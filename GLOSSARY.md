# SysCAD Skills

This context defines language for AI assistance with SysCAD projects and their state.

## Language

**Saved project state**:
The model state persisted by a SysCAD project, which can differ from the state currently loaded in SysCAD.

**Copilot session**:
One conversation between a user and GitHub Copilot.
_Avoid_: session (unqualified)

**SysCAD session**:
One running instance of SysCAD.
_Avoid_: session (unqualified)

**Live project state**:
The model and runtime state held by a SysCAD session, including changes not yet persisted to the project.

**Live authorization**:
The user's permission for a Copilot session to act on one project open in one SysCAD session.

**Flowsheet construction**:
Changing the structure of a model: adding, deleting or reconnecting units and links, or changing unit types. The user does this; the AI only instructs.

**Model development**:
Advancing a model by writing PGM code and setting tag values, plus instructing the user in any flowsheet construction needed.

**Tag export**:
A point-in-time export of tag values selected as an input to a task; it may not reflect later changes to the project.
