# Species

## Species Database

The species database defines every chemical species (solid, liquid, vapour) that can exist in the model. It stores molecular weight, phase, density, specific heat (Cp), heat of formation, solubility, and other thermodynamic properties used by SysCAD's mass and energy balance solver.

SysCAD ships with a species database such as `SysCAD.93.db3`. The active `.cfg`
selects the species used by a project and may point to a shared or project-local
database. A project can also contain `SpeciesData.ini` data. Treat precedence and
merge behavior as build- and configuration-dependent: inspect the active CFG and
confirm the effective properties in SysCAD's Species Database viewer or SDB
Editor rather than assuming that a nearby file is active.

SQLite is useful for read-only auditing of species definitions, but it does not
replace SDB validation. The user makes species and thermophysical-property
changes in SysCAD; the AI does not edit species databases or settings files.

Each species has:
- A full name and a short tag abbreviation (e.g., `SiliconDioxide(s)` / `SiO2(s)`)
- A phase designation: `Solid`, `Liquid`, or `Vapour`
- Molecular formula used for molar calculations
- Thermodynamic data (density, Cp, heat of formation, etc.)

### Species Tags in PGM
Use the documented **SDB class** and functions for the installed build. Copy
working declarations/calls from a native-compiled controller and verify species
membership/order. Do not infer that a database column or a familiar chemistry
abbreviation is a callable PGM function or live property path.

→ See: https://help.syscad.net/PGMs (Species Functions section)

---

## Help Links — Species

| Link | Description |
|------|-------------|
| https://help.syscad.net/Species_Database | **Overview** — what the database is, how to create and manage it |
| https://help.syscad.net/Species_Table | Theory and equations; how to add, edit, and validate species entries |
| https://help.syscad.net/Standard_Species_Model | How SysCAD calculates stream properties (density, Cp, heat of formation, BPE, etc.) from species data |
| https://help.syscad.net/Steam_and_Water | Steam and water species — built-in IAPWS properties |
| https://help.syscad.net/Species_Commands | Commands for managing species in the project |
| https://help.syscad.net/Species_Tags | How species appear as tags in SysCAD |
| https://help.syscad.net/Changing_Species_Models | How to switch the species model for a flowsheet |
| https://help.syscad.net/View_Species_Properties | Viewing species thermodynamic data in SysCAD |

---

## SDB Editor (Species Database Editor)

**When to use:** Adding new species, modifying thermodynamic properties, changing species phase or molecular formula.

The user may use the SDB Editor for species/property changes. A species must exist
in the effective database **and be selected in the active configuration**.
Verify phases, units, molecular/elemental basis, property methods and reaction
messages. Do not assume a database save makes it active everywhere, or that
missing species fail silently. If reopening is required, ask the user to do it.

---
