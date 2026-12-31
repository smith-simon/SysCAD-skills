---
name: syscad-application-control
description: Authorize and report live tag values from a running SysCAD session through command scripts.
compatibility: Windows; SysCAD 139.37057 or later (tested 139.37100)
---

# Report Live Tags

Use this skill when the user asks for values from the running SysCAD (Live
project state). Follow [authority](../../knowledge/authority.md),
[live control](../../knowledge/automation/live-control.md) and
[ADR 0001](../../docs/adr/0001-command-scripts-for-live-actions.md). Saved
values come from `syscad-inspect-project`, not here.

## Authorize first

On the first live request in a Copilot session, ask the user to authorize and
list what it covers: this Copilot session, the one running SysCAD instance, the
workspace project, and read-only tag reports (`ReportTags`). Do not start
SysCAD, load a project or write anything. A new Copilot session, SysCAD session
(restart) or project needs new authorization.

After approval, write the authorization JSON (`copilot_session`, `syscad_pid`,
`syscad_started`, `project`) to the run directory. Without it the helper refuses.

## Report tags

```
python scripts/live_control.py report-tags --live-authorized <auth.json> \
  --copilot-session <id> --project <.spf folder or Project.spj> \
  --run-dir <new directory> --tags "<Tag (units)>" ...
```

The helper requires exactly one SysCAD instance, reads the loaded project and
build, then reports the tags to a new unique file. Each script's last command is
a `ReportConditions` to a new unique marker file; commands run in order, so the
marker appearing, with no writer still holding the marker or tag report open
(Windows exclusive-open check), shows the tag report finished (the #35 completion condition;
it says nothing about convergence). Read its JSON:

- `refused` / `needs-authorization`: explain and stop; do not work around it.
- `blocked`: another script is in progress, or an earlier one is unresolved
  (timeout, failure or interruption). Nothing was dispatched. A timeout does
  not cancel the original script, so never retry. The block is machine-wide, so a
  replacement SysCAD instance stays blocked after an uncertain outcome. Identity is
  re-checked after every attempted dispatch, including timeouts and failures; a change
  is reported as uncertain ("may have been produced by another instance"). A changed
  supported build is reported as the build read in the same report, with an untested
  warning. Locks are shared by all helper processes and Copilot sessions through one fixed
  machine-wide lock directory (the Windows ProgramData known folder, `syscad-skills\live-state`;
  not read from any environment variable, no option to change it, and the helper
  refuses if it cannot be resolved or written, because a different directory would defeat the lock). Only after the
  **user** says they checked SysCAD (no script running, solver idle) may you run
  `python scripts/live_control.py clear-block --live-authorized <auth.json>
  --copilot-session <id> --user-verified-idle "<what they checked>"`, which
  never dispatches. It is `refused` while a helper process is still dispatching
  or waiting; the user's word never overrides an active owner. Never clear it on your own or after a wait.
- `project-mismatch`: tell the user the loaded project differs from the
  workspace one; take no further action.
- `timeout`: the marker never appeared; the script may still be running and the
  instance is now blocked. Report it, do not resubmit or kill SysCAD.
- A sender that exits non-zero proves neither completion nor failure (unverified live: one
  #36 live run exited 1 and still produced its marker). The helper still waits for the unique
  marker and validates the report and authorized identity; if all pass, values are returned with
  `sender_exit_codes` and a warning, which you must pass on. Every `uncertain` after a non-zero exit
  names that exit code. A project that differs from the authorized one in the tag report (it changed
  during dispatch) is `uncertain` with the block kept, not `needs-authorization`; a mismatch found by the
  identity read, before the tag script is sent, stays `project-mismatch`. A sender *timeout* is never treated this way.
- `uncertain`: the sender timed out, or exited non-zero and the marker or report did not validate,
  completion of the report could
  not be established (a file still open, or closure not checkable), or the
  report could not be read or is malformed (a header other than `Tag,Value`,
  a duplicate, missing or unrequested tag, or a row that is not two columns), or
  the authorized SysCAD process changed while the script ran; the script may or
  may not have run, and the
  instance is now blocked. Report it as uncertain, do not resubmit or kill SysCAD.
- `refused` includes: the authorized SysCAD process (pid and start time) is no
  longer the only running instance when re-checked immediately before each
  dispatch, or duplicate tag names were requested.
- `needs-authorization` also covers a project or build switched inside the same
  SysCAD process: the values report carries `PrjFile` and `Version` read by the
  same script as the values, and they are returned only if that project is the
  authorized one.
- **Accepted residual risk (user decision, read-only reports only):**
  `--sendrequired` has no documented way to bind a script to one process id or
  project, so SysCAD could restart between the pre-dispatch check and the
  sender and the script reach an unauthorized instance. The user accepted this
  **only for read-only `ReportTags`/`ReportConditions` reports** (spec #1,
  Application control). It does **not** cover tag writes, solves, saves or any
  other state-changing command; `dispatch_script` refuses those. The
  defence is detection: process checks before and after, values bound to the
  project and build in the same report, and on a detected change
  `uncertain`, every value withheld and the block retained. Always tell the
  user that a local report file may have been produced by another instance.
  This is detection, not prevention. A verified binding (for example `--title`
  with a title proven unique to the instance) would need a live test.
- `warnings`: pass on an untested-build warning. Below 139.37057 is refused.
- A tag with status `failed` is blank or whitespace-only, `NaN`/infinite, or
  returned error-like text
  (the helper returns the raw text in `error`; SysCAD's error format is
  undocumented, so a heuristic is used). Report it as failed, never as a value.
  Other strings are returned unchanged.

Every command line is validated (one `Name(...)` per physical line, no control
or line-separator characters) against the allowed list in spec #1 before
dispatch; anything else is refused. The helper only reads. Do not use `--send`, COM
`Dispatch`, or GUI control.

## Set, solve, restore and save (#37): blocked

Do not set tags, solve, restore or save through the helper. Spec #1 allows these
(`SetTag(s)`, `Solve`/`SolveUntil*`, `SaveScenario`, and the asked-every-time
`SaveProject`, `RestartHistorian`, `LoadScenario`), but the documented
`--sendrequired` cannot be bound to the authorized SysCAD process, and the user
accepted that restart race only for read-only `ReportTags`/`ReportConditions`.
`dispatch_script` therefore refuses every other command, and no helper command
dispatches a state-changing script. Do not write your own `--sendrequired` call,
use COM or GUI control to get around it. Tell the user it is blocked, and why.
A verified binding (for example `--title` with a title the user set when
starting SysCAD, proven by a live test) would be needed to lift it.

Classify a script before proposing it. This never contacts SysCAD:

```
python scripts/live_control.py check-script --mode <ProBal|Dynamic> --script <file.ssc>
```

- `refused`: `LoadProject`, `CloseProject`, `Exit`, `ExecuteMacro`, `StartSolve`,
  `StopSolve`, the `Wait*` commands, anything unlisted, `Solve()` on Dynamic, or a report
  to a file that already exists. Refused before any dispatch.
- `blocked`: allowed by the spec but not dispatchable (above). The JSON lists
  `asked_every_time` commands with their warnings and the other `warnings`. Show
  both when telling the user what would have been needed.
- `read-only`: only report commands to new files; use `report-tags`.

When a state-changing request is eventually allowed, the authorization request
must say that restoring values may not undo an action (buttons, reset-all,
ownership switches, PGM/PID overrides), that Dynamic restore does not restore
simulation time or inventories, and, for a save, that no backup is made and old
database revisions may be pruned. `SaveProject`, `RestartHistorian`,
`LoadScenario` and overwriting `SaveScenario` are asked every time; a SysCAD
restart means asking again.

General messages: ask for them from an available SysCAD screenshot or native
log; if neither is available or readable, ask the user to provide them.
`ReportConditions` exports only Conditions. After a script error, later lines
(including a restore) may not have run: read back what was applied before
anything else.

## Not verified (live assumptions, UNVERIFIED)

Nothing here has been tested against live SysCAD; the helper is tested only
against a mocked boundary. Treat each as an assumption until a live test confirms it:

- SysCAD's report writer keeps the file open until it has finished, so a
  closed file means a complete report (basis of the Windows exclusive-open check).
- Commands in a script run sequentially, so the final `ReportConditions` marker
  appearing means the earlier `ReportTags` finished.
- The `ReportTags` output layout (`Tag,Value` rows, blank value for an unknown
  tag) comes from the tag-exchange notes; error-like text is detected by a heuristic.
- Process discovery, `--sendrequired --script` dispatch and the one-script lock
  (a lock file cannot see a script started outside this helper).
- The in-flight `Solving` state and OPC notifications are unverified
  (see [issue #35 evidence](../../docs/issue-35-live-spike.md)); a `Ready` readback
  says nothing about what happened during a solve.
