# Historical COM and External-Calculation Experiments

Historical observations only: current [authority](../authority.md)
does not authorize launching SysCAD, COM model changes or construction.

SysCAD distributes Python examples and a `syscadif.py` wrapper; a similarly
named PyPI package is not necessarily that wrapper.


## Owned Activation And Cleanup

On Windows Build 139.37088, 64-bit Python `DispatchEx` successfully activated
the installed server despite an earlier `GetActiveObject` failure. Its server
registration was found in the 32-bit registry view; no registration or elevation
was needed. This is one client/server configuration, not general architecture
compatibility. A separate 64-bit C++ `IDispatch` probe also activated the server
and read its four-part version; C++ project operations were not tested.

Exception tracebacks retained Python frames containing COM references in one
failed experiment, initially preventing exit. Do not use a kill-all fallback.

## Experimental Model Generation

The official [programmatic generation page](https://help.syscad.net/Programmatic_Model_Generation)
calls these APIs experimental, undocumented and unsupported. Type-library
discovery and successful tests do not change that support status. The following
is bounded ProBal evidence from Build 139.37088, not a general construction SDK:

- Inspect the live class roster and exact connection-point names. Tested class
    IDs were `FeederSink`, `Tank-1` and `Pipe-1`; database table names and Access
    Window labels are not substitutes for API identifiers.
- `Solver.Nodes.AddUnit` and `AddLink` created a feed/tank/sink circuit. Tested
    paths were feeder `Out` to tank `I`, then tank `O` to sink `In`. Tank `I` and
    `O` both reported input/output flags; direction flags alone did not select
    the intended port. Enumerating `node.ConnectPoints` worked with the tested
    Python binding; calling it as a method did not.
- Reacquire node collections after topology changes. A retained collection
    raised `Topology Changed` after adding units. Failed attempts were closed
    without saving; the corrected run passed.
- Mathematical topology and graphics are separate. `Graphics.Add`, page
    `AddUnit` and `AddLinkM` produced visible symbols and links. Native save and
    reopen retained the construction. A later labelled/routed graphics test is
    described below; nonzero feed composition and independent
    mass/species/energy closure still need additional tests.
- Native `Tags.ChangeTag` renamed the tank, updated both connections and
    rewrote one direct PGM bracket-tag reference, adding an audit note to that
    source. The reverse rename also worked and the PGM remained healthy after
    reload/solve. This does not establish migration of indirect strings,
    includes, reports, historian configuration, external clients or PGM public
    field names. Inventory consumers and verify source diffs and each dependency;
    neither a returned integer nor successful convergence proves full migration.

## PGM And External Calculations

On the same ProBal fixture, a visible numeric PGM input and read-only output
passed deterministic arithmetic and engineering-unit checks. The saved input
survived reopen and a changed source default without a reset-all operation.
COM returned numeric `FileState=0` while `State` was the string `OK`; do not
assume all dropdown/status values use the CSV display representation.

A COM write to the read-only output returned zero but left its value unchanged.
Check writable-field metadata and immediate readback, then verify owner
behavior after solving. A non-throwing setter is not proof an input changed.

The earlier Python-to-C++ DLL experiment used explicit C ABI, calling
convention, numeric types, buffer ownership and `ctypes` signatures. The scoped
64-bit test passed standalone arithmetic, COM-read input to DLL to PGM input,
known PGM output and restored-input checks. It did not certify an external
thermodynamic engine or a DLL executing inside SysCAD itself.

## Python Workflow References

These pages are reference routes, not permission to execute their examples
unchanged. Their imports, paths, controller ownership and lifecycle actions
must be reviewed for the current project and build.

| Official page | Use and acceptance boundary |
| --- | --- |
| [Programmatic Model Generation](https://help.syscad.net/Programmatic_Model_Generation) | Experimental mathematical and graphical construction; scoped native observations above, not a supported API guarantee. |
| [Adding Visualisation with Plots](https://help.syscad.net/Python_Example_-_Adding_Visualisation_with_Plots) | Plotting and scenario sampling. Scenario routines write inputs and solve; a no-solve example may still open SysCAD. Prefer explicit captured data over reading an unrelated clipboard. Plot execution remains untested here. |
| [Python Tips and Tricks](https://help.syscad.net/Python_Tips_and_Tricks) | Project-relative scripts and Reports-list inclusion for project copy/save. Inclusion behavior is documented, not yet tested; registry ShellNew changes are not required. |
| [External DLL](https://help.syscad.net/Python_Example_-_External_DLL) | Explicit ctypes signatures, matching architecture and original C ABI calculations; standalone and scoped COM coupling tested separately from direct C++ COM. |
| [Dynamic with GUI](https://help.syscad.net/Python_Example_-_Dynamic_with_GUI) | Tk callbacks and live inputs. The example changes existing controller/profile ownership; review and restore that ownership. Wall-clock GUI callback timing is not the simulation timestep. GUI execution remains untested. |
| [Testing if SysCAD is Open](https://help.syscad.net/Testing_if_SysCAD_is_open_in_VBA_(COM_Automation)) | Process checks, not project identity. Do not follow its launch or termination examples. |
| [Command Line Options](https://help.syscad.net/Command_Line_Options) | `--sendrequired` is attach-only; sender exit is not receiving-script completion. Launch remains prohibited. |
