# Comminution and Classification Models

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
ore-specific calibration. Mill inputs may include dimensions, breakage
parameters and ball load; outputs include product PSD and power. Check feed PSD and species mapping, size-series
transformations, partitions/breakage and power/energy basis. Do not adopt
default breakage parameters as plant calibration. Inspect the entire
mill/classifier recycle; manual tearing is not a universal requirement.
