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
# SysCAD's error text for a bad tag is not documented. Any value that reads as an error is never
# trusted as a value; the raw text is returned so the user can judge it.
ERROR_LIKE = re.compile(r"^\s*#|^\s*(error|err|fail|failed|failure|invalid|unknown|not found|unable|exception)\b"
                        r"|\b(not found|unknown tag|invalid tag|unresolved)\b", re.IGNORECASE)


class Refused(Exception):
    pass


class DispatchTimeout(Exception):
    pass


class DispatchError(Exception):
    pass


class Uncertain(Exception):
    pass


def check_command(line):
    """Accept one fully validated command per line, or raise Refused.

    The line must be a single physical line holding either nothing/a comment or exactly
    `Name(...)` with balanced parentheses (quotes respected) and an optional `;` comment.
    """
    if any(ord(c) < 32 or ord(c) in (0x7F, 0x85, 0x2028, 0x2029) for c in line):
        raise Refused("control or line-separator characters are not allowed in a command line")
    text = line.strip()
    if not text or text.startswith(";"):
        return None
    m = re.match(r"([A-Za-z_]\w*)\(", text)
    if not m:
        raise Refused(f"not a single Name(...) command: {text!r}")
    depth, quoted, end = 0, False, None
    for i in range(m.end() - 1, len(text)):
        c = text[i]
        if c == '"':
            quoted = not quoted
        elif not quoted and c == "(":
            depth += 1
        elif not quoted and c == ")":
            depth -= 1
            if depth == 0:
                end = i
                break
    if end is None:
        raise Refused(f"unbalanced parentheses or quotes: {text!r}")
    rest = text[end + 1:].strip()
    if rest and not rest.startswith(";"):
        raise Refused(f"only one command per line is allowed: {text!r}")
    name = m.group(1).lower()
    if name in COVERED:
        return None
    if name in ASKED_EVERY_TIME:
        raise Refused(f"{name} must be approved by the user each time; this helper does not dispatch it")
    raise Refused(f"{name} is not an allowed command")


def _closed_exclusively(path):
    """Windows: an exclusive open (share mode 0) succeeds only when no other handle, including a
    writer, has the file open. Raises Uncertain where this cannot be checked."""
    if os.name != "nt":
        raise Uncertain("cannot verify that the report writer has finished on this platform")
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.restype = wintypes.HANDLE
    k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                                wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    handle = k32.CreateFileW(path, 0x80000000, 0, None, 3, 0, None)  # GENERIC_READ, no sharing, OPEN_EXISTING
    if handle == wintypes.HANDLE(-1).value:
        return False  # missing, or another handle (a writer) still holds it
    k32.CloseHandle(handle)
    return True


def wait_for_closed_file(path, timeout, poll=0.5):
    """True once the file exists and no writer has it open; False on timeout.

    An openable or non-empty file is not proof of completion, and an empty file can be complete
    (a Conditions export may be empty). Raises Uncertain if closure cannot be checked.
    """
    deadline = time.monotonic() + timeout
    while True:
        if _closed_exclusively(path):
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(poll)


class SysCADBoundary:
    """The live boundary: process discovery and script dispatch. Tests replace this."""

    def __init__(self, dispatch_timeout=30):
        self.dispatch_timeout = dispatch_timeout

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
        proc = subprocess.Popen([exe, "--sendrequired", "--script", script_path])
        try:
            code = proc.wait(timeout=self.dispatch_timeout)
        except subprocess.TimeoutExpired:
            # The sender is left alone: whether SysCAD received or is running the script is unknown.
            raise DispatchTimeout(f"sender did not return within {self.dispatch_timeout} s")
        if code != 0:
            raise DispatchError(f"sender exited with code {code}")

    def wait_for_report(self, path, timeout):
        return wait_for_closed_file(path, timeout)


def dispatch_script(boundary, instance, run_dir, lines):
    """Check every command, then dispatch one script. Nothing is dispatched if any line is refused."""
    for line in lines:
        check_command(line)
    path = os.path.join(run_dir, f"script-{uuid.uuid4().hex}.ssc")
    with open(path, "w", newline="") as f:
        f.write("\n".join(lines) + "\n")
    boundary.dispatch(instance["exe"], path)


def _report_script(run_dir, tags):
    """Write a TagList template; return the script lines (ReportTags, then a Conditions marker),
    the tag report path and the marker path."""
    for t in tags:
        if any(ord(c) < 32 or c in '"\x7f\x85\u2028\u2029' for c in t):
            raise Refused(f"tag name not accepted: {t!r}")
    token = uuid.uuid4().hex
    template = os.path.join(run_dir, f"template-{token}.csv")
    output = os.path.join(run_dir, f"report-{token}.csv")
    marker = os.path.join(run_dir, f"done-{token}.csv")
    with open(template, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Tag"])
        for t in tags:
            w.writerow([t])
    lines = [f'ReportTags(TagList, "{template}", "{output}")', f'ReportConditions("{marker}")']
    return lines, output, marker


def _read_report(path):
    try:
        with open(path, newline="") as f:
            rows = list(csv.reader(f))
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        raise Uncertain(f"tag report unreadable after the final marker appeared: {e}")
    if not rows or len(rows[0]) < 2:
        raise Uncertain("tag report has no recognisable header")
    return {r[0]: r[1] for r in rows[1:] if len(r) >= 2}


def _norm_project(p):
    p = os.path.normcase(os.path.abspath(p.strip().strip('"')))
    return os.path.join(p, "project.spj") if p.endswith(".spf") else p


def _build(version):
    m = re.match(r"(\d+)\.(\d+)", version or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def _read_tags(boundary, instance, run_dir, tags, timeout):
    """Dispatch one script and wait for its final marker. None means the marker never appeared."""
    lines, output, marker = _report_script(run_dir, tags)
    try:
        dispatch_script(boundary, instance, run_dir, lines)
    except (DispatchTimeout, DispatchError) as e:
        raise Uncertain(f"{e}; the script may or may not be running in SysCAD")
    if not boundary.wait_for_report(marker, timeout):
        return None
    # The marker shows the last command ran; the tag report must also be closed before it is read.
    if not boundary.wait_for_report(output, timeout):
        raise Uncertain("tag report still open or missing after the final marker appeared")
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
    except Uncertain as e:
        return result("uncertain", reason=f"{e}; not resubmitted, SysCAD not touched")

    out = {}
    for t in tags:
        v = values.get(t)
        if v in (None, ""):
            out[t] = {"status": "failed", "value": None}
        elif ERROR_LIKE.search(v):
            out[t] = {"status": "failed", "value": None, "error": v}
        else:
            out[t] = {"status": "ok", "value": v}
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
    p.add_argument("--timeout", type=float, default=120, help="seconds to wait for each script's marker")
    p.add_argument("--dispatch-timeout", type=float, default=30, help="seconds to wait for the sender to return")
    a = ap.parse_args(argv)

    auth = None
    if a.live_authorized:
        with open(a.live_authorized) as f:
            auth = json.load(f)
    os.makedirs(a.run_dir, exist_ok=True)
    r = report_tags(SysCADBoundary(a.dispatch_timeout), a.tags, a.run_dir, a.project, auth,
                    a.copilot_session, a.timeout)
    print(json.dumps(r, indent=2))
    return 0 if r["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
