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
| Cooling Tower Example | `Examples\03 UnitModels\Cooling Tower Example.spf` | ProBal | `03 UnitModels\CfgFiles\General Example.cfg`, unit inspection, PGM and live solve work |
| Water Treatment (Demand) Example | `Examples\02 Features\Water Treatment (Demand) Example.spf` | ProBal | PGM include load checked on a fresh copy without Energy Balance |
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

- the three project folders;
- their sibling Cfg folders, including `SysCAD.93.db3`;
- project databases and vendor reports that belong to the packaged examples.

The helper does not copy Water Treatment or Planning; issue #34 used separate
fresh copies of each project and its sibling Cfg folder.

Working copies may be edited or opened in SysCAD. `-Reset` removes the resolved
destination root and recopies all selected projects and dependencies from
`C:\SysCAD139`; only use it for the dedicated test-project destination.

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
  | Inspect ProBal units and flows | Cooling Tower Example | Planned; not live-verified |
  | Read project solver mode and Cfg | Cooling Tower, Dynamic Plant and Foundry projects | Copied Cooling Tower: ProBal, last-saved 139.37009, `$Prj\..\CfgFiles\General Example.cfg`; copied Dynamic Plant: Dynamic, last-saved 139.30115. Configured paths exist; not live-verified |
  | Read reactions, equations and extents | Cooling Tower and Dynamic Plant reaction files | File presence only; live verification remains |
  | PGM and Model Procedure editing | Water Treatment and Planning PGM; Foundry Model Procedure | Generated PGM include compiled in both modes; standalone PGM, execution and Model Procedure compilation remain unverified |
  | Bounded Dynamic runs | Dynamic Plant Example | Planned; not live-verified |
  | Dynamic archive configuration | Foundry Example | `.sac` and Cfg copied; live reload remains |
  | Tag lists, trends and Excel reports | Dynamic Plant and Foundry examples | File presence only; live behavior remains |

- The setup helper validates each copied `Project.spj` Cfg path and requires
  `SysCAD.93.db3` beside that Cfg. It does not open or compile projects.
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

These are source observations only; no SysCAD instance was accessed. Opening
an edited trend, and whether `.lst`, tag CSV, `.trn` or `.ssc` edits are
overwritten on save or close, remain unverified. In an exclusive live test slot, the
maintainer should use separate working copies, record the actual build and
compare each file before editing, after the external edit, after project save,
and in a separate run after close. Check a trend with the requested tag added
and then removed opens correctly. Create the report `.ssc` without executing
it. Do not treat these checks as permission to control a SysCAD session.
