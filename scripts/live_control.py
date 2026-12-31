"""Read live SysCAD tags through command scripts, behind the Live authorization rules.

Usage:
  python live_control.py report-tags --live-authorized auth.json --copilot-session ID
      --project <.spf folder or Project.spj> --run-dir <new empty dir>
      --tags "Tag A (units)" "Tag B (units)" [--timeout 120]

auth.json is written only after the user approves, for example:
  {"copilot_session": "...", "syscad_pid": 1234, "syscad_started": "<creation time>",
   "project": "<Project.spj>"}
The flag is a safeguard, not a security boundary. This helper never starts SysCAD.
"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys
import time
import uuid

MIN_BUILD = (139, 37057)
TESTED_BUILD = (139, 37100)

COVERED = {"settag", "settags", "reporttags", "reportconditions", "processsettags",
           "generatetagreport", "generatetrendreport", "saveandclosereport", "solve",
           "solveuntiltime", "solveuntilcount", "savescenario"}
ASKED_EVERY_TIME = {"saveproject", "restarthistorian", "loadscenario"}


class Refused(Exception):
    pass


def check_command(line):
    """Return None if the script line is covered by Live authorization, else raise Refused."""
    text = line.split(";", 1)[0].strip()
    if not text:
        return None
    name = re.match(r"[A-Za-z_]\w*", text)
    name = name.group(0).lower() if name else ""
    if name in COVERED:
        return None
    if name in ASKED_EVERY_TIME:
        raise Refused(f"{name} must be approved by the user each time; this helper does not dispatch it")
    raise Refused(f"{name or text} is not an allowed command")


def wait_until_complete(path, timeout, poll=0.5):
    """A report is complete when it exists, is non-empty and its size is stable across polls."""
    deadline = time.monotonic() + timeout
    last = -1
    while time.monotonic() < deadline:
        if os.path.exists(path):
            size = os.path.getsize(path)
            if size > 0 and size == last:
                return True
            last = size
        time.sleep(poll)
    return False


class SysCADBoundary:
    """The live boundary: process discovery and script dispatch. Tests replace this."""

    def instances(self):
        ps = ("Get-CimInstance Win32_Process -Filter \"Name='SysCAD93.exe'\" | "
              "Select-Object @{n='pid';e={$_.ProcessId}},@{n='exe';e={$_.ExecutablePath}},"
              "@{n='started';e={$_.CreationDate.ToString('o')}} | ConvertTo-Json -Compress")
        out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                             capture_output=True, text=True, check=True).stdout.strip()
        if not out:
            return []
        data = json.loads(out)
        return data if isinstance(data, list) else [data]

    def dispatch(self, exe, script_path):
        subprocess.run([exe, "--sendrequired", "--script", script_path], check=True)

    def wait_for_report(self, path, timeout):
        return wait_until_complete(path, timeout)


def dispatch_script(boundary, instance, run_dir, lines):
    """Check every command, then dispatch one script. Nothing is dispatched if any line is refused."""
    for line in lines:
        check_command(line)
    path = os.path.join(run_dir, f"script-{uuid.uuid4().hex}.ssc")
    with open(path, "w", newline="") as f:
        f.write("\n".join(lines) + "\n")
    boundary.dispatch(instance["exe"], path)


def _report_script(run_dir, tags):
    """Write a TagList template; return the ssc line reporting it to a new unique file."""
    for t in tags:
        if any(c in t for c in '"\r\n'):
            raise Refused(f"tag name not accepted: {t!r}")
    token = uuid.uuid4().hex
    template = os.path.join(run_dir, f"template-{token}.csv")
    output = os.path.join(run_dir, f"report-{token}.csv")
    with open(template, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Tag"])
        for t in tags:
            w.writerow([t])
    return f'ReportTags(TagList, "{template}", "{output}")', output


def _read_report(path):
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    return {r[0]: r[1] for r in rows[1:] if len(r) >= 2}


def _norm_project(p):
    p = os.path.normcase(os.path.abspath(p.strip().strip('"')))
    return os.path.join(p, "project.spj") if p.endswith(".spf") else p


def _build(version):
    m = re.match(r"(\d+)\.(\d+)", version or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def _read_tags(boundary, instance, run_dir, tags, timeout):
    line, output = _report_script(run_dir, tags)
    dispatch_script(boundary, instance, run_dir, [line])
    if not boundary.wait_for_report(output, timeout):
        return None
    return _read_report(output)


def report_tags(boundary, tags, run_dir, workspace_project, authorization, copilot_session, timeout=120):
    def result(status, **kw):
        return {"status": status, **kw}

    if not authorization:
        return result("refused", reason="no Live authorization flag; ask the user first")
    try:
        found = boundary.instances()
        if not found:
            return result("refused", reason="SysCAD is not running; this helper never starts it")
        if len(found) > 1:
            return result("refused", reason=f"{len(found)} SysCAD instances are open; exactly one is required")
        inst = found[0]
        if (authorization.get("copilot_session") != copilot_session
                or authorization.get("syscad_pid") != inst["pid"]
                or authorization.get("syscad_started") != inst["started"]):
            return result("needs-authorization",
                          reason="Copilot session or SysCAD session differs from the authorized one")

        identity = _read_tags(boundary, inst, run_dir,
                              ["PlantModel.System.PrjFile", "PlantModel.System.Version"], timeout)
        if identity is None:
            return result("timeout", reason="identity report not complete; not resubmitted")
        loaded = identity.get("PlantModel.System.PrjFile", "")
        version = identity.get("PlantModel.System.Version", "")
        if not loaded or not version:
            return result("refused", reason="could not read loaded project and build")
        if _norm_project(loaded) != _norm_project(workspace_project):
            return result("project-mismatch", loaded_project=loaded, workspace_project=workspace_project,
                          reason="loaded project differs from the workspace project; no further action taken")
        if _norm_project(loaded) != _norm_project(authorization.get("project", "")):
            return result("needs-authorization", reason="project differs from the authorized one")
        build = _build(version)
        if build is None or build < MIN_BUILD:
            return result("refused", build=version, reason="live control requires build 139.37057 or later")
        warnings = [] if build == TESTED_BUILD else [
            f"build {version} is untested; tested on {TESTED_BUILD[0]}.{TESTED_BUILD[1]}"]

        values = _read_tags(boundary, inst, run_dir, tags, timeout)
        if values is None:
            return result("timeout", reason="tag report not complete; not resubmitted")
    except Refused as e:
        return result("refused", reason=str(e))

    out = {}
    for t in tags:
        v = values.get(t)
        out[t] = {"status": "ok", "value": v} if v not in (None, "") else {"status": "failed", "value": None}
    return result("ok", build=version, loaded_project=loaded, warnings=warnings, tags=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("report-tags")
    p.add_argument("--live-authorized", help="authorization JSON written after user approval")
    p.add_argument("--copilot-session", required=True)
    p.add_argument("--project", required=True)
    p.add_argument("--run-dir", required=True)
    p.add_argument("--tags", nargs="+", required=True)
    p.add_argument("--timeout", type=float, default=120)
    a = ap.parse_args(argv)

    auth = None
    if a.live_authorized:
        with open(a.live_authorized) as f:
            auth = json.load(f)
    os.makedirs(a.run_dir, exist_ok=True)
    r = report_tags(SysCADBoundary(), a.tags, a.run_dir, a.project, auth, a.copilot_session, a.timeout)
    print(json.dumps(r, indent=2))
    return 0 if r["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
