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

Verify enabled tables, output paths, period/trigger, units, significant digits,
first-point policy and clearing/retention settings. A table with neither a
period nor a trigger does not accumulate data. Message/Event logging options
are separate from [command-script Conditions exports](../automation/command-scripts.md).

Aggregate functions have units and timing requirements. In particular, the
documented `Sum`/`SumTotal` flow inputs use a per-second basis; do not integrate
a t/h value as though it were t/s. Check recording interval and simulation
timestep independently. Read output databases in URI read-only mode.

---
