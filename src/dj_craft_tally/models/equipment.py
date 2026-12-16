"""Core domain models for equipment."""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from dj_craft_tally.identifiers import uuid7
from dj_craft_tally.models.core import Workshop

QUANTITY_MAX_DIGITS = 15
QUANTITY_DECIMAL_PLACES = 6
MONEY_DECIMAL_PLACES = 2
MAX_SCALE_TO_BASE = Decimal("999999999.999999")


class Equipment(models.Model):
    """A workshop machine or tool used to carry out activities."""

    class Kind(models.TextChoices):
        THREE_D_PRINTER = "3d_printer", _("3D printer")
        LASER_CUTTER = "laser_cutter", _("Laser cutter")
        CNC_MACHINE = "cnc_machine", _("CNC machine")
        CUTTING_MACHINE = "cutting_machine", _("Cutting machine")
        OTHER = "other", _("Other")

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    workshop = models.ForeignKey(
        Workshop,
        verbose_name=_("Workshop"),
        on_delete=models.PROTECT,
        related_name="equipment",
    )
    name = models.CharField(_("Name"), max_length=200)
    kind = models.CharField(_("Type"), max_length=32, choices=Kind, default=Kind.OTHER)
    technology = models.CharField(_("Technology"), max_length=100, blank=True)
    manufacturer = models.CharField(_("Manufacturer"), max_length=100, blank=True)
    model = models.CharField(_("Model"), max_length=100, blank=True)
    acquired_on = models.DateField(
        _("Purchased or first used on"),
        blank=True,
        null=True,
        help_text=_("Date purchased or first put into use, if known."),
    )
    notes = models.TextField(_("Notes"), blank=True)

    class Meta:
        verbose_name = _("Equipment")
        verbose_name_plural = pgettext_lazy("plural", "Equipment")
        ordering = ("name",)
        constraints = (
            models.UniqueConstraint(
                fields=["workshop", "name"], name="unique_workshop_equipment_name"
            ),
        )

    def __str__(self) -> str:
        return self.name

    def clean(self):
        super().clean()
        if (
            not self._state.adding
            and self.material_associations.exclude(
                material__workshop_id=self.workshop_id
            ).exists()
        ):
            raise ValidationError(
                {"workshop": _("Linked materials must belong to this workshop.")}
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
