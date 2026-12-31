# Issue #35: Live-Control Spike

## Status

The live spike ran on SysCAD 9.3 Build `139.37100` using a dedicated copy of
the Dynamic Planning Example. Command dispatch, project/build readback,
Conditions export and Excel report generation were exercised. One authorized
bounded Dynamic solve was used to verify state readback; no tag write or project
save was performed. This is mechanism-level evidence, not engineering
acceptance.

The documented `$Solver.AppState.*` tags provide the current application state.
`ReportTags` returned `Ready` before and after the bounded solve. The transient
`Solving` state was not sampled during execution.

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
3. Read project identity, build and current application state through
   `ReportTags` or a regenerated report. The tested state tags are
   `$Solver.AppState.Description`, `$Solver.AppState.Detail.Desc` and
   `$Solver.AppState.FullDetail.Desc`, documented in the [FS Solver
   access window](https://help.syscad.net/Solver_Setting_-_FS_Solver) and
   [Plant Model States](https://help.syscad.net/Plant_Model_-_States).
   `PlantModel.Status.Total.Error.Count`,
   `PlantModel.Status.Total.Warning.Count` and
   `PlantModel.Status.Cnds.Warning.Count` are message counters, not solver
   state.
   `GetActiveObject` was unavailable on this build; do not fall back to
   `Dispatch` or `DispatchEx`.
4. In a fresh run directory, prepare a no-model-write `.ssc` whose final
   command is `ReportConditions("<unique marker path>.csv")`. Dispatch it with
   the verified executable and exact
   `--sendrequired --script "<absolute script path>"` options. Do not treat the
   sender's return or exit code as script completion. Require a new,
   readable, complete marker file from this run. Recheck the instance count
   after dispatch.
5. Record the AppState tags before and after any separately authorized bounded
   solve. These are snapshots; a post-run `Ready` value does not prove which
   states occurred during the run. Do not infer convergence from application
   state, time or message counts. SysCAD documents AppState change reporting to
   connected OPC clients; that notification path was not tested here.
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

Any tag write or project save requires a separate explicit decision and
authorization. The bounded `SolveUntilCount(1)` in this spike was separately
authorized and changed simulation time. Starting SysCAD or opening, loading,
closing or switching a project is allowed for maintainer testing only when
the coordinator's slot explicitly grants that exact safe handling.

## Results Record

| Check | Status | Evidence |
|---|---|---|
| Build and license | Pass | SysCAD 9.3 Build `139.37100`; ProBal and Dynamic available, Energy Balance unavailable. Planning Example has `HeatCalculations=Off`. |
| Exactly-one-instance discovery | Pass | One `C:\SysCAD139\bin\SysCAD93.exe` process (PID 37004) before dispatches. |
| Loaded project and build readback | Pass | `Planning Example`; Build `139.37100`; `PlantModel.System.PrjFile` feedback pointed to `C:\SysCAD-TestRuns\issue-35-20261231-141843-a8311f08\planning-example-working\ExamplesDynamic\Planning Example.spf\Project.spj`. |
| `--sendrequired --script` dispatch and fresh completion marker | Pass | Conditions and tag-report scripts returned sender exit code 0 and produced unique markers in `C:\SysCAD-TestRuns\issue-35-20261231-141843-a8311f08`. |
| Direct `--sendrequired --project` switch | Fail | Sender returned 0 but the project remained Dynamic Plant Example. The authorized maintainer test switched copies with `LoadProject`; this does not permit that command in plugin end-user operation. |
| Read-only tag readback | Pass | Planning Example: before run, time 0, step size 600 s, 0 errors, 13 warnings, 0 Conditions warnings. |
| AppState readback around bounded run | Pass | `$Solver.AppState.Description`, `$Solver.AppState.Detail.Desc` and `$Solver.AppState.FullDetail.Desc` all returned `Ready` before and after via `ReportTags`. The authorized `SolveUntilCount(1)` at `2026-12-31 15:02:52 AWST` started at 0 s / 600 s step and returned 1 elapsed step / 600 s, 1 good step, 0 bad steps, `Step.Converged=1`, 0 errors and 7 warnings. The Conditions marker was empty; no save. This verifies pre/post readback, not the transient state or engineering acceptance. |
| In-flight `Solving` state | Blocked | No state snapshot was taken while the bounded solve was active; scripts were sequential and no OPC observer or UI capture was used. The documented state list includes `Solving`, but its live transition was not verified. The documented OPC notification path was not tested. This run's 1 step / 600 s differs from #33's separate 2 steps / 1200 s observation; endpoints are run-specific. |
| Planning Example `Report1` Excel export | Pass | Fresh macro-free workbook feedback named Planning Example and Build `139.37100` at `2026-12-31 14:32 AWST`; 3 tags returned, 8 project-specific tag/unit lookups not found. Packaged source workbook hash was unchanged. |
| Dynamic Plant Example load | Fail for this license | `HeatCalculations=On`; Energy Balance license errors and startup failure, plus reaction/species errors. Not clean acceptance evidence. |
| Read-only COM attachment | Blocked | `GetActiveObject("SysCADSimulator93.Application")` returned “Operation unavailable”; no `Dispatch`/`DispatchEx` fallback. |
