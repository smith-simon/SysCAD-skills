---
name: syscad-project-inspector
description: "Use when inspecting saved SysCAD .spf project facts: Project.spj, read-only ModelData.db3, configured CFG, unit/link inventories, species/PSD basis and controller records. Explains saved settings without Excel. Not a generic SQLite inspector or proof of current unsaved state; use syscad-native-automation for live values."
argument-hint: "Project path, model tag or saved-state audit question"
user-invocable: true
disable-model-invocation: false
---

# SysCAD Project Inspector

## Scope

- **Use for:** targeted saved-project inspection or an explicitly requested inventory/audit.
- **Do not use for:** unrelated databases, obligatory audits before source edits, or direct persistence changes. Use [knowledge routing](../syscad-knowledge-check/SKILL.md) for generic questions.
- **Inputs:** project location and the question/tag; identify the exact configured dependencies, saved revision and mode rather than assuming them.
- **Prerequisites:** readable saved files and Python's standard library for the optional inspector. Without Python, inspect available text evidence and report database facts as unverified; see [helper setup](../../syscad/INSTALL.md).
- **Effects:** read-only inspection and requested local findings; no database writes, implicit save or live dispatch.

Use this skill when saved project facts matter. Generic explanations and local
source edits need no database audit. Follow [permissions](../../syscad/knowledge/ASSISTANT_POLICY.md).

## Procedure

Resolve the helper relative to this skill and use an explicit project root. The
examples assume the terminal is at the bundle's workspace root; do not assume
that root is also the selected `.spf` project in a multi-project workspace.

1. Locate `Project.spj`; its containing `.spf` directory is the project root.
2. Run [inspect_syscad_project.py](./scripts/inspect_syscad_project.py) from the workspace:

   ```shell
   ./.venv/Scripts/python.exe .github/skills/syscad-project-inspector/scripts/inspect_syscad_project.py --root .
   ```

3. For one unit's complete saved class-table record, use its exact tag:

   ```shell
   ./.venv/Scripts/python.exe .github/skills/syscad-project-inspector/scripts/inspect_syscad_project.py --root . --model UNIT_TAG
   ```

4. Read only the relevant topic from [the knowledge index](../../syscad/knowledge/00_README.md).
5. Inspect `Controls/*.pgm`, PID/SetTag records, and tag references before declaring a saved value to be the effective operating input. Native command-script CSV is the preferred next step for live values; COM attachment is optional and may be unavailable.
6. State evidence and limitations. Separate:
   - project-wide configuration from per-unit configuration;
   - user inputs from calculated outputs;
   - saved values from live or unsaved values;
   - direct settings from controller-driven settings.

## Live Diagnostic Escalation

- Start with the first failed live intermediate flag, count, method index, or tag-resolution result. A downstream configuration error is a summary, not usually the root cause.
- For PGM `TagSelect`, record `Exec()`, `GetLen()`, `StatusString()`, and `CriteriaString()`. Successful execution with zero matches is different from invalid criteria.
- Confirm expensive `TagSelect` calls run only in initialization or another deliberate trigger, not on every solver iteration.
- Reproduce unexpected TagSelect criteria in SysCAD Find on the installed build. External regex or database matching can verify intended membership, but cannot prove SysCAD query-engine behavior.
- Read dropdowns as numeric values unless the live tag is demonstrably string-valued. Validate the numeric index against the selected display option.
- Compare source defaults with persisted live controller values after reload; existing instances may retain prior values.
- Confirm that selection counts and actual values are plausible before enabling grouped writes.

## Database Interpretation

- Open `ModelData.db3` only with SQLite URI `mode=ro`; the supplied script also enables `PRAGMA query_only`.
- Use the highest revision in `$Revisions` whose model and connection states are both `Done`.
- No completed revision or an unsupported schema stops database inference, not all inspection. The bundled tool returns partial project/CFG evidence with explicit gaps; it never falls back to the maximum incomplete revision or reports unavailable data as an empty model.
- `Solve()` does not refresh the database. A completed native save is required; record save time, revision and whether live identity was verified. Do not save an unaccepted case just to obtain current database data; export live tags instead.
- Old revisions may be pruned. Back up before changes and compare against that baseline; missing historical rows do not establish topology changes.
- Use one SQLite read transaction for related queries. Preserve port-qualified `$Connects` endpoints when tracing links. Do not invent live tag paths by flattening table/column names.
- `$Models` maps each saved tag to a model class. The table named by `Class` usually stores that model's record at the same `RevNo`.
- Linked submodels can occupy separate tables and may be referenced through encoded values such as `<<TableName>>`; follow them only as needed.
- Table and column names are internal persistence details, not a stable public API. Never assume the same schema across SysCAD builds.
- Inspect schema with SQLite metadata before querying revision-state or class-table columns; do not carry column names from another project or build without verification.
- A column name or stored value does not expose Access Window colour/status. Confirm input, output, and controller status in live SysCAD when consequential.

## Configuration Interpretation

- `Project.spj` identifies the last-saved build, solver mode and configured CFG path, not necessarily the current live build.
- Resolve `$Prj`, `$PrjFiles` and relative paths from the project location. Do not substitute another matching filename if the configured path is absent. Unresolved environment tokens require the native Environment List.
- The CFG defines project-wide species selection, model libraries, enabled models, PSD definitions, physical limits, and property methods.
- A selected model in the CFG is available to use; it does not prove that an instance exists.
- A species `.db3` supplies species definitions. A project `SpeciesData.ini` may extend or override local data; verify precedence in SysCAD/SDB Editor for the installed build before changing it.
- `Options.CopyBlockData.ini` is copied-block/template state, not authoritative evidence of live unit settings.

## Safe Escalation

Use the [native automation skill](../syscad-native-automation/SKILL.md) for live CSV/conditions, and the [screenshot skill](../syscad-screenshot/SKILL.md) for the Access Window or messages. A saved value, label or screenshot alone cannot establish writability. Never convert inspection into a write or implicit save.

Human-only flowsheet construction includes creating, replacing, deleting or reconnecting units/links and changing structural submodels/graphics. Provide a specification and request the human's action. Use no construction APIs or direct persistence edits. Do not launch a new COM instance if attach-only access fails.

After a PGM interface change, search all includes, instances, and external member references. Remove stale initialization for fields that no longer control behavior, while preserving independent validation fields such as expected equipment counts.

Keep shared classes project-agnostic where practical. Treat a move from configurable selection to embedded site-specific membership as an architectural change requiring explicit justification, not as the default response to an unexplained live query result.

## Result

Report the requested facts, source paths, saved build/mode/revision, controller
ownership caveats and evidence gaps. Clearly label anything not checked live.
Keep project-specific findings in the target project's records.

