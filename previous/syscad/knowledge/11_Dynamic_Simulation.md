# Dynamic Simulation

Use Dynamic when physical time, inventory, startup/shutdown, surge or control
response matters. ProBal iterations are numerical iterations, not residence
time or transient history. Both modes require mass/energy acceptance; Dynamic
balances include accumulation.

## Establish The Study

Record solver/build, flow method, integration method, timestep/control schedule,
time units, physical boundary, initial inventory and required response metrics.
Check that the installed models support the intended mode and behaviour.
Switching solver mode does not add holdup or transport lag to every model.

A human constructs or replaces units/links and configures structural submodels.
AI provides the capacity, connections, control ownership and acceptance
specification, then verifies the human's changes. Preserve calibrated geometry
and limits; do not enlarge vessels merely to remove a numerical failure.

## Initial Conditions

A converged ProBal case can inform flows and compositions but does not, by
itself, prove consistent Dynamic inventories. Inspect native initial/preset
settings for every vessel and the actual contents after the chosen native
initialisation. Do not assume a universal menu command fills all holdups.

Specify mass/volume, level, phase/species composition, temperature/pressure,
controller integral state, actuator position and sequence state. Distinguish
cold startup, warm restart and continuation. Document which states reset on
start, pause/resume, reset and reload. Preserve an external baseline before
testing since saves may prune prior revisions.

Do not treat native save/reopen as a complete warm restart without comparing
time, inventories, controller/profile state and historian settings. In one
Build 139.37088 fixture, a native save preserved two tank masses and the
timestep, but reopening returned simulation time and run counters to zero.
The saved time-on-load method was Historian; its causal role was not isolated.
Saved inventory alone therefore did not establish equivalent continuation.

## Model-Specific Behaviour

[Thickener2](https://help.syscad.net/Thickener_2) represents two well-mixed
volumes: mud bed and clarified liquid, not a detailed layered settling model.
Required UF/OF solids fractions partition new feed; stored and outlet
compositions can differ transiently. Its Dynamic modes include calculated UF
for target bed level, user UF mass/volume flow and UF pipe demand.

Check `Capacity.Defn` and preset data: a no-surge setting is not a vessel with
dynamic storage. Required UF rate fields depend on the selected mode. Use
native fields and full tag paths copied from the installed instance.

For tanks, pipes, pumps and other libraries, consult the actual model's
documentation for capacity, outlet demand, transport, pressure and integration
behaviour. Do not infer those features from the equipment name.

## Control And PGM Lifecycle

Use one effective actuator owner. For an outlet pump with positive flow gain,
an increase in measured level must call for more outflow; for an inlet valve
the action is opposite. Confirm native PID action with a small approved step
before tuning. Include bias/feed-forward where appropriate, actuator bounds,
anti-windup, empty/full protection and bumpless mode transfer.

Do not write an arbitrary calculated pipe `Qm` as a pump command. Confirm the
real writable demand, capacity, speed or valve input and its units. Check
command readback and delivered flow separately.

The General Controller executes its configured lifecycle/body. A class method
named `Exec()` runs only when called by that code; its name alone does not
register a Dynamic callback. Verify execution frequency and ordering relative
to the integration/control steps before accumulating mass or implementing
discrete control.

For integration, use actual elapsed simulation time in compatible units and
update once per intended accepted time interval. Define restart and reset
semantics explicitly. Do not multiply a rate by a nominal timestep on every
internal iteration or reset accumulated production on an ordinary resume.
Prefer a verified native archive/totaliser when it meets the requirement.

## Timestep And Numerical Checks

There is no universal timestep for a plant category. Resolve the fastest
relevant process, actuator, control and event dynamics using the installed
integration method. Repeat the same disturbance from equivalent initial
states with a smaller step and compare peaks, event times, inventories and
integrated balances. Choose accuracy criteria before comparing runtime.

An oscillation may reflect wrong control action, saturation, real dynamics,
timing or numerical error. Do not automatically increase timestep to fix a
PID, loosen tolerances or disable physical features to improve speed.

| Symptom | Discriminating checks |
| --- | --- |
| Negative/empty inventory | Outflow demand versus available material, units, initial state, integration step and native limiting behaviour |
| Level rises unexpectedly | Inflow/outflow balance, pump action and capacity, recycle arrival and overflow boundary |
| Bed composition drifts | Initial bed/clarified-liquid contents, new-feed split targets and actual outlet withdrawal |
| Control oscillates | Feedback sign, one-writer contract, limits, integral state, delay and timestep sensitivity |
| No expected transient | Actual enabled storage/transport model and capacity, not merely Dynamic mode |

## Bounded Native Runs

On supported builds, `SolveUntilCount(n)` requests a Dynamic step cutoff;
`SolveUntilTime(seconds)` requests elapsed simulation time, not an absolute
clock target or wall-clock timeout. These are documented as start/wait/stop
sequences. **Do not promise an exact final step or time.** In scoped Build
139.37088 tests, count 5 produced 6 steps at both 1 s and 0.5 s timesteps;
a 2 s time request at 0.5 s produced 3 s of advancement. This is evidence of
overshoot in that fixture, not a universal offset to subtract from requests.
If an exact endpoint is required, verify an appropriate native scenario/stop
configuration separately rather than compensating for an assumed overshoot.

Capture a fresh pre-run baseline and final readbacks. These full paths resolved
in the tested build; verify them in the current instance:

| Measurement | Tag |
| --- | --- |
| Simulation time | `$Solver.Dyn.Time (s)` |
| Configured timestep | `$Solver.Dyn.StepSize (s)` |
| Scenario steps | `$Solver.Dyn.Scenario.Elapsed.Steps` |
| Per-run step health | `$Solver.Convergence.Steps`, `.Steps.Good`, `.Steps.Bad` |
| Final step | `$Solver.Convergence.Step.Iterations`, `.Step.Converged` |

The abbreviated entries in the last two rows share `$Solver.Convergence`.
In the tested restart configuration, time continued while per-run counters and
tank `InitMt` reset. Compare each run to its own baseline; do not subtract
per-run counters across restarts. `Step.Converged=0` immediately after loading,
with no executed steps, is not evidence of a failed Dynamic run.

For a Dynamic Tank, verify `Mt (kg)`, `InitMt (kg)`, `DeltaMt (kg)` and
`QmAcc (kg/s)` under the actual tank tag, plus spill/vent totals and boundary
streams. An endpoint accumulation rate times elapsed time is only a consistency
check when that rate is constant; it is not independent mass-balance closure
or a substitute for integrating a changing trajectory. Restoring input values
does not reverse simulated time, inventories or controller state.

References: [command semantics](https://help.syscad.net/Command_Scripts),
[step health](https://help.syscad.net/Solver_Setting_-_Convergence),
[Dynamic Tank](https://help.syscad.net/Tank_-_Dynamic_Mode), and scoped native
observations in the [evidence ledger](EVIDENCE.md).

## Acceptance And Evidence

Check trajectories, extrema and event ordering, not just final values. Close
total/phase/species/energy balances with accumulation and reaction/source/sink
terms. Preserve message history where needed; a final Conditions export is
only the current Conditions tab. Label time-limited snapshots as diagnostic.

See [solver strategy](10_Convergence_Solver_Strategy.md),
[archive reporting](12_Excel_Archive_Reports.md),
[control practice](15_Modelling_Control_Practice.md) and the official
[Solver Methodology](https://help.syscad.net/Solver_Methodology).
