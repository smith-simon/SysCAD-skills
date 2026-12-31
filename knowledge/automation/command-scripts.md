# Command Scripts and CLI

Scripts are plain-text `.ssc` files, one command per line; `;` begins a
comment. Quote paths containing spaces. Scripts are parsed before execution;
warning dialogs are suppressed. Values without units are interpreted as SI.
See the [official command scripts](https://help.syscad.net/Command_Scripts).

Use `<verified SysCAD executable> --sendrequired --script "<absolute script path>"`
for an existing instance. `--sendrequired` ignores the request if none exists;
`--send` may start a new instance and is not an allowed fallback. Sender exit
does not prove receiver completion. See [live control](live-control.md).

`ReportConditions("filename.csv")` exports the current Conditions tab as CSV
and requires build 139.37057 or later. `LoadProject` closes the open project
without saving it. These are behavior facts, not permission to dispatch either
command: consult [authority](../authority.md) for command classification.

`SetTag(tag (units), value)` sets a verified input. `SetTags` and `ReportTags`
use [tag exchange](tag-exchange.md). A GControl can reload via
`SetTag(<owner>.Reload, 1)`; enumerate affected owners of an edited include.
