---
name: syscad-reports
description: "Use when preparing or interpreting SysCAD Excel/CSV reports, TagList/TagTable templates, report keywords, historian data or Dynamic Archive Reporter outputs. Covers report layout, data basis and validation, not unrelated spreadsheets or CSVs. Use syscad-native-automation for native dispatch; imports and solves are not read-only reporting."
argument-hint: "SysCAD report/template, requested tags, archive interval or output discrepancy"
user-invocable: true
disable-model-invocation: false
---

# Reports And Data Analysis

## Scope

- **Use for:** SysCAD report/template preparation and interpretation, including saved-versus-live and Dynamic archive basis.
- **Do not use for:** general spreadsheet work, default model inventory or operating-input imports. Use [inspection](../syscad-project-inspector/SKILL.md) for saved facts and [native automation](../syscad-native-automation/SKILL.md) for dispatch or approved mutations.
- **Inputs:** required tags/results, report or template paths, units and time basis; clarify whether saved, live or archived results are needed.
- **Prerequisites:** readable evidence/templates; Excel is optional for CSV work. Live export requires [native tooling](../syscad-native-automation/SKILL.md); if unavailable, prepare the template or analyse saved data without claiming a fresh export.
- **Effects:** requested template edits and report artifacts; imports, macros, solves and model saves require separate authority and are not read-only reporting.

## Procedure

Use [report options](../../syscad/knowledge/05_Reports_Historian_Automation.md),
[Excel/archive](../../syscad/knowledge/12_Excel_Archive_Reports.md) and
[authority](../../syscad/knowledge/ASSISTANT_POLICY.md). Choose the existing
format useful to the modeller; do not force Excel for a small tag export.

Read-only reporting is available by default. Review actual template keywords,
units and input/output paths. Separate GenerateTagReport from ProcessSetTags;
imports, solves and arbitrary macros are not read-only reports. Saving a report
workbook is not saving the SysCAD project. Launch/close is not implied by a
report request, but may be explicitly included in task approval through a
verified supported lifecycle workflow; bundled helpers remain attach-only.

For live exports use [native automation](../syscad-native-automation/SKILL.md).
Check fresh outputs, expected tags, blank/error/nonfinite cells, exact units and
saved/live evidence. Preserve templates and unrelated existing outputs.
Use native CSV when Excel is unavailable; explain layout/functionality limits.

Archive Reporter is documented for Dynamic. For Sum/SumTotal flow fields the
documented basis is per second. Distinguish samples, accumulated totals,
simulation time and wall-clock duration; never sum t/h samples as tonnes.
Inspect configuration dependencies without editing managed historian files.

## Result

Return the artifact, data basis, validation status and unresolved exclusions.
Do not claim convergence or current live data from an old workbook/database.