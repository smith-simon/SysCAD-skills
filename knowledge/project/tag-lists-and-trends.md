# Tag Lists and Trends

The example files are not included in this repository. File observations
alone do not prove native behavior; the scoped trend test below is the only
native edit/open result recorded here.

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

On build 139.37100, a disposable copy of the Planning Example's
`02 Material Transfer.trn` opened with `P_1.Qm (t/h)` added in vacant
`LineNo` 3, with `TrendNo` -1; the tag and its value were visible. After the
trend window was closed and the added row removed, the same file reopened with
that row blank. Closing the trend window did not change the added file's hash.
This tests one untrended tag and one window close, not other numbering or
historian settings.

On build 139.37100, saving a disposable Planning Example project overwrote
external edits made after its `.trn` and synthetic `.lst` documents were
opened. A separate copy switched projects without saving and retained those
edits byte-for-byte. In both tests, a CSV and a script that were not loaded or
executed also retained their external edits. These observations do not establish
what save or close does for other files, configurations or use cases. Native
opening of the externally edited `.lst` remains unverified. See
[test projects](../../docs/test-projects.md) for the test conditions. Warn for
an open project and test only on working copies in an authorized live slot.
