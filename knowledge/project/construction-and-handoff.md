# Construction and Handoff

Follow [authority](../authority.md) for the human-only construction
boundary. Select model details from the [unit catalogue](../models/general-and-control.md).


## Backup And Human Handoff

Back up the accepted project and active external CFG/species dependencies
before consequential changes. Verify the archive opens and excludes transient
lock files. A source-only backup cannot restore a model input change, and
retained database revisions are not a dependable backup.

For construction, the human performs the changes. Inspect relevant saved or
live evidence within the approved scope and report remaining uncertainties.

---

## Construction Reference

The [unit inspection reference](database-and-inspection.md#unit-inspection-reference)
lists details that may be useful for the question. Copy full tags and
engineering units from the Access Window; method-dependent fields may be
inactive or calculated.

## Engineering Context

Depending on the change, relevant context may include the decision the model
supports, its accuracy needs, physical boundary, independent inputs,
calculated outputs and constraints. Dry/wet and species bases, operating
conditions and calibration provenance may also matter.

For a proposed unit or control, possible considerations include:

| Area | Considerations |
|---|---|
| Physical behaviour | Conservation, capacity, attainable targets, limiting cases |
| Model choice | Actual native class, selected method and enabled submodels |
| Connectivity | Named units/ports, link direction, recycles and external boundary |
| Material basis | Species/phases, reaction stoichiometry, PSD definitions and routing |
| Ownership | Writer, writable actuator, measured variable, demand propagation |
| Lifecycle | Startup, iterative calculation, final reporting and restart behaviour |
| Acceptance | Native convergence, branch/boundary balances, meaningful tolerances |

