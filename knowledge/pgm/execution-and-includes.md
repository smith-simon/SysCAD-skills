# PGM Execution and Includes

## Include Files
```
>>IncludeFileName.pgm
```
The include line must contain only the include directive and filename, without
an inline comment. See [include syntax](https://help.syscad.net/PGM_Programming_and_Conventions#Include_Files).
Include filenames do not support `$` path tokens.
The included file must NOT contain a `$` (EOF marker) — only the main file has `$` or `EndFile`.

Build 139 expands an include at its exact position and resolves referenced
symbols in declaration order. A self-contained include that only defines a
class or enum should come before declarations that use that type. An include
that contains executable file-body code or class methods referring to external
globals requires those dependencies to be declared before `>>`. This gives the
safe order:

1. Declare globals needed by executable code inside the include, if any.
2. Include the class or enum definition with `>> Class_File.pgm`.
3. Declare instances and variables that use the included type.

Keep self-contained definitions before their use. For includes depending on
external globals, inspect the actual declaration order and compiler diagnostic;
do not prescribe one include order for all projects.

## Trigger Subroutines (execution lifecycle)
The modern General Controller provides these four lifecycle triggers. Do not
generalize this table to Model Procedures or legacy PGM formats. Per-iteration
logic goes in the file body.

| Subroutine | When it runs |
|-----------|-------------|
| `InitialisePreStart()` | Once on solve start, before `PreStart` |
| `PreStart()` | Once on solve start; apply approved method/options changes needed before initialization |
| `InitialiseSolution()` | Once on solve start after `PreStart`; initialize calculation state as required |
| *(file body — no keyword)* | **Once every iteration** — all per-iteration process logic goes here |
| `TerminateSolution()` | Once when the solver stops |

> `Exec()` is **not** a file-level trigger. It is only a conventional name for a class sub that you call yourself. (`OnInitialise()`/`OnTerminate()` are deprecated 9.2 names — do not use them.)

## Classes
Classes are the main reuse mechanism. Inside a class, `ClassTag()` returns the instance's tag name and `ClassName()` the class name — use `ClassTag()` to build tag paths so one class definition drives many instances. Class subs (`Init`, `Exec`, `PreSt`, …) are **not** auto-run; call them from the file body or a trigger sub. Display keywords: `ClassAsTextLabel`, `ClassAsGroup`, `ClassAsPageLabel`, `ClassGrid`.

```
Class MyClassName
    Double Param1*("Qm","t/h")
    Double Result1@("Qm","t/h")

    ; A Function with typed parameters (no "As"); return with Return; close with EndFunct
    Function Scale(Double x, Double k)
        Return x * k
    EndFunct

    Sub Exec()
        Result1 = Scale(Param1, 2)
    EndSub
EndClass

; Declare instances (comma-separated):
MyClassName Instance1, Instance2

; ...then drive them from the file body / a trigger sub:
Instance1.Exec()
Instance2.Exec()
```

> Trace a class definition, its instances and its explicit lifecycle calls in the current project's `Controls/` folder. Example names in this guide are schematic, not guaranteed project files.

## Source Loading
Changed PGM is not reloaded while solving. After stopping, SysCAD can reload it
when regaining focus, at the next solve or through Reload. Do not force a solve
or explicit reload merely to finish a source edit. When claiming native
validation, confirm the changed source loaded and inspect relevant messages;
an editor save or old FileState alone is insufficient.

---

## Final reporting

Execution order between controllers can cause a one-solve lag when one
controller reads another's termination-only output. Verify the actual order or
read final native boundary values. The observation on 139.37088 is not a test
of 139.37100. A class method such as `ReadFinal()` executes only when its
owner calls it.
