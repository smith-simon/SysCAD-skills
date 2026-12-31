# Tanks, Pipes and Pumps

## General Models

| Model | Description | Link |
|-------|-------------|------|
| Pipe | Simple material transfer between units (Steady State) | https://help.syscad.net/Pipe |
| Tank | Multi-purpose unit; supports RB, MU, HX, GM sub-models | https://help.syscad.net/Tank |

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

Link [reactions](../chemistry/reactions.md) using actual RB fields and native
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
