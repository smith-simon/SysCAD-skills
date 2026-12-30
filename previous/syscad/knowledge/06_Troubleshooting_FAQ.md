# Troubleshooting & FAQ

Navigation: [Main Page](https://help.syscad.net/Main_Page) → [FAQ & Troubleshooting](https://help.syscad.net/Frequently_Asked_Questions)

## Common Failure Modes

### Solver Not Converging
- Check tear stream residuals in the **Solver Status** window
- Look for controllers writing conflicting values to the same tag
- Check for over-specified models (too many constraints)
- Follow [convergence diagnosis](10_Convergence_Solver_Strategy.md); preserve tolerances and tuning unless an approved, evidence-based test calls for a change
- Check for zero-flow paths that create degenerate equations
- → https://help.syscad.net/Solver_Settings | https://help.syscad.net/Convergence_Methods | https://help.syscad.net/Solver_Status

### Mass/Energy Balance Errors
- Check the **Audit** tab on each suspect unit — inputs vs outputs are totalled there
- Check Makeup and Discard blocks for unintended additions/removals
- Verify referenced reactants/products are available in the effective project species set; nonreacting species need not appear in a reaction file
- → https://help.syscad.net/Audit | https://help.syscad.net/Mass_and_Energy_Balance

### PGM Compile / Runtime Errors
- SysCAD reports errors in the **Message Window** with an error code
- Common causes: mismatched tag string (wrong units, wrong case), undeclared variable, missing `EndSub` / `EndFunct` / `EndClass`, `$` marker in an include file
- Check the PGM Error Codes page for explanations
- Allow automatic reload; when native diagnosis is required, confirm affected owners loaded changed source and check new tags/messages. An old `FileState` alone does not establish this.
- Inspect the first failed intermediate flag/count and native messages before changing the final error expression.
- → https://help.syscad.net/PGM_Error_Codes | https://help.syscad.net/FAQ_-_PGM_Frequently_Asked_Questions

### Tag Not Found / Wrong Value
- Copy the tag name exactly from the SysCAD Access Window — right-click → Copy Tag
- Copy an explicit supported engineering unit; do not confuse the requested display/conversion unit with the internal SI value
- In PGM, verify the tag exists at the time the subroutine runs (some tags only exist after PreStart)
- Reject blank/missing CSV values; inspect actual headers and units. Dropdown exports may contain labels while PGM reads numeric indices.
- Distinguish current commands from delivered flow and saved values from unsaved live results. Only a completed native save refreshes the database.
- → https://help.syscad.net/Model_Tags | https://help.syscad.net/Copy_and_Paste_Tags

### Species Not Found in Model
- Species must exist in the species database AND be listed in the project species set (Plant Model → Species tab)
- Verify the species short name (abbreviation) matches exactly
- → https://help.syscad.net/Species_Database | https://help.syscad.net/Plant_Model

### Reaction Not Running
- Confirm the Reaction Block (RB) sub-model is enabled on the unit
- Check the `.rct` file path is correct and the file is saved
- Check reaction extents — a zero extent silently produces no conversion
- → https://help.syscad.net/Reaction_Block_(RB) | https://help.syscad.net/Reaction_Block_-_Extents

---

## Automation Or UI Mismatch

- Dispatch exited but no final report: inspect native messages and the fresh
	run directory. Execution errors abort later commands, including restoration.
	A timeout does not cancel SysCAD; do not dispatch again blindly.
- COM attachment unavailable: use native scripts or screenshots. Do not launch
	a second session or register COM as an implicit fallback.
- Source defaults not visible: existing persisted inputs may be retained. Do
	not reset all PGM variables. For display issues check More and Show Concealed.
- Missing historical revision: saves may prune history. Compare the external
	baseline, not an empty query against a revision that no longer exists.
- Locked historian/report file: report the inspection gap. Failed searches do
	not prove no consumers.
- Final aggregate lags one solve: check cross-PGM termination ordering and
	refresh final native boundary actuals.

See [safe automation](07_COM_Automation.md) and
[file safety](13_File_Editing_Safety.md). A human performs construction changes
even when they are suggested as a troubleshooting step.

## Help Links

| Link | Description |
|------|-------------|
| https://help.syscad.net/Frequently_Asked_Questions | **Main FAQ** — general SysCAD questions and answers |
| https://help.syscad.net/FAQ_-_PGM_Frequently_Asked_Questions | **PGM FAQ** — common scripting problems |
| https://help.syscad.net/PGM_Error_Codes | Full list of PGM error codes with explanations |
| https://help.syscad.net/Tips_%26_Tricks | Practical tips for efficient SysCAD modelling |
| https://help.syscad.net/Mass_and_Energy_Balance | Understanding and checking mass/energy balance |
| https://help.syscad.net/Audit | Audit tab — mass and energy balance summary for each unit |
| https://help.syscad.net/Solver_Status | Reading the solver status and residuals |
| https://help.syscad.net/Upgrading_Projects | Migrating a project to a newer SysCAD build |
| https://help.syscad.net/SysCAD_Tag_Changes | Tag name changes between builds (important when upgrading) |

---

## Freshness Check

Before diagnosing build-specific issues, verify your SysCAD build against the latest release:

- **What's New (latest features):** https://help.syscad.net/What%27s_New
- **Revision History (incremental changes):** https://help.syscad.net/Revision_History
- **Release Notes (full Build 139 feature list):** https://help.syscad.net/Release_Notes

Issues fixed in a newer build may already have a known resolution documented in the revision history.
