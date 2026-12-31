# Historical Graphics and DXF Experiments

Historical observations and human handoff checks only. All SysCAD
graphics work remains human-only under [authority](../authority.md).


## Graphics Quality Gates

Apply these design checks to a human construction handoff. Historical native
experiments do not authorize repeating them. A successful API call does not establish
a professional drawing. Mathematical connections, visible geometry, labels,
viewport presentation and native save/reopen require separate acceptance.

1. **Sheet and layout:** select the installed sheet template first and reserve
    its border/title block. Arrange the principal process left to right on a
    consistent grid, with separate utility-feed lanes. Choose a new sheet or
    split the drawing when it cannot fit; do not keep shrinking the labels.
2. **Symbols and routes:** use reviewed installed symbols at consistent scales.
    Terminate line geometry at symbol boundaries, not through symbol centres.
    Prefer orthogonal routes. Reject overlaps and unintended crossings: two
    independent pipes sharing a segment can falsely depict a physical junction.
    A drawing endpoint is not proof of its mathematical port or connectivity.
3. **Identification:** display exact equipment/stream tags, concise service
    labels and drawing title/identifier/revision. Use a restrained type hierarchy
    and reserve label rectangles before routing. Leave approval fields blank
    unless actually approved. Mark unvalidated engineering content as such.
4. **Geometry checks:** reject out-of-sheet content, label collisions, routes
    crossing labels and false junctions. Conservative text-width estimates are
    useful guards, not measured native font metrics. Check rendered symbols,
    arrow directions and title-block clearance visually as well.
5. **Presentation:** inspect a fresh native screenshot at the intended working
    size, not only a large monitor. Check the actual graphics child dimensions
    after resizing the application; fit/zoom cannot repair a stale viewport.
    Screen line weight/colour and paper/PDF legibility are separate checks.
6. **Persistence:** the user may save and reopen the accepted result to
    verify the same page, topology and complete rendering. Static inserted text
    is not a verified tag-linked annotation; rename synchronization needs its
    own test. Never substitute a regenerated preview for reopened native proof.

Scoped ProBal evidence on Build 139.37088: a five-unit/four-link A3 drawing used
22 text insertions and five orthogonal line segments. Native screenshots passed
at 3862 x 2110 and, after reopening/refitting, 1920 x 1080. All five symbols
also passed pixel-presence checks. The scope was layout/readability, not process
balances, print certification, arbitrary symbols or large-network autorouting.

The installed `IScdGraphic` interface and native tests established:

```text
InsertText(X, Y, Z, Text, Size, Width, Justification, Rotation)
AddLinkA(Tag, Points3D)
```

`Width=1`, left/centre justification values 0/1 and a flat tuple of floating
`x, y, z` triples worked. Coordinates were drawing coordinates, not screenshot
pixels. The tested hierarchy used title size 8, equipment tags 4.5, service
labels 4 and stream labels 3.5; these are a starting point for the tested sheet,
not universal readable sizes. No global font/colour settings were changed.

For the tested Python binding, explicit indexed `Graphics.Page` property access
worked for a saved page. Enumerated-page experiments left two project-free
servers alive after graceful close attempts; switching to indexed access and
explicit native exit passed later cleanup. This does not isolate the native
reference-counting cause or justify automatic force termination.

One resized application had a 1898 x 909 MDI area but retained a 3840 x 1939
graphics child, so both COM zoom and a ZoomAll command still produced clipped
images. Restoring/re-maximizing that child corrected its size; the enabled
native ZoomAll command then fitted the saved drawing. The observed menu ID is
not portable. Maximizing was a presentation test, not a recommended everyday
window arrangement.

Official references: [graphics windows and global colour scope](https://help.syscad.net/Graphics_Window),
[graphics commands, tags and ZoomAll](https://help.syscad.net/Graphics_Command_Summary),
[experimental generation](https://help.syscad.net/Programmatic_Model_Generation).

## External DXF And Graphics Editing

Distinguish a standalone CAD source from a SysCAD-managed project drawing.
The following material records earlier experiments, not an AI workflow; see
the current [file-safety rules](../authority.md#file-and-construction-boundaries).

For a human's graphics-only source, basic LINE entities and single-line TEXT
use explicit drawing coordinates, scale, insertion point and permitted fonts.
The [symbol guidance](https://help.syscad.net/Graphics_Symbols) describes
unsupported multiline text, hatching, polylines and nested symbol blocks.
The human can audit the generated source and validate it in SysCAD. A
parser audit does not prove native compatibility or that a
whole-file library rewrite preserves SysCAD-specific records and associations.

The documented native import route is Graphic > Construct > Load Drawing into
a **new empty page**, operated by the user. Loading over an existing page discards
its graphics while retaining mathematical models; tagged imports can reconnect
matching models. It is not a harmless refresh command.

Scoped ProBal observations on Build 139.37088, 2026-10-27:

- A standalone R12 source with four lines and one text imported, saved and
    reopened correctly. Editing that external source while open did not refresh
    the page; editing it while closed did not change the saved page on reopen.
    Initially disabled commands were reproduced in both COM-owned and CLI-owned
    sessions. Frame focus and MDI activation were insufficient; a normal click
    in the intended drawing enabled them. Explicit replacement then passed
    save/reopen. Check actual enabled state rather than infer it from a caption
    or stopped solver; this is not authority to force a disabled command.
- A structured edit to a new standalone source changed a label, its position
    and one line. Native import/save/reopen retained all six entities' intended
    text, geometry, nominal style and resolved line types. Native save reordered
    entities, renumbered handles and made inherited defaults explicit. Font-file
    equivalence and arbitrary metadata were not certified. Other tutorial drawings
    stayed byte-identical to the first native-save baseline; topology was unchanged.
- Native Change Text selected the exact old label and changed it, but converted
    imported STANDARD text to ROMANS. That failed strict font preservation.
    A subsequent edit of native ROMANS text preserved style, position, height,
    width, rotation and all line coordinates. Review the actual font mapping;
    unchanged dropdown text and zero errors are insufficient evidence.
- A visible text dialog made PID-only screenshot selection ambiguous and blocked
    graceful exit. Closing the dialog allowed the historical owned instance to
    exit; no forced termination was used. AI lifecycle operations remain refused.
- Native text and plain library-symbol insertion persisted. Unsaved text was
    discarded on close without save. DXF bytes changed while companion SCG bytes
    could remain unchanged; native save also normalised an existing drawing.
    Compare meaningful entities and associations, not only hashes or SCG timestamps.
- `InsertSymbol` group-relative filenames worked in one case; tested absolute
    paths and a prefixed key failed. Native errors occurred while collection
    `Graphics.ReturnCode` stayed zero. Verify actual imported entities and messages.
- A native delete/re-add unit-graphic attempt retained topology but silently
    used a default symbol, snapped coordinates and lost its visible tag label.
    Zero native errors and retained Tag attributes did not establish correct
    appearance. This failed recipe is not a supported replacement workflow.

Official documentation explains that inserted symbol definitions are cached
per drawing; editing the source symbol need not update existing placements.
Renaming the symbol, or the documented change-away/save/close/reopen sequence,
can force a new definition. These remedies were not newly verified here.
Custom constructed units may have Unknown symbols, and non-standard links can
be replaced by defaults during graphics copy/paste. Test those separately last.

Earlier work covered standalone plain sources, native text/import workflows and
mixed-page candidate inventories. These are historical observations, not an
available graphics-editing skill or permission for AI graphics changes. Classify entities individually without treating associated
neighbours as a whole-page prohibition, or treating top-level TEXT as automatically
safe. Read the registered SCG/DXF pairs, retain block/attribute ownership and
reconcile tags. An untagged block is review-only; nested contents inherit its
owner's protection. In a three-sheet native-opened fixture, five tear-associated
graphic tags were absent from the ordinary solver-node roster. Do not remove
suffixes to invent matches or call those graphics independent.

A read-only ten-sheet example scan found 245 tagged graphics, 86 top-level texts
and 12 untagged blocks. Of the texts, 65 were preliminary candidates and 21 were
ambiguous by repeated content or tag-reference checks. This demonstrates useful
inventory coverage, not native selection, absence of hidden associations or
large-model editing certification. Source files remained unchanged.

The [graphics command summary](https://help.syscad.net/Graphics_Command_Summary)
documents Group Operations for selected sheets/areas and says ordinary graphics
commands belong to their starting page. Change Symbol > Change All and window
selection for Move/Scale are other documented batch candidates; neither a button
label nor matching block names prove cross-page scope. Review target/excluded
pages and exact graphics-only effects; do not substitute activation, resets,
deletion, Change Unit or whole-page Load Drawing.

The multi-sheet Group Operations probe failed before applying a batch. Immediate
window discovery did not establish the intended dialog; inspecting/closing the
top window instead reached the main frame and caused further cleanup failure.
Native exit was not confirmed and a process wait was denied by Windows. Stop on
such a boundary, record actual state, and do not retry through elevation, repeated
scripts or force termination. That group-operation route remains unverified.

A later fresh three-sheet test used serial native Change Text to replace both
occurrences of a plain title label on two mixed sheets, leaving the third as a
control. Exact selection/readback, native save and independent reopen passed.
Positions, height, width, rotation, non-target entity records and block definitions
were unchanged. Completed-revision comparisons covered 56 tables and 54
port-qualified connection rows. Only model-index `SeqNo` values differed;
owner/tag/class/version records and the other checked tables matched after
revision normalization. This is scoped non-interference evidence without a solve,
not a universal model-equivalence guarantee or a global replacement API.

Strict formatting acceptance failed: explicitly selecting the displayed
`Standard` font still changed edited `STANDARD` styles to `ROMANS`. Keep that
failure visible; successful in-place replacement does not establish exact font
preservation. The narrower result is two title labels across two sheets, not
same-page duplicate selection, dense-layout editing or arbitrary CAD text.
All owned processes closed cleanly in the later test. Unit-associated symbol/
label replacement and custom-link cases remain separate prerequisites.

References: [Load Drawing and association hazards](https://help.syscad.net/Construct_Graphics_Commands#Load_Drawing),
[symbol sources, caching and non-standard links](https://help.syscad.net/Graphics_Symbols),
[Change Text and Change Symbol](https://help.syscad.net/Edit_Graphics_Commands),
[project files](https://help.syscad.net/Project_Structure#SysCAD_Projects_Files).
