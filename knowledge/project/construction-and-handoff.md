# Construction and Handoff

Follow [authority](../authority.md) for the human-only construction
boundary. Select model details from the [unit catalogue](../models/general-and-control.md).


## Backup And Human Handoff

Back up the accepted project and active external CFG/species dependencies
before consequential changes. Verify the archive opens and excludes transient
lock files. A source-only backup cannot restore a model input change, and
retained database revisions are not a dependable backup.

For construction, supply the contract below and ask the human to report
completion. Then inspect topology/settings, run approved checks and document
acceptance or remaining issues.

---

## Common Review Contract

Use the [unit review](database-and-inspection.md#complete-unit-review).
Copy full tags and engineering units from the Access Window; test one read
before batch exporting. Method-dependent fields may be inactive or calculated.

## Define The Engineering Contract

Before a change, identify the decision the model supports, its accuracy needs,
the physical boundary, independent inputs, calculated outputs and constraints.
Record dry/wet basis, phase/species basis, temperature/pressure assumptions,
PSD basis, property model, operating hours and calibration provenance. Avoid
turning a cleanup into a change of engineering assumptions.

For each proposed unit/control, specify:

| Contract | Evidence required |
|---|---|
| Physical behaviour | Conservation, capacity, attainable targets, limiting cases |
| Model choice | Actual native class, selected method and enabled submodels |
| Connectivity | Named units/ports, link direction, recycles and external boundary |
| Material basis | Species/phases, reaction stoichiometry, PSD definitions and routing |
| Ownership | Writer, writable actuator, measured variable, demand propagation |
| Lifecycle | Startup, iterative calculation, final reporting and restart behaviour |
| Acceptance | Native convergence, branch/boundary balances, meaningful tolerances |

