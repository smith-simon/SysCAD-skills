---
name: syscad-knowledge-check
description: "Use when answering general SysCAD questions, defining unfamiliar SysCAD terminology, finding official documentation or choosing a SysCAD workflow. Covers ProBal, Dynamic and PGM reference lookup. Not for unrelated software or engineering questions; use a task-specific SysCAD skill directly when the task is already clear."
argument-hint: "SysCAD term, question or documentation topic"
user-invocable: true
disable-model-invocation: false
---

# SysCAD Knowledge Routing

## Scope

- **Use for:** reference lookup and routing an unclear SysCAD request; no project or native instance is required.
- **Do not use for:** a mandatory preliminary audit before every SysCAD task, or unrelated applications with similar file extensions.
- **Inputs:** the user's term or question; build and ProBal/Dynamic mode only when the answer depends on them.
- **Prerequisites:** the bundled knowledge and policy; no Python, framework service or peer assistant. If current help is unavailable, use scoped local evidence and state its limits.
- **Effects:** reference lookup only; routing or a handoff grants no file-edit or native-operation authority.

## Procedure

Read the relevant row of [the index](../../syscad/knowledge/00_README.md), then
only that topic or task skill. Follow [permissions](../../syscad/knowledge/ASSISTANT_POLICY.md).
Generic questions need no open project, database or Windows tooling.

For a supplied source file, start there and in its nearest owner/callers. For
saved unit or configuration questions use [inspection](../syscad-project-inspector/SKILL.md).
For current unsaved values use [native automation](../syscad-native-automation/SKILL.md).
Do not confuse saved build/state, current live state and generic examples.

Use official help for build-sensitive signatures, units and model methods.
Separate documentary evidence from native-tested behavior and user preferences.
When web or native access is unavailable, give useful bounded advice and name
the uncertainty. Never invent a property path to fill missing evidence.

Resolve resources relative to this skill, not a personal folder or shell cwd.
The package does not require a global skill. If both copies are discovered,
report the conflict; do not silently alter the user's profile.

## Result

Give the focused answer, relevant references or next skill, mode/build
applicability, evidence classification and remaining uncertainty. Treat prior
AI reviews as leads to verify, not inherited facts. Keep project findings in
the project's own records. Do not load the entire library or every skill.