"""Report legacy workshop mismatches without modifying any rows."""

from django.core.management.base import BaseCommand, CommandError
from django.db.models import F, Q

from dj_craft_tally.models import (
    EquipmentMaterial,
    InventoryTransaction,
    InventoryTransactionLine,
    ProjectStockReservation,
)


class Command(BaseCommand):
    help = "List inconsistent workshop links by model and primary key."

    def add_arguments(self, parser):
        parser.add_argument("--database", default="default")

    def handle(self, **options):
        checks = [
            InventoryTransaction.objects.filter(
                Q(project__isnull=False) & ~Q(project__workshop=F("workshop"))
                | Q(activity__isnull=False) & ~Q(activity__workshop=F("workshop"))
                | Q(project__isnull=False, activity__isnull=False)
                & ~Q(activity__project=F("project"))
            ),
            InventoryTransactionLine.objects.filter(
                ~Q(material__workshop=F("transaction__workshop"))
                | Q(material_lot__isnull=False) & ~Q(material_lot__material=F("material"))
            ),
            ProjectStockReservation.objects.exclude(
                material__workshop=F("schedule_entry__project__workshop")
            ),
            EquipmentMaterial.objects.exclude(
                material__workshop=F("equipment__workshop")
            ),
        ]
        count = 0
        for rows in checks:
            ids = (
                rows.using(options["database"])
                .order_by("pk")
                .values_list("pk", flat=True)
            )
            for pk in ids.iterator():
                self.stdout.write(f"{rows.model.__name__} {pk}")
                count += 1
        if count:
            message = f"Found {count} inconsistent records."
            raise CommandError(message)
