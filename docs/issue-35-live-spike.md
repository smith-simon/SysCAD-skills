# Issue #35: Live-Control Spike

## Status

The read-only live spike ran on SysCAD 9.3 Build `139.37100` using a dedicated
copy of the Dynamic Planning Example. Command dispatch, project/build readback,
Conditions export and Excel report generation were exercised. This is
mechanism-level evidence, not solver or engineering acceptance: no solve, tag
write or project save was performed.
The captured counters do not identify a direct solver state, so that #35
acceptance criterion remains incomplete.

The proposed test seams were confirmed before recording this protocol:

1. Existing-instance discovery and `--sendrequired --script` dispatch, observed
   through a fresh final `ReportConditions` file.
2. Read-only project/build identity and solver-status evidence.
3. `GenerateTagReport` on a macro-free disposable workbook copy, with returned
   tags and refreshed project/build feedback checked.

Follow [ADR 0001](adr/0001-command-scripts-for-live-actions.md),
[authority](../knowledge/authority.md) and
[live control](../knowledge/automation/live-control.md) for every live action.
This procedure does not expand their permissions.

The plugin's end-user prohibition on starting SysCAD or loading/switching
projects remains unchanged. For this maintainer spike, the coordinator
explicitly authorized use of the current instance and switching only to copied
examples. That test authorization does not expand plugin permissions.

## Prepared Test Assets

The prepared working copies are present under `C:\SysCAD-TestProjects`, outside
the repository. The live test used a separate dedicated copy under
`C:\SysCAD-TestRuns\issue-35-20261231-141843-a8311f08`. Its
`ExamplesDynamic\Planning Example.spf\Project.spj` resolves to the copied Cfg
files and `SysCAD.93.db3`.

| Copy | Mode | Candidate use |
|---|---|---|
| `Examples\03 UnitModels\Cooling Tower Example.spf` | ProBal | ProBal identity or status checks if needed |
| `ExamplesDynamic\Dynamic Plant Example.spf` | Dynamic | Initial dispatch and Excel report test |
| `ExamplesDynamic\Foundry Example.spf` | Dynamic | Additional packaged example if the test requires it |
| `ExamplesDynamic\Planning Example.spf` | Dynamic | License-compatible read-only test; `HeatCalculations=Off` |

The Dynamic Plant Example has `HeatCalculations=On`; it reported that an Energy
Balance license was required and then a startup failure. It also reported
reaction/species errors. Do not treat that project or its run as clean
acceptance evidence for this license.

The Planning Example copy has `HeatCalculations=Off` and loaded without an
Energy Balance license error. The macro-enabled Planning workbook contains a
`Workbook_Open` macro and SysCAD-control code, so it was not opened. Instead,
the macro-free Dynamic Plant `Demo Report.xlsx` was copied to the dedicated run
directory; its Dynamic Plant-specific tags are not a matching Planning report
definition.

## Live Test Procedure

For any repeat, wait for the coordinator's live slot and explicit safe
handling for the current instance and named copied project. Use only that
approved handling path; preserve any user work.

1. Record the SysCAD build, executable path and available license options. Use
   a project whose options match the available license; `HeatCalculations=Off`
   allowed the Planning Example to load without Energy Balance.
2. Before each dispatch, count running `SysCAD93.exe` instances. Proceed only
   with exactly one; record its PID and executable path. Do not infer project
   identity from a window title or a remembered PID.
3. Read project identity and build through `ReportTags` or a regenerated
   report. The tested readback returned `PlantModel.System.PrjName` and
   `PlantModel.System.Version`; the Excel feedback included
   `PlantModel.System.PrjFile`. `GetActiveObject` was unavailable on this
   build; do not fall back to `Dispatch` or `DispatchEx`.
4. In a fresh run directory, prepare a no-model-write `.ssc` whose final
   command is `ReportConditions("<unique marker path>.csv")`. Dispatch it with
   the verified executable and exact
   `--sendrequired --script "<absolute script path>"` options. Do not treat the
   sender's return or exit code as script completion. Require a new,
   readable, complete marker file from this run. Recheck the instance count
   after dispatch.
5. Read solver-related tags through `ReportTags`, but do not infer convergence
   or a completed solve from those values. A solve is not part of this
   read-only spike and requires separate authorization.
6. Copy a macro-free report workbook to the fresh run directory. Call
   `GenerateTagReport("<disposable workbook path>", "Report1")`, then make
   `ReportConditions("<unique marker path>.csv")` the final command. Verify the
   marker, SysCAD-generated feedback, returned tag counts and refreshed values.
   Record missing project-specific tags; do not accept cached values as live
   evidence.
7. Record each check as `pass`, `fail` or `blocked`, with exact build, project,
   paths, timestamps, outputs and messages. Keep generated reports and workbook
   copies outside git. Do not save the SysCAD project.

Run one script at a time. If a marker is absent, an error occurs or a timeout
leaves completion unresolved, stop and preserve evidence; do not resubmit or
kill SysCAD. A report marker proves the script reached its final command; it
does not prove convergence or engineering acceptance.

## User Participation and Gates

Before any future live run, the coordinator and user must:

- Confirm the available SysCAD license options and target build. If a project
  requires Energy Balance, do not use it without that option.
- Confirm safe handling for the current SysCAD instance and the copied project
  to be used.
- Authorize this Copilot session, the exact test instance and copied project.
  The scope should cover only coordinator-approved project handling,
  process/project/build/status observation, no-model-write exports and
  disposable report workbook copies.

Any tag write, solve or project save requires a separate explicit decision and
authorization. Starting SysCAD or opening, loading, closing or switching a
project is allowed for maintainer testing only when the coordinator's slot
explicitly grants that exact safe handling. A Dynamic solve changes simulation
time and inventories; it was not part of this read-only spike.

## Results Record

| Check | Status | Evidence |
|---|---|---|
| Build and license | Pass | SysCAD 9.3 Build `139.37100`; ProBal and Dynamic available, Energy Balance unavailable. Planning Example has `HeatCalculations=Off`. |
| Exactly-one-instance discovery | Pass | One `C:\SysCAD139\bin\SysCAD93.exe` process (PID 37004) before dispatches. |
| Loaded project and build readback | Pass | `Planning Example`; Build `139.37100`; `PlantModel.System.PrjFile` feedback pointed to `C:\SysCAD-TestRuns\issue-35-20261231-141843-a8311f08\planning-example-working\ExamplesDynamic\Planning Example.spf\Project.spj`. |
| `--sendrequired --script` dispatch and fresh completion marker | Pass | Conditions and tag-report scripts returned sender exit code 0 and produced unique markers in `C:\SysCAD-TestRuns\issue-35-20261231-141843-a8311f08`. |
| Direct `--sendrequired --project` switch | Fail | Sender returned 0 but the project remained Dynamic Plant Example. The authorized maintainer test switched copies with `LoadProject`; this does not permit that command in plugin end-user operation. |
| Read-only tag readback | Pass | Planning Example: simulation time 0, step size 600 s, 0 errors, 13 warnings, 0 Conditions warnings. These are tag values, not a solver-state indication. |
| Direct solver-state detection | Blocked | No direct state tag or native UI/log comparison was captured; the readback does not establish Ready/Running/Paused. COM attachment was unavailable. #35 remains incomplete on this criterion. |
| Planning Example `Report1` Excel export | Pass | Fresh macro-free workbook feedback named Planning Example and Build `139.37100` at `2026-12-31 14:32 AWST`; 3 tags returned, 8 project-specific tag/unit lookups not found. Packaged source workbook hash was unchanged. |
| Dynamic Plant Example load | Fail for this license | `HeatCalculations=On`; Energy Balance license errors and startup failure, plus reaction/species errors. Not clean acceptance evidence. |
| Read-only COM attachment | Blocked | `GetActiveObject("SysCADSimulator93.Application")` returned “Operation unavailable”; no `Dispatch`/`DispatchEx` fallback. |
