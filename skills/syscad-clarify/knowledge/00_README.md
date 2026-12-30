# SysCAD AI Knowledge And Tools

Portable guidance for ProBal and Dynamic modelling, PGM, inspection and native
automation. Load this index only for a SysCAD task, then the relevant topic or
skill. Keep plant assumptions and measured findings in the target project's
design/change records, not in this reusable package.

## Authority And Evidence

For explicitly authorised disposable-fixture feature testing, apply the
[isolated-learning exception](ASSISTANT_POLICY.md) before the ordinary
human-handoff defaults below. It permits verified native construction
experiments, not direct managed-persistence edits or host-policy bypasses.

**A human performs flowsheet construction:** adding, deleting, replacing or
reconnecting units/links and changing ports, graphics or structural submodels.
AI specifies the change, requests the human's action and verifies it. No GUI,
COM, script or persistence-edit workaround is permitted.

Follow [task permissions](ASSISTANT_POLICY.md): inspection, read-only reports
and requested source edits are available by default; live inputs/solves need
scoped task approval. Launch/load/close/exit and model saves may be explicitly
included in that same approval, without repeated prompts for covered steps.
Lifecycle needs verified supported interfaces; bundled helpers remain
attach-only. Construction remains human-only. Use [file safety](13_File_Editing_Safety.md)
when file ownership matters, not as a mandatory full workflow.

For project-specific facts read `Project.spj` for saved build, mode and CFG
path. Generic questions need no model inventory. The CFG may be external.
Prefer current project files and live native
evidence over generic examples, previous AI reviews or this guide. A solve does
not update the database: a completed native save does. Preserve a baseline
before tests because later saves may prune history.

## Choose A Skill

These companion skills are discovered from `.github/skills` in the workspace:

| Task | Skill |
| --- | --- |
| Generic questions and reference lookup | [Knowledge routing](../../skills/syscad-knowledge-check/SKILL.md) |
| PGM syntax, source edits, compiler errors and interfaces | [PGM development](../../skills/syscad-pgm-development/SKILL.md) |
| Reaction files, species and thermophysical basis | [Reactions/species](../../skills/syscad-reactions-species/SKILL.md) |
| Excel/CSV exports and archive analysis | [Reports](../../skills/syscad-reports/SKILL.md) |
| Inventory saved units, connections, CFG/species/PSD, controllers | [Project inspector](../../skills/syscad-project-inspector/SKILL.md) |
| Live tags, solve messages, reload, case tests, recovery, accepted saves | [Native automation](../../skills/syscad-native-automation/SKILL.md) |
| Observe Access Windows, message tabs and convergence | [Screenshot](../../skills/syscad-screenshot/SKILL.md) |
| Standalone DXF edits, mixed multi-sheet candidate inventories, native import and batch plans | [Graphics editing](../../skills/syscad-graphics-editing/SKILL.md) |
| PGM/control design, interfaces, balances and human construction handoff | [Model development](../../skills/syscad-model-development/SKILL.md) |

Use the default Agent with the relevant skill, or invoke its `/syscad-*`
command explicitly. No custom agent is required. Skills are on-demand
procedures, not a deterministic security boundary. Inspect tool preflights
and native acceptance evidence.

## Topic Index

| Guide | Use For |
| --- | --- |
| [01 PGM language](01_PGM_Language.md) | Native syntax, declarations, classes, UI modifiers |
| [02 Unit operations](02_Unit_Operations.md) | Model discovery and reference routing |
| [03 Species and reactions](03_Species_Reactions.md) | Effective species, native RCT and chemistry/energy checks |
| [04 Project structure](04_Project_Structure.md) | Project files, exact CFG paths, tags and solver concepts |
| [05 Reports and historian](05_Reports_Historian_Automation.md) | Reporting/trends and tool choice |
| [06 Troubleshooting](06_Troubleshooting_FAQ.md) | Local diagnosis, stale source/state and message evidence |
| [07 Safe automation](07_COM_Automation.md) | Native SSC/CSV, scoped COM lifecycle, experimental construction evidence, Python/C++ and recovery |
| [08 PGM patterns](08_PGM_Worked_Examples.md) | Guarded calculations, small classes and lifecycle |
| [09 Unit configuration](09_Unit_Op_Configuration.md) | Method-aware inputs, phase/PSD boundaries and acceptance |
| [10 Convergence](10_Convergence_Solver_Strategy.md) | Tear/controller diagnosis and matched-state experiments |
| [11 Dynamic](11_Dynamic_Simulation.md) | Inventory, control direction, time integration and initial state |
| [12 Excel and archive](12_Excel_Archive_Reports.md) | Native report keywords, Dynamic archive and dependency audits |
| [13 File safety](13_File_Editing_Safety.md) | Allowed edits, backups, human handoff and validation |
| [14 Inspection and setup](14_AI_Project_Inspection.md) | Database workflow and portable package installation |
| [15 Modelling practice](15_Modelling_Control_Practice.md) | Ownership, demand/delivery, balances, UI and engineering design |

## Installation And Freshness

Copy the workspace bundle described in the
[installation guide](../INSTALL.md) into the model workspace.
The bundle includes shared knowledge, helpers and nine skills. Merge with
existing customizations rather than overwriting them. Do not copy model files,
logs, screenshots, virtual environments or machine-specific settings as part
of this package. Open the repository root when maintaining the assistant, or
the target model workspace after installation. Opening only this help folder
does not discover the companion skills.

Verify discovery in VS Code's Chat Customizations/diagnostics after installation.
Use the official SysCAD PGM extension supplied with the installed SysCAD build
for highlighting/snippets; it is not a native compiler or live-tag validator.

No build number here is a claim about the latest release. Check the target
build against [Revision History](https://help.syscad.net/Revision_History) and
[What's New](https://help.syscad.net/What%27s_New) when a feature matters. Native
checks are needed to claim native behavior, not to finish every source edit.
See [the evidence ledger](EVIDENCE.md) for documentary checks and unresolved
claims. Documentation fragments are not compiled acceptance examples.

Official starting points: [User Guide](https://help.syscad.net/User_Guide),
[Models](https://help.syscad.net/Models), [PGMs](https://help.syscad.net/PGMs) and
[FAQ](https://help.syscad.net/Frequently_Asked_Questions). If a link moves, use
the appropriate official index instead of guessing a URL or API.
