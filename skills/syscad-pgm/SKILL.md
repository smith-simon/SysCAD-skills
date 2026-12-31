---
name: syscad-pgm
description: Explain, write and edit SysCAD PGM and Model Procedure code.
compatibility: Windows; SysCAD 139.37100
---

# Work with PGM Code

Use this skill whenever reading, writing or editing PGM or Model Procedure
(`.mp`) code, whether invoked directly or as part of another task.

## Understand the project and source

- Use the workspace `.spf` project; if there is more than one, ask which one.
  Consult `syscad-inspect-project` for project selection and saved-state
  inspection. Ask for the source, project evidence or a tag export if needed.
- Read the actual controller or procedure, relevant includes, declarations,
  owners and calls. For an explanation, identify inputs, outputs and logic,
  including conditions, units and any unresolved dependencies.
- Check each referenced or proposed tag against project-specific evidence,
  such as a user-supplied tag export or copied Access Window paths. Identify
  the source and whether it is saved state, a tag export or live state. A
  source-code reference alone does not establish that a tag exists or is
  writable. Report which tags are verified by that evidence and label tags
  without sufficient evidence unverified; do not invent paths or present saved
  data as current live state.
- For writes, verify the intended tag is an appropriate writable input for the
  active method and identify competing owners where evidence permits. Report
  uncertainties rather than treating tag existence as proof of writability.
- Follow the project's own conventions and the relevant shared references
  below. If local knowledge does not answer a question or the build matters,
  consult `syscad-clarify`; do not guess if current help is unavailable.

## Editing

- Edit only the requested `.pgm` or `.mp` source in `Controls` and preserve
  unrelated behaviour. Do not edit managed project files.
- Before editing, back up each existing file that is not in git. Check the
  file itself is tracked, not just that its directory is a git worktree. If
  tracking or backup cannot be established, stop and report the problem.
- Before editing, warn that if the project is open the PGM may reload into the
  live model. Editing does not authorize a reload or other live action.
- After any edit, state that SysCAD has not compiled the edited source; static
  checks and editor highlighting are not native compilation.
- If the task requires flowsheet construction, consult `syscad-inspect-project`
  for construction instructions for the user. Write only the code; never add,
  delete, reconnect or change units yourself.

## References

Read only what the task needs:

- [PGM language](../../knowledge/pgm/language.md),
  [tags and units](../../knowledge/pgm/tags-and-units.md),
  [execution and includes](../../knowledge/pgm/execution-and-includes.md), and
  [examples](../../knowledge/pgm/examples.md).
- [Project files](../../knowledge/project/files-and-configuration.md),
  [saved-state inspection](../../knowledge/project/database-and-inspection.md),
  and [tag exports](../../knowledge/automation/tag-exchange.md).
- [Authority](../../knowledge/authority.md),
  [file editing and dependencies](../../knowledge/project/file-editing-and-dependencies.md),
  and [construction handoff](../../knowledge/project/construction-and-handoff.md).
- For relevant model or control questions, consult the
  [model catalogue](../../knowledge/models/general-and-control.md) and
  [modelling and control](../../knowledge/simulation/modelling-and-control.md).
  Follow [evidence](../../knowledge/evidence.md) for build attribution.
