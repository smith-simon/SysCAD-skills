# SysCAD test projects

These are the packaged SysCAD examples used for live test work. They are copied outside
the repository, opened only as working copies, and restored from the installation.

The Issue #35 live-control spike results are recorded in
[issue-35-live-spike.md](issue-35-live-spike.md). An initial read-only test used
a dedicated Planning Example copy with `HeatCalculations=Off`. A later
authorized bounded solve used another isolated Planning Example copy; neither
test saved the project.
The PGM include load checks for issue #34 are recorded in
[issue-34-pgm-live-validation.md](issue-34-pgm-live-validation.md).

## Selected projects

| Project | Relative installed path | Mode | Coverage |
|---|---|---|---|
| Cooling Tower Example | `Examples\03 UnitModels\Cooling Tower Example.spf` | ProBal | Offline unit and saved-connectivity inspection; live load blocked by unavailable licences |
| Water Treatment (Demand) Example | `Examples\02 Features\Water Treatment (Demand) Example.spf` | ProBal | Live connectivity target; PGM include load checked on a fresh copy without Energy Balance |
| Dynamic Plant Example | `ExamplesDynamic\Dynamic Plant Example.spf` | Dynamic | `ExamplesDynamic\CfgFiles\Dynamic Example.cfg`, bounded Dynamic runs and PGM work |
| Foundry Example | `ExamplesDynamic\Foundry Example.spf` | Dynamic | `ExamplesDynamic\CfgFiles\Dynamic Foundry Example.cfg`, `.sac` archive configuration |
| Planning Example | `ExamplesDynamic\Planning Example.spf` | Dynamic | Live-control and PGM include load checks without Energy Balance; project `HeatCalculations=Off` |

The `SysCAD.93.db3` species database is copied in the same Cfg directory as required.

## Prepare working copies

From the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\Prepare-SysCADTestProjects.ps1 -Reset
```

The default destination is `C:\SysCAD-TestProjects`. Pass `-SysCadRoot` when the
SysCAD installation is elsewhere, and pass `-DestinationRoot` when working copies
must be stored elsewhere.

The script does not commit vendor content. It copies:

- the five project folders above;
- their sibling Cfg folders, including `SysCAD.93.db3`;
- project databases and vendor reports that belong to the packaged examples.

Issue #34 used separate fresh copies of Water Treatment and Planning and their
Cfg folders for its live checks.

Working copies may be edited or opened in SysCAD. Close SysCAD and stop other
writers before preparing or replacing them. The script validates the source and
staged configurations and checks each copied source file's hash before replacing
a marked destination. Without `-Reset`, additional destination files are copied
into the new destination; `-Reset` prepares fresh copies.

Each replacement retains the entire previous destination in a uniquely named
sibling backup and reports its path. Staging is not a lock or an atomic snapshot:
concurrent edits may be absent from the new destination, and open handles may
continue writing to the backup after its rename. Once all writers are stopped,
check and reconcile the reported backup before any manual cleanup. Backups
accumulate until then. If replacement and restoration both fail, the error
reports the retained backup path. If interrupted between renames, the destination
may be absent; inspect sibling `.syscad-test-projects-backup-<id>` directories
before recovery. Failed staging cleanup is also reported.

## Restore after testing

Close SysCAD and rerun:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\Prepare-SysCADTestProjects.ps1 -Reset
```

Do not modify the installed `C:\SysCAD139\Examples` or
`C:\SysCAD139\ExamplesDynamic` originals.

## Coverage and remaining gaps

- | Issue #1 task | Selected coverage | Live status |
  |---|---|---|
  | Inspect ProBal units and flows | Water Treatment (Demand) Example | `RO_UNIT` saved connections match native Links and flowsheet; Cooling Tower checked offline |
  | Read project solver mode and Cfg | Cooling Tower, Dynamic Plant and Foundry projects | Copied Cooling Tower: ProBal, last-saved 139.37009, `$Prj\..\CfgFiles\General Example.cfg`; copied Dynamic Plant: Dynamic, last-saved 139.30115. Configured paths exist; not live-verified |
  | Read reactions, equations and extents | Cooling Tower and Dynamic Plant reaction files | File presence only; live verification remains |
  | PGM and Model Procedure editing | Water Treatment and Planning PGM; Foundry Model Procedure | Generated PGM include compiled in both modes; standalone PGM, execution and Model Procedure compilation remain unverified |
  | Bounded Dynamic runs | Dynamic Plant Example | Planned; not live-verified |
  | Dynamic archive configuration | Foundry Example | `.sac` and Cfg copied; live reload remains |
  | Tag lists, trends and Excel reports | Dynamic Plant, Foundry and Planning examples | Planning trend open and scoped save/close behavior checked; edited `.lst` reload and Excel reports remain unverified |

- The setup helper validates each source and staged `Project.spj` Cfg path and
  requires `SysCAD.93.db3` beside that Cfg. It does not open or compile projects.
- Live acceptance requires the maintainer's full licence and SysCAD build
  `139.37100`, with license options matching the selected project's settings.
  Planning Example loaded with `HeatCalculations=Off` on a seat without Energy
  Balance; no solve was tested. This repository does not infer license
  availability or generalize that result to projects with heat calculations
  enabled.
- For #27, the documented connection query was checked read-only against the
  copied Cooling Tower Example: saved revision 15 contains all six expected
  `CT_001` feed and outlet endpoint pairs, and the database hash was unchanged.
  Its `Project.spj` records build `139.37009`. This is saved-record evidence,
  not verification of the full flow paths or agreement with live SysCAD.
- On 2026-12-31, #27 repeated that query on a fresh copy at
  `C:\SysCAD-TestRuns\issue-27-preflight-fa093a8e8c1e49c780025c206b37aa9d`;
  the same six endpoint pairs were present among 30 connection records and
  the database hash was unchanged. The copied `Project.spj` and active
  `General Example.cfg` both set `HeatCalculations=On`. Energy Balance was
  unavailable on the test seat, so the live-test protocol blocked loading
  this project. The project was not loaded, solved or saved, and its settings
  were not changed. Native agreement remains unverified; this preflight does
  not establish what would happen if the project were loaded.
- In a later exclusive slot on 2026-12-31, the user approved changing
  `HeatCalculations=Off` in another private Cooling Tower `Project.spj`.
  Before dispatch, the only change to that file was verified against its
  backup; the private Cfg was not edited. The saved query found six `CT_001`
  endpoint pairs at revision 15. Before the switch, SysCAD 139.37100 reported Planning
  Example, `Ready`, 0 errors and 16 warnings. A single maintainer
  `LoadProject` and readback script returned sender exit 0 but neither the
  identity report nor its final Conditions marker appeared within 90 seconds.
  The script was not retried; no solve or save was issued. At timeout the
  loaded project and script completion were unknown. The slot was released
  with the coordinator warned that SysCAD state needed assessment. Evidence is in
  `C:\SysCAD-TestRuns\issue-27-native-84fc1157573346ca94780d0af49c0eda`.
- After the timeout, the user inspected SysCAD and reported that it was idle,
  safe for a new script, and had no project loaded.
- A later user-supplied screenshot of the General Message Log shows the
  private Cooling Tower project's `LoadProject` command terminated because
  the project could not open. SysCAD reported required add-on `HEATBAL` as
  unlicensed, unit types `CoolingTower`, `SimpleHX` and `SimpleHeater` as not
  licensed, and three units not allowed by the ProBal solver and model add-on
  licences. The screenshot is a session attachment, not part of this repository.
  The native connectivity comparison remains unverified; turning off heat
  calculations in this copy did not remove the reported licensing blocker.
- For the revised #27 live target, offline inspection of a fresh Water
  Treatment (Demand) copy selected `RO_UNIT` (`ReverseOsmosis`), at saved
  revision 16. Its connection records pair `RO_UNIT.Feed` with `P_001.O`,
  `RO_UNIT.Prod` with `P_003.I`, and `RO_UNIT.Brine` with `P_004.I`. The
  copied `Project.spj` records ProBal, build `139.37009` and
  `HeatCalculations=Off`.
- On 2026-12-31, a separately authorized live comparison used a fresh Water
  Treatment copy on SysCAD build `139.37100`. The readback identified the
  exact copied project, `Ready`, 0 errors, 2 SpeciesDB warnings and 0 Conditions
  warnings; the final Conditions report contained no rows. The native
  `RO_UNIT` Links tab showed `P_001` as Feed, `P_003` as Product and `P_004`
  as Brine. The flowsheet showed `PROCESS_WATER` through `P_001` to `RO_UNIT`,
  `P_003` to `WATER_DISTRIB` and its `P_005`, `P_006` and `P_007` branches
  to `POTABLE_WATER`, `TREATED_WATER` and `RECIRC_H2O`, and `P_004` to
  `BRINE`. These paths match the saved revision 16 endpoint records. The
  separate `RECIRC_H2O_IN` connection was not established as the same recycle.
  No solve or project save was issued. The database hash was unchanged.
  Scripts, readbacks and saved connection records are retained outside git in
  `C:\SysCAD-TestRuns\issue-27-water-live-2d960a937fa94c4b8dc2e41dd0a963df`;
  the native Links and flowsheet were observed in the Copilot session.
  At slot release the open project was
  `C:\SysCAD-TestRuns\issue-27-water-live-2d960a937fa94c4b8dc2e41dd0a963df\Examples\02 Features\Water Treatment (Demand) Example.spf\Project.spj`.
  The last readback was `Ready`; both scripts reached their final markers and
  no further script was dispatched. The copy and evidence were retained, with
  no cleanup performed. Do not remove the copy while it is open; any later
  project handling requires the appropriate authorization and live slot.
- The exact live result for a test must be confirmed in the relevant SysCAD
  session. Remaining coverage gaps must be recorded against the acceptance tasks
  rather than assumed from file presence.

## Tag list, trend and script samples

Non-live format inspection for issue #40 used read-only copies of these
packaged examples; the copies and vendor content are not in the repository:

- `Examples\02 Features\Water Treatment (Demand) Example.spf\DocsTagList\TagList_1.lst`
- `ExamplesDynamic\Dynamic Plant Example.spf\DocsTrend\Trend_1.trn` and
  `ExamplesDynamic\Foundry Example.spf\DocsTrend\FurnaceOutput.trn`
- `Examples\25 Gold\Demo Gold Project.spf\Reports\ModelCriteriaInput.csv`,
  `CommandScript\csvTemplate\ReportListCriteria.csv`, and
  `CommandScript\TestTagTransfer.ssc`
- `Examples\02 Features\Command Script Example.spf\Reports\SetTagList.csv`
  and `GetTagList.csv` (controller case-column CSVs, not the command-script
  TagList format).

The initial format inspection was read-only. In a later exclusive live slot on
build 139.37100, the Planning Example was open in the isolated
`issue-34-20261231-151213-7e5b3262\dynamic-baseline` copy. A separate
`C:\SysCAD-TestRuns\issue-40-native-11e7cc20d1b6` test folder held the files:

- A copy of `DocsTrend\02 Material Transfer.trn` opened with a known tag added
  in an unused row. The tag and its value were visible. Closing the trend
  window left the edited file hash unchanged. After restoring the backup, the
  same file reopened with the row blank. The restored hash matched the source.
- A copied `.lst` received one synthetic entry without changing other bytes and
  was restored from its backup; native `.lst` interpretation was not tested.
- A tag report `.ssc` and CSV template were created; the script was not
  executed and no output report was created.

That initial trend test did not save or close the project, solve, or execute
the generated report script.

### Save and close probes

In a later exclusive slot on build 139.37100, two fresh Planning Example
copies had `HeatCalculations=Off`:

- Save: `C:\SysCAD-TestRuns\issue-40-save-probe\ExamplesDynamic\Planning Example.spf`
- Close: `C:\SysCAD-TestRuns\issue-40-close-probe\ExamplesDynamic\Planning Example.spf`

Four files were backed up, externally edited after opening the trend and a
synthetic tag-list document, and compared by hash against both the backups
and edited snapshots:

| Action | Open trend `.trn` | Open tag list `.lst` | Unregistered tag CSV and unexecuted `.ssc` |
|---|---|---|---|
| One authorized project save | Added row was overwritten; other bytes also changed | Added section was overwritten; file matched its backup | Both retained their edits byte-for-byte |
| Switch projects without saving, on the other copy | Retained its edit byte-for-byte | Retained its edit byte-for-byte | Both retained their edits byte-for-byte |

The exact save-probe project path and `Ready` solver state were read back
immediately before the single save. A completion marker followed the save.
The close probe likewise verified its source project before switching away;
no save command was issued for that copy. The external `.lst` addition was
made *after* opening the baseline document, so native reload of the edited
list was not tested. The CSV and script were neither loaded nor executed; their
results do not establish behavior when registered or in use. The generated
report script was not executed.

Both probes used disposable copies under `C:\SysCAD-TestRuns`, with backups,
edited snapshots and post-action snapshots retained. The four test files in
each copy were restored from verified backups after unloading. These are
specific observations, not a guarantee about all save or close paths, other
formats, or other builds.
