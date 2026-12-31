# Excel Reports

## Excel Report Contracts

SysCAD processes report **keywords** in workbooks through Excel COM automation.
Use an installed example or existing workbook, not an invented worksheet
function or COM add-in. Representative keywords from the official reference:

```text
SysCAD_TagList("KPI", V, 20)
SysCAD_TagTable("Streams", V, 50, 2000)
SysCAD_SetTagList("Criteria", V, 20)
```

These are report definitions, not `=SysCADTag(...)` functions. The first
parameter is a report name; a workbook can contain multiple named reports.
Search ranges, orientation and tag selection determine what is read or written.
Excel formula recalculation alone does not establish that SysCAD refreshed data.

1. Verify the workbook, keyword, report name, range, full tags and explicit units.
2. Distinguish export keywords from **SetTag** imports before execution.
3. Generate/process the intended report using the native report command.
4. Check native messages, missing values, timestamps and representative live
   values. Do not accept cached Excel results as current evidence.
5. Preserve macros and formulas when editing reports. For read-only dependency
   searches, inspect XLSX ZIP/XML shared/inline strings, formulas and defined
   names without launching Excel. Report inaccessible or unsupported formats.

Read-only reporting must not execute imports or arbitrary workbook macros.

TagSelect reports can construct row membership. Validate actual selected tags
and counts; do not assume another regex engine proves SysCAD selector behaviour.
Do not launch/close Excel or SysCAD sessions implicitly to repair a report.

---

## Sensitivity Report

### What It Does
The Sensitivity Report sweeps one or more input tags through a range of values, solving the model at each point and recording a set of output tags. Produces a table of (input → output) pairs.

### Setup
Use the installed sensitivity example workbook or explicit native case scripts.
Verify its macros and instance behaviour before use; do not assume a particular
native menu exists. Define approved inputs, output contracts, acceptance gates,
captured baseline and a recovery script. Each case needs its own fresh results
and Conditions. Restore and verify original inputs before any final save.

### Worked Example: Feed Grade vs Recovery
- Input: `FeedGrade_GC.Fe_Grade` sweeping from 58% to 65% in 7 steps
- Outputs: `Concentrate.Qm (t/h)`, `Tails.Fe_Grade`, `Recovery_GC.Fe_Recovery`
- Result: table showing how recovery and concentrate grade respond to feed grade variation

### Multi-Variable Sweeps
- Add multiple input variables for a grid sweep (e.g., 5 feed grades × 4 acid doses = 20 solve points).
- Computation time scales with the product of all input step counts — keep grids modest.

---

## Automating Reports

Use [safe automation](../automation/live-control.md). Native `.ssc` scripts can call
`GenerateTagReport(filename, reportName)` for an existing Excel report or
`ReportTags` for an Excel-free CSV. Verify report names, tag inputs, units and
the intended existing instance before execution. Excel imports can change
many inputs; review the report's actual tag list and capture a restoration set.

Follow [authority](../authority.md) for live report execution.

---

## Help Links

| Link | Description |
|------|-------------|
| https://help.syscad.net/Excel_Reports | Excel report keywords and execution |
| https://help.syscad.net/Excel_Tag_Select_Reports | Tag Select report type detail |
| https://help.syscad.net/Archive_Reporter | Archive Reporter reference |
| https://help.syscad.net/Archive_Editor | Archive Editor — configuring archived tags |
| https://help.syscad.net/Sensitivity_Report | Sensitivity Report setup |
| https://help.syscad.net/Get_Tag_List | Get Tag List model |
| https://help.syscad.net/Set_Tag_List | Set Tag List model (inverse — read values from file into model) |
