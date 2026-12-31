# General, Control and System Models

## How Models Work

Use the placed unit's **Access Window**, exact native class and installed
library/build. Field colour is a useful UI cue, not sufficient evidence of
writability or ownership: running/stopped state, selected method, controller
status and display options matter. Inspect the full field and its native help.
Common tabs include the model page, **Info**, **Links** and **Audit**.

Follow [authority](../authority.md) for construction. Browse the official
[Models index](https://help.syscad.net/Models) for installed-class references.

Sub-models (Reaction Block, Makeup Block, etc.) appear as additional tabs when enabled.

**Common stream tab pages:** `Qi` (feed inlet), `Qo` (product outlet), `Sp` (species composition), `QFeed`, `QProd`

→ Reference: https://help.syscad.net/Common_Data_Sections | https://help.syscad.net/Access_Window

---

## General Models

| Model | Description | Link |
|-------|-------------|------|
| Feeder / Cross-Page Connector | Source or sink of material; also connects streams across flowsheet pages | https://help.syscad.net/Feeder |
| Tie | Mixes or splits streams; up to 55 combined input/output connections; consult the model page for supported submodels and split methods | https://help.syscad.net/Tie |

## Control Models

| Model | Description | Link |
|-------|-------------|------|
| General Controller (PGM) | Hosts PGM scripts for custom calculations and plant control | https://help.syscad.net/General_Controller |
| PID Controller | Simulates PID control loops | https://help.syscad.net/PID_Controller |
| Set Tag Controller | Ratio control or setting multiple tags from a common value | https://help.syscad.net/Set_Tag_Controller |
| Set Tag List | Sets predefined values from an external source (e.g., Excel) into the model | https://help.syscad.net/Set_Tag_List |
| Get Tag List | Reads configured tags; verify its actual reporting/trigger configuration | https://help.syscad.net/Get_Tag_List |

PID configuration includes a setpoint, PV and OP tags, and gains such as Kp,
Ki and Kd; the controller writes its output to the OP tag. A General
Controller is configured with the path to its PGM source.

---

## Sub-Models

Sub-models are optional additions enabled within a unit operation (appear as extra tabs).

| Sub-Model | Description | Link |
|-----------|-------------|------|
| Reaction Block (RB) | Evaluates configured reactions in an enabled submodel | https://help.syscad.net/Reaction_Block_(RB) |
| Makeup Block (MU) | Adds material from a Makeup Source without a physical pipe connection | https://help.syscad.net/Makeup_Block |
| Discard Block (DB) | Removes material to a Discard Sink without a physical pipe connection | https://help.syscad.net/Discard_Block |
| General Splitter (GM) | Flexible split of flow between outlets by phase, species, fraction, or flow | https://help.syscad.net/General_Splitter |
| Split Flows (Split) | Splits outlet streams by percentage, phase, or species | https://help.syscad.net/Split_Flows |
| Solid-Liquid Separator | Specifies solid/liquid split between two outlets | https://help.syscad.net/Solid-Liquid_Separator |
| Evaluation Blocks | Controls which sub-models are active and their evaluation order | https://help.syscad.net/Evaluation_Blocks |

---

## System Models

| Model | Description | Link |
|-------|-------------|------|
| Plant Model | Top-level project settings (species model, solver mode, add-ons) | https://help.syscad.net/Plant_Model |
| Solver Settings | Configure solver tolerances and behaviour | https://help.syscad.net/Solver_Settings |
| Species Properties ($SDB) | View species thermodynamic properties in the running model | https://help.syscad.net/Species_Properties_($SDB) |

---

## Quality / Tracking Models

| Model | Description | Link |
|-------|-------------|------|
| Material Tracking | Tracks individual feed sources through the flowsheet | https://help.syscad.net/Material_Tracking |
| Size Distribution (PSD) quality | Defines size intervals and species carrying PSD | https://help.syscad.net/Size_Distribution |
| LockUp | Hides a fraction of a species from reactions | https://help.syscad.net/LockUp |

## Get Tag List Model

An existing **Get Tag List** model can gather tags according to its configured
trigger and format. Verify its actual fields and timing in the installed build;
do not assume every such model automatically writes CSV after every solve.

A human must place any new reporting model and configure structural changes.
For an ad hoc export, `ReportTags` needs no new flowsheet model and is usually
the smaller choice. Excel can consume its CSV without becoming the automation
control path.

---
