---
name: syscad-screenshot
description: "Use when visually observing an existing SysCAD window: Access Window fields, More/concealed rows, flowsheet appearance, solve progress or message tabs using a DPI-aware screenshot. Observation only, no clicks or construction. Not a general desktop capture skill; full desktop capture requires an explicit user request."
argument-hint: "SysCAD window, field, message or visual state to inspect"
user-invocable: true
disable-model-invocation: false
---

# SysCAD Screenshot

## Scope

- **Use for:** selected SysCAD-window screenshots and visual verification of the existing UI.
- **Do not use for:** exact numeric/tag validation, UI control or flowsheet construction. Use [native automation](../syscad-native-automation/SKILL.md) for live values and [model development](../syscad-model-development/SKILL.md) for construction specifications.
- **Inputs:** the requested visual state and intended instance; discover current window identity rather than reusing old handles.
- **Prerequisites:** an existing visible SysCAD window and the optional [screenshot helper environment](../../syscad/INSTALL.md). Resolve scripts relative to this skill; examples assume the installation workspace root. If capture is unavailable, request a user-supplied image or describe the observation gap.
- **Effects:** local PNG/metadata creation and observation only; no clicks, activation, model changes or desktop capture without its explicit request.

Follow [shared authority](../../syscad/knowledge/ASSISTANT_POLICY.md) and preserve
host permissions. Capture only the selected window unless desktop capture was
explicitly requested.

Use screenshots for observation, not precise data exchange or proof that an
input is writable. Prefer native CSV for exact values. A human performs all
flowsheet construction; this helper has no input, click or COM functions.

## Procedure

1. Discover current visible SysCAD windows:

   ```shell
  ./.venv/Scripts/python.exe .github/skills/syscad-screenshot/scripts/capture_syscad.py --list
   ```

2. Choose the intended process/window from the returned executable, PID,
   handle and title. Do not reuse old handles or infer identity from a caption
   substring with assumed whitespace. Confirm the loaded project in SysCAD.
3. Capture a selected window to a new PNG path:

   ```shell
  ./.venv/Scripts/python.exe .github/skills/syscad-screenshot/scripts/capture_syscad.py --pid PID --hwnd HWND --output LogOutputs/inspection.png
   ```

   Replace `PID`/`HWND` with discovered numbers. `--foreground` selects the
   foreground window only if it is a visible SysCAD window. It does not move
   focus. With no selector, exactly one visible SysCAD window is required.
4. Open the PNG with the image-view tool. Confirm correct project/window,
   legible content, complete bounds and absence of blank/clipped rendering.
   Inspect the adjacent JSON metadata for identity, size, time and backend.
5. Interpret what is visible with the actual selected method and state.
   More and Show Concealed are different controls. Greyed fields while running
   do not prove external tag-write rejection; a screenshot is not a save.

## Privacy And Limitations

- Default capture is the selected SysCAD window via `PrintWindow`. No desktop
  fallback, restore, move, click, activation or automatic solve is performed.
- A full desktop can include unrelated or sensitive applications. Use
  `--desktop --output ...` **only after an explicit user request for desktop
  capture**. Review the image before sharing; prefer a selected window.
- Minimised windows, failed rendering and uniformly blank images are refused.
  Other partial/clipped render failures still need visual inspection. Ask the
  user to reveal the desired tab/dialog if necessary.
- Capture may be unavailable on a locked/remote session or mismatched privilege
  boundary. Do not elevate or force foreground as a fallback.
- Windows and the pinned screenshot helper dependencies are required. On first
  capture use, verify the selected interpreter and task-required imports, not
  every feature during setup. Diagnose failures and manage approved repairs. Follow
  [optional setup](../../syscad/INSTALL.md); obtain approval before adding
  missing packages to the project `.venv`.
- Output includes project/title data. Keep evidence local to the authorised
  task, not in the portable skill or a public repository by default.

## Result

Return the image path and observed state, identity/DPI and visibility limits,
and anything the human must reveal. Distinguish visual evidence from tag
writability, solved engineering acceptance or saved persistence.

## Verification

A live capture plus image inspection is required to validate
rendering on a particular desktop/DPI setup. See
[safe automation](../../syscad/knowledge/07_COM_Automation.md) for message and
solver-state interpretation.