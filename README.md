# Skills that enable AI to work effectively with SysCAD

Provide AI with the skills to understand your process model. Enable AI control of SysCAD via command line and command script options.

## Install the plugin

Add this repository as a plugin marketplace in Copilot CLI, the GitHub Copilot app, or VS Code, then install the `syscad` plugin and invoke `/syscad-inspect-project`, `/syscad-clarify`, `/syscad-pgm`, or `/syscad-edit-project`.

In VS Code, enable `chat.plugins.enabled` in your workspace or user settings. Organisation policy may block plugin installation or invocation.

The package targets SysCAD build 139.37100 and Python 3.11+ on Windows. Report
the build actually tested; earlier-build observations do not establish native
behavior on 139.37100.

For the local SysCAD live-test setup, see [test projects](docs/test-projects.md).
