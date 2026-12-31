# Tag CSV Exchange

## CSV Tag Exchange

### Reading and comparing

`scripts/Read-TagData.py` reads `.lst` tag lists and exports in either layout.
Where sources disagree beyond display rounding (a value shown to fewer decimals
is compared at that precision; whole numbers are exact apart from float noise),
report the disagreement and never merge the values silently. You cannot
distinguish inputs from calculated values using a list or export alone. A saved
or exported value may not be the value in effect: PGM, PID, SetTagList and
demand connections can override it.

TagList is simplest for small explicit input/result contracts. A report
template has a heading and one full tag per row (the packaged Gold example
uses the one-column heading `Tag`):

```csv
Tag
Feed.QmReqd (t/h)
```

An input file contains only verified writable inputs and their intended values
(the packaged Gold example uses `Tag,Value`):

```csv
Tag,Value
Feed.QmReqd (t/h),50
```

These are schematic names, not guaranteed tags in another project. Capture
existing values with `ReportTags` before live writes, then restore using the
captured TagList; this is a live action, not part of editing a CSV. Do not
import calculated outputs, action buttons, ownership switches or a general
stream report as though it were an input snapshot.

The packaged Command Script example also has SetTagList/GetTagList controller
CSVs with an empty first header cell and multiple case columns. Preserve the
actual file's layout; do not rewrite these as two-column command-script
TagList files. Edits to either CSV layout do not set or report live values.

For the documented script syntax, `SetTags(TagList, input.csv)` imports a
TagList; `ReportTags(TagList, template.csv, output.csv)` exports one.
`ReportTags(TagTable, template.csv, output.csv)` exports a TagTable.

TagTable template:

```csv
Tags,ProductA,ProductB
DataTags,Qo.SQm (t/h),Qo.LQm (t/h)
DataLabels,Solids,Liquid
Options,V
```

Specify engineering units wherever conversion matters; omitted units may
produce SI values. A vertical TagTable export can have an empty `""` row-key
header, not `Tag`. `H`, `V`, `C` and `N` alter layout. Parse CSV with a CSV
library, inspect headers, require expected rows/columns and reject blanks,
missing tags, non-finite numbers and unexpected error text. Do not turn missing
data into zero. Exported dropdown labels may differ from numeric PGM values.

An unknown TagList tag can produce a blank value, a warning and a report message
containing "OK" with fewer reported tags than requested. Check those counts and
every required value, not the message's "OK" substring. The
[carried notes](https://github.com/smith-simon/SysCAD-skills/issues/1) report
the blank-value/OK behaviour and identify Build 139.37088 for earlier tag
observations; the original test record is not included here. Other formats and
builds still require verification.

A documentation heading is not a proven live property path. Export one known
tag first; for example, a tear's `State` label is not necessarily its
convergence flag. Qualify submodels and units from live evidence.
