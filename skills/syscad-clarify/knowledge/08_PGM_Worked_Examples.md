# PGM Worked Patterns

Read [language and native UI rules](01_PGM_Language.md) and
[control practice](15_Modelling_Control_Practice.md). These are **fragments**,
not precompiled controllers. Use declarations/lifecycle from the actual owning
PGM. Native-test adapted source only within approved scope; label source-only
checks accurately. No example authorises model construction
or a write to an unverified native property.

## Lifecycle

| Location | Purpose |
| --- | --- |
| Native pre-start/start callbacks | Validate stable configuration and apply authorised solve-start inputs at the supported phase |
| Main file body | Iterative reads and flow-dependent calculations |
| `TerminateSolution()` | Refresh final native actuals and report; solver stopped does not prove convergence |
| Class `Init()`, `Exec()`, `ReadFinal()` | Ordinary methods called explicitly by the owner, not automatically registered callbacks |

Use the installed General Controller lifecycle. Initialise only state that
must reset; source defaults need not migrate persisted inputs. Construction
and structural submodel changes belong to the human, not startup callbacks.
An arbitrary iteration counter is not a convergence test.

## Guarded Ratio

Here the caller has already read two verified dry-solids boundary flows in the
same units. The validity flag distinguishes an undefined no-feed ratio from
a measured zero circulating load. Use an engineering low-flow threshold if
the study requires one, not an undocumented universal constant.

```pgm
Double FreshSolids
Double RecycleSolids
Double CirculatingLoad@
Bit RatioValid@

RatioValid = 0
CirculatingLoad = 0
If (FreshSolids > 0)
    CirculatingLoad = RecycleSolids / FreshSolids
    RatioValid = 1
EndIf
```

Do not rely on `iif` short-circuiting to protect division. An explicit `If`
makes the guard unambiguous. Read native solids/liquids/species fields using
full copied paths, not invented suffixes such as a universal `Qm[s]`.

## Reagent Calculation

For dry solids in t/h and dry reagent dose in g/t, the dry reagent demand in
t/h is `Solids * Dose / 1000000`. For a mixed reagent with dry mass fraction
`ConcentrationPct / 100`, the mixed demand is dry demand divided by that
fraction and water is mixed demand minus dry demand.

The following arithmetic fragment assumes nonnegative validated solids and
dose. It deliberately contains no native write:

```pgm
Double Solids
Double Dose
Double ConcentrationPct
Double DryDemand@
Double MixedDemand@
Double MixingWater@
Bit DemandValid@

DemandValid = 0
DryDemand = 0
MixedDemand = 0
MixingWater = 0
If (ConcentrationPct > 0 AND ConcentrationPct <= 100)
    DryDemand = Solids * Dose / 1000000
    MixedDemand = DryDemand / (ConcentrationPct / 100)
    MixingWater = MixedDemand - DryDemand
    DemandValid = 1
EndIf
```

Invalid demand must block dependent supplier writes, not silently become a
valid zero. A monitored consumer contributes its validated effective native
command, not a new PGM command and not a starved delivered flow. Keep dry,
mixed and water bases explicit in Access Window labels and units.

## Balance Residual

For a nonreacting ProBal boundary with all streams represented, retain the
absolute residual even when inflow is zero:

```pgm
Double InFlow
Double OutFlow
Double AbsoluteTolerance
Double RelativeTolerance
Double Residual@
Double FlowScale
Bit BalanceOK@

Residual = InFlow - OutFlow
FlowScale = Max(Abs(InFlow), Abs(OutFlow))
BalanceOK = Abs(Residual) <= AbsoluteTolerance + RelativeTolerance * FlowScale
```

Tolerances are study inputs in compatible units, not recommendations here.
Zero inflow with positive outflow must fail at a meaningful scale. Include
reactions/sources/sinks, phase conversion and Dynamic accumulation where
applicable. Check branches as well as totals to prevent cancellation.

## Small Classes And Explicit Rosters

Put a repeated equipment-specific contract in a small class: mapping and
permissions, stopped-only inputs, concise outputs and internal working state.
Use an explicit roster when equipment membership is known. Do not infer
ownership from a tag-name prefix or silently skip a missing required member.

Validate paths, active methods and expected counts at startup; calculate
flow-dependent demands iteratively; reread final native results for reporting.
`DynTagExists` is available in Build 139, but existence alone does not prove a
tag is writable, method-active or owned by this controller. Qualify support on
other builds. Reset status on invalid paths so stale success cannot persist.

Use `*{s}` for appropriate stopped-only inputs, `{h}` for secondary fields,
`@` for externally read-only outputs and unmarked variables for local scratch.
Do not use concealed persisted inputs as temporary working storage by default.
See the language guide for full declarations and visibility behaviour.

## Includes And Final Reporting

An include is expanded where `>>` appears. Declare required globals before
the include and instances/calls after their class definitions. Main programs
end at `$`; included class/function files must not terminate the main program.
Allow automatic reload. When claiming native validation, confirm every affected
owner loaded the changed include and verify relevant tags/behavior.

Final aggregates should read final native boundary actuals or use an explicit
central orchestration contract. Reading another PGM's termination-only output
can produce a one-solve lag. Annual production needs the agreed wet/dry basis,
operating hours and treatment of gas; a requested feed is not measured product.

## Debugging And Validation

Expose the first failing intermediate value/count, mapping and method through
native outputs or targeted exports. Rate-limit diagnostic logging rather than
writing the same warning every iteration. `TagSelect.Exec()` success and a
nonzero selection length are different checks.

Test normal, zero, endpoint, invalid mapping, monitor-only and restoration
cases appropriate to the change. Preserve calibrated values and independent
interlocks. A native readback tests a command; physical closure and convergence
remain separate. For Dynamic timing/accumulators use
[Dynamic guidance](11_Dynamic_Simulation.md), not ProBal iteration recipes.

Official references: [PGMs](https://help.syscad.net/PGMs),
[General Controller](https://help.syscad.net/General_Controller),
[examples](https://help.syscad.net/Example_PGM_Files) and
[PGM errors](https://help.syscad.net/PGM_Error_Codes).
