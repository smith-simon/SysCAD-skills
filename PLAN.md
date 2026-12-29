# Goal

Create a set of AI skills that enable AI to work effectively with SysCAD process modelling software. Easy install via marketplace plugin.

The repo should follow best practices outlined in https://github.com/mattpocock/skills. Progressive disclosure, no duplication.

# Skills

AI skills to be developed.

## SysCAD-inspect-project

Understand select project files. Read only. Allows the AI to understand the process model, tag values, and flowsheet connectivity and flow paths.
- ModelData.db3 stores the project model data, links provide connectivity information. SQL query.
- Reactions
- Cfg files

## SysCAD-edit-project

Edit select project files directly. For .PGM files refer to SysCAD-pgm. Only some project files are editable and useful to edit for example:
- Archive
- Trends
- Control trends
- Excel reports
- Tag list

## SysCAD-pgm

Used whenever reading or writing .PGM files. PGM (Programmable Modules) use SysCADs built in programming language. AI needs to be equipped with specialised knowledge.
- https://help.syscad.net/PGMs

## SysCAD-clarify

There should be no assumptions about SysCAD behaviour. Check local docs, then check online documentation.

## SysCAD-application-control

- SysCAD application state and project identity (SysCAD open, project loaded, solver state?)
- Send command line options and command scripts
- https://help.syscad.net/Command_Scripts
- https://help.syscad.net/Command_Line_Options
- Solve, set and report tags

# Some unresolved questions

- How should dependencies be managed? E.g. python packages.
- How should the extensive online documentation at https://help.syscad.net/ be best used? Local knowledge files vs links to online docs.
- How should skills be tested during development? SysCAD is installed on this machine with a demo license that permits up to 20 units.
- What shuold sit in skill files, what should go in docs? Should AGENTS.md files be used?

# Previous work
There is previous work in C:\Users\Simon\Documents\GitHub\SysCAD-skills\previous. These skills mostly work well but were developed hastily and likely have room for improvement and redesign. I want to start again fresh, but these are useful context.

