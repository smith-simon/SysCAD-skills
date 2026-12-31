---
name: syscad-inspect-project
description: Inspect a SysCAD project read-only and distinguish saved project state from live project state.
compatibility: Windows; SysCAD 139.37100; Python 3.11+
---

# Inspect a SysCAD Project

Use this skill to help a user understand a SysCAD project without changing it.

- Treat saved project state as the state persisted in project files.
- Treat live project state as the state held in a running SysCAD session.
- Do not infer live project state from saved project files.
- Ask for project files or a tag export when needed for the user's question.
- Do not change flowsheet structure or model values.

For flow paths, follow material connections using the
[database and inspection](../../knowledge/project/database-and-inspection.md)
reference. For a requested flowsheet change, give the user numbered instructions
using [construction and handoff](../../knowledge/project/construction-and-handoff.md);
the user performs the construction.

When inspecting saved units in a project using `ModelData.db3`, use the read-only
inspection script at `scripts/Inspect-ModelDatabase.py`. Pass `--database <path>`
for a known database or `--workspace <path>` for project discovery. In project
discovery, ask the user to choose if more than one `.spf` folder is found.
The script does not cache results and refuses write SQL.

For reactions, run `python scripts/Inspect-Reactions.py --project <.spf folder>`.
It reports which units use which `.rct` files (latest complete saved revision),
their equations and extents, species not in the species database or not selected
in the Cfg (reported separately), and species in a
project `SpeciesData.ini`. It reads files only and predicts no results.

For a `.lst` tag list or a user-selected tag export, run
`python scripts/Read-TagData.py --tag-list <file>` and/or
`--tag-export <file>` (repeatable). Several sources are compared; report every
disagreement it lists and never merge them silently.

Read only the relevant references:

- Project selection, saved mode, build, Cfg and file roles: [project files](../../knowledge/project/files-and-configuration.md).
- Saved revisions, units and connections: [database and inspection](../../knowledge/project/database-and-inspection.md).
- Species and reaction files: [species](../../knowledge/chemistry/species.md) and [reactions](../../knowledge/chemistry/reactions.md).
- Tag names and exports: [tags and units](../../knowledge/pgm/tags-and-units.md) and [tag exchange](../../knowledge/automation/tag-exchange.md).
- Construction instructions for the user: [construction and handoff](../../knowledge/project/construction-and-handoff.md).
- Before recommending actions: [authority](../../knowledge/authority.md).
