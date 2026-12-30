# SysCAD test projects

These are the packaged SysCAD examples used for live test work. They are copied outside
the repository, opened only as working copies, and restored from the installation.

## Selected projects

| Project | Relative installed path | Mode | Coverage |
|---|---|---|---|
| Cooling Tower Example | `Examples\03 UnitModels\Cooling Tower Example.spf` | ProBal | `03 UnitModels\CfgFiles\General Example.cfg`, unit inspection, PGM and live solve work |
| Dynamic Plant Example | `ExamplesDynamic\Dynamic Plant Example.spf` | Dynamic | `ExamplesDynamic\CfgFiles\Dynamic Example.cfg`, bounded Dynamic runs and PGM work |
| Foundry Example | `ExamplesDynamic\Foundry Example.spf` | Dynamic | `ExamplesDynamic\CfgFiles\Dynamic Foundry Example.cfg`, `.sac` archive configuration |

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

- Selected projects cover ProBal and Dynamic solver modes, PGM and Model Procedure
  files, reactions, trends, tag lists, Excel report definitions and a Dynamic
  archive configuration.
- Live acceptance requires the maintainer's full licence and SysCAD build
  `139.37100`; this repository does not infer licence availability or verify live
  behaviour.
- The exact live result for a test must be confirmed in the relevant SysCAD
  session. Remaining coverage gaps must be recorded against the acceptance tasks
  rather than assumed from file presence.
