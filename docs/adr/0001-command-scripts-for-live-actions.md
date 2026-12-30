# Live SysCAD actions use command scripts, not COM

All actions on a live SysCAD session go through command-line options and command scripts. PowerShell or COM may be used, read-only and only once proven in testing, to identify the SysCAD instance, the loaded project and the solver status.

COM automation could do more, including reading every message, but it would add a second way to change a model and extra dependencies. The accepted cost is that messages are limited to what `ReportConditions` exports.
