# SysCAD Authority and Evidence

These are the current project rules, not claims about what SysCAD can do.
Other host and user restrictions still apply. Historical examples do not grant
permission or establish that a helper is available.
Instructions, flags and model-written approval records are not a security
boundary. Retain host approvals; do not enable unrestricted execution to make
the package work.

## Live Authorization

Live authorization belongs to one Copilot session, one SysCAD session and one
project. State its scope when asking; a change to any of these requires new
authorization. Require exactly one running SysCAD instance and confirm the
loaded project and build before writes.

These restrictions govern shipped plugin end-user operation: the plugin does
not start SysCAD or load/switch projects. Maintainer testing is separate and
may load or switch projects only when the coordinator explicitly authorizes the
exact running instance, copied project and safe handling. Starting a SysCAD
instance requires separate explicit authorization. This test authorization
does not expand plugin permissions.

Use command-line options and command scripts for live actions. Dispatch with
`--sendrequired --script`; never fall back to `--send`. PowerShell or read-only
COM may identify the instance, loaded project and solver status only once
proven. Do not use COM to read other live tags or to change the model, and
never create a COM object with `Dispatch` or `DispatchEx`.

For plugin end-user operations, the permitted commands are `SetTag`, `SetTags`,
`ReportTags`, `ReportConditions`, `ProcessSetTags`, `GenerateTagReport`,
`GenerateTrendReport`, `SaveAndCloseReport`, `Solve` (ProBal only),
`SolveUntilTime`, `SolveUntilCount`, and `SaveScenario` to a new file.
Ask every time before `SaveProject`, `RestartHistorian`, `LoadScenario`, or
overwriting an existing scenario. The user's backup is their responsibility;
warn that saving can prune old database revisions.

Refuse `LoadProject`, `CloseProject`, `Exit`, `ExecuteMacro`, `StartSolve`,
`StopSolve`, `WaitTime`, `WaitCount`, `WaitTillStop`, `ResetWait`, legacy
commands, and anything not listed above. In Dynamic mode refuse `Solve()`;
use a permitted bounded solve. User approval or a disposable fixture does not
create an exception to these plugin restrictions. A coordinator-approved
maintainer test may use project loading/switching only within its named
copied-project scope; it does not imply permission to solve, write tags or save
the project.

Use one script at a time and finish it with a report to a new unique file.
An error stops later commands, including recovery; a timeout does not cancel
SysCAD. Confirm completion, check exact values and messages, and restore
captured original inputs where appropriate. Account for
[Dynamic state](simulation/dynamic.md) when restoring inputs.

Screenshots of the SysCAD window or available native logs may provide
messages; if unavailable or unreadable, ask the user to provide them. Treat
these as observations, not as permission to control SysCAD through the UI.

## File and Construction Boundaries

Flowsheet construction and SysCAD graphics work are human-only, including on
disposable fixtures. The AI supplies instructions, not GUI, COM, script or
managed-file workarounds. The user makes species-basis changes.

The AI may edit requested `.pgm`, `.mp`, `.sac`, `.trn`, `.lst`, tag CSV,
Excel report definitions, `.rct` and `.ssc` files. Back up files outside git
before editing; refuse an Excel save that would lose content. If the project
is open, warn that edited PGM code may reload into the live model.

All other project files are read-only for the AI: `.cfg`, `ModelData.db3`,
`Project.spj`, species databases, graphics, `.scn`, `.trc`, `Controls.Data`
and settings `.ini` files. In particular `.cfg` is read-only. Read SQLite in
read-only/query-only mode and distinguish saved from live project state.

## Dependencies

Use the standard library first. Install third-party packages only with user
agreement, pinned in a private environment under `%LOCALAPPDATA%`. A full
SysCAD licence covering ProBal and Dynamic is required for maintainer live
testing. Tool availability does not establish authorization.

See [evidence](evidence.md) for verification and build attribution.
