# SysCAD Clarify: Local Notes

These local notes are bundled with this skill. They reuse the reusable knowledge
files from previous work and remain usable after that source folder is deleted.
Hard-won facts remain **unverified** until re-verified on SysCAD build 139.37100.

## Topic Index

| Question area | Local topic file |
| --- | --- |
| PGM language, tags in PGM and includes | [01 PGM Language](knowledge/01_PGM_Language.md) |
| Species selection, reactions and extents | [03 Species and Reactions](knowledge/03_Species_Reactions.md) |
| Project structure, tags, CFG and solver concepts | [04 Project Structure](knowledge/04_Project_Structure.md) |
| Reports, historian, trends and native automation | [05 Reports and Historian Automation](knowledge/05_Reports_Historian_Automation.md) |
| Command scripts, CLI, CSV and safe automation | [07 Safe Automation](knowledge/07_COM_Automation.md) |
| Steady-state convergence and solver strategy | [10 Convergence and Solver Strategy](knowledge/10_Convergence_Solver_Strategy.md) |
| Dynamic simulation, time and inventories | [11 Dynamic Simulation](knowledge/11_Dynamic_Simulation.md) |
| Excel reports and `.sac` archive reporting | [12 Excel and Archive Reports](knowledge/12_Excel_Archive_Reports.md) |

## Quick Answers

- `ReportConditions("filename.csv")` exports the current Conditions tab as CSV
  and requires build 139.37057 or later. Official:
  [Command Scripts](https://help.syscad.net/Command_Scripts).
- `LoadProject` closes the open project without saving it. Official:
  [Command Scripts - Project Related Commands](https://help.syscad.net/Command_Scripts#Project_Related_Commands).

## Carried Hard-Won Facts

These facts remain unverified until re-tested on build 139.37100:

- `$Connects` endpoints include port suffixes.
- A project `SpeciesData.ini` may override species data.
- Controller execution order can cause a one-solve lag.
- Bulk renaming is performed in SysCAD through Bulk Tag Change.
- Archive Reporter is Dynamic-only and `Sum`/`SumTotal` flow values use a per-second basis.

## Routing

Read only the topic file needed for the question. Use the project build and mode
only when they affect the answer. Project-specific facts stay in the project;
reuse these files for portable SysCAD guidance.
