from decimal import Decimal

import pytest
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import RequestFactory
from django.utils.translation import override

from dj_craft_tally.models import Unit


@pytest.mark.django_db
def test_initial_units_define_dimensions_and_base_scales() -> None:
    kilogram = Unit.objects.get(code="kg")

    assert kilogram.dimension == Unit.Dimension.MASS
    assert kilogram.scale_to_base == Decimal("1000")
    assert kilogram.base_unit.code == "g"
    assert kilogram.base_unit.base_unit_id == kilogram.base_unit_id
    assert set(Unit.objects.values_list("code", flat=True)) == {
        "item",
        "g",
        "kg",
        "mL",
        "L",
        "mm",
        "cm",
        "m",
        "mm2",
        "cm2",
        "m2",
        "s",
        "min",
        "h",
        "oz",
        "lb",
        "in",
        "ft",
        "yd",
        "in2",
        "ft2",
        "yd2",
        "imp_pt",
        "imp_qt",
        "imp_gal",
    }
    assert Unit.objects.get(code="item").display_decimal_places == 0


@pytest.mark.django_db
def test_standard_unit_names_follow_the_reader_without_changing_data():
    unit = Unit.objects.get(code="kg")
    unit_admin = admin.site._registry[Unit]
    for language, expected in (
        ("es-es", "Kilogramo"),
        ("fr-fr", "Kilogramme"),
        ("de-de", "Kilogramm"),
        ("en-gb", "Kilogram"),
    ):
        with override(language):
            assert unit.display_name == expected
            assert unit_admin.unit_name(unit) == expected
            assert unit.name == "Kilogram"
            assert str(unit) == "kg"


@override("de-de")
def test_custom_unit_names_are_not_translation_keys():
    assert Unit(code="custom", name="Gram").display_name == "Gram"
    assert Unit(code="kg", name="Mass").display_name == "Mass"


@pytest.mark.django_db
def test_seeded_units_have_explicit_base_units():
    bases = {
        "count": "item",
        "mass": "g",
        "volume": "mL",
        "length": "mm",
        "area": "mm2",
        "time": "s",
    }
    for unit in Unit.objects.select_related("base_unit"):
        assert unit.base_unit.code == bases[unit.dimension]
        unit.full_clean()


@pytest.mark.django_db
def test_unit_base_validation():
    kilogram = Unit.objects.get(code="kg")
    kilogram.base_unit = Unit.objects.get(code="m")
    with pytest.raises(ValidationError, match="same dimension"):
        kilogram.full_clean()
    gram = Unit.objects.get(code="g")
    gram.base_unit = kilogram
    with pytest.raises(ValidationError, match="refer to itself"):
        gram.full_clean()
    gram.base_unit = gram
    gram.scale_to_base = Decimal("2")
    with pytest.raises(ValidationError, match="scale of 1"):
        gram.full_clean()
    kilogram.base_unit = None
    kilogram.full_clean()


@pytest.mark.django_db
def test_unit_scale_cannot_exceed_the_supported_range() -> None:
    unit = Unit(
        code="large-unit",
        name="Large unit",
        symbol="large",
        dimension=Unit.Dimension.COUNT,
        scale_to_base=Decimal("1000000000"),
    )

    with pytest.raises(ValidationError, match="less than or equal"):
        unit.full_clean()
    with pytest.raises(IntegrityError):
        unit.save()


@pytest.mark.django_db
def test_unit_display_precision_is_bounded_and_not_editable(gram):
    gram.display_decimal_places = 3
    gram.full_clean()
    gram.save()
    gram.refresh_from_db()
    assert gram.display_decimal_places == 3  # noqa: PLR2004
    gram.display_decimal_places = 7
    with pytest.raises(ValidationError):
        gram.full_clean()
    unit_admin = admin.site._registry[Unit]
    request = RequestFactory().get("/")
    request.user = get_user_model().objects.create_superuser(
        username="admin", password="test"
    )
    assert unit_admin.get_form(request).base_fields.keys() == {"code"}


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("code", "base", "scale"),
    [
        ("oz", "g", "28.349523"),
        ("lb", "g", "453.59237"),
        ("in", "mm", "25.4"),
        ("ft", "mm", "304.8"),
        ("yd", "mm", "914.4"),
        ("in2", "mm2", "645.16"),
        ("ft2", "mm2", "92903.04"),
        ("yd2", "mm2", "836127.36"),
        ("imp_pt", "mL", "568.26125"),
        ("imp_qt", "mL", "1136.5225"),
        ("imp_gal", "mL", "4546.09"),
    ],
)
def test_imperial_unit_scales(code, base, scale):
    unit = Unit.objects.get(code=code)
    assert unit.base_unit.code == base
    assert unit.scale_to_base == Decimal(scale)
