# Projects and activities

## Track a project

Create a **Project** in a workshop and optionally select a blueprint from that workshop. Change
its status as work progresses: planned, active, stalled, complete or abandoned. The initial
status and subsequent changes appear in read-only status history. Set the completion date when
appropriate.

## Schedule work and reserve stock

1. Add a schedule entry with a start time on the project form and save.
2. Create a **Project stock reservation**, selecting the schedule entry, material and positive
   quantity in the material's stock unit. The material must be in the project's workshop.
3. Change the schedule entry to complete or cancelled when it no longer holds stock.

Only scheduled entries count towards reservations. Available stock is posted stock minus
scheduled reservations and can be negative. Reservations do not post inventory movements. Each
material can appear once per schedule entry.

## Record work

Create an **Activity** with a name and workshop. Optionally link a project, blueprint,
equipment, process step and financial transaction from the same workshop. If a project is
selected, the workshop can be inferred. Add a timestamp when known, an outcome and notes as
needed. Activities can also stand alone for maintenance or other work.  
Activities can be planned ahead by setting `planned_for`. This optional start time is
independent of `occurred_at`: planning or rescheduling does not record that work occurred,
change the project's status, or post inventory movements. Clear it to remove the plan.
Host projects can add collaboration and assignment interfaces around these activities.

Activities can optionally identify the user who recorded them through `recorded_by`.

Use the activity's inline forms to record:

- **Materials**: input, output or waste. A quantity and unit are both optional, but must be
  supplied together.
- **Measurements**: named quantities with units, such as actual duration.
- **Feedback**: notes about the work; save first to manage attached files.

Observations do not change stock. Post an [inventory
transaction](inventory.md#record-a-movement) for the movement. An activity material can link to
a posted line for the same activity and material: output requires a positive line, input or
waste a negative line. The observed quantity need not match the ledger line.

## Reuse a process

Create a **Process** in a workshop and add ordered, named **Process steps** with optional
instructions. Link activities to steps as work occurs. Steps do not schedule work or require
every step to be completed; the activity name remains independent of the process.

## Importing projects and updating status

Use `Project.objects.create()` for each imported project, setting `created_at` to the known
creation time. Replay known transitions with `set_status(status, occurred_at=..., notes=...)`.
Use an outer transaction on the same database for an all-or-nothing import. Upgrading from
0.11.0 leaves existing entries and gaps unchanged. No historical dates are inferred.

Bulk project creation and queryset status changes are rejected. History entries cannot
be bulk created, edited or individually removed. Deleting the project still cascades to
its history. For notes alone, use `save(update_fields=["description"])` so a stale copy
cannot restore an earlier status.

Each status save reads the persisted status on the write database in the same transaction
as the history insert. On databases supporting row locks, competing writers wait their
turn and each transition starts from the last committed status. A full save of a stale
instance can therefore change status back. SQLite may reject overlapping writes with a
database lock error. Retry the entire transaction with a freshly loaded project.
