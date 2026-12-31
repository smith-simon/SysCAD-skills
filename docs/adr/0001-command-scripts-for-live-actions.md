# Live SysCAD actions use command scripts, not COM

Live SysCAD control and tag access use command-line options and command scripts. PowerShell or COM may be used, read-only and only once proven in testing, to identify the SysCAD instance, the loaded project and the solver status.

`ReportConditions` exports the current Conditions tab. Other messages may be observed in a screenshot of the SysCAD window or an available native log; if neither is available, ask the user to provide them. Observation does not authorize GUI control or broader COM access.

COM automation could do more, but it would add a second way to change a model and extra dependencies.
