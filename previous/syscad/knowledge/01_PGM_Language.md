# PGM Language Reference

Navigation: [Main Page](https://help.syscad.net/Main_Page) → [PGMs](https://help.syscad.net/PGMs)

## What is PGM?

PGM (Programmable Module) is SysCAD's built-in scripting language. It runs inside the **General Controller** model and is used to:
- Perform custom calculations and set model tags
- Implement plant control logic (ratios, setpoints, scheduling)
- Define reusable classes that appear as structured data in the access window
- Read available model tags and write existing writable inputs within the approved task

Files are plain text (`.pgm`) edited in any text editor; VS Code or Notepad++ with colour syntax is recommended.

PGM is SysCAD's own language, not VBA. Keywords, variable names and function
names are case-insensitive; engineering units and species literals are not.
Use the official [language conventions](https://help.syscad.net/PGM_Programming_and_Conventions)
and nearby working source. These examples are documentary references, not
native-compiled fixtures; see the [evidence record](EVIDENCE.md).

## How PGM Executes

The General Controller runs the PGM as follows (see https://help.syscad.net/General_Controller#PGM_Execution):
1. On solve start, the optional trigger subs run **once**, in order: `InitialisePreStart()`, `PreStart()`, `InitialiseSolution()`.
2. **All top-level (non-sub) code runs once every iteration.** If the project solves for 5 iterations, the body runs 5 times. There is **no** `Exec()` trigger at file level — put per-iteration logic in the file body (or call your own subs from it).
3. On solve stop, `TerminateSolution()` runs once.

Classes may define their own `Init()` and `Exec()` subs, but these are ordinary subs that you must **call explicitly** from the file body / trigger subs — they are not invoked automatically.

---

## VB → PGM Translation (read this first)

| If you would write (VB/VBA) | In PGM write instead |
|---|---|
| `If x > 0 Then … End If` | `If (x > 0) … EndIf` (no `Then`) |
| `ElseIf`, `Else` | `ElseIf`, `Else` (block ends with `EndIf`) |
| `Sub Foo() … End Sub` | `Sub Foo() … EndSub` |
| `Function F() As Double … End Function` | `Function F(Double a) … Return x … EndFunct` |
| `Dim v As Double` | `Double v` (declare with the type keyword; no `Dim`/`As`) |
| `While c … Wend` | `While (c) … EndWhile` |
| `For i = 1 To n … Next i` | **not supported** — use `While`, or class `ForEach…` macros |
| `Select Case … End Select` | **not supported** — use `If / ElseIf / Else / EndIf` |
| `IIf(c, a, b)` | `iif(c, a, b)` (case-insensitive); strings: `iifStr(...)` |
| `a & b` (string concat) | `Concatenate(a, b)` or `StrCat(a, b)` |
| `Len(s)` | `StrLen(s)` |
| `UCase(s)` / `LCase(s)` | `StrUpr(s)` / `StrLwr(s)` |
| `Sqr(x)` | `Sqrt(x)` |
| `Log(x)` (natural log) | `Ln(x)` — note `Log(x)` in PGM is log**10** |
| `x ^ 2` | `x ^ 2` or `Pow(x, 2)` |
| `Format(x, "0.00")` | `FltStr(x, 2, 0)`; unformatted: `FltToStr(x)` |
| `MsgBox("…")` | Legacy alias for `LogNote`; prefer `LogNote/LogWarning/LogError` |
| `Call Foo()` | `Foo()` (call directly) |
| `x = y` comparison in `If` | `==` for equality (e.g. `If (mode == 1)`) |
| `y = -x` | Unary minus is listed in the native operator reference; preserve working expressions |

---

## Language Quick-Reference

### Data Types
| Type | Keyword(s) | Notes |
|------|-----------|-------|
| Real (float) | `Real`, `Double` | Default numeric type |
| Integer | `Integer`, `Long`, `Byte` | Whole numbers |
| Boolean | `Bit`, `Bool`, `CheckBox` | 0/1. `Bit`/`Bool` plain; `CheckBox` renders as a tick box. Real project code uses `Bool` |
| String | `Str`, `String` | Text |
| Constant | `Const` | Read-only value |
| Enumeration | `Enum`, `DropList`, `EnumDropList` | Named integer values; DropList renders as a dropdown |
| Multi-line text | `Memo` | Editable text block |

### Variable Status Modifiers
Appended directly after the variable name:
| Modifier | Meaning |
|---------|---------|
| `*` | Read/write (white background in access window) |
| `@` | Read-only / calculated output (grey background) |
| `**` | Concealed read/write |
| `@@` | Concealed read-only |

> **Build 139 class-instance restriction:** these modifiers apply to scalar
> variables, not class instances. Predefined collections are classes, so write
> `Array values`, not `Array values@@`. A modifier after an `Array`, `StrArray`,
> `Matrix`, or user-defined class instance causes build error 131: "Cannot
> follow a class instance with *, @, ( or <."

### Engineering Units, Ranges & Initial Values
Declared inline after the variable name: `Double FlowRate*("Qm","t/h")`
- First argument: **unit family** code (e.g. `"Qm"` = mass flow). This must be a valid SysCAD family or the file fails to load.
- Second argument: units of the numeric value **inside the PGM**, independently of the Access Window display (e.g. `"t/h"`, `"%"`, `"mm"`).
- Optional **valid range** `<min,max>` and **initial value** `<<value>>` can be appended (order: units, then `<<init>>`, then `<min,max>`):
```
Real ReactionTempReqd*("T","C")<<80>><40,120>   ; init 80, valid 40..120
CheckBox eStop*<<0>>                            ; init unticked (from real project code)
```

### Tag Access (Reading and Writing Model Tags)
```
; Read a tag
Variable = ["ModelTag.PropertyName (units)"]
Variable = GetTag("ModelTag.PropertyName (units)")

; Write a tag
["ModelTag.PropertyName (units)"] = Variable
SetTag("ModelTag.PropertyName (units)", Value)

; Dynamic (runtime string-built) tag access
Variable = GetDynTag(StringExpression)
SetDynTag(StringExpression, Value)
```

### Include Files
```
>>IncludeFileName.pgm
```
The include line must contain only the include directive and filename, without
an inline comment. See [include syntax](https://help.syscad.net/PGM_Programming_and_Conventions#Include_Files).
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

### Trigger Subroutines (execution lifecycle)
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

### Formatting Keywords (access window layout)
```
PageLabel("Tab Name")     ; creates a new tab in the access window
TextLabel(, "Section")    ; adds a section heading
TextBreak                 ; blank line spacer
```

`PageLabel` order controls Access Window tab order, not execution order. Tabs and their declarations may be rearranged after all required class includes, provided each type is included before its instances and every instance remains declared before lifecycle or file-body code refers to it. Runtime order remains the explicit order of calls in the trigger subs and file body.

### Classes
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

### Enums / DropLists
```
EnumDropList Mode{Manual, Auto, Constraint}   ; inline enum -> named integers 0,1,2
Mode PlantMode*                                ; a variable of that enum type (dropdown in access window)
If (PlantMode == Auto)                         ; compare against the named value
    ; ...
EndIf
```

### Arrays and TagSelect
```
Array MyArray             ; dynamic array for collecting tag values
TagSelect TS_MyStream     ; selects a stream tag for read access
```

---

## Full Language Reference

### Variable Status Modifiers
| Modifier | External interface | Assignable by owning PGM | Notes |
|---------|--------------------|--------------------------|-------|
| `*` | Editable input | Yes | Normal user input; existing saved values are retained on reload |
| `@` | Read-only result | Yes | Read-only applies to external callers, not the owning PGM |
| `**` | Concealed input | Yes | Public editable input, visible with Show Concealed; not private scratch storage |
| `@@` | Concealed result | Yes | Calculated result, normally absent from the Access Window |
| *(none, no display options)* | Internal variable | Yes | Not a public input or external tag |

Declaration options `{s}` / `{stopped}` restrict external input editing to a stopped solver. `{h}` / `{hidden}` places a field behind **More**, unlike a concealed field. `{help("...")}` adds native field help. For example:

```pgm
Double Feed_Rate*{s}("Qm", "t/h")<0,100000>
Double Actual_Demand@{h,help("Native demand command, not measured flow")}("Qm", "t/h")
```

These options are documented in the declaration reference; this package does
not certify their native behavior on every build. A source default `<<value>>`
does not migrate an existing saved input. Do not reset all inputs for a display
change. Check More and Show Concealed separately when UI validation is relevant.

Reference: https://help.syscad.net/Declaring_Variables

### Selected Data Types
| Type | Keyword | Notes |
|------|---------|-------|
| `Real` / `Double` | `Real`, `Double` | Float; default numeric type; use for all process quantities |
| `Integer` / `Long` | `Integer`, `Long` | Whole numbers (indices, counters, enum values) |
| `Byte` | `Byte` | Small non-negative integer; rarely needed |
| `Bit` / `Bool` / `CheckBox` | `Bit`, `Bool`, `CheckBox` | Boolean 0/1. `Bit`/`Bool` = plain; `CheckBox` = tick box in access window. Real code uses `Bool` |
| `Str` / `String` | `Str`, `String` | Text string |
| `Const` | `Const` | Compile-time constant; cannot be reassigned |
| `Enum` / `DropList` / `EnumDropList` | `Enum`, `DropList`, `EnumDropList` | Named integer values; `EnumDropList Name{A,B,C}` defines inline |
| `Memo` | `Memo` | Multi-line editable text block (not used in calculations) |
| `Array` / `StrArray` / `Matrix` | `Array`, `StrArray`, `Matrix` | Predefined collection classes (see below) |

### Engineering Unit Families (common)
Use [Declaring Variables](https://help.syscad.net/Declaring_Variables) and the
[Conversion List Table](https://help.syscad.net/Conversion_List_Table), or copy
the declaration from SysCAD. Family and conversion are different strings;
unit spelling and case matter. Selected documented families are `Qm` (mass
flow), `Qv` (volume flow), `Rho` (density), `Conc` (concentration) and `Pwr`
(power). Do not guess particle-size, temperature or dimensionless conversions
from labels in another application.

### Tag Access — Full Syntax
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

### Control Flow
```
; --- If / ElseIf / Else  (NOTE: no "Then"; block closes with EndIf) ---
If (Condition)
    ; ...
ElseIf (OtherCondition)
    ; ...
Else
    ; ...
EndIf

; --- Equality uses ==  ---
If (Mode == 1)
    ; ...
EndIf

; --- While loop  (closes with EndWhile) ---
While (Condition)
    ; ...
EndWhile

; --- Inline conditional (ternary) ---
MaxVal = iif(a > b, a, b)          ; numeric
Label  = iifStr(ok, "OK", "BAD")   ; string

; --- Return a result from a Function ---
Return Result
```
The documented Sub syntax does not support Return. Use conditional blocks
inside a Sub; see [Defining a Subroutine](https://help.syscad.net/Defining_a_Subroutine).

> There is **no** `For…Next`, no `Select Case`, and no `Exit Sub`. To iterate a fixed count, use a `While` loop with your own counter, or the class `ForEach…` macros (see Classes). To branch on many values, chain `If / ElseIf`.

### Mathematical and Logical Operations
```
; Arithmetic
Result = A + B
Result = A - B
Result = A * B
Result = A / B
Result = A ^ 2         ; power; Pow(A, 2) is also available
Result = Abs(A)
Result = Sqrt(A)        ; square root        -- NOT Sqr
Result = Cbrt(A)        ; cube root
Result = Ln(A)          ; NATURAL log         -- NOT Log
Result = Log(A)         ; log base 10
Result = Exp(A)
Result = Trunc(A)       ; truncate toward zero (also Floor, Ceil)
Result = Round(A)       ; nearest integer (also RoundTo, RoundUp)
Result = Mod(A, B)      ; modulo ; Div(A,B) integer divide

; Native Min / Max / Range  (these DO exist — do not emulate with iif)
MaxVal = Max(A, B)
MinVal = Min(A, B)
Clamped = Range(Lo, X, Hi)   ; clamp X to [Lo, Hi]

; Logical operators (AND OR NOT — commonly written upper-case in project code)
If (A > 0 AND B > 0)  ; ...
If (A > 0 OR B > 0)   ; ...
If (NOT Flag)         ; ...

; String operations
S  = Concatenate("Prefix", VariableName)   ; concatenation -- NOT &
N  = StrLen(S)                              ; length        -- NOT Len
S2 = Mid(S, 2, 4)                           ; substring (also Left, Right)
S3 = StrUpr(S)                              ; upper case    -- NOT UCase
Txt = FltStr(Value, 2, 0)                   ; fixed precision, no minimum width
```

### Selected Built-In SysCAD Functions
```
; --- Tag access ---
["Tag"]  /  ["Tag (units)"]              ; read/write (preferred modern form)
GetTag(TagPath) / SetTag(TagPath, Value)  ; legacy function form
GetDynTag(Expr) / SetDynTag(Expr, Value)  ; runtime-built path
GetDynStrTag(Expr) / SetDynStrTag(Expr, S); runtime-built string tag
DynTagExists(Expr)                        ; 1 if the full dynamic tag exists, else 0

; --- Species database (also via the SDB global class) ---
MW("SpeciesName(phase)")                ; molecular weight (g/mol)
SpI("SpeciesName(phase)")               ; species index (integer)
SDB.SpDensity(SpeciesIndex, TemperatureK, PressureKPa) ; returns kg/m^3

; --- Logging / conditions / solver ---
LogNote("Message")                      ; note to the message window
LogWarning("Message")                   ; warning
LogError("Message")                     ; error
ConditionNote(0, Condition, "Message") / ConditionError(0, Condition, "Message")
StopSolver("Reason") / PauseSolver("Reason")
Beep() / Sound(2000, 10)

; --- Math helpers ---
Abs(x) Sqrt(x) Cbrt(x) Pow(x,y) Exp(x) Ln(x) Log(x)
Floor(x) Ceil(x) Trunc(x) Round(x) RoundTo(x,n) Mod(x,y) Div(x,y)
Max(a,b) Min(a,b) Range(lo,x,hi) IsNAN(x) Random(100)
iif(cond, trueVal, falseVal)            ; function names are case-insensitive

; --- Conversions & time ---
Cnv(Value, "unit") / CnvVal(Value, "family", "from-unit", "to-unit")
Time()                                  ; SysCAD simulation time in seconds
DeltaTime()                             ; seconds; ProBal 1, initialization 0
```

See [Predefined Functions](https://help.syscad.net/Predefined_Functions),
[String Functions](https://help.syscad.net/String_Functions) and
[Species Database Class](https://help.syscad.net/Species_Database_Class).
Condition message indices are 0 through 7. `MsgBox` is a deprecated LogNote
equivalent. Use documented functions and copied system tags, not guessed APIs.

### Scope and Lifetime Rules
- Variables declared at the **top level** of a PGM file (outside any Sub or Class) are **file-global** — they persist across solver iterations and are visible everywhere in the file.
- Variables declared inside a Sub have local scope, but the documented recursion model does not use a true local stack. Do not assume reset-on-call semantics; explicitly initialize scratch values and keep intentional state at the owning scope.
- Variables declared inside a **Class** are **instance-scoped** — each class instance has its own copy.
- **`Const`** values are compiled in and cannot change at runtime.
- Arrays (`Array`) declared at file level maintain their state between iterations.
- The `**` modifier exposes a concealed editable input. Use unmarked variables for private working state; concealment is not privacy or a requirement for inter-iteration storage.

### Error Handling Patterns
```
; Pattern 1: Guard clause before writing (avoid divide-by-zero / NaN)
If (DenomValue > 0.001)
    ["Model.Ratio"] = NumerValue / DenomValue
Else
    ["Model.Ratio"] = 0
    LogWarning("Denominator is zero — ratio set to 0")
EndIf

; Pattern 2: Use Max() to make a denominator safe (never divide by < small number)
SolidFrac = SolidFlow / Max(SlurryFlow, 0.001)

; Pattern 3: Clamp an output to a valid range with the native Range() function
Setpoint = Range(0, RawSetpoint, 100)
```

### Performance Considerations
- Prefer `LogNote` to deprecated `MsgBox`; rate-limit repeated diagnostics.
- **Minimise runtime-built tags** (`[Concatenate(...)]` / `GetDynTag`) — they resolve slower than a static `["Model.Prop"]`; use them only when the path must be built at runtime (e.g. looping over numbered models).
- Use owned working variables for intermediate state. Diagnose actual evaluation order before claiming a one-iteration lag.
- **Keep class subs lean** — anything you call every iteration runs every iteration; move one-time setup into `Init()`/`PreStart()`.
- Use `PreStart()` for approved method choices required before initialization, following the target model's documented lifecycle.

### Source Loading
Changed PGM is not reloaded while solving. After stopping, SysCAD can reload it
when regaining focus, at the next solve or through Reload. Do not force a solve
or explicit reload merely to finish a source edit. When claiming native
validation, confirm the changed source loaded and inspect relevant messages;
an editor save or old FileState alone is insufficient.

---

## Help Links

| Link | Description |
|------|-------------|
| https://help.syscad.net/PGMs | **Master reference** — complete language feature table (authoritative keyword list) |
| https://help.syscad.net/Data_Types | Data types: `Bit`, `CheckBox`, `Real`, `Integer`, `Str`, `Enum`, `DropList`, `EnumDropList`, `Memo` |
| https://help.syscad.net/Declaring_Variables | Modifiers, engineering units, ranges `<min,max>`, initial values `<<val>>` |
| https://help.syscad.net/Tag_Functions | **Current** tag syntax (`[ ]` brackets) vs legacy `GetTag`/`SetTag`/`GetDynTag` |
| https://help.syscad.net/Trigger_Subroutines | `InitialisePreStart`, `PreStart`, `InitialiseSolution`, `TerminateSolution` |
| https://help.syscad.net/Conditional_Functions | `If`/`ElseIf`/`Else`/`EndIf`, `iif()`, `iifStr()` |
| https://help.syscad.net/Mathematical_Functions | `Sqrt`, `Pow`, `Ln`, `Log`, `Max`, `Min`, `Range`, `Round`, etc. |
| https://help.syscad.net/String_Functions | `Concatenate`/`StrCat`, `StrLen`, `StrUpr`, `FltToStr`, `Mid`, `Trim`, etc. |
| https://help.syscad.net/Conversion_List_Table | Conversion families and units |
| https://help.syscad.net/Species_Database_Class | `SDB` global class: species lookup, molecular weights, density and thermophysical properties |
| https://help.syscad.net/General_Controller | How the General Controller hosts and runs PGM (execution order) |
| https://help.syscad.net/Example_PGM_Files | Official worked example PGM files |
| https://help.syscad.net/FAQ_-_PGM_Frequently_Asked_Questions | FAQ: common mistakes and solutions |
| https://help.syscad.net/PGM_Error_Codes | Explanation of all PGM error codes |
| https://help.syscad.net/Model_Procedures | MP variant — PGM embedded in Tank, Tie, Pipe models |
| https://help.syscad.net/Using_Notepad%2B%2B | Notepad++ syntax highlighting and autocomplete setup |
| https://help.syscad.net/VS_Code | VS Code integration for PGM editing |
