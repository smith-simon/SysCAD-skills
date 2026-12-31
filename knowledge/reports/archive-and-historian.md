# Archive, Historian and Trends

## Historian / Trends

The SysCAD **Trend Window** plots tag values over time (Dynamic) or solve iterations (Steady State). The **Historian** archives trend data for later review.

For dependency audits, inspect historian tag configuration (often `.cat`), not
locked binary trend data. A locked file is an inspection limitation, not proof
that no references exist. Do not restart/delete historian data for diagnosis.

→ Reference: https://help.syscad.net/Historian | https://help.syscad.net/Trend_Window

---

## Archive Reporter

The official [Archive Reporter](https://help.syscad.net/Archive_Reporter) is
for **Dynamic** projects. Its text
configuration is `.sac`, edited through the Archive Editor and loaded/reloaded
from Project Settings. Tables can write SQLite, CSV or text; periods, offsets
and trigger conditions govern recording. It is not a generic ProBal
after-every-solve `.arc` mechanism.

### Editing a Dynamic `.sac`

The packaged Foundry Example `Archive.sac` is `;` commented INI text with
`[Options]`, `[Columns]`, `[MessageLog]`, `[EventLog]` and numbered `[Table1]`, `[Table2]` sections (`Name`, `On`, `Format`, `Path`, `Period` or `TriggerN`, and
`Field1 = ...`, `Field2 = ...`). A field line is `FieldN = "Title", Tag (units), Current`, with the
tag spelled as in the model and the unit in parentheses. To add a field, add one
line at the next unused `FieldN` in the requested table, copying the form of an
existing field line in that file, and leave other lines, comments, encoding and
line endings (CRLF in that example) unchanged. Take the tag from project
evidence, otherwise report it as unverified. Do not renumber or reorder other
fields, and do not add a `.sac` to a ProBal project for this purpose.

On build 139.37100, in a disposable copy of the Planning Example (the example's
`Archive.sac`), one added `Table7` field using an existing tag loaded with
error count 0 and the same 13 warnings as the unedited copy; the same edit with a
misspelled tag raised error count 1, so the counter does detect a bad
`.sac` field. That is a project load, not a reload from Project Settings, which
was not tested. After the `.sac` was edited externally while the project was
open, switching to another project without saving retained the edit
byte-for-byte. One project save with the `.sac` edited externally while open
also retained the edit (hash unchanged), so on this build neither switching nor
a save overwrote it. That tests one edit to one field title and one save, not
every `.sac` setting or in-app archive edit. Still warn that SysCAD may
overwrite external edits, and have the user check the messages after loading.

Verify enabled tables, output paths, period/trigger, units, significant digits,
first-point policy and clearing/retention settings. A table with neither a
period nor a trigger does not accumulate data. Message/Event logging options
are separate from [command-script Conditions exports](../automation/command-scripts.md).

Aggregate functions have units and timing requirements. In particular, the
documented `Sum`/`SumTotal` flow inputs use a per-second basis; do not integrate
a t/h value as though it were t/s. Check recording interval and simulation
timestep independently. Read output databases in URI read-only mode.

---
