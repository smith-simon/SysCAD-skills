# SysCAD skills

This repository is the foundation for a GitHub Copilot plugin for SysCAD. The
included skill identifies the evidence needed for SysCAD questions and
distinguishes saved state, live state and tag exports. Project inspection and
application control are not implemented yet.

## Load locally

From the repository root, start a Copilot CLI session with:

```shell
copilot --plugin-dir .
```

Use `/skills list` in that session to check that `syscad` is available. To
install through the local marketplace instead:

```shell
copilot plugin marketplace add .
copilot plugin install syscad@syscad-skills
```

## Offline tests

With Python 3 installed, run:

```shell
python -m unittest discover -s tests -v
```

The tests do not require SysCAD or a license. They use the Python standard
library; when Copilot CLI is installed, they also check actual skill discovery.
That check is skipped when the CLI is unavailable.

`tests/fixture_project.py` creates independent temporary project copies from
`tests/fixtures`. The placeholder configuration, project metadata and
SQLite tables are invented test data, **not validated SysCAD formats**. Future
capability tests must validate real project formats independently before relying
on them; do not use a real project as a test target.
