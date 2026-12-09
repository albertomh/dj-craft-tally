# Equipment and consumables

Create **Equipment** in a workshop to record a machine or tool. Link activities and currency
transactions to it to keep work and costs together.

Optionally record **Purchased or first used on** (`Equipment.acquired_on`) as a date. Leave it
blank when unknown; it records when you acquired the equipment or began using it, independently
of any linked purchase transaction.

On the equipment form, add materials used by the equipment. Choose input or replacement and
optionally set a reserve quantity in the material's stock unit. The equipment and material must
belong to the same workshop.

To forecast consumption in Python, use `consumable_forecast()` from [Python
integration](python-api.md#forecast-consumables). It considers posted consumption linked to
activities on that equipment. The forecast reports the configured reserve separately; its
depletion date estimates when available stock reaches zero.
