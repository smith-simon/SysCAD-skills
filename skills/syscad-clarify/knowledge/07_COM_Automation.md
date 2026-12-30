# Safe SysCAD Automation

Use native command scripts for repeatable operations on an existing project,
CSV for tag exchange, and read-only SQLite for saved-state inspection. COM is
optional, not a prerequisite. Read [file safety](13_File_Editing_Safety.md)
before any change.

## Authority Comes Before Capability

**A human performs flowsheet construction:** adding, deleting, replacing or
reconnecting units and links; changing ports, graphics or structural submodel
configuration. An AI supplies a change specification and checks the result.
Do not bypass this boundary with COM, GUI clicks, command scripts or database
writes. Operating inputs on existing equipment may be changed only within the
authorised task. Species, PSD, reaction basis, calibration, ownership and solver
tuning changes need their own engineering approval.

Full task-scoped authority permits launch/load/replace/close/exit when explicitly
included in the agreed task and performed through verified supported interfaces.
Confirm the designated executable/project and resulting instance; reconcile
unsaved work before replacing/closing a project. Registration, elevation and
additional sessions require explicit additional scope and host permissions.
Read-only inspection and reports need no extra package approval. Inputs/solves
need scoped approval; saves must be named but may be approved with the task.
Do not prompt again for covered steps. The bundled runner/MCP remains attach-only
and does not implement lifecycle operations. See [authority](ASSISTANT_POLICY.md).

## Choose The Smallest Tool

| Need | Preferred route | What it cannot prove |
|---|---|---|
| Inventory units, connections, saved settings | Read-only database inspector | Unsaved state or tag writability |
| Export live values or conditions | Native `.ssc` plus CSV | Convergence merely from file creation |
| Reload PGM, run an approved case, restore inputs, save | Native `.ssc` in the verified existing instance | Engineering acceptance merely from script completion |
| Observe Access Windows, messages or solve progress | Selected-window screenshot | Exact numeric precision, writability or persistence |
| Interactive tag access unavailable through CSV | Verified attach-only COM, when supported | Correct project identity without checking it |
| Construct or reconnect a flowsheet | Human in SysCAD | AI authorisation from API availability |

## Existing-Instance Command Scripts

Scripts are plain-text `.ssc` files, one command per line; lines beginning
with `;` are comments. Quote paths with spaces. Use project-relative paths
inside scripts, and an absolute script path at the executable boundary.

For builds supporting the newer CLI (139.37043 onward):

```text
<verified SysCAD executable> --sendrequired --script "<absolute script path>"
```

`--sendrequired` ignores the request and exits if no receiving instance exists.
`--send` can execute in a newly started instance and is not a safe substitute.
The sender's process exit is **not** proof that the receiving script finished.
Nor is a nonzero sender code by itself proof of native script failure: record
it separately and reconcile fresh artifacts and native messages.

For approved launch/load, the documented modern CLI uses
`<verified executable> --project "<absolute project path>" --title "<unique title>"`.
Confirm the revision from native evidence: executable version resources may
omit the minor build. After load, verify `PlantModel.System.PrjFile` and
`PlantModel.System.Version`; a title alone is insufficient. On supported builds,
`PlantModel.System.ApplicationTitle` reports the assigned selector.
`CloseProject()` closes without saving; `Exit(0)` exits without saving and
`Exit(1)` saves before exit. Use only the approved save/discard decision and
verify process termination separately. These lifecycle commands remain outside
the bundled runner's allowlist; see the official references below.

Before dispatch:

1. Discover the executable, process and current window title. Verify the actual
    project path in SysCAD; a similar title is insufficient. Do not reuse a PID,
    HWND or remembered window coordinates from a previous task.
2. Require one unambiguous intended instance and a stopped solver with no script
    already running. Refuse ambiguity. The documented `--title` selector matches
    an application title assigned to the instance, not an arbitrary caption or
    PID; use it only after separately verifying that title.
3. Review every command and every imported CSV tag against the approved inputs.
    Scripts suppress warning dialogs. A native command is not automatically safe.
4. Create a fresh run directory, capture original writable inputs, and prepare
    a separate recovery script before perturbing the case. Keep the pre-change
    project and active external CFG/species dependencies backed up.
5. Allow only one script at a time. Do not alter its source or CSV inputs during
    execution, and do not switch projects while it is running.

### Supported Operations

| Command | Meaning and acceptance check |
|---|---|
| `SetTag(tag (units), value)` | Write an existing verified input; check owner, method and readback |
| `SetTags(TagList, input.csv)` | Import captured/approved inputs, not a whole result export |
| `SetTag(Controller.Reload, 1)` | Explicitly reload a verified GControl; enumerate all owners of an edited include |
| `Solve()` | Wait until the solver stops; inspect convergence and conditions separately |
| `SolveUntilCount(n)` | Diagnostic iteration/step cutoff, not physical acceptance |
| `SolveUntilTime(seconds)` | Diagnostic simulation-time cutoff, not wall-clock timeout |
| `ReportTags(TagList, template.csv, output.csv)` | Export full tags with explicit units |
| `ReportTags(TagTable, template.csv, output.csv)` | Export a table; inspect the actual headers |
| `ReportConditions(output.csv)` | Export the Message Window Conditions tab, not the whole message history |
| `SaveProject()` | Save live state; wait for completion before inspecting the database |

`ReportConditions`, `SolveUntilCount` and `SolveUntilTime` require Build
139.37057 or later. Verify support in the installed build. A clean GControl
`FileState` alone does not prove edited source was loaded. Allow automatic
reload after stopping/focus; verify changed source only when native validation
is in scope. Do not solve merely to apply a source edit.

Limited-solve requests are not exact-endpoint guarantees. Dynamic native tests
on 139.37088 exceeded requested counts/times; inspect actual pre/post time,
per-run counters and step health instead of assuming the requested interval
elapsed exactly. Do not apply an empirical fixed offset. Restoring inputs does
not restore Dynamic inventories or time, and save/reopen must be checked as a
separate state round trip. See [Dynamic run checks](11_Dynamic_Simulation.md).

### Completion And Failure

Place a uniquely named final report **after** all intended commands. An event
watcher can wait for that artifact without fixed sleeps. Require a new file
from this run, not a stale file; validate its content after the file is closed.
Keep capture, case validation and final save separate so an unvalidated case
is not automatically persisted.

The native interpreter checks script syntax first, but parameter checking is
limited. **An execution error terminates the script immediately.** Restoration
commands later in the same file may never execute; a sequence is not a
transaction. On failure, inspect messages and current inputs, then run the
reviewed recovery script only after SysCAD is stopped and no prior script is
active. Reconcile restored readbacks. Solves and saves remain subject to their
explicitly approved task scope; recovery does not grant additional permissions.

A wrapper timeout does not cancel the receiving script or solver. Mark the run
unresolved, retain its lock/evidence, inspect SysCAD and do not resubmit blindly.
Do not kill SysCAD to clear a timeout. Wait for tool completion notifications
rather than repeatedly polling or using arbitrary sleep commands.

## CSV Tag Exchange

TagList is simplest for small explicit input/result contracts. An export
template has a heading and one full tag per row:

```csv
Tag,Value
Feed.QmReqd (t/h),
```

An input file contains only verified writable inputs and their intended values:

```csv
Tag,Value
Feed.QmReqd (t/h),50
```

These are schematic names, not guaranteed tags in another project. Capture
existing values with `ReportTags` before writing, then restore using the
captured TagList. Do not import calculated outputs, action buttons, ownership
switches or a general stream report as though it were an input snapshot.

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
every required value, not the message's "OK" substring. Build 139.37088 native
tests confirmed this behaviour; other formats/builds still require verification.

A documentation heading is not a proven live property path. Export one known
tag first; for example, a tear's `State` label is not necessarily its
convergence flag. Qualify submodels and units from live evidence.

## Read And Interpret Solve Messages

1. Capture Conditions before/after a case and inspect the General/Errors message
    tabs for compile, tag-resolution and script errors. Use a screenshot or the
    native log where a CSV does not expose the needed message. Preserve exact
    text, model tag, severity, time and case identifier.
2. Separate transport completion, PGM compile/tag resolution, controller health,
    solver convergence, physical closure and engineering acceptance. None
    implies all the others.
3. Compare warning **sets**, not just counts. A stable count can hide a new
    warning. Call an issue pre-existing only with captured baseline evidence.
4. High iterations alone do not establish a stalled solve. Compare error trend,
    specific tear components, flow/species residuals and good-iteration criteria.
    An iteration-limited snapshot can test a command, not settled recovery.
5. Report unresolved conditions; do not relax tolerances, enable disabled owners
    or change species/topology to make status flags green.

## Read-Only Database Inspection

See [project inspection](14_AI_Project_Inspection.md) and its bundled inspector.
Open using `Path.resolve().as_uri() + "?mode=ro"`, `uri=True`, and
`PRAGMA query_only=ON`. Discover schema, select the latest completed revision
and keep that same revision in related queries. `$Connects` endpoints can
include ports; do not assume they equal bare unit tags.

The database is a **saved snapshot**. `Solve()` does not refresh it. Only a
completed native save can make it represent the accepted live case. Previous
revisions may be pruned on save, so preserve a baseline before testing. Do not
edit retention settings or managed files to recover missing history. Inspect
archived databases read-only or deserialize an archived copy into memory with
query-only enabled. Missing revision rows are not evidence of deleted units.

## COM Is An Optional Escalation

The official [COM limitations](https://help.syscad.net/COM_Automation#Limitations)
state that existing-instance attachment is technically possible but not
formally supported. It is not a baseline package capability. Native SSC/CSV
remains available without COM; do not assume successful attachment on every build.

Use the installed build's official wrapper/API documentation. Python and VBA
property syntax are not interchangeable; do not invent indexed-property setter
syntax. A read-only attach attempt may use:

```python
import win32com.client

application = win32com.client.GetActiveObject("SysCADSimulator93.Application")
```

This succeeds only if a compatible instance is registered in the Running Object
Table. Failure does not prove SysCAD is closed. Stop that route and use native
scripts/screenshots; **do not fall back to `Dispatch`, `DispatchEx` or a wrapper
constructor that launches SysCAD** as an implicit attachment fallback. Verify
project identity before any access with side effects. Approved lifecycle work
must use a deliberately selected, verified supported workflow, not attachment
failure as permission to launch. Registration, elevation and additional
instances require explicit additional scope and host permissions.

Keep COM references scoped and release them when finished; releasing a reference
is not permission to close the user's application. Under ordinary model-work
authority, construction remains a human action. Only the explicitly authorised
[isolated-learning exception](ASSISTANT_POLICY.md) permits AI native construction
experiments on disposable fixtures. It does not permit managed-file editing.

### Owned Activation And Cleanup

For an approved owned-launch experiment, establish that no existing SysCAD
process is present, inspect the registered server and verify the created
instance's executable, complete build and loaded project before mutation.
Process existence alone does not establish project identity. Do not copy old
process-enumeration snippets or mass-termination helpers from examples.

On Windows Build 139.37088, 64-bit Python `DispatchEx` successfully activated
the installed server despite an earlier `GetActiveObject` failure. Its server
registration was found in the 32-bit registry view; no registration or elevation
was needed. This is one client/server configuration, not general architecture
compatibility. A separate 64-bit C++ `IDispatch` probe also activated the server
and read its four-part version; C++ project operations were not tested.

Close only the owned disposable project, release child objects before the
application, and verify process exit. Exception tracebacks can retain Python
frames containing COM references: one failed experiment initially prevented
exit until those references were released. Do not use a kill-all fallback.

### Experimental Model Generation

The official [programmatic generation page](https://help.syscad.net/Programmatic_Model_Generation)
calls these APIs experimental, undocumented and unsupported. Type-library
discovery and successful tests do not change that support status. The following
is bounded ProBal evidence from Build 139.37088, not a general construction SDK:

- Inspect the live class roster and exact connection-point names. Tested class
    IDs were `FeederSink`, `Tank-1` and `Pipe-1`; database table names and Access
    Window labels are not substitutes for API identifiers.
- `Solver.Nodes.AddUnit` and `AddLink` created a feed/tank/sink circuit. Tested
    paths were feeder `Out` to tank `I`, then tank `O` to sink `In`. Tank `I` and
    `O` both reported input/output flags; direction flags alone did not select
    the intended port. Enumerating `node.ConnectPoints` worked with the tested
    Python binding; calling it as a method did not.
- Reacquire node collections after topology changes. A retained collection
    raised `Topology Changed` after adding units. Failed attempts were closed
    without saving; the corrected run passed.
- Mathematical topology and graphics are separate. `Graphics.Add`, page
    `AddUnit` and `AddLinkM` produced visible symbols and links. Native save and
    reopen retained the construction. A later labelled/routed graphics test is
    described below; nonzero feed composition and independent
    mass/species/energy closure still need additional tests.
- Native `Tags.ChangeTag` renamed the tank, updated both connections and
    rewrote one direct PGM bracket-tag reference, adding an audit note to that
    source. The reverse rename also worked and the PGM remained healthy after
    reload/solve. This does not establish migration of indirect strings,
    includes, reports, historian configuration, external clients or PGM public
    field names. Inventory consumers and verify source diffs and each dependency;
    neither a returned integer nor successful convergence proves full migration.

### Graphics Quality Gates

Apply these design checks to a human construction handoff or an explicitly
authorised isolated native experiment. A successful API call does not establish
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
6. **Persistence:** save only the accepted disposable result, reopen it and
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
native ZoomAll command then fitted the saved drawing. Discover command identity
and enabled state at runtime; do not hard-code the observed menu ID. Maximizing
was a presentation test, not a recommended everyday window arrangement.

Official references: [graphics windows and global colour scope](https://help.syscad.net/Graphics_Window),
[graphics commands, tags and ZoomAll](https://help.syscad.net/Graphics_Command_Summary),
[experimental generation](https://help.syscad.net/Programmatic_Model_Generation).

### External DXF And Graphics Editing

Distinguish a standalone CAD source from a SysCAD-managed project drawing.
The [file-safety rules](13_File_Editing_Safety.md#standalone-dxf-sources) permit
scoped source authoring, not direct patching of managed DXF/SCG persistence.
Ordinary graphics changes remain human handoffs; native learning requires the
explicit isolated-fixture authority above. COM generation remains experimental.

For a graphics-only source, prefer basic LINE entities and single-line TEXT,
with explicit drawing coordinates, scale, insertion point and permitted fonts.
Use a structured DXF library and audit the generated source, then validate in
SysCAD. Do not assume a parser audit proves native compatibility or that a
whole-file library rewrite preserves SysCAD-specific records and associations.

The documented native import route is Graphic > Construct > Load Drawing into
a **new empty page**. Loading over an existing page discards its graphics while
retaining mathematical models; tagged imports can reconnect matching models.
It is not a harmless refresh command. Save only after reviewing native messages,
actual geometry/text and model associations; then reopen and check independently.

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
    graceful exit. Close the known editing dialog before lifecycle operations,
    select an explicit HWND for capture and reconcile pending scripts before
    another request. Normal UI closure recovered the owned instance; no forced
    termination was used. The experimental coordinate-based driver is not shipped.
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

The [graphics-editing skill](../../skills/syscad-graphics-editing/SKILL.md) covers
standalone plain sources, scoped native text/import workflows and mixed-page
candidate inventories. Classify entities individually without treating associated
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

### PGM And External Calculations

On the same ProBal fixture, a visible numeric PGM input and read-only output
passed deterministic arithmetic and engineering-unit checks. The saved input
survived reopen and a changed source default without a reset-all operation.
COM returned numeric `FileState=0` while `State` was the string `OK`; do not
assume all dropdown/status values use the CSV display representation.

A COM write to the read-only output returned zero but left its value unchanged.
Check writable-field metadata and immediate readback, then verify owner
behavior after solving. A non-throwing setter is not proof an input changed.

For a Python-to-C++ DLL, agree a C ABI, calling convention, numeric types and
buffer ownership before loading it. Match in-process Python/DLL architectures;
declare `ctypes` argument and result types explicitly. First test an original
standalone calculation against independent expected results, then couple it to
verified writable tags with captured inputs and separate recovery. The scoped
64-bit test passed standalone arithmetic, COM-read input to DLL to PGM input,
known PGM output and restored-input checks. It did not certify an external
thermodynamic engine or a DLL executing inside SysCAD itself.

### Python Workflow References

These pages are reference routes, not permission to execute their examples
unchanged. Their imports, paths, controller ownership and lifecycle actions
must be reviewed for the current project and build.

| Official page | Use and acceptance boundary |
| --- | --- |
| [Programmatic Model Generation](https://help.syscad.net/Programmatic_Model_Generation) | Experimental mathematical and graphical construction; scoped native observations above, not a supported API guarantee. |
| [Adding Visualisation with Plots](https://help.syscad.net/Python_Example_-_Adding_Visualisation_with_Plots) | Plotting and scenario sampling. Scenario routines write inputs and solve; a no-solve example may still open SysCAD. Prefer explicit captured data over reading an unrelated clipboard. Plot execution remains untested here. |
| [Python Tips and Tricks](https://help.syscad.net/Python_Tips_and_Tricks) | Project-relative scripts and Reports-list inclusion for project copy/save. Inclusion behavior is documented, not yet tested; registry ShellNew changes are not required. |
| [External DLL](https://help.syscad.net/Python_Example_-_External_DLL) | Explicit ctypes signatures, matching architecture and original C ABI calculations; standalone and scoped COM coupling tested separately from direct C++ COM. |
| [Dynamic with GUI](https://help.syscad.net/Python_Example_-_Dynamic_with_GUI) | Tk callbacks and live inputs. The example changes existing controller/profile ownership; review and restore that ownership. Wall-clock GUI callback timing is not the simulation timestep. GUI execution remains untested. |
| [Testing if SysCAD is Open](https://help.syscad.net/Testing_if_SysCAD_is_open_in_VBA_(COM_Automation)) | Pre-launch process checks, not project identity. Use current psutil APIs and ownership-specific cleanup, never the example's blanket termination approach. |
| [Command Line Options](https://help.syscad.net/Command_Line_Options) | Build-aware launch and instance selection. `--sendrequired` is attach-only; sender exit is not receiving-script completion. Registration changes require separate host authority. |

## Official References

- [Command scripts](https://help.syscad.net/Command_Scripts)
- [Command line and instance selection](https://help.syscad.net/Command_Line_Options)
- [CSV formats](https://help.syscad.net/Setting_and_Reporting_Tags_from_text_files)
- [Message Window](https://help.syscad.net/Message_Window)
- [COM automation](https://help.syscad.net/COM_Automation)
- [Python automation](https://help.syscad.net/Python_Automation_-_Getting_Started)
- [Database access](https://help.syscad.net/Database_Access)
