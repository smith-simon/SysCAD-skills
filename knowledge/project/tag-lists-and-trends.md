# Tag Lists and Trends

These are observations from read-only copies of packaged examples, not proof
that an edited file opens in SysCAD. The example files are not included in this
repository. Their native behavior on build 139.37100 is unverified.

## Tag list documents

`DocsTagList\*.lst` is different from a tag-exchange CSV. The packaged Water
Treatment (Demand) example's `TagList_1.lst` has `[General]` and `[ColWidth]`
sections and numbered `[ValueN]` sections; entries may contain `Tag`, `Desc`,
`Ref` and `Fmt`, and some sections describe blanks. `Count` and numbering occur
even where numbered sections are absent. Do not equate section count with tag
count or renumber unrelated entries.

For an add, change or remove, preserve all unrelated sections and settings.
For an addition, add only the requested entry using a known valid available slot
and metadata. If slot or count rules are unclear for the actual file, do not
guess: ask for a matching SysCAD-created example or have the user make the
change in SysCAD. Compare the original and edited file.

## Trend documents

`DocsTrend\*.trn` in the packaged Dynamic Plant and Foundry examples is CSV.
The observed header includes `Type`, `LineNo`, `Tag`, `Min`, `Max`, `TrendNo`,
`Color`, `Format`, `Display`, `Other`, `Description` and `AutoScaleType`.
`Tag` rows coexist with `Other` rows for counts, timebase and column widths;
some tag rows have `TrendNo` of `-1`. Keep these distinct and preserve CSV
quoting, unrequested rows and settings.

Use the actual file and a matching native-created example to establish a valid
slot, trend number and settings before adding or removing a row. Do not infer
count, numbering, scaling or reload rules from the header alone. If those rules
are unclear, stop and have the user edit the trend in SysCAD rather than
inventing them. Do not edit `.trc` control trends.

For both formats, native opening and whether a project save or close overwrites
external edits are unverified. The same save/close uncertainty applies to tag
CSVs and command scripts. Warn for an open project and test only on working
copies in an authorized live test slot.
