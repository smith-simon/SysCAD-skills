# Unit Operations — Model Reference

Navigation: [Main Page](https://help.syscad.net/Main_Page) → [Models](https://help.syscad.net/Models)

## How Models Work

Use the placed unit's **Access Window**, exact native class and installed
library/build. Field colour is a useful UI cue, not sufficient evidence of
writability or ownership: running/stopped state, selected method, controller
status and display options matter. Inspect the full field and its native help.
Common tabs include the model page, **Info**, **Links** and **Audit**.

A human adds/replaces/connects units and changes ports, graphics or structural
submodels. AI may specify and verify that work, not automate construction.

Sub-models (Reaction Block, Makeup Block, etc.) appear as additional tabs when enabled.

**Common stream tab pages:** `Qi` (feed inlet), `Qo` (product outlet), `Sp` (species composition), `QFeed`, `QProd`

→ Reference: https://help.syscad.net/Common_Data_Sections | https://help.syscad.net/Access_Window

---

## Quick Config Reference

This is a routing index, not a writable-tag contract. Method, class and solver
mode determine actual fields. See [configuration checks](09_Unit_Op_Configuration.md).

| Model | Primary input(s) | Primary output(s) | Key sub-model |
|-------|-----------------|-------------------|--------------|
| **Thickener** | UF solids fraction, OF solids conc | UF/OF mass flows and compositions | Reaction Block (for in-thickener reactions) |
| **Thickener2** | Required UF/OF solids, capacity/preset, mode-dependent UF demand | Inventories, levels, actual UF/OF composition and flows | Dynamic bed/clarified-liquid volumes |
| **Washer** | Wash efficiency (0–1), UF solids fraction | Washed UF, PLS overflow | — |
| **CCD Washers** | Number of stages, wash efficiency per stage | Final washed cake, final overflow PLS | — |
| **Hydrocyclone** | Selected native method, partition/geometry and liquid-split basis | UF/OF phase and size splits, actual performance | Method-specific PSD requirements |
| **Screen2** | Method-specific cut/partition settings, independent liquid basis | Oversize/undersize per connected deck, up to eight | PSD for size-based methods; Simple needs no PSD |
| **Tank (Leach)** | Volume (m³), residence time via volume | Leached product; temperature | Reaction Block (required for chemistry) |
| **Met Dynamics Mill** | Mill dimensions, breakage parameters, ball load | Product PSD, power draw | Size Distribution (required) |
| **General Separator** | Solid-liquid separator split fractions | Overflow/underflow flows | Solid-Liquid Separator sub-model |
| **Filter Press** | Cake moisture (%), wash efficiency | Cake (solids + moisture), filtrate | — |
| **PID Controller** | SP, PV tag, OP tag, Kp, Ki, Kd | Controller output (written to OP tag) | — |
| **General Controller** | PGM file path | Whatever the PGM script writes | — |

---

## Full Model List

**Master index of all models:** https://help.syscad.net/Models

---

## General Models

| Model | Description | Link |
|-------|-------------|------|
| Feeder / Cross-Page Connector | Source or sink of material; also connects streams across flowsheet pages | https://help.syscad.net/Feeder |
| Tie | Mixes or splits streams; up to 55 combined input/output connections; consult the model page for supported submodels and split methods | https://help.syscad.net/Tie |
| Pipe | Simple material transfer between units (Steady State) | https://help.syscad.net/Pipe |
| Tank | Multi-purpose unit; supports RB, MU, HX, GM sub-models | https://help.syscad.net/Tank |

---

## Mass Separation Models

| Model | Description | Link |
|-------|-------------|------|
| Thickener | Separates solids/liquids; user sets underflow solids fraction and overflow solids conc | https://help.syscad.net/Thickener |
| Thickener2 | Two-zone thickener; calculated UF or user/demand-driven UF depending on mode | https://help.syscad.net/Thickener_2 |
| Classifier | Mixes feed and splits to underflow/overflow based on user configuration | https://help.syscad.net/Classifier |
| Washer | Thickener with mixing efficiency setting | https://help.syscad.net/Washer |
| Underflow Washer | Thickener with underflow wash efficiency | https://help.syscad.net/Underflow_Washer |
| CCD Washers | Single model simulating a complete counter-current decantation circuit | https://help.syscad.net/Washers_(CCD) |
| Filter Press | Separates solids and liquids; user sets cake moisture and wash efficiency | https://help.syscad.net/Filter_Press |
| Drum Filter | Filter with wash water; user sets liquid in cake and wash bypass | https://help.syscad.net/Drum_Filter |
| Belt Filter | Belt filter with counter-current wash stages | https://help.syscad.net/Belt_Filter |
| Centrifuge (Disk) | User defines cake moisture and filtrate solids | https://help.syscad.net/Disk_Centrifuge |
| Centrifuge (Batch) | Emulates batch washing in up to 2 stages | https://help.syscad.net/Batch_Centrifuge |
| Hydrocyclone | Classifies feed by cut point, efficiency curve, or empirical models | https://help.syscad.net/Hydrocyclone |
| General Separator | Flexible solid-liquid split using Solid-Liquid Separator sub-model | https://help.syscad.net/General_Separator |
| Flotation Cell | Recovery to concentrate by species, element, or size distribution | https://help.syscad.net/Flotation_Cell |
| Solids Recovery Unit | Float/sink/magnetic separation; recovery by species or size data | https://help.syscad.net/Solids_Recovery_Unit |

---

## Size Distribution (PSD) Models

Size-based methods require the relevant PSD configuration and feed size data.
Verify the active CFG, sieve series and species carrying PSD, plus feed
definitions. A Simple split mode may not require PSD.

| Model | Description | Link |
|-------|-------------|------|
| Crusher2 | Multi-ore crusher; Whiten, selection/breakage, or user-defined methods | https://help.syscad.net/Crusher2 |
| Screen2 | Multi-deck screen; partition curve, Whiten, Karra, or Rosin-Rammler methods | https://help.syscad.net/Screen_2 |
| Hydrocyclone (PSD) | Cyclone with PSD-aware methods (Plitt, Nageswararao, Krebbs, etc.) | https://help.syscad.net/Hydrocyclone |
| Change Sieve Series | Converts PSD from one sieve series to another | https://help.syscad.net/Change_Sieve_Series |
| Size Distribution Definition | Configure size intervals and which species carry PSD — set on the Feeder | https://help.syscad.net/Size_Distribution_Definition |

---

## Met Dynamics Models

Requires the **Size Distribution**, **Integrated Libraries**, and **Met Dynamics** add-ons, plus a Met Dynamics license from [metdynamics.com.au](https://metdynamics.com.au/).

| Model | Description | Link |
|-------|-------------|------|
| Overview | Architecture, licensing, and workflow | https://help.syscad.net/Met_Dynamics_Overview |
| Crusher | Whiten Crusher or user-defined; multi-ore | https://help.syscad.net/Met_Dynamics_-_Crusher |
| Screen | Multi-deck; Reid-Plitt, Whiten-Beta, Karra, Whiten-White, Metso, Mwale methods | https://help.syscad.net/Met_Dynamics_-_Screen |
| Classifier | Partition curve or gravity classification models | https://help.syscad.net/Met_Dynamics_-_Classifier |
| Hydrocyclone | Nageswararao, Narasimha-Mainza, Plitt, and other cyclone models | https://help.syscad.net/Met_Dynamics_-_Hydrocyclone |
| Mill | AG/SAG (Leung), rod mill (Lynch), ball mill, stirred mill, Herbst-Fuerstenau | https://help.syscad.net/Met_Dynamics_-_Mill |
| HPGR | Morrell-Tondo-Shi, Torres, Campos, or user-defined methods | https://help.syscad.net/Met_Dynamics_-_HPGR |
| Dense Medium Separator | Pivot, stochastic, Baguley-Napier-Munn, or user-defined partition | https://help.syscad.net/Met_Dynamics_-_Dense_Medium_Separator |
| Gravity Concentrator | Pivot, stochastic, Bazin, King jig, or user-defined | https://help.syscad.net/Met_Dynamics_-_Gravity_Concentrator |
| Flotation | Savassi model or user-defined size-based recovery | https://help.syscad.net/Met_Dynamics_-_Flotation |
| Magnetic Separator | Separates solids based on magnetic properties (from Build 139.36389) | https://help.syscad.net/Met_Dynamics_-_Magnetic_Separator |
| Pump | Centrifugal slurry pump (Steady State and Dynamic Transfer mode) | https://help.syscad.net/Met_Dynamics_-_Pump |

---

## Control Models

| Model | Description | Link |
|-------|-------------|------|
| General Controller (PGM) | Hosts PGM scripts for custom calculations and plant control | https://help.syscad.net/General_Controller |
| PID Controller | Simulates PID control loops | https://help.syscad.net/PID_Controller |
| Set Tag Controller | Ratio control or setting multiple tags from a common value | https://help.syscad.net/Set_Tag_Controller |
| Set Tag List | Sets predefined values from an external source (e.g., Excel) into the model | https://help.syscad.net/Set_Tag_List |
| Get Tag List | Reads configured tags; verify its actual reporting/trigger configuration | https://help.syscad.net/Get_Tag_List |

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
