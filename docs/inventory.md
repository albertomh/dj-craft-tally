# Materials and inventory

## Receive material

1. Create a **Material** in a workshop. Choose its kind and stock unit, such as grams.
2. Create a **Material lot** for the material. Enter package count and quantity per package in
   the stock unit. Add supplier, receipt date and reference if known.
3. Save. The app posts a receipt for package count × quantity per package.

The material's stock unit cannot change once referenced by a lot, inventory line or blueprint
requirement. A lot's material, package quantities, receipt date and reference cannot change
after creation. Correct a receipt with a new inventory transaction. Lots created before
automatic receipts were introduced are not backfilled.

To record a lot's purchase cost, link it to a [currency transaction](records.md). Do not create
a second receipt for the same lot.

## Record a movement

1. Create an **Inventory transaction** with workshop, kind and occurrence time. Optionally link
   a project or activity in the same workshop.
2. Add one or more lines with a material and signed, nonzero quantity in its stock unit. Select
   the lot when known. For example, `-42.5` records consumption; `500` adds stock.
3. Save, select the transaction in the list and use the **Post** action.

Drafts do not affect stock. A posted transaction and its lines cannot be edited or deleted. Post
a new transaction to correct an error. The kind describes the movement; the signed line quantity
determines its effect. Convert quantities to the stock unit before entry.

A material's on-hand balance is the sum of its posted lines. Scheduled reservations reduce
available stock, but do not change the ledger. See
[scheduling](projects.md#schedule-work-and-reserve-stock).

## Check workshop links

Run `python manage.py check_workshop_links` to find inconsistent links in inventory
transactions, lines, lots, reservations and equipment materials. Use `--database ALIAS`
to select a database. The command is read-only. If it finds inconsistencies, it lists
the affected model names and record IDs and exits with an error.

A draft can move only if its lines and linked records match the destination. Posting
rechecks stored relationships. Correct a failed draft by editing its lines or header.
Schedules can move between projects if reservations still match the workshop. Projects
with reservations, activities or inventory transactions and materials with dependent
quantities cannot move. Equipment must remain in the same workshop as linked materials.

Use instance saves and change related fields together. Bulk writes, raw SQL and fixture
loads can bypass model validation. Serialize concurrent parent moves and child creation
in the host. Creating an equipment material link through a related manager also checks
that the equipment and material belong to the same workshop.
