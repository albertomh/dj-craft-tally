from decimal import Decimal

import pytest
from django.contrib import admin
from django.test import RequestFactory
from django.utils import timezone

from dj_craft_tally.models import (
    BlueprintMaterialRequirement,
    InventoryTransaction,
    InventoryTransactionLine,
    Material,
    Project,
    Unit,
    Workshop,
)
from dj_craft_tally.services import stock_balances


@pytest.mark.django_db
def test_balances_and_complete_blueprint_runs(
    workshop, gram, blueprint, material
) -> None:
    clay = material
    glaze = Material.objects.create(name="Glaze", unit=gram, workshop=workshop)
    blueprint.output_quantity = 2
    assert clay.stock_balance() == 0
    assert blueprint.available_runs() is None
    assert blueprint.available_output() is None
    for stock_material, quantity in [(clay, 100), (clay, -10), (glaze, 12)]:
        movement = InventoryTransaction.objects.create(
            workshop=workshop, kind="adjust", occurred_at="2026-01-01T00:00Z"
        )
        InventoryTransactionLine.objects.create(
            transaction=movement, material=stock_material, quantity=quantity
        )
        movement.post()
    BlueprintMaterialRequirement.objects.create(
        blueprint=blueprint, material=clay, quantity=Decimal("20")
    )
    BlueprintMaterialRequirement.objects.create(
        blueprint=blueprint, material=glaze, quantity=Decimal("5")
    )
    assert clay.stock_balance() == Decimal("90")
    assert blueprint.available_runs() == 2  # noqa: PLR2004
    assert blueprint.available_output() == Decimal("4")

    movement = InventoryTransaction.objects.create(
        workshop=workshop, kind="adjust", occurred_at="2026-01-01T00:00Z"
    )
    InventoryTransactionLine.objects.create(
        transaction=movement, material=glaze, quantity=-20
    )
    movement.post()
    assert blueprint.available_runs() == 0


def test_batch_exact_posted_only(material, workshop, gram, django_assert_num_queries):
    debt, cancelled, empty, excluded = [
        Material.objects.create(workshop=workshop, unit=gram, name=name)
        for name in ("Debt", "Cancelled", "Empty", "Excluded")
    ]
    entry = InventoryTransaction.objects.create(
        workshop=workshop, kind="adjust", occurred_at=timezone.now()
    )
    for target, quantity in [
        (material, "999999999.999999"),
        (material, "0.000002"),
        (material, "-999999999.999999"),
        (debt, "-1.125"),
        (cancelled, "0.123456"),
        (cancelled, "-0.123456"),
        (excluded, "9"),
    ]:
        entry.lines.create(material=target, quantity=Decimal(quantity))
    entry.post()
    draft = InventoryTransaction.objects.create(
        workshop=workshop, kind="adjust", occurred_at=timezone.now()
    )
    draft.lines.create(material=material, quantity=10)
    project = Project.objects.create(workshop=workshop, name="Plan")
    schedule = project.schedule_entries.create(starts_at=timezone.now())
    schedule.stock_reservations.create(material=material, quantity=1)
    scoped = [material, debt, cancelled, empty]
    with django_assert_num_queries(1):
        balances = stock_balances(iter(scoped))
    assert balances == {m.pk: m.stock_balance() for m in scoped}
    assert balances == {
        material.pk: Decimal("0.000002"),
        debt.pk: Decimal("-1.125"),
        cancelled.pk: Decimal(0),
        empty.pk: Decimal(0),
    }
    with django_assert_num_queries(0):
        assert stock_balances([]) == {}
    with pytest.raises(ValueError, match="saved"):
        stock_balances([Material()])


@pytest.mark.parametrize("size", [1, 50])
def test_material_page_queries(
    size, workshop, gram, django_assert_num_queries, admin_user
):
    materials = Material.objects.bulk_create(
        [Material(workshop=workshop, name=str(i), unit=gram) for i in range(size)]
    )
    with django_assert_num_queries(1):
        assert len(stock_balances(materials)) == size
    request = RequestFactory().get("/")
    request.user = admin_user
    model_admin = admin.site._registry[Material]
    page = model_admin.get_changelist_instance(request)
    with django_assert_num_queries(0):
        for row in page.result_list:
            assert model_admin.display_stock_balance(row)
            assert model_admin.display_available_stock(row)


@pytest.mark.django_db(databases=["default", "other"])
def test_batch_rejects_mixed_databases(material):
    other = Workshop.objects.using("other").create(name="Remote")
    unit = Unit.objects.using("other").create(code="x", name="Remote", symbol="x")
    remote = Material.objects.using("other").create(workshop=other, name="X", unit=unit)
    with pytest.raises(ValueError, match="one database"):
        stock_balances([material, remote])


def test_blueprint_admin_reuses_runs(blueprint, material, django_assert_num_queries):
    blueprint.requirements.create(material=material, quantity=1)
    model_admin = admin.site._registry[type(blueprint)]
    with django_assert_num_queries(2):
        assert model_admin.display_available_runs(blueprint) == 0
        assert model_admin.display_available_output(blueprint)
