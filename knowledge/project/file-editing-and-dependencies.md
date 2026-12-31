# File Editing and Tag Dependencies

Follow [authority](../authority.md) for permitted edits and backups.
The format-specific references are [PGM](../pgm/language.md),
[reactions](../chemistry/reactions.md), [command scripts](../automation/command-scripts.md),
[CSV tags](../automation/tag-exchange.md), [tag lists and trends](tag-lists-and-trends.md)
and [reports](../reports/overview.md).


## Bulk Tag Change Tool

**When to use:** Native model-tag renaming uses the supported
[Bulk Tag Change tool](https://help.syscad.net/Bulk_Tag_Change).
Public PGM symbols are source-editable, with coordinated dependency migration;
do not confuse those with directly editing managed model persistence.

Model and public PGM names can be consumed by includes, PID/SetTag controllers,
Excel report keywords, archive/historian configuration and external scripts.
Before removal or renaming, search exact names and dynamically constructed
paths. Inspect XLSX shared strings, inline strings, formulas and defined names
with ZIP/XML or a workbook reader; ordinary text search is insufficient.

A human performs model renaming with the supported SysCAD utility. Verify its
scope and options for the installed build. Do not promise regex compatibility,
automatic updates to every external file or rollback-atomic changes without
proof. Coordinate source/report updates, reload and rerun dependent reports.
A failed/locked search is not a clean dependency audit.

---
