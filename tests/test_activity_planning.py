"""Activity plans remain independent of actual work and inventory."""

from datetime import timedelta

import pytest
from django.contrib import admin
from django.test import RequestFactory
from django.utils import timezone

from dj_craft_tally.models import Activity


@pytest.mark.django_db
def test_planning_and_rescheduling_do_not_record_work(workshop):
    start = timezone.now() + timedelta(days=2)
    project = workshop.projects.create(name="Bowls")
    activity = Activity.objects.create(project=project, name="Glaze", planned_for=start)
    activity.refresh_from_db()
    assert activity.planned_for == start
    assert activity.occurred_at is None
    assert activity.outcome == ""
    assert project.status_changes.count() == 1
    assert not workshop.inventory_transactions.exists()
    activity.planned_for += timedelta(days=1)
    activity.save()
    activity.occurred_at = timezone.now()
    activity.save()
    activity.refresh_from_db()
    assert activity.planned_for == start + timedelta(days=1)
    assert activity.occurred_at < activity.planned_for
    activity.planned_for = None
    activity.save()
    activity.refresh_from_db()
    assert activity.planned_for is None
    assert activity.occurred_at is not None


@pytest.mark.django_db
def test_planned_start_is_optional_and_editable_in_admin(workshop):
    activity = Activity.objects.create(workshop=workshop, name="Shape")
    assert activity.planned_for is None
    model_admin = admin.site._registry[Activity]
    assert "planned_for" in model_admin.get_fields(RequestFactory().get("/"), activity)
