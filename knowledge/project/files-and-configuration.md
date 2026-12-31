# Project Files and Configuration

## SysCAD Project File Structure

A folder-based SysCAD project uses a `.spf` directory. Read `Project.spj`
when saved project facts matter. It identifies the last-saved build, solver and
configured external dependencies, not necessarily the currently running build.
Use the project in the workspace; if multiple projects are present, ask which
one. Report an unavailable configured CFG or unresolved path token rather than
substituting another file.

| File / Folder | Purpose |
|--------------|---------|
| `Project.spj` | Main project file — opened by SysCAD to load the project |
| Active `*.cfg` | Project basis; may be outside the `.spf` folder |
| `ModelData.db3` | Revisioned saved model/connection state, not unsaved live values |
| `Controls/` | PGM controller script files (`.pgm`) |
| `Reactions/` | Common location for `.rct` files; inspect actual linked paths |
| `DocsTagList/` | Common location for `.lst` tag lists |
| `DocsGraphics/` or `Graphics/` | Flowsheet graphics files (`.scg`, `.dxf`) |
| `Reports/` | Excel/CSV report templates and project-specific command scripts |
| `Historian/` | Archived trend/historian data |
| `AI_Assistance/` | (Convention) AI context files — not a SysCAD system folder |

→ Reference: https://help.syscad.net/SysCAD_Files

---

## Project Configuration (cfg File)

The `.cfg` file controls project-wide settings including:
- Species model selection (Standard, Bayer3, etc.)
- Enabled add-ons (Size Distribution, Met Dynamics, Energy Balance, etc.)
- Solver mode (Steady State / Dynamic)
- Default engineering units

Resolve the configured CFG path, including `$Prj`/`$PrjFiles` and relative
paths from the project, not the shell working directory. A similarly named
copy is not a substitute. Not every CFG field is a Plant Model property.
Follow [authority](../authority.md) for basis changes, and use
[database inspection](database-and-inspection.md) for saved-state freshness.

→ Reference: https://help.syscad.net/Project_Configuration | https://help.syscad.net/Plant_Model

---

## Interpreting CFG and Option Files

The active CFG describes the model basis, including:

- Standard conditions and allowed temperature/pressure ranges
- ProBal and Dynamic availability
- heat-calculation selection and selected species
- loaded model DLLs and models available for placement
- size series, PSD definitions, interpolation, and measurements
- selected thermophysical property methods

An available model is not necessarily placed on the flowsheet. Use `$Models`
for instances.

Option files usually describe UI, conversion, or copy/paste behavior.
`Options.CopyBlockData.ini` can preserve a copied unit's parameters, but it is
not authoritative live model state.

---
