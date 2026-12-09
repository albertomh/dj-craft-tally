from datetime import UTC, date, datetime
from decimal import Decimal
from http import HTTPStatus

import pytest
from django.core.exceptions import ValidationError
from django.test import override_settings

from dj_craft_tally.models import CurrencyTransaction, Equipment, Workshop


@pytest.mark.django_db
def test_equipment_admin_shows_linked_purchase(client, django_user_model):
    user = django_user_model.objects.create_superuser(username="admin", password="pw")
    client.force_login(user)
    workshop = Workshop.objects.create(name="Workshop")
    equipment = Equipment.objects.create(
        workshop=workshop, name="Caliper", acquired_on=date(2026, 1, 2)
    )
    CurrencyTransaction.objects.create(
        workshop=workshop,
        equipment=equipment,
        description="Caliper purchase",
        created_at=datetime(2026, 1, 3, 12, tzinfo=UTC),
        amount=Decimal("-112.28"),
        currency_id="GBP",
    )
    with override_settings(ROOT_URLCONF="tests.admin_urls", ALLOWED_HOSTS=["testserver"]):
        response = client.get(f"/admin/crafttally/equipment/{equipment.pk}/change/")
    assert response.status_code == HTTPStatus.OK
    assert b"Caliper purchase" in response.content
    assert b"112.28" in response.content
    assert b"2026-01-03" in response.content
    form = response.context["adminform"].form
    assert not form.fields["acquired_on"].required
    assert form["acquired_on"].value() == date(2026, 1, 2)


@pytest.mark.django_db
@pytest.mark.parametrize("acquired_on", [None, date(2026, 1, 3)])
def test_equipment_acquired_date_is_optional_and_can_be_cleared(workshop, acquired_on):
    equipment = Equipment(workshop=workshop, name="Caliper", acquired_on=acquired_on)
    equipment.full_clean()
    equipment.save()
    equipment.refresh_from_db()
    assert equipment.acquired_on == acquired_on
    equipment.acquired_on = None
    equipment.full_clean()
    equipment.save()
    equipment.refresh_from_db()
    assert equipment.acquired_on is None


@pytest.mark.django_db
def test_equipment_acquired_date_rejects_invalid_dates(workshop):
    equipment = Equipment(workshop=workshop, name="Caliper", acquired_on="2026-02-30")
    with pytest.raises(ValidationError) as error:
        equipment.full_clean()
    assert "acquired_on" in error.value.message_dict
