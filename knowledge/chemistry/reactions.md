# Reactions

## Reactions

### Inspecting saved reactions

`scripts/Inspect-Reactions.py` links units to `.rct` files through the saved
`RCT_Name` of each reaction block in the latest complete revision. A species
must be in the species database and selected in the Cfg; the script reports the
two separately per reaction file (`present`, `notSelectedInCfg`, `notInDatabase`)
and never calls a species present from the Cfg selection alone. A species
selected in the Cfg `[SpecieList]` is available, not an instance on the
flowsheet. The database is `SysCAD.93.db3` in the Cfg folder
([Species Database](https://help.syscad.net/Species_Database)); if it cannot be
read, database membership is reported as unknown.

A project `SpeciesData.ini` is read from the file listed in `Project.spj`
`[Other_Files]`, else `Reactions\SpeciesData.ini`. That location is observed in
packaged examples, not documented in the official help. Its species are
flagged but are not database membership, and how it overrides database values
is not determined. The script also lists what it does not check (hardwired
species, `Default.93.db3`); relay those limits. Report extents as written (they
are not all fractions) and predict no results.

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

### Editing An Extent

A requested extent change changes only the `Extent` line of that reaction; the
number after `=` is the only token that moves unless the user asks for another
method or species. Match the reaction by its stoichiometry line, not by the
`;RCn` comment (a label that SysCAD's editor writes and may not match position).
Leave `;RCn` comment lines, blank lines, `HeatExchange:`, `End`, the trailing
`;<LastSelected=n>` and `;<ReactionEditorVer=...>` lines, the encoding and the
line endings (the packaged examples use CRLF) untouched, and diff against the
original to confirm one changed line. Report the old and new value as written,
including the extent method.

On build 139.37100, in a disposable copy of the Demand Example whose copied
`Project.spj` was set to `HeatCalculations=Off` (the seat lacks Energy Balance;
the installed example has it On), the unedited copy loaded with error count 0
and 2 warnings. After the `Extent` of the single reaction in `desuperheat.rct`
changed from 1 to 0.5 (one line differs), the project loaded with error count 0
and the same 2 warnings. A misspelled species in that file gave
`Reaction Load failed` on the three linked RBs (error count 9), so a load error would show.
The applied extent was not read back, so this shows the edited file parses and
loads, not that 0.5 is in effect. Editing the file externally while the project
was open, then switching without saving, retained the edit byte-for-byte.
After one project save with the `.rct` edited externally while open (extent 0.25), the `.rct` was retained byte-for-byte, not overwritten, with error count 0.
The warning count rose from 2 to 4 after that save; the cause was not investigated.
Do not claim the edit is safe; warn if the project may be open, and have
the user reload or reopen to apply it.

### Safe Change And Validation

1. Establish the active species database/CFG and actual linked `.rct` path.
2. Follow [authority](../authority.md): the user makes species-basis changes;
   requested `.rct` edits do not need an additional preview or approval.
3. Edit the requested reaction text using the documented format. Source-only
  work may finish with static checks and explicit native-validation limits.
4. When native testing is in the approved scope, verify the linked RB loaded
  the change, inspect messages and test relevant reaction/energy boundaries.
  Scale recycle and edge-case checks to the change; do not start an unapproved solve.
5. Restore approved test inputs without overwriting newer user changes.
  An editor save alone cannot establish valid chemistry.
