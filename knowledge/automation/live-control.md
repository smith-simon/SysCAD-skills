# Live Control

Follow [authority](../authority.md) before any live action.
Use [command scripts](command-scripts.md) and [CSV tags](tag-exchange.md).


## Before Dispatch

1. Discover the executable, process and current window title. Verify the actual
    project path in SysCAD; a similar title is insufficient. Do not reuse a PID,
    HWND or remembered window coordinates from a previous task.
2. Verify a stopped solver with no script already running. The `--title` selector matches
    an application title assigned to the instance, not an arbitrary caption or
    PID; use it only after separately verifying that title.
3. Review every command and every imported CSV tag against the approved inputs.
4. Create a fresh run directory, capture original writable inputs, and prepare
    a separate recovery script before perturbing the case. Keep the pre-change
    project and active external CFG/species dependencies backed up.
5. Do not alter the script source or CSV inputs during execution, and do not
    switch projects while it is running.

## Completion And Failure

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

After a wrapper timeout, mark the run unresolved, retain its lock/evidence,
inspect SysCAD and do not resubmit blindly.
Do not kill SysCAD to clear a timeout. Wait for tool completion notifications
rather than repeatedly polling or using arbitrary sleep commands.

## Read And Interpret Solve Messages

1. Capture Conditions before/after a case and inspect the General/Errors
    [message](https://help.syscad.net/Message_Window)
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

## COM Limitations

The official [COM limitations](https://help.syscad.net/COM_Automation#Limitations)
state that existing-instance attachment is technically possible but not
formally supported. It is not a baseline package capability. Native SSC/CSV
remains available without COM; do not assume successful attachment on every build.
`GetActiveObject("SysCADSimulator93.Application")` is an attachment candidate,
not proof that an instance or its project has been identified.

An attach failure does not prove SysCAD is closed. Consult
[authority](../authority.md#live-authorization) for permitted COM use.
