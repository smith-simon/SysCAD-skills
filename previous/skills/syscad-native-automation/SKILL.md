---
name: syscad-native-automation
description: "Use when executing or planning live SysCAD operations: read tags/messages, dispatch .ssc scripts, export CSV/Excel, reload PGM owners, apply operating inputs, solve, recover or save, and explicitly approved launch/load/close/exit. Requires identity and operation-scope checks. Bundled runner/MCP is attach-only. Not needed for source-only edits or saved inspection."
argument-hint: "Live operation, intended project/instance, script or tags and authorised scope"
user-invocable: true
disable-model-invocation: false
---

# SysCAD Native Automation

## Scope

- **Use for:** live SysCAD operation planning and dispatch, including preflight-only review and explicitly authorised disposable-fixture experiments.
- **Do not use for:** generic source questions, unrelated automation or ordinary flowsheet construction. Use [inspection](../syscad-project-inspector/SKILL.md) for saved state and [reports](../syscad-reports/SKILL.md) for template/data semantics.
- **Inputs:** exact project and instance, requested operation, approved scope and relevant scripts/templates. Acquire missing identity or permission evidence before mutation.
- **Prerequisites:** verified supported interfaces and an approved [helper environment](../../syscad/INSTALL.md) for execution. Without them, perform source/preflight review or provide a human handoff; never launch or install as an implicit fallback.
- **Effects:** only the requested and approved native operations and local artifacts; preflight alone has no native effects. The shared policy governs identity, recovery and explicit lifecycle/save authority.
- **Coordination:** keep live execution with one coordinator and one script at a time. Independent read-only research may be delegated; other agents or tools must not submit concurrent native operations.

Follow [shared authority](../../syscad/knowledge/ASSISTANT_POLICY.md): requested
inspection/reports/source edits need no additional package approval. Input
changes, solves and launch/load/close/exit may be covered by one explicit task
approval; model saving must be named in that approval. Do not prompt again for
covered steps. Additional sessions, registration and elevation require explicit
additional scope and host permissions. Construction remains human-only.

Explicitly authorised disposable-fixture learning follows the shared policy's
isolated-learning exception before these default human-handoff rules. Native
construction and other features may be tested through verified interfaces;
record evidence and recovery without editing managed persistence directly.
The bundled helper's restricted command subset is unchanged.

## Procedure

### Task-Scoped Lifecycle

For approved launch/load, verify the designated executable/build and project
path and inspect existing sessions before using a supported lifecycle interface.
Confirm the resulting instance and loaded project before dispatching model
operations. For load/close/exit, reconcile unsaved work against the approved
save/discard decision; ask if it is not covered. Never silently launch as an
attachment fallback. The bundled runner/MCP does not implement lifecycle
operations: use a separately verified supported workflow, or state the missing
capability and request the human's action. Permission is not API verification.

Read [safe automation](../../syscad/knowledge/07_COM_Automation.md) for native
syntax, CSV layouts, build gates and message interpretation. Use the
[inspector](../syscad-project-inspector/SKILL.md) for saved-state facts and the
[screenshot skill](../syscad-screenshot/SKILL.md) for current UI/messages.

## Authority And Preconditions

- A human constructs/reconnects units and links and changes structural ports,
  graphics and submodels. No command, COM API or click is an AI workaround.
- Confirm the intended existing project path, current executable/PID/window,
  installed build, stopped solver and absence of another active script. Do
  not infer loaded project path or idle status from a similar caption alone.
- Preserve calibration, physics, ownership and tolerances unless specifically
  approved. Solving runs native controllers; even `Solve()` is not read-only.
- Capture original writable inputs and review a separate recovery script
  before any perturbation. Back up the complete project and active external
  CFG/species dependencies before consequential changes.

## Guarded Runner

On first native use, follow [first-use guidance](../../syscad/INSTALL.md#first-use-and-recovery)
for the task's prerequisites and approved repairs. Setup never proves native
readiness; do not run this skill just to complete configuration. Recheck the
intended instance/project before every consequential operation.

[run_syscad.py](./scripts/run_syscad.py) supports a deliberately small SSC
subset. It defaults to **preflight only**, with no native dispatch or output
creation. Windows execution requires Python 3.10+, `psutil` and `pywin32`.
Use the explicitly selected assistant-owned interpreter; do not assume terminal
`python` or the shared VS Code selection matches. Resolve the helper relative to
this skill and pass the chosen project explicitly when it differs from the
installation root. Install missing packages only through approved isolated setup.

Prepare one command per line, semicolon-led comment lines, simple double-quoted
string parameters and numeric values. This restricted parser does not accept
all legal native SSC syntax. Native scripts remain the real interpreter.

```text
ReportTags(TagList, "Reports/Case/Status.csv", "LogOutputs/Case001/status.csv")
ReportConditions("LogOutputs/Case001/conditions.csv")
```

Create the fresh output directory beforehand. All runner script, template,
input and output paths must resolve inside the selected project; `$Prj` and
`$PrjFiles` are supported. Final command must be a report to a unique marker.
Use project-relative paths inside SSC. From the project root:

```shell
./.venv/Scripts/python.exe .github/skills/syscad-native-automation/scripts/run_syscad.py --project . --script Reports/Case/observe.ssc --marker LogOutputs/Case001/conditions.csv
```

Inspect the reported commands, exact `write_values`, resolved paths and hashes.
After verifying the native identity and permissions, add:

```text
--execute --pid PID --hwnd HWND --caption "exact discovered main caption"
--confirm-project-loaded --confirm-stopped-idle --confirm-reviewed
```

The confirmation flags record the caller's checks; they are not automatic
proof of native project path or stopped state. The runner checks one SysCAD
process, PID/window/caption and command-specific build, then rechecks identity
immediately before dispatching only
`--sendrequired --script`. It deliberately refuses multiple instances instead
of guessing a `--title` selector. A caption/HWND is not a CLI instance selector.
The command-line baseline is 139.37043; ReportConditions and the limited-solve
commands require 139.37057. These are documented minima, not live certification.

## Operation Contracts

| Operation | Extra review/runner option |
| --- | --- |
| `ReportTags`, `ReportConditions` | Fresh CSV outputs, actual template headers/units; export one known tag first |
| `SetTag`, `SetTags(TagList, ...)` | `--allow-write`, `--baseline` captured two-column original-input CSV and `--recovery` separate single-command import script; review exact values as well as the baseline's tag allowlist |
| `GenerateTagReport`, `GenerateTrendReport`, `SaveAndCloseReport` | `--report-workbook` for each reviewed disposable XLSX copy; save/close workbook before final CSV marker; no model-save permission implied |
| `SetTag("Owner.Reload", 1)` | `--reload-owner Owner`; enumerate every owner of an edited include |
| `Solve`, `SolveUntilCount`, `SolveUntilTime` | `--allow-solve`; cutoffs are diagnostic, not convergence evidence |
| `SaveProject` | `--allow-save`; separate script after acceptance, with no writes/reloads/solve in that script |

Automatic PGM reload is allowed where active. Do not explicitly reload or solve
just to finish source work. A reload action is not approval to run controller
side effects; establish affected owners and approved consequences first.

For Excel export, use a reviewed copy inside the selected project:

```text
GenerateTagReport("Reports/Case/report-copy.xlsx", "ReportName")
SaveAndCloseReport("Reports/Case/report-copy.xlsx")
ReportConditions("LogOutputs/Case001/conditions.csv")
```

The restricted XLSX inspector rejects macros, imports, external relationships
and connections; it is not a comprehensive Excel security scanner. The wrapper
requires the workbook hash to match before dispatch, then fresh closed valid
XLSX output. It does not prove report cell values or engineering acceptance.
Use CSV or a separately reviewed workflow for unsupported workbook features.

For example, the recovery contract contains only
`SetTags(TagList, "LogOutputs/Case001/original-inputs.csv")`. It is native SSC
that can be run by the modeller when idle. For guarded recovery execution,
make a separate dispatch copy containing that import followed by a fresh
final report, passing the same original baseline/recovery contract. Never
overwrite the captured baseline or automatically run recovery after timeout.

The helper supports nonblank two-column TagList inputs, not arbitrary table
imports, blank-string restoration, padded strings, embedded quotes or
action-button snapshots. It refuses unsupported whitespace instead of silently
trimming intended tag/value strings.
For a case outside that subset, stop and specify a separately reviewed native
workflow; do not weaken checks or change intended values to fit the helper.

An exact allowlist does **not** establish writability, active method, valid
value, effective owner or nonstructural meaning. Inspect each full tag in the
native model and review every imported value. Do not whitelist construction,
reset-all, bulk-copy, ownership or other action fields as operating inputs.
The runner is a workflow guard, not a security sandbox or transaction engine.

## Completion, Messages And Recovery

The runner hashes reviewed source/CSV files and checks they stayed unchanged.
It uses a Windows directory-change event and exclusive final-report read, not
fixed sleeps. A per-PID lock in the OS temp directory prevents another helper
dispatch; it cannot prevent a user or other tool submitting a script.

On timeout or a post-dispatch error the lock remains. SysCAD was **not** stopped
or cancelled. Inspect the native solver, script status, messages, final report
and actual inputs. Do not resubmit, kill SysCAD or delete the lock just to retry.
After positively reconciling completion/abort and documenting input state,
remove only that printed run lock as an explicit recovery step. Then execute
reviewed recovery if needed and reconcile readbacks. Any solve remains within
the approved batch; any model save must be explicitly covered by task approval
and acceptance. Do not request approval again when it already covers recovery.

Native execution errors abort all later commands. Restoration at the end of
the same script is not guaranteed. Sender exit is not script completion; a
fresh closed final report indicates command progress, not model acceptance.
For a final two-column `Tag,Value` TagList marker, the runner returns
`taglist_diagnostics` listing blank values, duplicate tags and malformed rows.
Other marker formats are not checked by this diagnostic. Blanks may be valid
strings or unresolved tags; inspect expected membership, values and native
messages. This is not validation of intermediate reports or engineering results.
The runner returns the sender exit code separately. A nonzero sender code can
coexist with successful native reports; neither zero nor nonzero alone is a
receiving-script result. Reconcile it against fresh artifacts and Messages.

Inspect exact Messages text and Conditions before/after. `ReportConditions`
contains current Conditions, not all General/Errors history. Use a selected
window capture or native log for the latter. Compare warning sets, model tags
and severities, not just counts. Check missing/blank/error/non-finite results,
PGM health, active controller/tear convergence and physical closure separately.

A solve does not update `ModelData.db3`. Save only the accepted state, wait for
the final artifact, then inspect the latest completed revision read-only.
Older revisions may have been pruned; use the external baseline.

## Optional MCP

[syscad_mcp.py](./scripts/syscad_mcp.py) exposes offline inspection, window
listing/capture, report export, input application, solve and save separately.
Startup only registers tools. Native tools default to preflight, accept the
same script contract, and require explicit live readiness for dispatch.
Mutation tools require `approved_scope`; that string is a caller attestation,
not proof of a human decision. Keep host-side mutation approval enabled.
The MCP adapter does not expose arbitrary commands, lifecycle, construction,
desktop capture or explicit PGM reload. See [deployment](../../syscad/INSTALL.md).

## Result

Report the intended instance/project, operations actually completed, fresh
artifacts, PGM health, convergence and engineering acceptance separately.
End with actual input/recovery/save/instance state and unresolved warnings;
command exit alone is not success. Keep native evidence in the project records.

## Verification

Validate native dispatch with an authorised read-only
report before using a new installation for mutation. Case-specific input,
reload, solve, restoration and save acceptance remain mandatory and are not
proved by offline helper tests. Do not perturb a restored model merely to test
the portable tooling.