# Modelling and Control Practice

## One Effective Writer Per Actuator

Trace all PGM, PID, SetTag, demand and manual ownership paths before adding a
write. A checked PGM apply flag alone does not prove exclusive ownership. A
disabled legacy controller is still a dependency to understand, not an
instruction to enable it.

- Use native feedback control when an achieved state must track a target and
  a real independent actuator exists. Verify controller action, bounds, limits,
  mode, initialisation and integral behaviour before tuning.
- Use algebraic feed-forward for a known dose/ratio or fixed split. Do not add
  an iterative controller to solve an exact algebraic identity.
- Preserve native control where it already expresses the engineering intent;
  PGM should coordinate it, not duplicate its solver or maintain shadow state.
- Separate **permission**, **attempted write**, **command readback**, **achieved
  process result** and **physical closure**. One boolean cannot explain all five.
- Monitor-only means this controller makes no writes. It does not mean native
  demand is zero, the unit is off, or another owner's command should be reset.

## Demand And Reagent Supply

Distinguish requested/effective demand from delivered flow. If delivered flow
is starved, summing that flow to command the supplier creates a self-reinforcing
shortfall. Sum verified consumer demand on a common basis, and independently
compare actual delivery with demand.

See the [reagent example](../pgm/examples.md) for dry/mixed-flow arithmetic.
A monitored consumer's retained native
mixed-solution command contributes `MixedDemand * Fraction` to dry demand.
Confirm that this really is a mass concentration, not volume concentration or
active-component content. Validate each route/concentration before changing a
shared supply; unknown demand is not zero. State whether an invalid consumer
blocks its group or the whole common supplier, and retain unrelated logic.

## Lifecycle And Reporting

Validate stable mappings, methods and counts at startup. Apply fixed case
settings once at their authorised lifecycle point. Keep feed-dependent doses,
moisture adjustments and balances iterative. Removing repeated writes is a
simplification, not proof of a solve-time improvement.

See [PGM execution](../pgm/execution-and-includes.md) for lifecycle and
include behavior. When validating final aggregates, test a changed input and
the aggregate in the same solve, then restore and repeat.

Refresh final actuals before reporting. A requested feed rate is not measured
production. Declare wet/dry and gas treatment: for example, solid plus liquid
product flow excludes gas deliberately. Annual tonnes require the correct
hours and unit conversion; do not double-count recycles or an extra feed.

## Match Native Methods And Boundaries

Write only the property active for the unit's selected method. A visible enum
label in CSV is not necessarily the numeric index read by PGM. Validate each
method-to-property mapping and engineering conversion on the installed build.

Related classes are not identical APIs. A descriptive name such as "triple
deck" does not establish that an adapter exposes three decks. Monitor every
supported active deck without inventing editable controls for nonexistent
fields. Hide follower/off-deck inputs while keeping useful status visible.

Choose `QFeed`, post-evaluation `QProd`, pipe `Qi`/`Qo` or another boundary
according to submodel evaluation order. Reactions, makeup, discard and phase
changes can alter the material between those points. Moving a measurement
upstream merely because it is easier to access changes the engineering meaning.

## Conservation And Edge Cases

- Close total mass and relevant elemental/species balances, plus energy when
  enabled. Individual reacting species are not conserved; include their
  reaction source/sink or use elemental conservation. In Dynamic mode include
  accumulation, not only instantaneous inlet-minus-outlet flow.
- Validate each branch and the total. Equal-and-opposite allocation errors can
  leave a correct total with an incorrect distribution.
- Test zero feed, zero dose, 0/100% splits and method changes where physically
  meaningful. A no-flow recovery can be undefined; expose that status rather
  than silently reporting success or dividing by zero.
- Choose tolerances from numerical resolution, scale and engineering purpose.
  Use an absolute floor near zero and a justified relative component elsewhere.
  Do not replace a proven readback tolerance because an AI calls it "too tight"
  without a failing case. Exact enum/boolean matches differ from flow closure.
- Recycles need a feasible steady state: every continuously added conserved
  component needs a removal route or accumulation model. Small concentrations
  can control convergence long after bulk flow looks steady.

## Maintainable PGM And Access Windows

Keep classes small and aligned with equipment or control responsibilities.
Explicit per-site/per-unit rosters can be the simplest auditable mapping. Shared
classes should accept configuration; avoid embedding site names or replacing
clear rosters with an unneeded hierarchy or generic registry.

Use visible operating inputs, primary actuals and actionable health. Put
secondary diagnostics behind More and conceal implementation state. Explain
non-obvious command-versus-measurement distinctions with short native help.
Check Show Concealed before adding visibility workarounds; see
[PGM declarations](../pgm/language.md) for persisted inputs.

Before removing a field, follow [tag dependency checks](../project/file-editing-and-dependencies.md).

## One-Shot Configuration Applies

Preflight selected membership, expected count, native class/method, tag
existence, species order, units, bounds and explicit ownership/apply permission.
Then apply sequentially, read back and report results. Reset the one-shot
request after each armed attempt, including validation failure, as the design
requires. An adapter selection is not necessarily native unit On/Off.

Preflight reduces partial changes but does not provide rollback atomicity.
Prepare recovery from captured inputs. Test successful apply, unarmed
non-reapply, invalid-input block, native On/Off preservation and restoration.
Do not retain a complex approval/latch framework when a native stopped input
and explicit one-shot apply express the actual requirement.

## Evidence And Productivity

The most useful sequence is a local hypothesis, one discriminating read/test,
the smallest change and native validation. Use saved DB inspection for
inventory, small CSV contracts for behaviour, screenshots for UI ambiguity,
and official docs for unknown build-specific APIs. COM is limited to the
identification checks in [authority](../authority.md).

Read reviewer/subagent suggestions as leads, not findings. Recheck controlling
code and contrary evidence before accepting them. A failed search, source
syntax check, clean transport exit or single screenshot proves much less than
an end-to-end case with restoration.

Do not infer kinetics or unique physical causation from slow ProBal iterations.
Do not claim speedup from unlike endpoint cases, changing initial states or
timings that include different report overhead. Label observations,
hypotheses, verified fixes and untested requirements separately.

Keep project names, tags, PIDs, paths, warning lists and numeric regression
results in project records. Transfer only verified mechanisms and procedures
into portable skills. End with a concise account of what passed, what remains
unresolved and whether the accepted state was saved.
