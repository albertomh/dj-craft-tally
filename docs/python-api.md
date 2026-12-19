# Python integration

Import models from `dj_craft_tally.models`. The Django app label is `crafttally`. Use `Decimal`
for quantities and amounts.

## Display unit names

Use `unit.display_name` for the standard unit name in the active Django language.
Custom units and renamed standard units keep their stored names. The `name`,
`code` and `symbol` fields stay unchanged, and `str(unit)` returns the symbol.

## Post inventory

```python
from decimal import Decimal
from django.utils import timezone
from dj_craft_tally.models import InventoryTransaction, InventoryTransactionLine

movement = InventoryTransaction.objects.create(
    workshop=workshop,
    kind=InventoryTransaction.Kind.CONSUME,
    occurred_at=timezone.now(),
    project=project,
)
InventoryTransactionLine.objects.create(
    transaction=movement, material=material, quantity=Decimal("-42.5")
)
movement.post()

on_hand = material.stock_balance()
reserved = material.scheduled_reservation_balance()
available = material.available_stock_balance()
```

Create a `MaterialLot` through its model instance to post its receipt automatically. Do not
bulk-create lots or ledger records. Ledger bulk updates and deletes are also blocked. Posted
records are immutable; post corrections as new records.

## Estimate a blueprint

```python
runs = blueprint.available_runs()  # int or None
output = blueprint.available_output()  # Decimal or None
breakdown = blueprint.cost_per_output_unit()
# breakdown.cost_per_unit maps currency codes to Decimal values.
# breakdown.usages contains the lots, quantities and costs used.
last_made = blueprint.last_made()  # datetime or None
```

See [blueprints](blueprints.md) for the estimate's assumptions.

## Change project status

```python
from dj_craft_tally.models import Project

project.set_status(Project.Status.ACTIVE, notes="Started cutting")
```

`set_status()` accepts an optional `occurred_at`. Saving a changed status also records history.
Bulk updates of project status are blocked. Save activities individually; bulk creation and bulk
updates of their ownership are blocked.

## Forecast consumables

```python
from dj_craft_tally.services import consumable_forecast

forecast = consumable_forecast(equipment_material, months=3)
print(forecast.available_quantity, forecast.depletion_at)
```

The lookback defaults to three calendar months. Pass a timezone-aware `as_of` for a reproducible
forecast; `months` must be at least one. The service sums negative posted **Consumed** lines for
the material linked to activities on that equipment, divides by the full lookback duration and
projects available stock to zero. It returns `None` for depletion when consumption is zero. The
result also includes stock, scheduled reservations, reserve quantity, consumption and daily
average.

## Report expenditure

```python
from datetime import date
from dj_craft_tally.services import expenditure_periods

periods = expenditure_periods(as_of=date(2026, 6, 30))
# Each entry has key, label and totals (currency code -> Decimal).
```

The report covers negative transactions through the supplied UTC date, across workshops. It
groups currencies separately. The last-week window starts seven days before that date and is
limited to transactions in the current year.

## Customize admin

`dj_craft_tally.sites.CustomAdminSite.dashboard_context(request)` returns the dashboard's
read-only metrics. A host can subclass the site and override this method and its template to add
metrics. The supplied dashboard aggregates data across workshops; host projects must implement
any required access isolation.

## Read stock for a list

Apply the host's access rules to select the materials the user can see. Pass those
saved materials from a single database to `stock_balances()`.

```python
from dj_craft_tally.services import stock_balances

page = list(visible_materials.select_related("unit").with_scheduled_reservations()[:50])
posted = stock_balances(page)
for material in page:
    on_hand = posted[material.pk]
    available = on_hand - material.scheduled_reservation_balance()
```

Each ID maps to a Decimal in its own stock unit, including zero for unused materials.
Drafts and reservations are excluded. Signed quantities are added in Python to preserve
decimal precision on SQLite. Each batch of up to 500 distinct IDs takes one ledger query.
For a single material, `material.stock_balance()` remains available.
