# Unit Operation Configuration

Start from the placed model's exact class and installed documentation, not a
generic equipment name. See [model index](02_Unit_Operations.md) and
[inspection](14_AI_Project_Inspection.md). Advice below is an engineering
checklist, not a portable list of writable tag suffixes.

**A human performs construction:** unit/link placement, deletion, replacement,
reconnection, ports, graphics and structural submodels. AI specifies the
required work and verifies it. Approved operating inputs on existing models
can be set through the workflow in [safe automation](07_COM_Automation.md).

## Common Review Contract

For each unit record class/build, native On/Off, method, active ports/submodels,
required inputs, calculated results, controller writers and physical boundary.
Copy full tags and engineering units from the Access Window. Test one read
before batch exporting. A database field or familiar suffix does not establish
writability; method-dependent fields may be inactive or calculated.

## Thickeners And Filters

Separate requested underflow solids/cake moisture, achieved composition,
overflow/filtrate solids and actual liquid/solid flows. Check attainability
with available feed, entrainment and washing; examine makeup/discard/reaction
effects before declaring a mass-balance defect. Reagent dose is a separate
control path from native separation performance unless explicitly modelled.

[Thickener 2](https://help.syscad.net/Thickener_2) represents mud-bed and clarified
liquid volumes. It still has required underflow/overflow solids specifications.
In Dynamic, its operating modes distinguish calculated UF to maintain bed
level from user-specified UF or pipe demand. Do not describe density as a free
calculated outcome independent of the chosen specifications and initial state.

Check whether a filter/thickener adapter owns its demand or monitors native
demand. Common supply must account for effective commanded demand, not a
starved delivered flow. Validate concentration and routing before writes.

## Hydrocyclones And Classifiers

Use the exact native or integrated-library model and selected method. Verify
PSD distributions/sieve series, species carrying PSD, water split, bypass and
partition convention. Do not conflate corrected cut size with uncorrected
recovery or infer calibrated parameters from another library's field names.

For a cluster, check unit count, capacity/pressure assumptions, feed-solids
measurement and independent dilution actuator. Preserve native PID feedback
where appropriate; a PGM reporting field can be an external PID dependency.
Monitor requested/achieved states and partition/solids/water closure separately.

## Screens

[Screen2](https://help.syscad.net/Screen_2) supports up to eight decks, determined
by connected oversize ports. Deck numbering need not be contiguous. Do not
truncate validation at two/three decks or create editable control for an
unmapped deck. A human changes deck connectivity.

Screen2 Simple mode does not need PSD; size-based methods do. Whiten's selected
calculation method distinguishes specified `d50` from aperture/efficiency.
The fines-bypass parameter `Whiten.Rf` does not independently set the actual
liquid split: inspect `LiquidMethod`. Required OS moisture and fraction of
feed liquid to OS are different quantities.

An integrated-library screen is a different API. Confirm exposed deck count,
method indices, liquid-basis property and units in that exact build. A unit
description is not evidence of a supported third deck. Validate active method
before writes, hide inapplicable follower/off-deck controls and preserve
per-unit settings. Monitor-only adapters must remain write-free.

## Mills And Crushers

Confirm loaded library/licence, model type, method, capacity, geometry and
ore-specific calibration. Check feed PSD and species mapping, size-series
transformations, partitions/breakage and power/energy basis. Do not adopt
default breakage parameters as plant calibration. Inspect the entire
mill/classifier recycle; manual tearing is not a universal requirement.

## Tanks, Leach And CCD

Establish ProBal versus Dynamic and native capacity/holdup, outlet-demand and
reaction configuration. Inspect existing native residence-time results before
adding PGM. A volume/volumetric-flow estimate needs a defined working volume,
phase basis and nonzero flow; it is not a general kinetic model.

For CCD, map counter-current fresh wash, internal overflow recycle, solids
entrainment and all external boundaries. Do not divide fresh wash equally
among stages unless the physical circuit really uses distributed addition.
Choose aggregate versus individual-stage models from the study requirements;
have the human construct the chosen topology and validate it incrementally.

Link [reactions](03_Species_Reactions.md) using actual RB fields and native
format. Validate reaction order, limiting species, phase changes, heat and
source/sink terms. Total dissolved-species recovery needs all inputs and
losses, not just an arbitrary pair of stream tags.

## Pumps, Pipes And Sumps

Identify the project flow solution and the actual flow setter: feeder, outlet
demand, pipe capacity, hydraulic network or pump model. A pipe's calculated
`Qm` is not a universal writable pump setpoint. Check pressure/head and power
modelling requirements separately from a ProBal mass-flow balance.

In Dynamic, inspect sump inventory, physical bounds, pump curves/limits and
level control. Increasing outlet flow should reduce level; test feedback
direction before tuning. Prefer an existing native PID with anti-windup and
proper actuator limits over an unvalidated PGM approximation.

## Acceptance

Verify native configuration and commands, achieved performance, phase/species
and PSD consistency, per-branch/external balances, warnings and convergence.
Test meaningful zero/endpoint and monitor cases without changing calibration.
Restore inputs and save only the accepted state. See
[modelling practice](15_Modelling_Control_Practice.md) and
[convergence diagnosis](10_Convergence_Solver_Strategy.md).

Use the official [Models index](https://help.syscad.net/Models) for model-specific
references; if a page moves, navigate from that index rather than inventing a
new URL or copying another model's tags.
