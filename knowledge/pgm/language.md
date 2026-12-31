# PGM Language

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
native-compiled fixtures; see the [evidence record](../evidence.md).

## Variable Status Modifiers
| Modifier | External interface | Assignable by owning PGM | Notes |
|---------|--------------------|--------------------------|-------|
| `*` | Editable input | Yes | Normal user input; existing saved values are retained on reload |
| `@` | Read-only result | Yes | Read-only applies to external callers, not the owning PGM |
| `**` | Concealed input | Yes | Public editable input, visible with Show Concealed; not private scratch storage |
| `@@` | Concealed result | Yes | Calculated result, normally absent from the Access Window |
| *(none, no display options)* | Internal variable | Yes | Not a public input or external tag |

In Build 139, status modifiers apply to scalar variables, not class instances.
Collections such as `Array`, `StrArray` and `Matrix` are classes: a modifier
after an instance causes build error 131. For example, use `Array values`,
not `Array values@@`.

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

## Selected Data Types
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

## Enums / DropLists
```
EnumDropList Mode{Manual, Auto, Constraint}   ; inline enum -> named integers 0,1,2
Mode PlantMode*                                ; a variable of that enum type (dropdown in access window)
If (PlantMode == Auto)                         ; compare against the named value
    ; ...
EndIf
```

## Arrays and TagSelect
```
Array MyArray             ; dynamic array for collecting tag values
TagSelect TS_MyStream     ; selects a stream tag for read access
```

---

## Formatting Keywords (access window layout)
```
PageLabel("Tab Name")     ; creates a new tab in the access window
TextLabel(, "Section")    ; adds a section heading
TextBreak                 ; blank line spacer
```

`PageLabel` order controls Access Window tab order, not execution order. Tabs and their declarations may be rearranged after all required class includes, provided each type is included before its instances and every instance remains declared before lifecycle or file-body code refers to it. Runtime order remains the explicit order of calls in the trigger subs and file body.

## Control Flow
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

## Mathematical and Logical Operations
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

## Selected Built-In SysCAD Functions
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

## Scope and Lifetime Rules
- Variables declared at the **top level** of a PGM file (outside any Sub or Class) are **file-global** — they persist across solver iterations and are visible everywhere in the file.
- Variables declared inside a Sub have local scope, but the documented recursion model does not use a true local stack. Do not assume reset-on-call semantics; explicitly initialize scratch values and keep intentional state at the owning scope.
- Variables declared inside a **Class** are **instance-scoped** — each class instance has its own copy.
- **`Const`** values are compiled in and cannot change at runtime.
- Arrays (`Array`) declared at file level maintain their state between iterations.
- The `**` modifier exposes a concealed editable input. Use unmarked variables for private working state; concealment is not privacy or a requirement for inter-iteration storage.

## Error Handling Patterns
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

## Performance Considerations
- Prefer `LogNote` to deprecated `MsgBox`; rate-limit repeated diagnostics.
- **Minimise runtime-built tags** (`[Concatenate(...)]` / `GetDynTag`) — they resolve slower than a static `["Model.Prop"]`; use them only when the path must be built at runtime (e.g. looping over numbered models).
- Use owned working variables for intermediate state. Diagnose actual evaluation order before claiming a one-iteration lag.
- **Keep class subs lean** — anything you call every iteration runs every iteration; move one-time setup into `Init()`/`PreStart()`.
- Use `PreStart()` for approved method choices required before initialization, following the target model's documented lifecycle.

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

## Editor support

Build 139 distributions include the official SysCAD PGM VS Code extension in
`Setup\VSCode_PGM_Extension`. It supplies the `pgm` language ID, syntax highlighting and snippets for
`.pgm` and `.mp`; check publisher SysCAD KWA Australia Pty Ltd. It is not a
native compiler or live-tag validator.
