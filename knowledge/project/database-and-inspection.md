# Saved Database and Project Inspection

## Evidence Hierarchy

Use the narrowest authoritative source for each question:

| Question | Preferred evidence |
|---|---|
| SysCAD build and saved solver mode | `Project.spj` |
| Species, loaded libraries, available models, PSD definitions | Active `.cfg` |
| Placed units and saved configuration | Read-only `ModelData.db3` |
| Current values and Access Window status | Native CSV tags plus selected-window observation |
| Custom control behavior | `Controls/*.pgm`, PID and SetTag records |
| Reaction behavior | Unit RB configuration plus linked `.rct` |
| Effective species properties | SysCAD Species viewer or SDB Editor |
| Topology and connections | SysCAD flowsheet; database only as supporting evidence |

Always distinguish saved data from unsaved live state. A database audit cannot
see changes that have not been saved by SysCAD.
`Solve()` does not update the database. Follow [authority](../authority.md)
before saving; wait for completion and record the revision/time. Old revisions can be
pruned; preserve an external baseline before testing. Do not save unaccepted
perturbations just to inspect them; export live tags instead.

---

## Reading `ModelData.db3`

Use SQLite URI read-only mode and enforce query-only behavior:

```python
import sqlite3
from contextlib import closing
from pathlib import Path

database = Path("ModelData.db3").resolve()
with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as connection:
    connection.execute("PRAGMA query_only = ON")
    connection.execute("BEGIN")
    tables = connection.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
```

Typical inspection sequence:

1. Discover table/column schema. Read `$Revisions` and require the latest
  revision with both `ModelTblState` and `ConnectTblState` equal to `Done`. If none exists
  or essential schema is unsupported, report the database limitation and what
  other files show; do not use an incomplete save or report an empty model.
2. Read `$Models` at that revision to map `Tag` to `Class`.
3. Query the same-named class table, where present, by `Tag` and `RevNo`.
4. Follow linked submodel records only when needed.
5. Correlate the unit with controllers and connected streams.

Keep related queries in one read transaction at the same revision. Quote
discovered table names correctly; use bound parameters for tag/revision values.
`$Connects` endpoints can include port suffixes, so bare-tag equality may miss
them. Do not invent live property paths from database columns.

The database schema is internal and build-dependent. Values such as
`<<SR_Cfg>>` or `[[NdJoins]]` are persistence references, not ordinary process
values. Preserve them as evidence; do not rewrite or casually interpret them.

Class-table records often contain both requested settings and calculated
results. The schema does not reliably encode the Access Window's white, grey,
or controller-driven status. Confirm that distinction in live SysCAD before
changing a value or reporting it as an input.

---

## Complete Unit Review

For each unit, report:

1. Tag, class, description, active/on/hold state, and solution method.
2. Selected operating method and required/setpoint values.
3. Enabled energy, reaction, PSD, partition, or other submodels.
4. Relevant calculated outputs, clearly labelled as outputs.
5. Incoming and outgoing streams and any recycle role.
6. PGM, PID, demand, or SetTag logic that can override settings.
7. Physical feasibility, units, and convergence implications.
8. Evidence source and whether it is saved or live.

Use authorized live CSV reports and selected-window observation when input
status, current values, writable tags or unsaved changes matter. COM is limited
to the identification checks described in [authority](../authority.md).
Inspect PGM/PID, SetTag and demand writers before calling a value effective.

---

## Productive Evidence Workflow

Start with one named symptom, controlling input/code path, falsifiable hypothesis
and cheap check. Prefer a small native export and targeted regression to broad
unstructured searches or repeated full solves. Allow automatic source reload;
record only the checks actually performed, with runtime limits when applicable.

Use screenshots where appearance/state matters, SQLite for saved inventories,
and native CSV for current precise values. A reviewer or previous AI summary
is a lead, not evidence. A failed search or locked file is an inspection gap,
not proof of no dependencies. Preserve a clear distinction between observed
facts, engineering assumptions and unresolved hypotheses.

## Archived databases

Inspect archived databases read-only or deserialize an archived copy into
memory with query-only enabled. Missing revision rows do not prove units were
deleted. See [file safety](file-editing-and-dependencies.md) for backups.
