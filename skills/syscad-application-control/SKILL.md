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
- `project-mismatch`: tell the user the loaded project differs from the
  workspace one; take no further action.
- `timeout`: the marker never appeared; report it, do not resubmit or kill SysCAD.
- `uncertain`: the sender timed out or failed, completion of the report could
  not be established (a file still open, or closure not checkable), or the
  report could not be read; the script may or may not have run. Report it as
  uncertain, do not resubmit or kill SysCAD.
- `warnings`: pass on an untested-build warning. Below 139.37057 is refused.
- A tag with status `failed` is blank, missing or returned error-like text
  (the helper returns the raw text in `error`; SysCAD's error format is
  undocumented, so a heuristic is used). Report it as failed, never as a value.

Every command line is validated (one `Name(...)` per physical line, no control
or line-separator characters) against the allowed list in spec #1 before
dispatch; anything else is refused. The helper only reads. Do not use `--send`, COM
`Dispatch`, or GUI control.

## Not verified

The in-flight `Solving` state and OPC notifications are unverified
(see [issue #35 evidence](../../docs/issue-35-live-spike.md)); a `Ready` readback
says nothing about what happened during a solve. The `ReportTags` output layout
the helper parses (`Tag,Value` rows) is assumed from the tag-exchange notes and
has not been confirmed against live SysCAD.
