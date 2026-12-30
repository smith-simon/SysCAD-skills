# File Editing Safety & SysCAD Tools

Navigation: [Main Page](https://help.syscad.net/Main_Page) → [User Guide](https://help.syscad.net/User_Guide)

Identify the file owner and the authorised change before editing. A readable
file or writable API is not proof that direct modification is safe.

Follow the [authority policy](ASSISTANT_POLICY.md), including its explicitly
authorised disposable-fixture learning exception, before applying the ordinary
model-work defaults below. The exception never permits direct managed-persistence
edits or bypassing host, project or enterprise restrictions.

**By default, a human performs flowsheet construction.** This includes adding, deleting,
replacing or reconnecting units/links; ports, graphics and structural submodel
configuration. AI may design the change, specify exact steps and verify the
human's result. Do not construct through COM, scripts, GUI automation or
managed-file edits. Existing operating inputs are a separate, approved scope.

---

## Quick Reference: Safe vs Unsafe Direct Editing

| File type | Extension | Safe to edit in text editor? | Use instead |
|-----------|-----------|------------------------------|-------------|
| PGM controller scripts | `.pgm` | ✅ **Yes** | Any text editor or VS Code |
| Reaction files | `.rct` | ✅ **Yes** | Any text editor; or SysCAD Reaction Editor |
| Project config | `.cfg` | ⚠️ **Some fields only** | See section below |
| Archive configuration | `.sac` | Format-aware, authorised edits only | Archive Editor; native reload validation |
| Command scripts | `.ssc` | Yes, review commands before execution | Existing-instance native runner |
| Tag list files (Get/Set Tag List) | `.tl` / `.csv` | ✅ **Yes** | Any text editor or Excel |
| SysCAD Excel reports | `.xlsx` / `.xlsm` | Not as plain text | Excel or a format-aware workbook tool; preserve macros |
| Flowsheet / graphics pages | `.scg` / `.grf` | **Never** | SysCAD graphics editor |
| Project folder | `.spf` directory | Not a file | Work on contained files according to type |
| Project metadata | `Project.spj` | Inspect only | SysCAD project UI |
| Model database | `ModelData.db3` | Read-only audit only | Native save; approved existing inputs via SysCAD |
| Species database | `SysCAD.*.db3` | Read-only audit only | SDB Editor |
| Local species data | `SpeciesData.ini` | Avoid direct edits | SDB Editor preferred |
| Historian configuration | (internal) | ❌ **Never** | SysCAD Historian UI |
| Model tag names (renaming) | (embedded in project) | ❌ **Never by hand** | **Bulk Tag Change tool** |

---

## Files Safe to Edit Directly

### `.pgm` — PGM Controller Scripts
- Plain text; can be edited in any text editor, VS Code, Notepad++.
- Allow automatic reload while stopped. When native validation is in scope, confirm all affected owners loaded changed source; an old `FileState` is insufficient evidence.
- Saving source is not saving the model. Source edits may finish with static checks and explicit runtime limitations. Solves require scoped approval; model saving must be explicitly included and may be approved with the task. Do not ask again for covered steps. See [task policy](ASSISTANT_POLICY.md).
- SysCAD distributes an official **SysCAD PGM** VS Code extension with Build 139
   installations. It provides the `pgm` language ID, syntax highlighting, and
   snippets for `.pgm` and `.mp` files. It does not replace compile/reload
   validation in SysCAD. Do not associate PGM with Visual Basic.
- → See `01_PGM_Language.md` and `08_PGM_Worked_Examples.md` for language reference.

### `.rct` — Reaction Files
- Plain text; can be edited in any text editor.
- Verify the linked file and reload it through the existing Reaction Block using the installed build's controls. Inspect native error messages and realised reaction behaviour.
- Use consistent species names exactly as defined in the species database.
- → See `03_Species_Reactions.md` for full syntax.

### `.cfg` — Project Configuration (partial)
- Resolve the active file from `Project.spj`; it can be outside the project.
- This is the project-wide basis: species, available models, PSD, modes and physical methods, not a store of each placed unit's settings.
- Do not label an arbitrary field safe from its extension or apparent name. Use the applicable SysCAD configuration editor and official field documentation.
- Basis changes require engineering approval, backups of external dependencies and an appropriate reopen/reload/validation plan. Human structural changes remain human-only.

### `.ssc` — Command Scripts
- Plain text; edit in any text editor.
- Run via SysCAD → Tools → Command Scripts → Run.
- → See `07_COM_Automation.md` for command script syntax and patterns.

### `.sac` — Archive Configuration
- Use the Archive Editor and documented SAC text format; do not assume XML or `.aed`.
- Reload through Project Settings and inspect Messages. Verify time/trigger settings, output destination and clearing/retention behaviour before enabling it.
- The Archive Reporter is documented for Dynamic reporting. Use native CSV case reports for a ProBal regression unless another mechanism is verified.

---

## Standalone DXF Sources

A standalone drawing or symbol authored for native import is different from
the DXF paired with an existing project SCG. Official SysCAD documentation
supports externally authored DXFs; the extension alone does not establish
ownership or safe editing authority.

For an authorised standalone source, use a format-aware CAD library, basic
lines/single-line text, explicit geometry and a fresh output outside managed
project graphics. Keep the original and audit the result. Avoid unsupported
multiline text, hatching, polylines and nested symbol blocks as described in
the [symbol guidance](https://help.syscad.net/Graphics_Symbols).

Native import and graphics changes still follow the ordinary human handoff or
explicit isolated-learning exception. Import into a new empty page first;
Load Drawing replaces existing page graphics and can recognise model tags.
Verify rendering, associations, messages and native save/reopen. An external
source edit is not a reload of the imported drawing. See
[tested scope and limitations](07_COM_Automation.md#external-dxf-and-graphics-editing).

Do not apply this source-authoring workflow to a managed project DXF. Direct
managed DXF/SCG edits remain excluded, even when a CAD parser can read them.
Never remove or rewrite Tag attributes, block definitions or companion SCG
records to bypass native construction/association handling.

## Files That Must NOT Be Edited Directly

### `.scg` / `.grf` — Flowsheet / Graphics Pages
**Never edit in a text editor.**
- Treat graphics formats as SysCAD-managed, regardless of whether a particular
   build exposes any readable content.
- Opening and saving them in a text editor can corrupt the page or invalidate
   internal references.
- Changes to model positions, connections, page layout, and stream routing are all made inside SysCAD's flowsheet editor.
- Back up graphics files before any major flowsheet restructuring.

### `.spf` Project Folder and `Project.spj`
In current folder-based projects, `.spf` is the project directory, not a file
format. Its contents have different owners and safety rules. `Project.spj` is
readable project metadata, but structural changes should be made in SysCAD.

### `ModelData.db3`
Read-only SQLite inspection is useful for inventorying saved units and settings.
Direct writes bypass SysCAD validation, cross-reference handling, and versioned
schema behaviour. Open with URI `mode=ro` and `PRAGMA query_only=ON`. A native
save must finish before the database reflects live results. Require completed
model and connection states at one revision; older revisions may be pruned.

### Species Database (`.db3`, `SpeciesData.ini`)
Do not edit the species `.db3` directly. Even when SQLite can open it, direct
writes bypass the SDB Editor's validation and can create invalid or inconsistent
property data.

For `SpeciesData.ini` (local project species overrides): this can technically be edited, but the **SDB Editor** is strongly preferred — it validates property entries and catches unit errors.

**→ Always use the SDB Editor for any species or thermodynamic property changes.**

---

## Bulk Tag Change Tool

**When to use:** Native model-tag renaming uses the supported SysCAD tool.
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

## SDB Editor (Species Database Editor)

**When to use:** Adding new species, modifying thermodynamic properties, changing species phase or molecular formula.

Use the SDB Editor for approved species/property changes. A species must exist
in the effective database **and be selected in the active configuration**.
Verify phases, units, molecular/elemental basis, property methods and reaction
messages. Do not assume a database save makes it active everywhere, or that
missing species fail silently. Reopen/reload as required by the installed build.

---

## Command Scripts for Safe Batch Operations

Use `.ssc` for approved input changes, explicit reload, solve, CSV export,
conditions and save on the verified existing project. Review each tag and
controller owner. Do not bulk-reset assumptions, commission disabled owners,
copy structural configuration or trust calculated exports as input snapshots.

Capture originals and prepare a separate recovery script. An execution error
aborts remaining commands; grouped writes are sequential, not transactional.
Completion and restoration must each be verified. A timeout does not cancel
the native script, and dispatcher exit is not script completion.

→ See `07_COM_Automation.md` for command script syntax.

---

## Backup And Human Handoff

Back up the accepted project and active external CFG/species dependencies
before consequential changes. Verify the archive opens and excludes transient
lock files. A source-only backup cannot restore a model input change, and
retained database revisions are not a dependable backup.

For construction, supply the mode, exact unit classes/tags, ports/link direction,
submodels, species/PSD requirements, ownership changes, boundary balances and
recycle implications. Ask the human to perform those steps in SysCAD and report
completion. Then inspect topology/settings, run approved checks and document
acceptance or remaining issues. Do not quietly perform the construction.

---

## Help Links

| Link | Description |
|------|-------------|
| https://help.syscad.net/Bulk_Tag_Change | Bulk Tag Change tool reference |
| https://help.syscad.net/Species_Database | Species database overview |
| https://help.syscad.net/Species_Table | SDB Editor — adding and editing species |
| https://help.syscad.net/Command_Scripts | Command script syntax |
| https://help.syscad.net/Reaction_Editor | SysCAD reaction editor (alternative to plain text) |
| https://help.syscad.net/Archive_Editor | Archive editor for managing archived tag definitions |
