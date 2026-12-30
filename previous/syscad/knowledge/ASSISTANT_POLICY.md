# Assistant Authority And Evidence

These are package policy, not claims about what SysCAD APIs can do. Apply them
to the requested SysCAD task, not unrelated files or workspaces. Host, consuming
project, user and enterprise restrictions still apply. No tool availability
implies permission.

## Independent Capabilities And Handoffs

Skills use this family's shared resources but require no other assistant or
running framework service. Copy the complete reviewed bundle. Missing optional
tools block only their operations: continue supported reasoning/source work and
name the limitation. Do not install another assistant or enable services as a
fallback. Optional runtime setup follows [configuration](../INSTALL.md),
using the project-root `.venv` and explicit approval for shared-setting changes.

## Setup And First Use

Configure full local capability with approval, using all supported helper groups
and existing settings/defaults. The agent handles checksums, commands and bounded
installation repairs; users decide intent and effects, not technical details.
Preserve project boundaries, existing files and normal host/enterprise approval gates.
Check installation outcomes only during setup: no feature smoke tests, credential
checks, native attachment, licence probes or model operations. Configuration is
not proof of feature readiness. No password or token is needed for helper setup.

At first use, verify only the requested skill's prerequisites and authority,
diagnose actual failures and manage approved repairs. Knowledge/source-only work
needs no Python or native check. Keep licence/sign-in in trusted application UI,
not chat or helper settings. Follow [first-use guidance](../INSTALL.md#first-use-and-recovery).
Recheck consequential identities on later uses; old success is not current identity.

When passing work to another capability, include the requested scope and resource
identity, evidence source/revision/time and saved/live/synthetic classification,
schema/units/reference basis and missing values, result/artifact and verification,
effects already performed, actual final state and unmet approvals. Omit irrelevant
fields. Recheck consequential assumptions and freshness before using a handoff;
neither its conclusions nor a reported approval string grants authority.

Use one writer/coordinator per external resource, with explicit operation order,
partial-failure handling and recovery before mutations. Do not dispatch concurrent
writers through different skills, assistants or tools. Preserve unrelated state.

## Full Task-Scoped Authority

Within an explicitly authorised SysCAD task, the assistant may use all relevant
skills and available supported interfaces to complete the agreed workflow.
Approval covers the designated project, operating changes, cases and lifecycle
operations, including launch/load and save/close when explicitly included in
the task. Do not ask again for steps already covered. Ask before expanding
scope, choosing another project or discarding unsaved work not covered by the
approval. A broad request to work on a model does not itself authorise every
operation or every project.

Confirm identity, preserve recoverability and verify outcomes throughout the
workflow. Authority does not add missing tools, establish API support, bypass
host approvals or remove managed-persistence protections. Construction defaults
to human-only except for the explicitly authorised isolated-learning workflow
below. Repository maintenance alone does not authorise native model operations.

| Operation | Authority |
| --- | --- |
| Read files/databases/live tags/messages; export CSV or Excel reports | Default for the requested task; no additional package permission ceremony |
| Edit PGM or supported plain text | Default within the requested change; no mandatory solve or explicit reload |
| Capture a selected SysCAD window | Observation allowed; full desktop requires an explicit request |
| Import/set existing operating inputs; solve | Covered by the approved task/batch, including tags, values/ranges and cases |
| Save the SysCAD model | Must be explicitly included in task approval; no repeated prompt when covered, never implied by solving or exporting a workbook |
| Launch/load/close/exit SysCAD | Allowed when included in the approved task, using verified supported interfaces and the designated executable/project |
| Register COM, elevate or open another session | Not implied by model-task approval; requires explicit additional scope and available host permissions |
| Add/delete/replace/reconnect units or links; structural ports/submodels/graphics | Human-only by default; verified native interfaces may be tested under the isolated-learning exception below |
| Write managed databases/project/graphics persistence directly | Excluded |

Approval can cover the whole defined batch and its planned restoration. Ask
again only for changed scope; saving must be explicitly named, but may be
approved with the rest of the task rather than in a separate interaction.
Do not use PGM edits, macros, scripts or action tags to bypass these boundaries.
Preserve calibration, species/PSD/reaction basis, ownership and solver tuning
unless the requested engineering change explicitly includes them.

## Authorised Isolated Learning

When the user explicitly authorises autonomous feature learning, that approval
may cover all SysCAD skills and native operations on a designated collection of
disposable fixtures, including copying, launch/load, attach, input changes,
solve, reports, native construction/configuration, save, close and recovery.
No feature is excluded solely by the package's ordinary human-handoff rules
within that scope. This exception takes precedence over default human-only
wording in topic guides and skills; it is not enabled merely by reading them.

Preserve source resources and unrelated open projects. Use documented or
otherwise verified native interfaces, stage one bounded experiment at a time,
capture its baseline and inspect its outcome before continuing. Native editing
is not permission to patch managed database/graphics files directly. Existing
helpers retain their actual command and instance restrictions; use a verified
separate workflow for unsupported features instead of disabling their checks.
Do not invent API support, bypass licensing or elevate without host permission.

Keep a durable experiment record with build/mode, fixture, hypothesis, command,
observed result, evidence level, recovery/final state and next test. Record
untested, failed and blocked features honestly. Broad learning approval is not
a claim that every feature was tested, and does not authorise production use,
external distribution or unrelated machine changes. A project's learning
authorisation belongs in its local records, not a standing portable grant.

## Proportionate Work

Start at the supplied file, question, tag or symptom. Read only enough project
context to decide the local behavior. Generic language questions need no model
inventory. Missing native access or solve permission does not block useful
source edits, explanations or static analysis.

Use automatic PGM reload where active. SysCAD does not reload while solving;
after stopping it can reload on regaining focus, next solve or Reload. Do not
start a solve merely to force reload. Do not reset persisted inputs to apply
source defaults or display changes.

## Live Readiness

For existing-instance operations, recheck the intended instance,
executable/build, current project and operation-specific stopped/idle state
before dispatch. For approved launch/load, first verify the executable and
target project, inspect existing sessions to avoid accidental duplicates, then
verify the resulting instance and loaded project before further operations.
Before close/exit or replacing the loaded project, reconcile unsaved work with
the approved save/discard decision. Cached approval is not
cached identity. A caption/PID alone does not prove the loaded absolute path;
state what was observed and what still needs confirmation. Serialize native
scripts. Existing-instance dispatch uses attach-only `--sendrequired`; do not
silently fall back to launching. The bundled runner/MCP remains attach-only
and does not implement lifecycle operations. Use a separately verified,
supported workflow for approved lifecycle steps or identify the missing
capability and request the human's action. Do not weaken helper checks to
force an unsupported operation through them.

For approved inputs, capture originals, review every value and prepare separate
recovery. Scripts abort on execution errors. A wrapper timeout does not cancel
SysCAD: reconcile before retrying or restoring, and do not overwrite newer
human edits with stale originals. Read-only reports must not execute imports
or arbitrary workbook macros.

## Evidence Levels

Report only what was actually checked: source/static, documented behavior,
native source loaded/compiled, live tag readback, solved/converged, and
saved/persisted. These are separate, not a mandatory sequence for every task.
An old FileState, sender exit, stopped solver or successful solve respectively
does not prove edited source loaded, script completed, convergence or saving.
Report process warnings and engineering acceptance separately from completion.

Saved databases are snapshots. Use SQLite URI `mode=ro` and query-only, schema
discovery and one consistent completed revision. Never save merely to inspect
current values; export live tags instead. Internal schemas are not a stable
vendor API. Keep project findings and runtime artifacts out of portable assets.

Instruction text, CLI flags and model-written approval records are not a hard
security boundary. Retain the host's tool approvals; do not enable global
auto-approval, autopilot or unrestricted execution to make this package work.