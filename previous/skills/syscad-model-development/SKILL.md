---
name: syscad-model-development
description: "Use when designing or troubleshooting SysCAD ProBal or Dynamic process behavior: mass/species/energy balances, recycles, convergence, inventories, PSD, pressure/heat treatment, actuator ownership and PID/feed-forward control. Produces engineering decisions and human construction handoffs. Not a general PGM syntax or saved-inventory workflow."
argument-hint: "Process goal, balance or convergence symptom, control scheme or proposed circuit change"
user-invocable: true
disable-model-invocation: false
---

# SysCAD Model Development

Use [modelling and control practice](../../syscad/knowledge/15_Modelling_Control_Practice.md)
for engineering guidance and [permissions](../../syscad/knowledge/ASSISTANT_POLICY.md).
Inspect only project facts needed for the request; use
[the inspector](../syscad-project-inspector/SKILL.md) for saved facts and
[native automation](../syscad-native-automation/SKILL.md) for live checks.

## Scope And Authority

- **Use for:** physical model and control design, engineering acceptance criteria and convergence diagnosis in ProBal or Dynamic.
- **Do not use for:** routine syntax-only edits; use [PGM development](../syscad-pgm-development/SKILL.md). Native execution requires [native automation](../syscad-native-automation/SKILL.md); design advice alone is not solve or save permission.
- **Inputs:** the engineering goal or symptom, model mode and relevant physical boundary; obtain only the missing basis, actuator and connection evidence needed.
- **Prerequisites:** sufficient physical basis and bundled guidance; no executable helper is required for design advice. Missing saved/live evidence limits conclusions, not useful bounded analysis.
- **Effects:** engineering recommendations and authorised text changes; native operations and structural construction remain governed by the linked policy and their separate workflows.

A human performs flowsheet construction, including unit/link creation,
deletion, replacement, reconnection, ports, graphics and structural submodels.
Do not use UI automation, COM, scripts or managed-file edits to construct.
AI may edit authorised PGM/text and operate approved existing inputs.
Changing calibration, species/PSD/reaction basis, solver tuning or control
ownership is a separate decision, not incidental cleanup.

## Procedure

1. Establish build, ProBal/Dynamic mode, active CFG, physical boundary and
   engineering purpose. Classify inputs, outputs, controller targets and
   assumptions. State units, phases, wet/dry and PSD bases.
2. Trace the actual owning code and every actuator writer. Check native methods
   and enabled submodels; descriptive names are not APIs. Choose one local
   hypothesis and a cheap check that could disprove it.
3. Prefer a small class, explicit roster or existing native controller. Use
   startup validation/fixed settings, iterative flow-dependent calculations
   and final readbacks deliberately. Avoid cross-controller termination-order
   dependencies and extra snapshot/latch frameworks.
4. For a construction requirement, give the human exact classes/tags, ports,
   links, submodels, inputs, prerequisites, recycle implications and acceptance
   checks. Request the action and wait. Verify their completed changes before
   continuing with approved solves.
5. For text/interface changes, search includes, instances, PID/SetTag records,
   reports and historian/archive configuration. Preserve tag contracts or
   coordinate migration. A failed search is not proof of no consumers.
6. Make the smallest authorised change. Use native stopped-only inputs, More,
   concealment and help for a focused Access Window; do not reset persisted
   inputs or commission disabled owners.
7. Allow automatic reload. Source work can finish with static checks and named
   runtime limits. Within approved native test scope, confirm changed source,
   capture originals, test meaningful cases and restore. Do not force a solve.
8. Check command readback, achieved process behaviour, per-branch and external
   balances, native convergence and warning changes separately. Save only an
   accepted/restored case when authorised, then verify completed persistence.

## Decision Checks

- Route Dynamic accumulation/time integration to [Dynamic guidance](../../syscad/knowledge/11_Dynamic_Simulation.md) and tear/controller questions to [convergence](../../syscad/knowledge/10_Convergence_Solver_Strategy.md). State mode applicability; ProBal convergence is not dynamic stability.
- For energy, pressure, phase equilibrium or external thermodynamic libraries, inspect enabled methods and official model-specific documentation. Do not generalize a mineral-processing example into universal model physics.
- Monitor-only retains effective native demand; do not replace it with zero
  or starved delivery when calculating common reagent supply.
- Use one effective writer per actuator. Native PID needs a measured variable,
  an independent writable actuator and verified action/limits.
- Distinguish demand command, measured delivery, physical closure and ownership. Monitor-only means no writes, not zero demand. Preserve disabled owners, calibration and case assumptions unless their change is approved.
- Check physical feasibility and units before changing targets or splits. Before grouped writes validate membership, methods, values and ownership; do not add universal apply switches or cross-controller termination dependencies.
- Validate methods and concentration before grouped writes. Preflight plus
  sequential apply is not a transaction; prepare recovery.
- Preserve the correct pre/post-evaluation measurement boundary. Reactions,
  makeup/discard and phase changes can separate `QFeed` from `QProd`.
- Totals can hide compensating branch errors. Explicitly handle zero flow and
  use justified absolute/relative tolerances; do not weaken them to pass.
- Do not infer dynamic validity, runtime speedup or unique root cause from a
  ProBal compile, snapshot or unmatched solve timing.

## Result

Report the engineering change, exact affected files/tags, evidence used,
restoration/save state, unresolved warnings and any human actions still needed.
Keep project-specific findings outside the portable skill.