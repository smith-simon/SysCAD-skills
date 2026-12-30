# AI-Assisted SysCAD Project Inspection

This guide describes a project-agnostic workflow for an AI agent working beside
a modeller in a SysCAD project. It focuses on evidence, safe tooling, and the
boundary between offline inspection and live SysCAD behavior.

---

## Recognising a SysCAD Project

A folder-based project commonly has a `.spf` directory containing:

- `Project.spj`: project metadata, build, mode, and active CFG path
- `ModelData.db3`: revisioned saved model data
- `Controls/`: PGM controller source
- `Reactions/`: reaction files and possible local species data
- graphics folders containing `.scg` or related SysCAD-managed files
- optional reports, historian data, scenarios, and option files

The CFG may be outside the `.spf` directory. Resolve the `CfgFile` value from
`Project.spj`, including `$Prj`, `..`, and Windows path separators. A convenient
copy found nearby is not necessarily the active configuration.

---

## Evidence Hierarchy

Use the narrowest authoritative source for each question:

| Question | Preferred evidence |
|---|---|
| SysCAD build and saved solver mode | `Project.spj` |
| Species, loaded libraries, available models, PSD definitions | Active `.cfg` |
| Placed units and saved configuration | Read-only `ModelData.db3` |
| Current values and Access Window status | Native CSV tags plus selected-window observation; attach-only COM if needed |
| Custom control behavior | `Controls/*.pgm`, PID and SetTag records |
| Reaction behavior | Unit RB configuration plus linked `.rct` |
| Effective species properties | SysCAD Species viewer or SDB Editor |
| Topology and connections | SysCAD flowsheet; database only as supporting evidence |

Always distinguish saved data from unsaved live state. A database audit cannot
see changes that have not been saved by SysCAD.
`Solve()` does not update the database. Save only an accepted case, wait for a
completed native save and record the revision/time. Old revisions can be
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
  revision whose model and connection states are both complete. No completed
  revision or unsupported essential schema means stop, not use an incomplete save.
2. Read `$Models` at that revision to map `Tag` to `Class`.
3. Query the same-named class table, where present, by `Tag` and `RevNo`.
4. Follow linked submodel records only when needed.
5. Correlate the unit with controllers and connected streams.

Keep related queries in one read transaction at the same revision. Quote
discovered table names correctly; use bound parameters for tag/revision values.
Connection endpoints can include port suffixes, so bare-tag equality may miss
them. Do not invent live property paths from database columns.

The database schema is internal and build-dependent. Values such as
`<<SR_Cfg>>` or `[[NdJoins]]` are persistence references, not ordinary process
values. Preserve them as evidence; do not rewrite or casually interpret them.

Class-table records often contain both requested settings and calculated
results. The schema does not reliably encode the Access Window's white, grey,
or controller-driven status. Confirm that distinction in live SysCAD before
changing a value or reporting it as an input.

---

## Interpreting CFG and Option Files

The active CFG describes the model basis, including:

- Standard conditions and allowed temperature/pressure ranges
- ProBal and Dynamic availability and selected mode
- heat-calculation selection
- species model and selected species
- loaded model DLLs and models available for placement
- size series, PSD definitions, interpolation, and measurements
- selected thermophysical property methods

An available model is not necessarily placed on the flowsheet. Use `$Models`
for instances.

Option files usually describe UI, conversion, or copy/paste behavior.
`Options.CopyBlockData.ini` can preserve a copied unit's parameters, but it is
not authoritative live model state.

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

Use live tag/COM inspection when input status, current values, writable tags,
or unsaved changes matter. CSV tag reporting is a good Excel-free exchange
format when a repeatable set of tags is already known.

Prefer [native automation](../../skills/syscad-native-automation/SKILL.md)
and [window observation](../../skills/syscad-screenshot/SKILL.md). A failed
COM attachment is not permission to launch a new instance. Inspect PGM/PID,
SetTag and demand writers before calling a value the effective setting.

---

## VS Code and AI Setup

Use the default Copilot Agent and a reviewed workspace bundle, not the source
repository's `.github` folder. The [installation guide](../INSTALL.md)
owns the current payload layout, manifest, safe merge, migration and discovery
procedure. Do not maintain another installation inventory in this topic guide.

Open the selected model workspace root, not only its knowledge folder. In a
parent/multi-project workspace, pass the intended `.spf` project explicitly to
the inspector; ambiguity is refused. Keep model files, exports, screenshots,
runtime environments and private settings outside reusable package content.

The root location matters: open the model workspace, not just its knowledge
folder. Use **Chat: Open Customizations** and Chat diagnostics to verify the
eight skills are discovered. Test actual default-Agent routing and references
in a fresh chat, plus an unrelated task with another installed skill. Metadata
visibility alone does not prove invocation. Each skill supports an explicit
`/syscad-*` command as a fallback. See the
[official skills documentation](https://code.visualstudio.com/docs/agent-customization/agent-skills).

Skill instructions load on demand and do not override host approvals, add
missing tools or isolate conflicting instructions. Personal customization
changes are separate; copying this workspace bundle does not modify profiles.

The inspector needs only Python's standard library. Native runner execution
requires Windows, `psutil` and `pywin32`; screenshots require Windows,
`pywin32` and `Pillow`. Use the explicitly selected assistant-owned interpreter,
not an assumed terminal/editor default. Follow [configuration](../INSTALL.md)
for optional pinned helper setup and offline checks. Do not modify the project's
shared environment or package any local environment/settings. Skills and
knowledge remain usable without executable helpers.

Package authors run each skill's documented `unittest` command. Inspector
tests use synthetic temporary databases, runner tests use mocks and temporary
files, and screenshot guard tests use synthetic images. Within an authorised
live task, a read-only report can check the selected instance; ordinary
knowledge/source tasks do not require native acceptance or a release matrix.

SysCAD Build 139 distributions include an official **SysCAD PGM** VS Code
extension as a VSIX. It contributes the `pgm` language ID, syntax highlighting,
snippets, and `.pgm`/`.mp` associations. Install it using the script supplied
under the SysCAD installation's `Setup/VSCode_PGM_Extension` folder, then verify
the publisher is **SysCAD KWA Australia Pty Ltd**. Do not install unrelated
extensions merely because they claim the `.pgm` extension; `.pgm` is also used
by image and other programming formats.

---

## Safety Boundary

- Read databases; do not write them as part of discovery or auditing.
- A human performs all flowsheet construction, structural unit/submodel and
  graphics changes. Supply exact instructions and acceptance checks, request
  their action, then verify the result. No automated construction route.
- Approved existing operating inputs use reviewed native scripts with captured
  originals, separate recovery, one-instance dispatch and fresh completion
  evidence. Lifecycle operations may be explicitly included in task approval
  using verified supported interfaces; bundled helpers remain attach-only.
  Registration and additional sessions need explicit additional scope and host
  permissions, not an implicit discovery fallback.
- Do not edit graphics files outside SysCAD.
- Back up before structural, species, database, or bulk-tag changes.
- Scale validation to the requested change and approved permissions. Source
  checks do not claim native behavior; no automatic solve/save follows an edit.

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