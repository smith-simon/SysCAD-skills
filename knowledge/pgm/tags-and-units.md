# PGM Tags and Units

## Model Tags

Every variable in SysCAD has a **tag** — a unique dot-separated string identifying the model and property:

```
ModelName.PropertyName (units)
```

Examples:
```
Tank1.Qo.Qm (t/h)           ; mass flow out of Tank1
Crusher1.P80 (mm)            ; P80 of Crusher1 product
PGM_Controller.MyVariable    ; variable declared in a PGM
```

**Key rules:**
- Preserve exact names and case from the live model; do not assume another API's matching rules
- Units (in parentheses) are part of the tag string when used in PGM `GetTag` / `SetTag`
- Spaces in the tag string must be included exactly as shown in SysCAD

→ Reference: https://help.syscad.net/Model_Tags

---

## Engineering Units, Ranges & Initial Values
Declared inline after the variable name: `Double FlowRate*("Qm","t/h")`
- First argument: **unit family** code (e.g. `"Qm"` = mass flow). This must be a valid SysCAD family or the file fails to load.
- Second argument: units of the numeric value **inside the PGM**, independently of the Access Window display (e.g. `"t/h"`, `"%"`, `"mm"`).
- Optional **valid range** `<min,max>` and **initial value** `<<value>>` can be appended (order: units, then `<<init>>`, then `<min,max>`):
```
Real ReactionTempReqd*("T","C")<<80>><40,120>   ; init 80, valid 40..120
CheckBox eStop*<<0>>                            ; init unticked (from real project code)
```

## Engineering Unit Families (common)
Use [Declaring Variables](https://help.syscad.net/Declaring_Variables) and the
[Conversion List Table](https://help.syscad.net/Conversion_List_Table), or copy
the declaration from SysCAD. Family and conversion are different strings;
unit spelling and case matter. Selected documented families are `Qm` (mass
flow), `Qv` (volume flow), `Rho` (density), `Conc` (concentration) and `Pwr`
(power). Do not guess particle-size, temperature or dimensionless conversions
from labels in another application.

## Tag Access — Full Syntax
```
; --- Modern syntax: brackets do everything (read and write, static or dynamic) ---
Variable = ["ModelName.PropertyName"]                    ; read, no unit conversion
Variable = ["ModelName.PropertyName (units)"]            ; read with unit conversion
["ModelName.PropertyName (units)"] = Variable            ; write with unit conversion

; --- Dynamic (runtime-built) tag: build the string with Concatenate inside [ ] ---
Variable = [Concatenate("Model", IntToStr(Index), ".Qm (t/h)")]
[Concatenate(prefix, ".Speed.Run")] = 1

; --- String-valued tags ---
Name = [str "ModelName.SomeStringProp"]                  ; read a string tag
[str "ModelName.SomeStringProp"] = "Text"                ; write a string tag

; --- Older function forms (still valid, but [ ] is now preferred) ---
Variable = GetTag("ModelName.PropertyName (units)")
SetTag("ModelName.PropertyName (units)", Value)
Variable = GetDynTag(TagStringExpr)                      ; runtime-built path
SetDynTag(TagStringExpr, Value)
Name     = GetDynStrTag(TagStringExpr)                   ; runtime-built string read

; --- Schematic pipe outlet examples; copy actual paths from the model ---
TotalFlow  = ["StreamName.Qo.Qm (t/h)"]
SolidsFlow = ["StreamName.Qo.SQm (t/h)"]
LiquidFlow = ["StreamName.Qo.LQm (t/h)"]
```

> **Old vs new tag syntax:** `GetTag`/`SetTag` are checked once at solve start; `GetDynTag`/`SetDynTag` build and check the tag at runtime (needed when the path is composed with `Concatenate`). Per the wiki these separate functions are now legacy — the bracket `[ ]` form handles both cases. There is no `TagExists()` function, but Build 139 supports `DynTagExists(string)`, which returns 1 when the full dynamic tag exists and 0 otherwise. Use it before optional dynamic reads or writes.
