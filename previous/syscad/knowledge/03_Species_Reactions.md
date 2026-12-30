# Species Database & Reactions

Navigation: [Main Page](https://help.syscad.net/Main_Page) → [User Guide](https://help.syscad.net/User_Guide)

## Species Database

The species database defines every chemical species (solid, liquid, vapour) that can exist in the model. It stores molecular weight, phase, density, specific heat (Cp), heat of formation, solubility, and other thermodynamic properties used by SysCAD's mass and energy balance solver.

SysCAD ships with a species database such as `SysCAD.93.db3`. The active `.cfg`
selects the species used by a project and may point to a shared or project-local
database. A project can also contain `SpeciesData.ini` data. Treat precedence and
merge behavior as build- and configuration-dependent: inspect the active CFG and
confirm the effective properties in SysCAD's Species Database viewer or SDB
Editor rather than assuming that a nearby file is active.

SQLite is useful for read-only auditing of species definitions, but it does not
replace SDB validation. Approved species and thermophysical-property changes
belong in the SDB Editor, not direct database writes. Keep the model basis
unchanged during code cleanup unless its change is explicitly authorised.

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

## Reactions

SysCAD reactions define how species transform within a unit. They are written as text files (`.rct`) using SysCAD's reaction syntax and linked to unit models via the **Reaction Block (RB)** sub-model.

Reactions can specify:
- Stoichiometry (reactants → products)
- Extent method and reference species, such as fractional conversion or a requested amount; verify supported methods on the actual RB
- Heat of reaction (calculated from species data or user-overridden)

Reaction files commonly use the project's `Reactions/` folder; resolve the
actual linked file instead of assuming that location.

### Native File Format

Use the Reaction Editor or the official
[RCT text format](https://help.syscad.net/Reaction_File_(RCT)_Text_Format).
PGM bracket syntax is not automatically valid inside a reaction file. Preserve
the actual format/version, reaction ordering, species spelling and existing
extent method. A minimal format-4 illustration is:

```text
format:4

Reactions:

1 H2O(l) = 1 H2O(g)
 Extent : Fraction H2O(l) = 0.01

End
```

This illustrates a fraction referenced to a named species, not a recommended
evaporation model or calibrated operating value. Check species selection and
energy treatment before use. Do not copy heat-of-reaction overrides from an
unrelated project. This documentation example is not a new model validation.

### Extent, Order And Availability

Inspect the existing reaction's method and reference species. Fractional
conversion, requested mass/moles, rate and other methods do not share a single
unit/basis. Do not treat every extent as a number in `[0,1]` or equate file
fractions with percentage displays.

Record requested versus achieved conversion, limiting species, locked-up
material, reaction order and sequential/simultaneous settings. For control,
copy the exact live writable reaction property and units, identify its owner
and check readback. Do not invent a `RB.Rqd[Name]` path or assume arbitrary tag
expressions can be embedded in the file.

### Chemistry And Energy Checks

- Verify elemental/charge balance as appropriate, phases, molecular basis and
  real species availability. Inspect any deliberate source/sink terms.
- A kinetic rate constant is not a conversion. Include the residence-time,
  reaction-order and integration model with consistent units. An Arrhenius
  calculation requires absolute temperature and a validated parameter basis.
- Inspect heat-of-reaction reference species, mass/molar basis, reference
  temperature/pressure and sign convention. Avoid double-counting latent heat
  or heat supplied by other submodels. Verify energy only when it is enabled.
- Check pre/post-reaction boundaries and how products, dissolved reagent and
  water return through recycles. Slow numerical settling does not prove a
  kinetic mechanism.

### Safe Change And Validation

1. Establish the active species database/CFG and actual linked `.rct` path.
2. Back up and obtain approval for chemistry or basis changes. A human enables,
   adds or structurally changes the RB/unit/links in SysCAD.
3. Edit the requested reaction text using the documented format. Source-only
  work may finish with static checks and explicit native-validation limits.
4. When native testing is in the approved scope, verify the linked RB loaded
  the change, inspect messages and test relevant reaction/energy boundaries.
  Scale recycle and edge-case checks to the change; do not start an unapproved solve.
5. Restore approved test inputs without overwriting newer user changes. Solve
  only within approved scope; save only with separately explicit permission.
  An editor save alone cannot establish valid chemistry. See [authority](ASSISTANT_POLICY.md).

---

## Help Links — Reactions

| Link | Description |
|------|-------------|
| https://help.syscad.net/Reactions | **Summary page** — overview of the reaction system and all sub-pages |
| https://help.syscad.net/Reaction_Block_(RB) | Native RB data sections |
| https://help.syscad.net/Reaction_Editor | How to create and edit `.rct` reaction files using the SysCAD reaction editor |
| https://help.syscad.net/Reaction_File_(RCT)_Text_Format | Reaction file syntax |
| https://help.syscad.net/Reaction_Block_-_Individual_Reactions | Individual reaction settings |
| https://help.syscad.net/Reaction_Block_-_Extents | Extent methods and bases |
| https://help.syscad.net/Reaction_Block_-_HOR_%26_Energy | Heat of reaction and energy |
| https://help.syscad.net/Reaction_Block_-_Solving_Reactions | Sequential/simultaneous evaluation |
