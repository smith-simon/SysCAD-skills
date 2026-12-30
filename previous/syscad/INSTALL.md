# Install And Configure SysCAD Assistance

## Copy Into A Project

Merge this repository's `.github` folder into the target project. Copy `syscad/`
and all `syscad-*` folders under `skills/` together. No build, manifest, framework
service or other assistant is needed. Preserve unrelated instructions, skills and
settings. Review collisions before replacing local edits; use Git or a backup
for updates and rollback. Remove only explicitly reviewed obsolete owned files.

Knowledge and source guidance work without Python or SysCAD. Executable helpers
use the target project's root `.venv`, shared with its other Python work. Paths
are resolved from the installed helper, not the terminal directory. Explicitly
select the target in multi-root workspaces. No assistant settings file or profile
environment is required, and no existing legacy environment/settings are migrated.

## Setup

The assistant manages approved commands and repairs; ask the user only for
decisions, approvals or user-only interactions. Follow [policy](knowledge/ASSISTANT_POLICY.md).
Before creating an environment, review tracked files and merge `/.venv/` into the
project's ignore rules with approval. Never untrack project files implicitly.

Locate an approved 64-bit Python 3.13 interpreter on Windows. This is the supported
helper setup baseline, not a requirement for using the knowledge. Obtain missing
Python through approved supplier/software-centre installation with consent.
With approval for environment creation and missing packages, run:

```powershell
py -3.13 .github/syscad/scripts/configure.py --setup --agent --approve-install
```

Setup creates `.venv` only if absent, checks the existing environment, and installs
missing dependencies. All helper groups are included by default. `--groups` may
limit an explicitly scoped request to `saved`, `native`, `screenshot` or `mcp`.
[Runtime requirements](requirements-runtime.txt) own package versions, and
[configure.py](scripts/configure.py) owns group membership.

Existing installed distributions are constrained during installation; setup never
silently upgrades/downgrades them. Conflicts require an explicit project dependency
decision, not a second environment or blind reinstall. Incomplete/incompatible
environments are refused, not overwritten. An unchanged ready rerun installs
nothing and writes no configuration. Partial package failures remain reported
blockers; do not silently drop groups or claim installation succeeded.

Setup never launches SysCAD/Excel, probes licences, attaches to a model, runs
feature smoke tests, solves, saves, registers COM, enables MCP or edits VS Code
settings. Local package checks do not prove native readiness.

## Native Prerequisites

Saved inspection needs supplied readable project files. Native automation and
screenshots need the intended installed SysCAD application on Windows; Excel
exports additionally need Excel when that workflow is requested. Helper setup
needs no credentials. Keep licence/sign-in secrets in trusted application UI.

For missing software, identify the installed version/bitness and use the approved
software-centre or supplier route with specific consent. The user handles licences,
elevation and restart prompts. Do not upgrade working applications, guess package
IDs, change COM registration or launch a model just to obtain a green setup status.

## Optional MCP

[mcp.json.example](mcp.json.example) is an inert template using the project `.venv`.
Preview an additive merge into the host configuration and obtain approval before
enabling it. Preserve unrelated servers; never enable tool auto-approval. In a
multi-root host, confirm `${workspaceFolder}` resolves to the installed target.
MCP is optional; the same native scripts can be used directly.

## First Use And Recovery

For a relevant task or explicit diagnosis, check only the needed group:

```powershell
.\.venv\Scripts\python.exe .github/syscad/scripts/configure.py --doctor --groups native
```

Doctor dispatches to the project interpreter and checks platform, bitness, Python
and package metadata only. It never contacts SysCAD. Saved inspection and knowledge
work must not trigger live checks. For native work verify the intended instance,
project and stopped/idle state as specified by policy and the relevant skill.

Run helpers with `.venv/Scripts/python.exe` explicitly. Configure notebook kernels
to the same environment when using them. Diagnose actual task failures and retry
only within approved scope. Never delete/recreate the project environment, alter
shared settings, launch, solve or save as an automatic repair. Old profile settings
and environments are left untouched; review them separately before removal.

Report installation status separately from native/host checks not yet performed.
Fresh-session Copilot discovery, live execution, compilation, convergence and
saved persistence are distinct evidence levels.