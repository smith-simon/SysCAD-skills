# Issue #28: Reaction Live Check

On 2026-12-31 the exclusive maintainer slot was used with SysCAD 9.3 Build
`139.37100` (ProBal and Dynamic available, Energy Balance unavailable).

## Candidate survey

Every packaged example project with a `.rct` file (50+ in `Examples`,
`ExamplesDynamic` and `Tutorial`) has `HeatCalculations=On` in its
`Project.spj`. The only Cfg files with `HeatCalculations=Off` are the MetDynamics
grinding examples, which have no reactions. So no packaged no-energy reaction
example exists on this seat.

## Check

A fresh copy of the Dynamic Plant Example and its Cfg folder was made outside
git. Only the copy's `Project.spj` was edited (`HeatCalculations=On` to `Off`;
a Cfg edit was tried first and reverted, as `Project.spj` is the setting that
applies). `Inspect-Reactions.py` on the copy reported every species of
`NiDiss.rct` as present (selected in the Cfg and in `SysCAD.93.db3`), and a
`SpeciesData.ini` at `Reactions\SpeciesData.ini`.

`LoadProject` of the copy loaded the project (one instance, no Energy Balance
error), but Conditions held one error, `REACTION_TANK.RB: Reaction Load failed`,
and the project error count was 3.

## Findings

| Check | Result |
|---|---|
| Copy loads with heat off | Pass |
| Inspector species status vs SysCAD | Inconclusive: SysCAD failed the reaction load although the inspector found no missing species. The Conditions message gives no cause, so a species cause is neither confirmed nor excluded. Heat off is a plausible but unproven cause. |
| Hardwired species effect | Not tested; no baseline that loads |
| SpeciesData.ini override semantics and official location | Not tested; needs a loading reaction baseline |

No project was saved, no tag written, no solve run. The slot was released
with SysCAD on the unmodified Planning copy. Raw files remain in
`C:\SysCAD-TestRuns\issue-28-202612311537`, not in git.
