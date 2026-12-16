from io import StringIO

import pytest
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.core.management import CommandError, call_command
from django.utils import timezone

from dj_craft_tally.admin.activities import ProjectStockReservationInline
from dj_craft_tally.admin.equipment import EquipmentMaterialInline
from dj_craft_tally.models import (
    Equipment,
    EquipmentMaterial,
    InventoryTransaction,
    Material,
    Project,
    ProjectSchedule,
    Workshop,
)


@pytest.fixture
def other(db):
    return Workshop.objects.create(name="Other")


def test_draft_revalidates_persisted_lines(material, other):
    entry = InventoryTransaction.objects.create(
        workshop=material.workshop, kind="receive", occurred_at=timezone.now()
    )
    foreign = Material.objects.create(workshop=other, unit=material.unit, name="Clay")
    stale = InventoryTransaction.objects.get(pk=entry.pk)
    entry.workshop = other
    entry.save()
    with pytest.raises(ValidationError, match="transaction's workshop"):
        stale.lines.create(material=material, quantity=1)
    line = entry.lines.create(material=foreign, quantity=1)
    entry.workshop = material.workshop
    with pytest.raises(ValidationError) as error:
        entry.save()
    assert "workshop" in error.value.message_dict
    call_command("check_workshop_links")
    # Simulate a legacy row, bypassing the public ledger manager.
    InventoryTransaction._base_manager.filter(pk=entry.pk).update(
        workshop=material.workshop
    )
    with pytest.raises(ValidationError, match="workshop"):
        stale.post()
    entry.refresh_from_db()
    assert not entry.posted
    assert material.stock_balance() == foreign.stock_balance() == 0
    output = StringIO()
    with pytest.raises(CommandError, match="1 inconsistent"):
        call_command("check_workshop_links", stdout=output)
    assert str(line.pk) in output.getvalue()
    line.material = material
    line.save()
    entry.post()
    assert material.stock_balance() == 1


def test_reserved_schedule_and_parents(material, other):
    project = Project.objects.create(workshop=material.workshop, name="A")
    second = Project.objects.create(workshop=other, name="B")
    schedule = ProjectSchedule.objects.create(project=project, starts_at=timezone.now())
    stale = ProjectSchedule.objects.get(pk=schedule.pk)
    schedule.project = second
    schedule.save()
    with pytest.raises(ValidationError, match="project's workshop"):
        stale.stock_reservations.create(material=material, quantity=1)
    schedule.project = project
    schedule.save()
    schedule.stock_reservations.create(material=material, quantity=1)
    schedule.project = second
    with pytest.raises(ValidationError) as error:
        schedule.save()
    assert "project" in error.value.message_dict
    for parent in [material, project]:
        parent.workshop = other
        with pytest.raises(ValidationError, match="cannot change workshop"):
            parent.save(update_fields=["workshop"])


def test_equipment_link_validates_stale_equipment(material, other):
    equipment = Equipment.objects.create(workshop=other, name="Press")
    stale = Equipment.objects.get(pk=equipment.pk)
    equipment.workshop = material.workshop
    equipment.save()
    with pytest.raises(ValidationError, match="same workshop"):
        EquipmentMaterial.objects.create(
            equipment=stale,
            material=Material.objects.create(
                workshop=other, name="Ink", unit=material.unit
            ),
        )
    equipment.material_associations.create(material=material)
    equipment.workshop = other
    with pytest.raises(ValidationError, match="workshop"):
        equipment.save()


@pytest.mark.parametrize("kind", ["equipment", "schedule"])
def test_new_parent_inline_reports_material_error(kind, material, other, rf, admin_user):
    request = rf.get("/")
    request.user = admin_user
    if kind == "equipment":
        parent = Equipment(workshop=other, name="Press")
        inline = EquipmentMaterialInline(Equipment, admin.site)
        data = {"role": "input", "reserve_quantity": "0"}
    else:
        parent = ProjectSchedule(
            project=Project.objects.create(workshop=other, name="Test"),
            starts_at=timezone.now(),
        )
        inline = ProjectStockReservationInline(ProjectSchedule, admin.site)
        data = {"quantity": "1"}
    formset = inline.get_formset(request, parent)(
        instance=parent,
        prefix="links",
        data={
            "links-TOTAL_FORMS": "1",
            "links-INITIAL_FORMS": "0",
            "links-0-material": str(material.pk),
            **{f"links-0-{key}": value for key, value in data.items()},
        },
    )
    assert not formset.is_valid()
    assert "material" in formset.errors[0]
