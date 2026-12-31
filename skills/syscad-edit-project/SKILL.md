---
name: syscad-edit-project
description: Edit supported SysCAD project files without changing managed project state.
compatibility: Windows; SysCAD 139.37100
---

# Edit a SysCAD Project

Use this skill for requested edits to supported SysCAD project files.

## Boundaries

Follow [authority](../../knowledge/authority.md) and
[file editing and dependencies](../../knowledge/project/file-editing-and-dependencies.md).
Select the workspace `.spf` project; if there is more than one, ask which one.
Resolve its configured Cfg rather than substituting a different file.

- Edit only the formats permitted by authority. `.cfg` is read-only, as are
  `Project.spj`, model and species databases, graphics, `.scn`, `.trc`,
  `Controls.Data`, settings `.ini`, and any other unlisted project files.
  Refuse those changes; do not use another route to modify them.
- For a species-list change, tell the user to select species in SysCAD's
  [Species Configuration](https://help.syscad.net/Species_Configuration),
  Edit Configuration step 2, Species tab. The user makes the basis change.
- Before changing an existing file, back up any file not tracked in git to a
  separate, non-overwriting file and report its path. If the backup cannot be
  made, do not edit. Do not rely on a repository merely containing the file.
- If the project is open, warn that SysCAD may overwrite external edits on
  save or close. If its open state is unknown, give the same warning. File
  edits follow the request without asking for live authorization or an extra
  preview. Do not inspect or control a SysCAD session to determine its state.
- Creating or editing `.ssc` is a file edit; do not execute the script.
  Refer separately requested live actions to `syscad-application-control`.

## Editing

Read the actual target first and use only the relevant format guidance:

- `.lst` tag lists and `.trn` trends: [tag lists and trends](../../knowledge/project/tag-lists-and-trends.md).
- Tag import/export CSVs: [tag exchange](../../knowledge/automation/tag-exchange.md).
- `.rct` reactions: [reactions](../../knowledge/chemistry/reactions.md); an
  extent change touches only that `Extent` line.
- `.sac` archive configuration (Dynamic): [archive and historian](../../knowledge/reports/archive-and-historian.md).
- `.ssc` scripts: [command scripts](../../knowledge/automation/command-scripts.md).
- Excel report definitions (`.xlsx`/`.xlsm`): [Excel reports](../../knowledge/reports/excel.md).
  To add a tag, run `python scripts/Edit-ExcelReport.py --workbook <file> --sheet <name> --cell <ref> --value <tag>`
  (plugin root). It rewrites only that worksheet part, backs up a workbook not in git, and
  refuses, leaving the file unchanged, when content would be lost (binary `.xls`/`.xlsb`,
  encrypted or signed workbooks, an occupied cell or formula, unknown sheet). Report a refusal
  to the user and do not save the workbook by any other route (Excel COM, openpyxl).

Use the requested tag names and units, verifying them against available
project evidence or identifying them as unverified. Preserve unrelated bytes,
encoding, line endings, ordering and metadata; compare the result with the
original and report exactly what changed. For a rename or removal, check
dependencies as described in file editing and dependencies. If the format or
required metadata cannot be determined safely, stop and explain what is needed.

For a requested tag-list report script, create an `.ssc` containing
`ReportTags(TagList, template, output)` using an actual tag CSV template and a
new output path; a `.lst` document is not that CSV template. Quote paths with
spaces. Creating the script does not generate a report and does not authorize
running it.

On build 139.37100, one project save overwrote external edits to an open
`.lst` and `.trn`; other save or close behavior remains dependent on the
project and how files are used. Warn rather than claiming edits are safe from
overwrite. Report native acceptance only for the specific build and example
actually tested.
