# Excel Reports & Archive Reporter

Navigation: [Excel Reports](https://help.syscad.net/Excel_Reports) | [Archive Reporter](https://help.syscad.net/Archive_Reporter)

---

## Overview of Reporting Options

| Method | Output | When to use |
|--------|--------|-------------|
| **Excel TagList/TagTable/TagSelect** | Workbook populated by SysCAD report execution via Excel COM | Engineering analysis, formatted balances |
| **Native CSV** | `ReportTags` and `ReportConditions` from `.ssc` | Focused checks without Excel or a new model |
| **Archive Reporter** | Dynamic data in SQLite, CSV or text | Time/trigger-based history and statistics |
| **Sensitivity workflow** | One result set per accepted case | Approved input sweeps with capture/restoration |
| **Quick View / Trend Window** | In-SysCAD tag viewer | Spot-checking, on-screen trending |

---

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

TagSelect reports can construct row membership. Validate actual selected tags
and counts; do not assume another regex engine proves SysCAD selector behaviour.
Do not launch/close Excel or SysCAD sessions implicitly to repair a report.

---

## Archive Reporter

The official Archive Reporter is for **Dynamic** projects. Its text
configuration is `.sac`, edited through the Archive Editor and loaded/reloaded
from Project Settings. Tables can write SQLite, CSV or text; periods, offsets
and trigger conditions govern recording. It is not a generic ProBal
after-every-solve `.arc` mechanism.

Verify enabled tables, output paths, period/trigger, units, significant digits,
first-point policy and clearing/retention settings. A table with neither a
period nor a trigger does not accumulate data. Message/Event logging options
are separate from `ReportConditions`, which exports only current Conditions.

Aggregate functions have units and timing requirements. In particular, the
documented `Sum`/`SumTotal` flow inputs use a per-second basis; do not integrate
a t/h value as though it were t/s. Check recording interval and simulation
timestep independently. Read output databases in URI read-only mode.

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

## Automating Reports via COM/Python

Use [safe automation](07_COM_Automation.md). Native `.ssc` scripts can call
`GenerateTagReport(filename, reportName)` for an existing Excel report or
`ReportTags` for an Excel-free CSV. Verify report names, tag inputs, units and
the intended existing instance before execution. Excel imports can change
many inputs; review the report's actual tag list and capture a restoration set.

For Python, use the installed build's documented COM interface only after
successful attach and identity checks. Do not invent COM ProgIDs, methods,
refresh tags or a fixed 120-second solve limit. Failure to attach is not a
reason to launch a second session.

---

## Get Tag List Model

An existing **Get Tag List** model can gather tags according to its configured
trigger and format. Verify its actual fields and timing in the installed build;
do not assume every such model automatically writes CSV after every solve.

A human must place any new reporting model and configure structural changes.
For an ad hoc export, `ReportTags` needs no new flowsheet model and is usually
the smaller choice. Excel can consume its CSV without becoming the automation
control path.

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
