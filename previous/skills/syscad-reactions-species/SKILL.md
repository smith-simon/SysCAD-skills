---
name: syscad-reactions-species
description: "Use when explaining or editing SysCAD .rct reactions, checking stoichiometry, conversion or limiting species, or assessing configured species and thermophysical properties, heat of reaction, phase equilibrium and steam/water basis. Not general chemistry unrelated to SysCAD, direct database editing or authority to solve a model."
argument-hint: "Reaction file, species/property question or chemistry/energy discrepancy"
user-invocable: true
disable-model-invocation: false
---

# Reactions, Species And Thermodynamics

## Scope

- **Use for:** SysCAD reaction/species/property basis and chemistry-specific energy checks; requested RCT text edits are supported.
- **Do not use for:** overall circuit design or convergence ownership; use [model development](../syscad-model-development/SKILL.md). Use [inspection](../syscad-project-inspector/SKILL.md) to establish saved basis and [native automation](../syscad-native-automation/SKILL.md) for live execution.
- **Inputs:** reaction or species/property question, exact file when relevant, and configured phases, basis and energy treatment for project-specific conclusions.
- **Prerequisites:** relevant source/basis and bundled chemistry references; no Python or native session for advice/text work. Missing property data or native tools requires scoped uncertainty, not a substitute model.
- **Effects:** requested RCT/plain-text changes and static checks; no managed database writes or implicit native species changes, solve or save.

## Procedure

Use [chemistry guidance](../../syscad/knowledge/03_Species_Reactions.md) and
[authority](../../syscad/knowledge/ASSISTANT_POLICY.md). Generic chemistry or
syntax questions need no project audit. For model-specific conclusions resolve
the configured species/CFG and actual linked reaction file, not a nearby copy.

State ProBal/Dynamic applicability, selected species model and enabled energy
treatment when relevant. Distinguish reaction conversion from kinetic rates,
requested from achieved extent, mass from molar basis, phase change from
reaction, and physical limitations from numerical settling.

Check stoichiometry, charge where relevant, phases, limiting species, reaction
order and heat/reference-state conventions. Use official model/library sources
for equilibrium, pressure, external property packages and thermodynamics;
never infer a material model from a familiar species abbreviation.

Requested RCT edits are supported text work, not permission to change unrelated
calibration or structure. Database edits are read-only; native species/model
basis changes need the applicable human tools. Human enables or constructs
structural submodels. Give exact handoff steps when required.

Use targeted static balance checks first. Native readback, energy/recycle
acceptance and solve cases are separate evidence levels requiring the approved
scope. State unresolved species/property assumptions rather than silently
substituting a different database or model.

## Result

Return the checked reaction/property basis or exact source change, balance and
unit checks, mode/build applicability and unresolved thermodynamic assumptions.
Distinguish documentary/static checks from native solved evidence.