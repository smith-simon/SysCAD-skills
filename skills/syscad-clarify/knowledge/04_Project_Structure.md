# Project Structure, Tags & Solver

Navigation: [Main Page](https://help.syscad.net/Main_Page) → [User Guide](https://help.syscad.net/User_Guide)

## SysCAD Project File Structure

A folder-based SysCAD project uses a `.spf` directory. Read `Project.spj`
when saved project facts matter. It identifies the last-saved build, solver and
configured external dependencies, not necessarily the currently running build.

| File / Folder | Purpose |
|--------------|---------|
| `Project.spj` | Main project file — opened by SysCAD to load the project |
| Active `*.cfg` | Project basis; may be outside the `.spf` folder |
| `ModelData.db3` | Revisioned saved model/connection state, not unsaved live values |
| `Controls/` | PGM controller script files (`.pgm`) |
| `Reactions/` | Common location for `.rct` files; inspect actual linked paths |
| `DocsGraphics/` or `Graphics/` | Flowsheet graphics files (`.scg`, `.dxf`) |
| `Reports/` | Excel/CSV report templates and project-specific command scripts |
| `Historian/` | Archived trend/historian data |
| `AI_Assistance/` | (Convention) AI context files — not a SysCAD system folder |

→ Reference: https://help.syscad.net/SysCAD_Files

---

## Model Tags

Every variable in SysCAD has a **tag** — a unique dot-separated string identifying the model and property:

```
ModelName.PropertyName (units)
```

Examples:
```
Tank1.Qo.Qm (t/h)           ; mass flow out of Tank1
Crusher1.P80 (mm)            ; P80 of Crusher1 product
PGM_Controller.MyVariable    ; variable declared in a PGM
```

**Key rules:**
- Preserve exact names and case from the live model; do not assume another API's matching rules
- Units (in parentheses) are part of the tag string when used in PGM `GetTag` / `SetTag`
- Spaces in the tag string must be included exactly as shown in SysCAD

→ Reference: https://help.syscad.net/Model_Tags

---

## Project Configuration (cfg File)

The `.cfg` file controls project-wide settings including:
- Species model selection (Standard, Bayer3, etc.)
- Enabled add-ons (Size Distribution, Met Dynamics, Energy Balance, etc.)
- Solver mode (Steady State / Dynamic)
- Default engineering units

Resolve the configured CFG path, including `$Prj`/`$PrjFiles` and relative
paths from the project, not the shell working directory. A similarly named
copy is not a substitute. Available classes in CFG differ from placed
instances in the database. Use applicable native tools for approved basis
changes; not every CFG field is a Plant Model property.

Human-only construction includes units, links, ports, graphics and structural
submodels. Managed project/graphics/database files are not editing surfaces.
A solve does not refresh the database; wait for a completed native save and
select the latest revision with both model and connection states complete.
Preserve an external baseline because saves may prune history. See
[file safety](13_File_Editing_Safety.md).

→ Reference: https://help.syscad.net/Project_Configuration | https://help.syscad.net/Plant_Model

---

## Solver

### Steady State Solver
The solver iterates according to active convergence criteria, including tears,
controllers and configured solver checks. A stopped solver is not necessarily
converged. Recycle loops require tear handling; inspect the current strategy.

Key concepts:
- **Tear streams** — automatically placed at recycle loop breaks
- **Convergence tolerance** — set per-project in Solver Settings
- **Controlled variables** — tags driven by controllers or PGMs
- **Referenced variables** — tags read but not set by controllers

→ Reference: https://help.syscad.net/Solver_Settings | https://help.syscad.net/Solver_Methodology | https://help.syscad.net/Convergence_Methods

### Flash Train (Steady State only)
Specialised macro model for interacting flash units in ProBal, not a third
project solver mode or a requirement for every phase change.
→ https://help.syscad.net/Flash_Train

### Solver Status
The Solver Status window shows convergence progress, error messages, and which tags are not converging.
→ https://help.syscad.net/Solver_Status

---

## Help Links

| Link | Description |
|------|-------------|
| https://help.syscad.net/SysCAD_Files | All SysCAD file types and their purpose |
| https://help.syscad.net/Model_Tags | Tag naming, copying tags, tag status colours |
| https://help.syscad.net/Copy_and_Paste_Tags | How to copy tag names from the access window |
| https://help.syscad.net/Project_Configuration | cfg file — species model, add-ons, solver mode |
| https://help.syscad.net/Plant_Model | Top-level plant/project settings in SysCAD |
| https://help.syscad.net/Solver_Settings | Solver tolerances, iteration limits, and mode |
| https://help.syscad.net/Solver_Methodology | How the steady state and dynamic solvers work |
| https://help.syscad.net/Convergence_Methods | Native Direct/Adaptive tear methods and damping |
| https://help.syscad.net/Solver_Status | Reading the solver status window |
| https://help.syscad.net/Project_Window | SysCAD project explorer window |
| https://help.syscad.net/Access_Window | Model properties (access) window — full reference |
| https://help.syscad.net/Graphics_Window | Flowsheet graphics window |
| https://help.syscad.net/Getting_Started | Installation, licensing, and first-project tutorial |
| https://help.syscad.net/Upgrading_Projects | Migrating projects between SysCAD builds |
