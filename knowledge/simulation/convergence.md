# Convergence and Solver Strategy

This guide applies to ProBal unless otherwise stated. For Dynamic time and
step checks, see [Dynamic simulation](dynamic.md). ProBal iterates against
active convergence criteria. Controlled variables are
driven by controllers or PGMs; referenced variables are read by them. A stopped
solver is not necessarily converged.

## What A Tear Represents

SysCAD analyses recycles and creates tears at unit-to-pipe flanges. A tear
breaks the evaluation dependency; its inlet/output states must satisfy native
tolerance tests. Manual placement can help some networks but can also add
unnecessary tears. It is not automatically faster or better than system tears.

Inspect the actual pipe/flange, source/destination ports, system/manual type,
global settings and local overrides. A thickener's slow flange can be driven
by an upstream/downstream recycle or a trace species, not the thickener alone.
Read port-qualified database endpoints without discarding their identities.

The documented tear methods include **Direct** and **Adaptive** substitution.
Use [Convergence Methods](https://help.syscad.net/Convergence_Methods) and the
installed Access Window. Do not import generic simulator method names such as
Wegstein or Broyden as though they were verified SysCAD menu options.

## Diagnose Before Tuning

1. Capture the operating case, initial state and conditions. Obtain exact
	messages, not only a screenshot of an iteration count. Distinguish warm
	solves from cold/reinitialised cases and changes in reporting overhead.
2. Map the worst tear to its physical circuit and controlling logic. Identify
	the first failed intermediate value: requested demand, delivery, method,
	controller state, species flow, PSD or temperature.
3. Observe a short trend of native convergence state, worst variable/error,
	consecutive good iterations, damping and inlet/output component residuals.
	Check solid, liquid and individual circulating species, not just total mass.
4. Compare requested settings and readbacks with achieved process values. A
	stable demand and bulk flow can coexist with slow trace-species settling.
	Monitor-only consumers can still have retained native demand.
5. Choose one falsifiable hypothesis and a small approved test. Capture inputs,
	perturb one dimension, export results and reconcile restoration. Fully solve
	only within the approved batch; otherwise state the remaining runtime limit.
	A short `SolveUntilCount()` trace is diagnostic, not convergence acceptance.
6. Escalate to calibration, chemistry, species treatment, topology or tuning
	only with evidence and approval; follow [authority](../authority.md).
	Never loosen tolerances just to clear a warning.

| Observed pattern | Discriminating check, not an automatic fix |
|---|---|
| Alternating flow or command | Trace actuator writers, PID action/limits, switches and recycle gain |
| Growing inventory/species in a ProBal recycle | Check all inputs, purge/removal and conservation; establish whether a finite steady state exists |
| Bulk flow stable, one species slow | Compare that species on both sides of the tear and every source/removal path |
| Residual decreases slowly | Check damping, active criteria and changing worst variable; slow is not necessarily stalled |
| Flat residual | Check stale/held state, infeasible specification, missing route or limit saturation before numerical changes |
| Native convergence but poor physical closure | Recheck boundary, uncounted outlets, phase changes, reactions and unit conversions |

## Read Metrics Correctly

Use native **Converged**, active/in-use variables, good-iteration criteria and
Conditions together. `Solve()` returns when stopped, which can include a
manual stop or failure. A controller's zero condition count is not whole-plant
acceptance.

The [Tear reference](https://help.syscad.net/Tear) distinguishes tear type from
convergence state. Copy full live property paths before CSV export; a heading
or short `State` property can refer to another object. A blank export is not
false/zero. When exact live paths are unresolved, inspect the native window or
a completed saved class/submodel record and label the evidence source.

The documented displayed `WorstError` is a normalised relative error presented
as a percentage, while variable error and persisted fields may use other
scales. Do not attach display units to raw database values without conversion
evidence. Read actual absolute/relative tolerances and their override strategy;
there is no universal numeric tolerance or damping setting for all projects.

Earlier work reported native tutorial exports on Build 139.37088 ProBal for
`$Solver.Convergence.Converged`, `$Solver.Convergence.Iterations` and
`$Solver.Convergence.ConvergedIters`. Message counts used
`PlantModel.Status.Total.Error.Count`, `PlantModel.Status.Total.Warning.Count`
and `PlantModel.Status.Cnds.Warning.Count`; omitting `.Count` did not resolve
the reported total-message tags. The [carried notes](https://github.com/smith-simon/SysCAD-skills/issues/1)
identify the tags and build; the original exports are not included here.
Confirm the paths on the current build. Empty Conditions do not imply zero
species-database warnings.

## Approved Numerical Experiments

Keep global settings unchanged while isolating a local mechanism. If tuning
is authorised, record original values and change one local setting at a time
using the installed documentation. Compare matched initial states, iteration
counts, elapsed solve time, messages and final mass/species/energy/PSD results.
Confirm any apparent improvement over repeated equivalent cases.

Manual tear initialisation has its own documented controls and timing. Do not
write a calculated pipe mass-flow tag and call it an initial guess. Do not
reset all tears or histories as an exploratory default. Any proposed tear
placement or structural circuit change is specified for the human to perform.

## Circuit And Mode Checks

- **CCD/washing:** map counter-current liquid and solids paths, entrainment,
  interstage demands and attainable underflow targets. Test each stage and
  the external circuit balance; gradients depend on actual sources/reactions,
  not a universal monotonic rule. Human construction should be incremental.
- **Reaction/reagent recycle:** verify reaction order, limiting reagents,
  dissolved/solid phase treatment and a real removal route for each accumulating
  species. A near-total recycle is especially sensitive to small purge flows.
- **Zero/100% splits:** allow a valid zero-flow branch, guard undefined ratios,
  and use absolute plus meaningful relative closure limits. Verify each branch
  as well as the total so equal-and-opposite errors cannot cancel.
- **Dynamic:** distinguish steady-state convergence from time evolution and
  accumulated tear errors. Check inventories, transport/residence times,
  actuator response, reporting step and timestep sensitivity. Never interpret
  ProBal iteration time as physical settling time.

## References

- [Solver methodology](https://help.syscad.net/Solver_Methodology)
- [Tear model](https://help.syscad.net/Tear)
- [Convergence methods](https://help.syscad.net/Convergence_Methods)
- [Tolerance testing](https://help.syscad.net/Tolerance_Testing)
- [Global tear settings](https://help.syscad.net/Solver_Setting_-_GlobalTear)
- [Flash Train](https://help.syscad.net/Flash_Train)
- [Safe automation and messages](../automation/live-control.md)

## Flash Train (Steady State only)
Specialised macro model for interacting flash units in ProBal, not a third
project solver mode or a requirement for every phase change.
→ https://help.syscad.net/Flash_Train

## Solver Status
The Solver Status window shows convergence progress, error messages, and which tags are not converging.
→ https://help.syscad.net/Solver_Status

---
