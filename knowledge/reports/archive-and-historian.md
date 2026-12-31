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

SysCAD reload of an externally edited `.sac` is unverified on build
139.37100 (it needs a live slot and the Foundry copy). Whether the `.sac` is
overwritten on save or close was not tested; warn rather than call the edit safe.
Have the user reload the configuration from Project Settings and check the
messages.

Verify enabled tables, output paths, period/trigger, units, significant digits,
first-point policy and clearing/retention settings. A table with neither a
period nor a trigger does not accumulate data. Message/Event logging options
are separate from [command-script Conditions exports](../automation/command-scripts.md).

Aggregate functions have units and timing requirements. In particular, the
documented `Sum`/`SumTotal` flow inputs use a per-second basis; do not integrate
a t/h value as though it were t/s. Check recording interval and simulation
timestep independently. Read output databases in URI read-only mode.

---
