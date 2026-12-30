---
name: syscad-pgm-development
description: "Use when writing, editing or debugging SysCAD .pgm source: compiler errors, functions, includes, classes, lifecycle, units, persisted inputs, tag references and Access Window fields. Not Visual Basic or generic programming. For physical control design use syscad-model-development; for live reload or solve execution also use syscad-native-automation."
argument-hint: "PGM file, compiler message or requested source/interface change"
user-invocable: true
disable-model-invocation: false
---

# PGM Development

## Scope

- **Use for:** local PGM source and Access Window interface changes, including public-tag dependency checks.
- **Do not use for:** flowsheet construction, reaction syntax or implicit native execution. Use [model development](../syscad-model-development/SKILL.md) for engineering design and [native automation](../syscad-native-automation/SKILL.md) for approved live actions.
- **Inputs:** the source or compiler error and requested behavior; relevant includes, owners and consumers only as needed.
- **Prerequisites:** relevant source and bundled language/policy references; Python and a running SysCAD instance are not required for source work. Missing compiler access remains an explicit validation limit.
- **Effects:** requested plain-text edits only; native reload, solve and save need their separately scoped workflow and approvals.

## Procedure

Use [language](../../syscad/knowledge/01_PGM_Language.md),
[patterns](../../syscad/knowledge/08_PGM_Worked_Examples.md) and
[file safety](../../syscad/knowledge/13_File_Editing_Safety.md) as needed.
Follow [permissions](../../syscad/knowledge/ASSISTANT_POLICY.md) before changes.

Start at the named source or error. Find the deciding code, owning General
Controller and relevant include/call sites. Choose one local hypothesis and
the cheapest check that could disprove it; edit a small slice and check it.
For public interface changes, search PGM, PID/SetTag, reports and historian
consumers. An inaccessible file is an evidence gap, not proof of no consumers.

Preserve exact units, model tags, calibration and ownership. Use native PGM,
small classes and explicit lifecycle calls. Do not make scratch state a public
input. Source defaults do not migrate saved inputs; never reset all variables
for a display change. Treat UI preferences as choices, not compiler limits.

Allow automatic reload while stopped. Do not solve merely to finish an edit.
Static syntax/reference checks are useful but not a native compiler. When
native validation is requested, establish changed-source loading and exact
messages/new tags; test process behavior only within approved solve/input scope.
Do not assume an SSC solve proves a modified PGM reloaded. If a new diagnostic
tag is unresolved while FileState remains OK, verify the exact owning source
path and compare approved explicit reload with automatic reload before changing
the tag path or resetting variables. A newly resolved field proves loading;
its expected updated value after execution is separate evidence.

## Interface And Ownership Checks

- Keep operating inputs, primary results and actionable health visible. Use stopped-only inputs, More for secondary diagnostics and conditional concealment deliberately; hidden fields and Show Concealed are separate mechanisms.
- Do not reset persisted inputs for display changes. Source defaults do not migrate saved values; any migration needs an explicit mapping and authorised intent.
- When removing fields, search all includes, owners, PID/SetTag records, reports and historian configuration; remove stale initialization but retain independent interlocks such as expected equipment counts.
- Keep classes data-driven with explicit rosters or verified selectors. Do not replace a failing query with plant-specific hard-coded membership without diagnosing it; use [inspection diagnostics](../syscad-project-inspector/SKILL.md) for live TagSelect evidence.

## Result

Return the change, affected files/tags, checks actually performed and remaining
runtime uncertainty. Keep plant findings outside portable guidance.