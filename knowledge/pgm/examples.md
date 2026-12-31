# PGM Examples

These fragments are not precompiled controllers. Use the actual
owning PGM and label source-only checks; see [evidence](../evidence.md).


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

## Debugging And Validation

Expose the first failing intermediate value/count, mapping and method through
native outputs or targeted exports. Rate-limit diagnostic logging rather than
writing the same warning every iteration. `TagSelect.Exec()` success and a
nonzero selection length are different checks.

Test normal, zero, endpoint, invalid mapping, monitor-only and restoration
cases appropriate to the change. Preserve calibrated values and independent
interlocks. A native readback tests a command; physical closure and convergence
remain separate. For Dynamic timing/accumulators use
[Dynamic guidance](../simulation/dynamic.md), not ProBal iteration recipes.

Official references: [PGMs](https://help.syscad.net/PGMs),
[General Controller](https://help.syscad.net/General_Controller),
[examples](https://help.syscad.net/Example_PGM_Files) and
[PGM errors](https://help.syscad.net/PGM_Error_Codes).
