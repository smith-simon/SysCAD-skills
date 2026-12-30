# SysCAD Clarify: Local Notes

The notes below are concise. Hard-won facts are **unverified** until re-verified on SysCAD build 139.37100; tag names and solver behaviour may need the exact project build and state.

## PGM

- PGM is not VBA: `If ... EndIf` has no `Then`; use `While/EndWhile`, `Sub/EndSub`, and `Function/EndFunct`, not VBA-style `For` or `Select`.
- Equality is `==`; `Log` is base 10 and `Ln` is natural. Keywords are case-insensitive.
- Includes use `>>file.pgm`, with no inline comment and no `$` path tokens.
- Source defaults do not overwrite values already saved in a project.
- A PGM does not reload while solving. Force reload with `<owner>.Reload` for every owner of an edited include; an OK file state does not prove reload.
- Official reference: [PGMs](https://help.syscad.net/PGMs) and [Example PGM Files](https://help.syscad.net/Example_PGM_Files).

## Tags

- TagList CSV is a `Tag,Value` heading with one full tag per row. Restore with `SetTags` using the original export.
- PGM, PID, SetTagList, reports and historian configuration refer to tags by name. Check consumers before renaming or removing a tag.
- Dropdown tags export labels, while PGM code reads numeric indices.
- Official reference: [SysCAD Files](https://help.syscad.net/SysCAD_Files).

## Project files

- `Project.spj` identifies the project solver mode through `PrjSolverMode`.
- Open `ModelData.db3` with `mode=ro` and set `PRAGMA query_only=ON`; read a complete revision in one transaction.
- Use a revision in `$Revisions` when `ModelTblState` and `ConnectTblState` are both `Done`.
- `$Models` maps tags to classes; the class-named table holds the record. Linked submodels may use `<<TableName>>` or `[[...]]`.
- Internal table and column names can change between builds.
- Official reference: [SysCAD Files](https://help.syscad.net/SysCAD_Files).

## Command scripts and command line

- `ReportConditions("filename.csv")` exports the current Conditions tab as CSV and requires build 139.37057 or later. Official reference: [Command Scripts](https://help.syscad.net/Command_Scripts) and [Build 139 Revision History](https://help.syscad.net/Build_139_Revision_History).
- `LoadProject` closes the open project before loading another; it does not save the open project. Official reference: [Project Related Commands](https://help.syscad.net/Command_Scripts#Project_Related_Commands).
- Dispatch live scripts with `SysCAD93.exe --sendrequired --script "<absolute .ssc>"`; `--send` or older syntax may start a new instance.
- One command per line; `;` starts a comment. The whole file is parsed before commands run, warning dialogs are suppressed, and unitless values are taken as SI.
- Official reference: [Command Scripts](https://help.syscad.net/Command_Scripts).

## Tag import/export

- TagTable templates and exports have layouts other than the two-column TagList CSV, including vertical forms with an empty `""` header.
- Unknown tags in an export may yield blank values while the export reports OK; check the tag count and every value.
- Official reference: [Tag List and Import/Export](https://help.syscad.net/Tag_Lists).

## Reactions and species

- `.rct` reaction extent methods are not all fractions, and reaction order matters.
- A species must exist in the database and be selected in the Cfg.
- A zero extent silently gives no conversion.
- Official reference: [Reaction Block (RB)](https://help.syscad.net/Reaction_Block_%28RB%29).

## Solver and convergence

- Useful tags include `$Solver.Convergence.Converged`, `$Solver.Convergence.Iterations`, `$Solver.Convergence.ConvergedIters`, `PlantModel.Status.Total.Error.Count`, `PlantModel.Status.Total.Warning.Count`, and `PlantModel.Status.Cnds.Warning.Count`.
- Dynamic tags include `$Solver.Dyn.Time (s)`, `$Solver.Dyn.StepSize (s)`, and `$Solver.Dyn.Scenario.Elapsed.Steps`.
- Saving and reopening a Dynamic project resets simulation time and counters.
- Official reference: [Solver Setting - FS Solver](https://help.syscad.net/Solver_Setting_-_FS_Solver).
