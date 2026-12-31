# Issue #34: PGM Load Validation

## Scope and setup

On 2026-12-31, an exclusive maintainer slot was used with SysCAD 9.3 Build
`139.37100`, ProBal and Dynamic available, and Energy Balance unavailable.
Four fresh copies of packaged examples and their Cfg folders were made outside
the repository: a baseline and a test copy for each mode.

| Mode | Packaged example | Project setting | Tested owner |
|---|---|---|---|
| ProBal | `Examples\02 Features\Water Treatment (Demand) Example.spf` | `HeatCalculations=Off` | `GC_WATER_BAL` |
| Dynamic | `ExamplesDynamic\Planning Example.spf` | `HeatCalculations=Off` | `Financials` |

These are the settings in `Project.spj`; the corresponding installed Cfg
files contain `HeatCalculations=On`. No Cfg was edited. Both project copies
loaded without an Energy Balance error on this seat.

Each test copy's existing controller file was backed up, then given one include
directive near its start. The generated `Issue34Probe.pgm` include declared a
new public result, `Issue34NativeProbe`, and a subroutine assigning it `34`.
The subroutine was not called. The identical generated include had SHA-256
`2C5C533A6FB576770BBF4EA2EC0D0EF16AAF6E3C88DAB41254952888E776B348`.

The test loaded each baseline and then its distinct modified copy, with
`LoadProject`, a tag report, and a final unique `ReportConditions` marker.
The one running instance and stopped solver were checked between switches.
The tag report verified the full loaded project path and build; a marker, not
the sender exit code, confirmed each script reached its final command.

## Results

| Case | Time (AWST) | Owner FileState / State / Condition | Probe value | Conditions |
|---|---|---|---|---|
| ProBal baseline | 15:13:44 | OK / OK / OK | Not requested | No rows |
| ProBal test | 15:14:06 | OK / OK / OK | `0` | No rows |
| Dynamic baseline | 15:14:30 | OK / OK / OK | Not requested | No rows |
| Dynamic test | 15:14:56 | OK / OK / OK | `0` | No rows |

All four reports showed zero total errors and zero Conditions warnings.
The new tag's presence, together with the owner state and Conditions, is
evidence that the generated include was compiled in each modified controller.
It does not establish that a standalone generated controller loads, that the
subroutine executes, or that a solver run or engineering results are correct.
The broader skill behaviour and Model Procedure compilation remain unverified.

After each test, SysCAD was switched away before restoration. Both original
controller files were restored byte-for-byte from their backups; generated
includes were removed from the project copies. The installed controller source
hashes still matched the pre-test backups. No project save, solve, tag write,
or change to an installed original was performed. The prior unsaved Planning
state was discarded during the authorized first switch. The slot was released
with SysCAD stopped on the unmodified Dynamic baseline copy.

Raw scripts, reports, backups and generated code are retained only in the
local run directory
`C:\SysCAD-TestRuns\issue-34-20261231-151213-7e5b3262`; they are not in git.
