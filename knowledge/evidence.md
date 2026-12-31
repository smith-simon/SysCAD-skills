# Evidence and Verification

Distinguish documented facts from observations, source checks, mocked tests,
native compilation, live readback, convergence and saved results. Cite the
source and state the build and conditions actually tested.

Earlier tests can inform newer builds, but do not claim a different build was
tested. Tag names and solver behavior observed on 139.37088 have unverified
applicability to 139.37100 until tested on that build. Mark a row verified only
to the extent its stated claim was actually reproduced; note partial results
and fixture differences explicitly. If an untested local claim disagrees with
official help, report both as an unconfirmed mismatch. Record a documentation
error only after a repeatable native test on the same build.

## 139.37100 Re-verification Register

This register covers every fact in issue #1's **Hard-won facts to carry into
the notes** section, including documentation-derived facts, as well as the
additional carried observations retained from earlier work. `Unverified`
means the complete carried claim was not reproduced on 139.37100, not that it
is known to be wrong. Documentation support alone does not count as target-build
verification.

| ID | Hard-won fact | Prior evidence | 139.37100 status | 139.37100 evidence / remaining checks |
|---|---|---|---|---|
| db-readonly-snapshot | Read `ModelData.db3` using a read-only URI and `PRAGMA query_only=ON`; read related tables in one transaction at one `RevNo`. ([database-and-inspection.md](project/database-and-inspection.md)) | Issue #1 carried query guidance; no target-build database audit recorded. | Unverified on 139.37100 | On a project database saved by 139.37100, record the connection mode, query-only setting, transaction and selected revision without writing. |
| db-complete-revision | Use a `$Revisions` row only when both `ModelTblState` and `ConnectTblState` are `Done`. ([database-and-inspection.md](project/database-and-inspection.md)) | Issue #1 carried revision guidance; no target-build database audit recorded. | Unverified on 139.37100 | Record revision rows and confirm the selected row has both states `Done`; report if no complete row exists. |
| db-model-records | `$Models` maps tags to classes; the class-named table holds records, and linked submodels may use `<<TableName>>` or `[[...]]` references. ([database-and-inspection.md](project/database-and-inspection.md)) | Issue #1 carried the mapping; no target-build database audit recorded. | Unverified on 139.37100 | Trace representative model and linked-submodel records in a 139.37100-saved project database. |
| db-connection-endpoints | `$Connects` endpoints can include port suffixes. ([database-and-inspection.md](project/database-and-inspection.md)) | Issue #1 carried this database observation; no target-build sample is recorded. | Unverified on 139.37100 | Compare saved connection endpoints with the corresponding ports in the same project. |
| db-build-dependent-schema | Database table and column names are internal and may change between builds; inspect the schema before querying and do not construct live tag paths from database columns. ([database-and-inspection.md](project/database-and-inspection.md)) | Issue #1 carried this warning; no paired database schema inventory is recorded. | Unverified on 139.37100 | Compare schema inventories from equivalent databases saved by 139.37088 and 139.37100; record any differences and confirm queries discover names before use. |
| species-cfg-does-not-prove-instance | A species selected in the Cfg, or a model enabled there, does not prove an instance exists in the project. | Issue #1 Hard-won facts; no target-build native comparison is recorded. | Unverified on 139.37100 | Compare Cfg species/model selections with actual instances in a project loaded by 139.37100; retain both sources and report any mismatch. |
| project-speciesdata-overrides-species-data | A project `SpeciesData.ini` may override species data. | Issue #1 Hard-won facts; documentation-derived, with no target-build override test recorded. | Unverified on 139.37100 | Compare a project's `SpeciesData.ini` values with the selected species database and record an observed override in a target-build project. |
| species-requires-database-and-cfg | A species must be present in the species database and selected in the Cfg. | Issue #1 Hard-won facts; no target-build native check is recorded. | Unverified on 139.37100 | On a suitable project, separately verify database membership and Cfg selection and record the resulting native availability. |
| pgm-syntax-not-vba | PGM is not VBA: `If ... EndIf` has no `Then`; `For` and `Select` are unavailable; `While/EndWhile`, `Sub/EndSub` and `Function/EndFunct` are used. | Issue #1 Hard-won facts; language guidance was not executed on 139.37100. | Unverified on 139.37100 | Compile and run a controlled PGM example covering the listed syntax on 139.37100; retain the source and native result. |
| pgm-math-and-keywords | `Log` is base 10, `Ln` is natural, equality uses `==`, and keywords are case-insensitive. | Issue #1 Hard-won facts; documentation-derived, with no target-build expression test recorded. | Unverified on 139.37100 | Evaluate controlled expressions and mixed-case keywords in a 139.37100 PGM and retain the readbacks. |
| pgm-include-syntax | PGM includes use `>>file.pgm`, without an inline comment or `$` path token. | Issue #1 Hard-won facts; no target-build include test is recorded. | Unverified on 139.37100 | Load a controlled include using the stated syntax and capture the native result and any messages. |
| pgm-saved-default | Changing a PGM source default does not overwrite an input value already saved in the project. ([language.md](pgm/language.md)) | Historical native experiment on 139.37088; see [COM experiments](historical/com-experiments.md). | Unverified on 139.37100 | The copied source hash changed when the default changed from 75 to 74, but `LoadProject` was called with the same already-open project path and readback remained `0.75`; this did not establish that the changed source was reloaded. A same-path load also retained Dynamic run state. The original PGM source was restored and its hash verified; saved project-data hashes stayed at baseline and no project save was issued. To verify, change the source, switch to another project, then load the modified copy and compare the persisted input. |
| pgm-reload-state | A changed PGM is not loaded while solving; reload every owner of an edited include, and an `OK` file state alone does not prove the changed source loaded. ([execution-and-includes.md](pgm/execution-and-includes.md)) | Issue #1 carried this guidance; no build-attributed trace is recorded. | Unverified on 139.37100 | A generated include's new tag appeared after switching to a distinct modified project copy in each mode ([issue #34 evidence](../docs/issue-34-pgm-live-validation.md)). This does not test editing while solving or reloading every owner. Observe those separately and record the source, owners, messages and values. |
| pgm-controller-lag | Controller execution order can produce a one-solve lag when one controller reads another controller's termination-only output. ([execution-and-includes.md](pgm/execution-and-includes.md)) | Observation recorded on 139.37088; original test project/output is not included. | Unverified on 139.37100 | Repeat in a controlled PGM fixture, capture the relevant controller order and readbacks over successive solves, and limit the claim to the reproduced case. |
| pgm-extension | SysCAD ships a PGM VS Code extension under `Setup\VSCode_PGM_Extension`. | Issue #1 Hard-won facts; no target-build installation check is recorded. | Unverified on 139.37100 | Check the installed 139.37100 distribution for the extension directory and retain the path and contents observed. |
| tag-dropdown-values | Dropdown values exported to tags may be labels while PGM reads numeric indices. ([tag-exchange.md](automation/tag-exchange.md)) | Earlier tag observation on 139.37088; target-build export is retained, but no PGM readback was captured. | Unverified on 139.37100 | Build 139.37100; steps: exported `ShipLogic.Ship1.LoadWhat` and `ShipLogic.Ship1.LoadWhatInd` from the isolated Planning Example; result: the export showed label `Load_B` and numeric value `2`. This verifies only the export subset—PGM was not read, so the complete claim remains unverified. Read the PGM-visible value and compare it with the exported index. |
| taglist-csv-format | TagList CSV uses a `Tag,Value` heading and one full tag per row. | Issue #1 Hard-won facts; target-build export is retained in the local live evidence. | Verified on 139.37100 | Build 139.37100; steps: exported two full paths from the isolated Planning Example using TagList; result: the header was `Tag,Value` and each requested full tag occupied its own row. |
| taglist-settags-restoration | `SetTags` with the original TagList export restores the exported values. | Issue #1 Hard-won facts; no target-build restoration run is recorded. | Unverified on 139.37100 | Export inputs, change them on a working copy, apply the original export with `SetTags`, and compare readbacks without saving the project. |
| taglist-unknown-tag | An unknown TagList tag can yield a blank value and warning while the report contains `OK` and fewer rows than requested. ([tag-exchange.md](automation/tag-exchange.md)) | Earlier tag observation on 139.37088; original export is not included. | Unverified on 139.37100 | A target-build export returned `Load_B` for the known tag and a blank value for `Issue33.NoSuchTag`, but still returned two rows for two requested tags. The warning and `OK` message were not captured; reproduce and retain those messages and the row-count comparison. |
| tagtable-template-export-layouts | TagTable templates and exports have their own layouts. | Issue #1 Hard-won facts; only one vertical export layout was checked on 139.37100. | Unverified on 139.37100 | Compare representative TagTable templates with their exports in each supported layout; the vertical empty-header observation is recorded separately. |
| tagtable-empty-header | A vertical TagTable export can use an empty `""` row-key header rather than `Tag`. ([tag-exchange.md](automation/tag-exchange.md)) | Output layout is recorded in the carried notes; original export/build is not included. | Verified on 139.37100 | Build 139.37100; steps: exported a vertical TagTable from the isolated Planning Example using a matching template; result: the raw header began with an empty field (`,Content.Mt (t),Content.Mt (t)`), and the resolved export returned both product rows and values. |
| tag-references-by-name | PGM, PID, SetTagList, reports and historian configuration refer to tags by name; check these references before renaming or removing a tag. | Issue #1 Hard-won facts; no target-build rename/reference audit is recorded. | Unverified on 139.37100 | Trace a tag through each listed reference type on a working copy and confirm rename/removal effects before changing it. |
| bulk-tag-change-user-operated | The user performs bulk renaming with SysCAD's Bulk Tag Change. | Issue #1 Hard-won facts; no target-build workflow check is recorded. | Unverified on 139.37100 | Confirm the target-build tool and record a user-operated bulk rename on a disposable copy; do not automate it. |
| reaction-extents-and-order | `.rct` extent methods are not all fractions, and reaction order matters. | Issue #1 Hard-won facts; no target-build reaction comparison is recorded. | Unverified on 139.37100 | Compare multiple extent methods and reaction order in a suitable licensed fixture; retain extent and conversion readbacks. |
| reaction-zero-extent | A zero reaction extent gives no conversion without a visible warning. ([reactions.md](chemistry/reactions.md)) | Issue #1 carried this claim; no build or original test output is recorded. | Unverified on 139.37100 | On a working copy with a linked Reaction Block, compare a zero-extent run with a nonzero control and retain conversion readbacks and messages. |
| command-script-one-command-per-line | Command scripts use one command per line. | Issue #1 Hard-won facts; target-build scripts with separate command lines ran, but no line-limit test was performed. | Unverified on 139.37100 | Build 139.37100; steps: ran multi-command scripts with separate `LoadProject`, `ReportTags` and `ReportConditions` lines; result: that form completed and produced the expected readbacks, but does not establish that only one command per line is permitted. Test the asserted line limit separately. |
| command-script-semicolon-comments | A semicolon starts a command-script comment. | Issue #1 Hard-won facts; documentation-derived, with no target-build comment test recorded. | Unverified on 139.37100 | Execute a controlled script containing a semicolon comment and confirm subsequent commands and outputs on 139.37100. |
| command-script-parse-before-run | The whole command-script file is parsed before any command runs. | Issue #1 Hard-won facts; no target-build parse-order test is recorded. | Unverified on 139.37100 | Use a safe disposable script with a deliberately invalid later line and determine whether an earlier harmless command executes; retain output and messages. |
| command-script-warning-dialogs-suppressed | Command scripts suppress warning dialogs. | Issue #1 Hard-won facts; no target-build dialog observation is recorded. | Unverified on 139.37100 | Trigger a controlled warning through a script and capture whether a dialog appears and what messages are emitted. |
| command-script-unitless-values-si | A command-script value without units is interpreted as SI. | Issue #1 Hard-won facts; no target-build unit interpretation test is recorded. | Unverified on 139.37100 | Set a unit-bearing tag with a unitless value on a disposable copy and compare the native readback with the SI interpretation. |
| solver-convergence-tags | The carried convergence and message-count tag paths resolve, including `.Count` on total-message tags. ([convergence.md](simulation/convergence.md)) | Native tutorial exports on 139.37088; original exports are not included. | Verified on 139.37100 | Build 139.37100; steps: exported all six carried paths from the isolated ProBal Water Treatment (Demand) copy; result: all resolved with values `0, 0, 0, 0, 2, 0` in listed order, including the total warning count `.Count` path; no ProBal solve was run. |
| dynamic-clock-tags | `$Solver.Dyn.Time (s)`, `$Solver.Dyn.StepSize (s)` and `$Solver.Dyn.Scenario.Elapsed.Steps` provide the carried Dynamic measurements. ([dynamic.md](simulation/dynamic.md)) | Issue #1 carried these paths; no target-build readback is recorded. | Verified on 139.37100 | Build 139.37100; steps: exported the three paths on the isolated Planning Example before and after `SolveUntilCount(1)`; result: `0 s / 600 s / 0 steps` before and `1200 s / 600 s / 2 steps` after. Switching to another project and back without saving returned them to `0 / 600 / 0`. |
| dynamic-save-reopen | In the tested 139.37088 Dynamic fixture, saving and reopening reset simulation time and run counters while preserving two tank masses and the timestep; the saved time-on-load method was Historian, whose causal role was not isolated. ([dynamic.md](simulation/dynamic.md)) | Scoped native observation on 139.37088; the original project/output is not included. | Unverified on 139.37100 | No `SaveProject` was issued. A same-project `LoadProject` call retained the in-memory `1200 s / 2 steps`; switching to ProBal and back without saving reset time and steps to `0` and retained the `600 s` timestep. The carried save/reopen claim still needs an authorized save and before/after tank-mass and time-on-load readbacks. |
| dynamic-stop-overshoot | In the 139.37088 fixture, `SolveUntilCount(5)` produced six steps at 1 s and 0.5 s timesteps; a 2 s `SolveUntilTime` request at 0.5 s advanced 3 s. ([dynamic.md](simulation/dynamic.md)) | Scoped native observations on 139.37088; the original project/output is not included. | Unverified on 139.37100 | Target-build observation only: on the different Planning Example fixture, `SolveUntilCount(1)` at a 600 s timestep ended at 2 steps / 1200 s from a `0 / 0` baseline. This does not reproduce the carried count-5, 1 s/0.5 s or 2 s request cases; repeat those exact requests on their original or equivalent fixture and do not generalize. |
| archive-reporter-dynamic-only | Archive Reporter (`.sac`) is documented for Dynamic projects only. | Issue #1 Hard-won facts; documentation-derived, with no target-build archive test recorded. | Unverified on 139.37100 | Check the installed 139.37100 Help and a suitable ProBal/Dynamic project pair; record documentation and native availability separately. |
| archive-reporter-sum-per-second | Archive Reporter `Sum` and `SumTotal` flow values use a per-second basis. | Issue #1 Hard-won facts; documentation-derived, with no target-build archive output recorded. | Unverified on 139.37100 | Export a known flow over a controlled interval and compare `Sum`/`SumTotal` with an independent unit-basis calculation on a suitable target-build project. |

### Participation needed for remaining live verification

Build 139.37100 live checks used only isolated copies of packaged examples.
Verified target-build results are recorded above. The ProBal PGM source was
restored from its backup; its source hash matched the original, and no project
save was issued. The bounded Dynamic test advanced the in-memory Planning
Example by two 600-second steps; switching to ProBal and back without saving
reopened it at its saved baseline (`0 s`, `0 steps`, `600 s` timestep).
No live SysCAD actions were performed for this register expansion; #35 owns
the live slot. The PGM language, include, species/Cfg, TagList restoration,
reaction extent/order, remaining command-script, and Archive Reporter facts
are explicitly unverified above because no target-build evidence was collected
for them.

Remaining checks need suitable fixtures or additional authorization:

- Database claims need a `ModelData.db3` saved by 139.37100; the schema
  comparison also needs an equivalent 139.37088 database. No project was saved
  for this task.
- PGM saved-default persistence needs a confirmed source reload: the target
  test called `LoadProject` with the same already-open path, so it does not
  establish that the edited PGM source was loaded. Switch to another project
  before loading the modified copy; no project save is needed for this check.
  PGM reload-during-solve and controller-order lag also need controlled
  fixtures and captured native traces.
- The unknown-tag warning and `OK` message were not captured; the target-build
  export returned two rows for two requested tags.
- Reaction zero-extent verification is blocked by the maintainer licence's
  missing Energy Balance feature. The inspected reaction-equipped packaged
  examples require Energy Balance; no suitable no-energy reaction fixture was
  found.
- Save/reopen testing requires separate authorization to save a working copy.
- The original bounded-solve overshoot cases (count 5 at 1 s and 0.5 s, plus
  the 2 s time request at 0.5 s) remain unverified on 139.37100; the new
  count-1 result is scoped to the Planning Example and its 600 s timestep.

Package tests do not establish native compatibility, licences, automatic skill
selection or engineering acceptance. The historical [COM](historical/com-experiments.md)
and [graphics](historical/graphics-experiments.md) experiments are scoped
observations, not permission to repeat their methods.
