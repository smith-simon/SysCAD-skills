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

This register covers carried claims based on project-file inspection or prior
native observations. Claims taken directly from SysCAD Help are intentionally
excluded; their documentation source and build limits remain in their topic
notes. `Unverified` means the complete carried claim was not reproduced on
139.37100, not that it is known to be wrong.

| ID | Hard-won fact | Prior evidence | 139.37100 status | 139.37100 evidence / remaining checks |
|---|---|---|---|---|
| db-readonly-snapshot | Read `ModelData.db3` using a read-only URI and `PRAGMA query_only=ON`; read related tables in one transaction at one `RevNo`. ([database-and-inspection.md](project/database-and-inspection.md)) | Issue #1 carried query guidance; no target-build database audit recorded. | Unverified on 139.37100 | On a project database saved by 139.37100, record the connection mode, query-only setting, transaction and selected revision without writing. |
| db-complete-revision | Use a `$Revisions` row only when both `ModelTblState` and `ConnectTblState` are `Done`. ([database-and-inspection.md](project/database-and-inspection.md)) | Issue #1 carried revision guidance; no target-build database audit recorded. | Unverified on 139.37100 | Record revision rows and confirm the selected row has both states `Done`; report if no complete row exists. |
| db-model-records | `$Models` maps tags to classes; the class-named table holds records, and linked submodels may use `<<TableName>>` or `[[...]]` references. ([database-and-inspection.md](project/database-and-inspection.md)) | Issue #1 carried the mapping; no target-build database audit recorded. | Unverified on 139.37100 | Trace representative model and linked-submodel records in a 139.37100-saved project database. |
| db-connection-endpoints | `$Connects` endpoints can include port suffixes. ([database-and-inspection.md](project/database-and-inspection.md)) | Issue #1 carried this database observation; no target-build sample is recorded. | Unverified on 139.37100 | Compare saved connection endpoints with the corresponding ports in the same project. |
| db-build-dependent-schema | Database table and column names are internal and may change between builds; inspect the schema before querying and do not construct live tag paths from database columns. ([database-and-inspection.md](project/database-and-inspection.md)) | Issue #1 carried this warning; no paired database schema inventory is recorded. | Unverified on 139.37100 | Compare schema inventories from equivalent databases saved by 139.37088 and 139.37100; record any differences and confirm queries discover names before use. |
| pgm-saved-default | Changing a PGM source default does not overwrite an input value already saved in the project. ([language.md](pgm/language.md)) | Historical native experiment on 139.37088; see [COM experiments](historical/com-experiments.md). | Unverified on 139.37100 | The copied source hash changed when the default changed from 75 to 74, but `LoadProject` was called with the same already-open project path and readback remained `0.75`; this did not establish that the changed source was reloaded. A same-path load also retained Dynamic run state. The original PGM source was restored and its hash verified; saved project-data hashes stayed at baseline and no project save was issued. To verify, change the source, switch to another project, then load the modified copy and compare the persisted input. |
| pgm-reload-state | A changed PGM is not loaded while solving; reload every owner of an edited include, and an `OK` file state alone does not prove the changed source loaded. ([execution-and-includes.md](pgm/execution-and-includes.md)) | Issue #1 carried this guidance; no build-attributed trace is recorded. | Unverified on 139.37100 | A generated include's new tag appeared after switching to a distinct modified project copy in each mode ([issue #34 evidence](../docs/issue-34-pgm-live-validation.md)). This does not test editing while solving or reloading every owner. Observe those separately and record the source, owners, messages and values. |
| pgm-controller-lag | Controller execution order can produce a one-solve lag when one controller reads another controller's termination-only output. ([execution-and-includes.md](pgm/execution-and-includes.md)) | Observation recorded on 139.37088; original test project/output is not included. | Unverified on 139.37100 | Repeat in a controlled PGM fixture, capture the relevant controller order and readbacks over successive solves, and limit the claim to the reproduced case. |
| tag-dropdown-values | Dropdown values exported to tags may be labels while PGM reads numeric indices. ([tag-exchange.md](automation/tag-exchange.md)) | Earlier tag observation on 139.37088; original export is not included. | Verified on 139.37100 | Build 139.37100; steps: exported the known `ShipLogic.Ship1.LoadWhat` and `ShipLogic.Ship1.LoadWhatInd` tags from the isolated Planning Example; result: the label was `Load_B` and the numeric index was `2`. |
| taglist-unknown-tag | An unknown TagList tag can yield a blank value and warning while the report contains `OK` and fewer rows than requested. ([tag-exchange.md](automation/tag-exchange.md)) | Earlier tag observation on 139.37088; original export is not included. | Unverified on 139.37100 | A target-build export returned `Load_B` for the known tag and a blank value for `Issue33.NoSuchTag`, but still returned two rows for two requested tags. The warning and `OK` message were not captured; reproduce and retain those messages and the row-count comparison. |
| tagtable-empty-header | A vertical TagTable export can use an empty `""` row-key header rather than `Tag`. ([tag-exchange.md](automation/tag-exchange.md)) | Output layout is recorded in the carried notes; original export/build is not included. | Verified on 139.37100 | Build 139.37100; steps: exported a vertical TagTable from the isolated Planning Example using a matching template; result: the raw header began with an empty field (`,Content.Mt (t),Content.Mt (t)`), and the resolved export returned both product rows and values. |
| reaction-zero-extent | A zero reaction extent gives no conversion without a visible warning. ([reactions.md](chemistry/reactions.md)) | Issue #1 carried this claim; no build or original test output is recorded. | Unverified on 139.37100 | On a working copy with a linked Reaction Block, compare a zero-extent run with a nonzero control and retain conversion readbacks and messages. |
| solver-convergence-tags | The carried convergence and message-count tag paths resolve, including `.Count` on total-message tags. ([convergence.md](simulation/convergence.md)) | Native tutorial exports on 139.37088; original exports are not included. | Verified on 139.37100 | Build 139.37100; steps: exported all six carried paths from the isolated ProBal Water Treatment (Demand) copy; result: all resolved with values `0, 0, 0, 0, 2, 0` in listed order, including the total warning count `.Count` path; no ProBal solve was run. |
| dynamic-clock-tags | `$Solver.Dyn.Time (s)`, `$Solver.Dyn.StepSize (s)` and `$Solver.Dyn.Scenario.Elapsed.Steps` provide the carried Dynamic measurements. ([dynamic.md](simulation/dynamic.md)) | Issue #1 carried these paths; no target-build readback is recorded. | Verified on 139.37100 | Build 139.37100; steps: exported the three paths on the isolated Planning Example before and after `SolveUntilCount(1)`; result: `0 s / 600 s / 0 steps` before and `1200 s / 600 s / 2 steps` after. Switching to another project and back without saving returned them to `0 / 600 / 0`. |
| dynamic-save-reopen | In the tested 139.37088 Dynamic fixture, saving and reopening reset simulation time and run counters while preserving two tank masses and the timestep; the saved time-on-load method was Historian, whose causal role was not isolated. ([dynamic.md](simulation/dynamic.md)) | Scoped native observation on 139.37088; the original project/output is not included. | Unverified on 139.37100 | No `SaveProject` was issued. A same-project `LoadProject` call retained the in-memory `1200 s / 2 steps`; switching to ProBal and back without saving reset time and steps to `0` and retained the `600 s` timestep. The carried save/reopen claim still needs an authorized save and before/after tank-mass and time-on-load readbacks. |
| dynamic-stop-overshoot | In the 139.37088 fixture, `SolveUntilCount(5)` produced six steps at 1 s and 0.5 s timesteps; a 2 s `SolveUntilTime` request at 0.5 s advanced 3 s. ([dynamic.md](simulation/dynamic.md)) | Scoped native observations on 139.37088; the original project/output is not included. | Unverified on 139.37100 | Target-build observation only: on the different Planning Example fixture, `SolveUntilCount(1)` at a 600 s timestep ended at 2 steps / 1200 s from a `0 / 0` baseline. This does not reproduce the carried count-5, 1 s/0.5 s or 2 s request cases; repeat those exact requests on their original or equivalent fixture and do not generalize. |

### Participation needed for remaining live verification

Build 139.37100 live checks used only isolated copies of packaged examples.
Verified target-build results are recorded above. The ProBal PGM source was
restored from its backup; its source hash matched the original, and no project
save was issued. The bounded Dynamic test advanced the in-memory Planning
Example by two 600-second steps; switching to ProBal and back without saving
reopened it at its saved baseline (`0 s`, `0 steps`, `600 s` timestep).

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
