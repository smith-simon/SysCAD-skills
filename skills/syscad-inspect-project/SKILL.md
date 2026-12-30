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
