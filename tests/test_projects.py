import pytest
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import RequestFactory

import dj_craft_tally.admin as ct_admin
from dj_craft_tally.models import Blueprint, Project, ProjectStatusChange, Unit, Workshop


@pytest.mark.django_db
def test_project_names_are_unique_per_workshop() -> None:
    workshop = Workshop.objects.create(name="First")
    other = Workshop.objects.create(name="Second")
    Project.objects.create(name="Glaze test", workshop=workshop)
    Project.objects.create(name="Glaze test", workshop=other)
    duplicate = Project(name="Glaze test", workshop=workshop)
    with pytest.raises(ValidationError):
        duplicate.full_clean()
    with pytest.raises(IntegrityError), transaction.atomic():
        Project._base_manager.bulk_create([duplicate])


@pytest.mark.django_db
def test_project_records_immutable_status_history() -> None:
    workshop = Workshop.objects.create(name="Home")
    project = Project.objects.create(name="Tray", workshop=workshop)
    project.set_status(Project.Status.STALLED, notes="Waiting")
    assert list(project.status_changes.values_list("status", flat=True)) == [
        "planned",
        "stalled",
    ]
    with pytest.raises(ValidationError):
        project.status_changes.first().delete()


@pytest.mark.django_db
def test_project_rejects_foreign_workshop_blueprint() -> None:
    blueprint = Blueprint.objects.create(
        name="Guide",
        output_name="Guide",
        output_unit=Unit.objects.get(code="item"),
        workshop=Workshop.objects.create(name="Other"),
    )
    with pytest.raises(ValidationError, match="project's workshop"):
        Project.objects.create(
            name="Bad", workshop=Workshop.objects.create(name="Home"), blueprint=blueprint
        )


@pytest.mark.django_db
def test_project_status_history_entries_cannot_be_changed() -> None:
    project = Project.objects.create(
        name="Tray", workshop=Workshop.objects.create(name="Home")
    )
    change = project.status_changes.first()
    change.notes = "Changed"
    with pytest.raises(ValidationError, match="cannot be changed"):
        change.save()


def test_project_status_history_inline_cannot_add_records():
    request = RequestFactory().get("/")
    assert not ct_admin.ProjectStatusChangeInline(Project, admin.site).has_add_permission(
        request
    )


@pytest.mark.django_db
def test_project_status_history_inline_orders_newest_first():
    project = Project.objects.create(
        name="Tray",
        workshop=Workshop.objects.create(name="Home"),
        created_at="2026-01-01T00:00Z",
    )
    project.set_status(Project.Status.ACTIVE, occurred_at="2026-01-02T00:00Z")
    project.set_status(Project.Status.COMPLETE, occurred_at="2026-01-03T00:00Z")
    request = RequestFactory().get("/")
    request.user = get_user_model()(is_staff=True, is_superuser=True)

    changes = ct_admin.ProjectStatusChangeInline(Project, admin.site).get_queryset(
        request
    )

    assert list(changes.filter(project=project).values_list("status", flat=True)) == [
        Project.Status.COMPLETE,
        Project.Status.ACTIVE,
        Project.Status.PLANNED,
    ]


@pytest.mark.django_db
def test_partial_save_only_records_persisted_status_changes(workshop):
    project = Project.objects.create(name="Tray", workshop=workshop)
    project.status = Project.Status.ACTIVE
    project.description = "Walnut"
    project.save(update_fields=["description"])

    assert project.status_changes.count() == 1
    project.save(update_fields=["status"])
    assert list(project.status_changes.values_list("previous_status", "status")) == [
        ("", "planned"),
        ("planned", "active"),
    ]


def test_stale_status_writers_and_description_only_save(workshop):
    first = Project.objects.create(workshop=workshop, name="Tray")
    second = Project.objects.get(pk=first.pk)
    first.set_status(Project.Status.ACTIVE)
    second.set_status(Project.Status.STALLED)
    first.description = "Notes"
    first.save(update_fields=["description"])
    first.refresh_from_db()
    assert first.status == Project.Status.STALLED
    assert list(first.status_changes.values_list("previous_status", "status")) == [
        ("", "planned"),
        ("planned", "active"),
        ("active", "stalled"),
    ]


def test_history_failure_rolls_back_status(workshop, monkeypatch):
    project = Project.objects.create(workshop=workshop, name="Tray")

    def fail_insert(*args, **kwargs):
        raise IntegrityError

    monkeypatch.setattr(ProjectStatusChange, "save", fail_insert)
    with pytest.raises(IntegrityError):
        project.set_status(Project.Status.ACTIVE)
    project.refresh_from_db()
    assert project.status == Project.Status.PLANNED
    assert project.status_changes.count() == 1


def test_protected_history_and_project_cascade(workshop):
    project = Project.objects.create(workshop=workshop, name="Tray")
    history = project.status_changes.all()
    change = history.get()
    for operation in [
        lambda: Project.objects.bulk_create([Project(workshop=workshop, name="Other")]),
        lambda: Project.objects.update(status="active"),
        lambda: Project.objects.bulk_update([project], ["status"]),
        lambda: history.update(notes="changed"),
        lambda: history.bulk_update([change], ["notes"]),
        lambda: history.bulk_create([change]),
        history.delete,
    ]:
        with pytest.raises(ValidationError):
            operation()
    project.delete()
    assert not ProjectStatusChange.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_upgrade_from_011_preserves_history():
    executor = MigrationExecutor(connection)
    old = executor.migrate([("crafttally", "0012_feedback")]).apps
    workshop = old.get_model("crafttally", "Workshop").objects.create(name="Studio")
    projects = old.get_model("crafttally", "Project").objects
    project = projects.create(workshop=workshop, name="Tray", status="active")
    missing = projects.create(workshop=workshop, name="Missing")
    history = old.get_model("crafttally", "ProjectStatusChange").objects
    history.create(project=project, status="planned", occurred_at="2025-01-01T00:00Z")
    history.create(
        project=project,
        previous_status="planned",
        status="active",
        notes="Original",
        occurred_at="2025-02-01T00:00Z",
    )
    original = list(history.values())

    executor = MigrationExecutor(connection)
    executor.migrate(executor.loader.graph.leaf_nodes())
    assert list(ProjectStatusChange.objects.values()) == original
    assert not Project.objects.get(pk=missing.pk).status_changes.exists()
    Project.objects.get(pk=project.pk).set_status(Project.Status.COMPLETE)
    assert ProjectStatusChange.objects.get(status="complete").previous_status == "active"


@pytest.mark.django_db(databases=["other"])
def test_status_history_uses_write_database():
    workshop = Workshop.objects.using("other").create(name="Remote")
    project = Project.objects.using("other").create(workshop=workshop, name="Tray")
    project.set_status(Project.Status.ACTIVE)
    assert list(project.status_changes.values_list("status", flat=True)) == [
        "planned",
        "active",
    ]
