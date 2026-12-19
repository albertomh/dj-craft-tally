"""Core domain models for workshop inventory and projects."""

from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext, gettext_noop
from django.utils.translation import gettext_lazy as _

from dj_craft_tally.identifiers import uuid7

QUANTITY_MAX_DIGITS = 15
QUANTITY_DECIMAL_PLACES = 6
MONEY_DECIMAL_PLACES = 2
MAX_SCALE_TO_BASE = Decimal("999999999.999999")


class Workshop(models.Model):
    """A shared workshop that owns inventory, equipment, and projects."""

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    name = models.CharField(_("Name"), max_length=200)
    description = models.TextField(_("Description"), blank=True)
    created_at = models.DateTimeField(
        _("Created at"), default=timezone.now, editable=False
    )

    class Meta:
        verbose_name = _("Workshop")
        verbose_name_plural = _("Workshops")
        ordering = ("name",)

    def __str__(self) -> str:
        return self.name


class WorkshopMembership(models.Model):
    """A user's role in a workshop, using the host project's user model."""

    class Role(models.TextChoices):
        OWNER = "owner", _("Owner")
        MEMBER = "member", _("Member")

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    workshop = models.ForeignKey(
        Workshop,
        verbose_name=_("Workshop"),
        on_delete=models.CASCADE,
        related_name="memberships",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=_("User"),
        on_delete=models.CASCADE,
        related_name="crafttally_workshop_memberships",
    )
    role = models.CharField(_("Role"), max_length=16, choices=Role, default=Role.MEMBER)
    created_at = models.DateTimeField(
        _("Created at"), default=timezone.now, editable=False
    )

    class Meta:
        verbose_name = _("Workshop membership")
        verbose_name_plural = _("Workshop memberships")
        db_table = "crafttally_workshop_membership"
        ordering = ("workshop", "user")
        constraints = (
            models.UniqueConstraint(
                fields=["workshop", "user"], name="unique_workshop_membership"
            ),
        )

    def __str__(self) -> str:
        return _("%(user)s in %(workshop)s") % {
            "user": self.user,
            "workshop": self.workshop,
        }


# Match both values from the seed migration so a renamed unit stays as entered.
_STANDARD_UNIT_NAMES = {
    "item": gettext_noop("Item"),
    "g": gettext_noop("Gram"),
    "kg": gettext_noop("Kilogram"),
    "mL": gettext_noop("Millilitre"),
    "L": gettext_noop("Litre"),
    "mm": gettext_noop("Millimetre"),
    "cm": gettext_noop("Centimetre"),
    "m": gettext_noop("Metre"),
    "mm2": gettext_noop("Square millimetre"),
    "cm2": gettext_noop("Square centimetre"),
    "m2": gettext_noop("Square metre"),
    "oz": gettext_noop("Ounce"),
    "lb": gettext_noop("Pound"),
    "in": gettext_noop("Inch"),
    "ft": gettext_noop("Foot"),
    "yd": gettext_noop("Yard"),
    "in2": gettext_noop("Square inch"),
    "ft2": gettext_noop("Square foot"),
    "yd2": gettext_noop("Square yard"),
    "imp_pt": gettext_noop("Imperial pint"),
    "imp_qt": gettext_noop("Imperial quart"),
    "imp_gal": gettext_noop("Imperial gallon"),
    "s": gettext_noop("Second"),
    "min": gettext_noop("Minute"),
    "h": gettext_noop("Hour"),
}


class Unit(models.Model):
    """A global unit of measure used for inventory and outputs.

    ``base_unit`` identifies the unit used by ``scale_to_base``. Base units
    refer to themselves and have a scale of one. For example, kilograms have
    grams as their base and a scale of ``1000``. A null base is unspecified.
    """

    class Dimension(models.TextChoices):
        COUNT = "count", _("Count")
        MASS = "mass", _("Mass")
        VOLUME = "volume", _("Volume")
        LENGTH = "length", _("Length")
        AREA = "area", _("Area")
        TIME = "time", _("Time")

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    code = models.CharField(
        _("Code"),
        max_length=32,
        unique=True,
        help_text=_("A stable identifier, such as g, mL, or item."),
    )
    name = models.CharField(_("Name"), max_length=100)
    symbol = models.CharField(_("Symbol"), max_length=16)
    dimension = models.CharField(_("Dimension"), max_length=16, choices=Dimension)
    base_unit = models.ForeignKey(
        "self",
        verbose_name=_("Base unit"),
        on_delete=models.PROTECT,
        related_name="derived_units",
        null=True,
        blank=True,
        help_text=_("Unit in which the conversion scale is expressed, if known."),
    )
    display_decimal_places = models.PositiveSmallIntegerField(
        _("Decimal places"),
        default=2,
        validators=[MaxValueValidator(QUANTITY_DECIMAL_PLACES)],
        help_text=_("Decimal places used when displaying quantities in this unit."),
    )
    scale_to_base = models.DecimalField(
        _("Conversion factor"),
        max_digits=QUANTITY_MAX_DIGITS,
        decimal_places=QUANTITY_DECIMAL_PLACES,
        default=Decimal("1"),
        validators=[
            MinValueValidator(Decimal("0.000001")),
            MaxValueValidator(MAX_SCALE_TO_BASE),
        ],
        help_text=_("How many base units this unit represents within its dimension."),
    )

    class Meta:
        verbose_name = _("Unit")
        verbose_name_plural = _("Units")
        ordering = ("dimension", "scale_to_base", "name")
        constraints = (
            models.CheckConstraint(
                condition=models.Q(display_decimal_places__lte=QUANTITY_DECIMAL_PLACES),
                name="unit_display_decimal_places_within_range",
            ),
            models.UniqueConstraint(
                fields=["dimension", "symbol"], name="unique_unit_dimension_symbol"
            ),
            models.CheckConstraint(
                condition=models.Q(scale_to_base__lte=MAX_SCALE_TO_BASE),
                name="unit_scale_to_base_within_range",
            ),
        )

    @property
    def display_name(self) -> str:
        """Translate the standard unit names in the active language."""
        if _STANDARD_UNIT_NAMES.get(self.code) == self.name:
            return gettext(self.name)
        return self.name

    def __str__(self) -> str:
        return self.symbol

    def clean(self):
        super().clean()
        if not self.base_unit_id:
            return
        if self.base_unit_id == self.pk:
            if self.scale_to_base != Decimal("1"):
                raise ValidationError(
                    {"scale_to_base": _("A base unit must have a scale of 1.")}
                )
            return
        base = self.base_unit
        if base.dimension != self.dimension:
            raise ValidationError(
                {"base_unit": _("The base unit must have the same dimension.")}
            )
        if base.base_unit_id != base.pk or base.scale_to_base != Decimal("1"):
            raise ValidationError(
                {
                    "base_unit": _(
                        "The base unit must refer to itself and have a scale of 1."
                    )
                }
            )


class Currency(models.Model):
    """A currency and its display convention for monetary values."""

    class SymbolPosition(models.TextChoices):
        PREFIX = "prefix", _("Prefix")
        SUFFIX = "suffix", _("Suffix")

    code = models.CharField(_("Code"), primary_key=True, max_length=3)
    name = models.CharField(_("Name"), max_length=100)
    symbol = models.CharField(_("Symbol"), max_length=10)
    symbol_position = models.CharField(
        _("Symbol position"),
        max_length=6,
        choices=SymbolPosition.choices,
        default=SymbolPosition.PREFIX,
    )

    class Meta:
        verbose_name = _("Currency")
        verbose_name_plural = _("Currencies")
        db_table = "crafttally_currency"
        ordering = ("code",)

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"
