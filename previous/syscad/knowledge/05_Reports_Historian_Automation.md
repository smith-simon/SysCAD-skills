# Reports, Historian & Automation

Navigation: [Main Page](https://help.syscad.net/Main_Page) → [User Guide](https://help.syscad.net/User_Guide)

## Reporting Options

SysCAD provides several ways to extract and present results:

| Method | Description |
|--------|-------------|
| **Excel Reports** | Workbooks with SysCAD report keywords, processed through Excel COM automation |
| **Archive Reporter** | Dynamic time/trigger-based data in SQLite, CSV or text, configured by `.sac` |
| **Archive Editor** | Configures which tags are included in the archive and their display format |
| **Quick View** | Simple in-SysCAD tag viewer for spot-checking values |
| **Sensitivity cases** | Reviewed native SSC cases or an existing installed workbook workflow; do not assume a universal menu/report type |
| **Native CSV reports** | `ReportTags` and `ReportConditions` in an `.ssc` script; no Excel or new model required |

Use native CSV for focused automated checks. Use existing Excel reports when
their layout or engineering workflow is useful; not every Excel report uses
Tag Select. Preserve the distinction between live exports and saved databases.

Reference: https://help.syscad.net/Excel_Reports

---

## Historian / Trends

The SysCAD **Trend Window** plots tag values over time (Dynamic) or solve iterations (Steady State). The **Historian** archives trend data for later review.

For dependency audits, inspect historian tag configuration (often `.cat`), not
locked binary trend data. A locked file is an inspection limitation, not proof
that no references exist. Do not restart/delete historian data for diagnosis.

→ Reference: https://help.syscad.net/Historian | https://help.syscad.net/Trend_Window

---

## Automation

Follow [safe automation](07_COM_Automation.md) for instance selection, approved
inputs, capture/restoration, message interpretation and save freshness. Human
flowsheet construction is never replaced by a reporting or automation API.

### Python
SysCAD distributes Python examples and a `syscadif.py` wrapper. Do not assume a
similarly named PyPI package is that wrapper. Check the installed build's API
and whether a constructor launches an instance. Prefer native scripts when
COM cannot attach to the intended already-open project.

→ Reference: https://help.syscad.net/Python_Automation

### COM (General)
Available from VBA, C#, C++, or any COM-capable language.

→ Reference: https://help.syscad.net/COM_Automation | https://help.syscad.net/VBA_Automation | https://help.syscad.net/CSharp_Automation

### Command Scripts
SysCAD command scripts (`.ssc`) allow sequenced operations on a verified existing
project. Script completion is not proof of convergence; Conditions CSV is not
the entire Message Window history. Inspect General/Errors messages as needed.

→ Reference: https://help.syscad.net/Command_Scripts

### VS Code Integration
SysCAD distributes a PGM VS Code extension for syntax highlighting and snippets.
It does not replace native reload, compilation or live tag validation.

See [PGM guidance](01_PGM_Language.md) and the extension supplied with the
installed SysCAD distribution.

---

## Help Links

| Link | Description |
|------|-------------|
| https://help.syscad.net/Excel_Reports | Excel report keywords, types and execution |
| https://help.syscad.net/Archive_Reporter | Archive reporter — configuration and output |
| https://help.syscad.net/Archive_Editor | Archive editor — selecting tags for archiving |
| https://help.syscad.net/Historian | Historian — archiving and reviewing trend data |
| https://help.syscad.net/Trend_Window | Trend window — plotting tag values |
| https://help.syscad.net/Python_Automation | Python automation via COM interface |
| https://help.syscad.net/COM_Automation | General COM automation reference |
| https://help.syscad.net/VBA_Automation | VBA automation |
| https://help.syscad.net/Command_Scripts | SysCAD command scripts |
| https://help.syscad.net/Excel_Tag_Select_Reports | Tag Select report type in Excel |
