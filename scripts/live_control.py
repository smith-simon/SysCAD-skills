"""Read live SysCAD tags through command scripts, behind the Live authorization rules.

Usage:
  python live_control.py check-script --mode ProBal|Dynamic --script file.ssc   (never dispatches)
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
import hashlib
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
NON_FINITE = re.compile(r"^\s*[-+]?(nan|inf|infinity|1\.#\w+)\s*$", re.IGNORECASE)


class Refused(Exception):
    pass


class DispatchTimeout(Exception):
    pass


class DispatchError(Exception):
    def __init__(self, message="", code=None):
        super().__init__(message)
        self.code = code


class Uncertain(Exception):
    pass


class Blocked(Exception):
    def __init__(self, info):
        super().__init__("instance blocked")
        self.info = info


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
            raise DispatchError(f"sender exited with code {code}", code=code)

    def wait_for_report(self, path, timeout):
        return wait_for_closed_file(path, timeout)


READ_ONLY = {"reporttags", "reportconditions"}

STATE_BLOCKED = ("state-changing commands are not dispatched: the documented --sendrequired cannot be bound "
                 "to the authorized SysCAD process, and the accepted restart race covers only read-only "
                 "ReportTags/ReportConditions")


def dispatch_script(boundary, instance, run_dir, lines):
    """The only dispatch path. Every line is checked first and nothing is dispatched if any is refused.

    The user accepted the SysCAD-restart race (a script reaching an unauthorized instance) for
    read-only reports only, so every other command, including SetTag(s), Solve and SaveProject,
    is refused here.
    """
    for line in lines:
        check_command(line)
        m = re.match(r"\s*([A-Za-z_]\w*)\(", line)
        if m and m.group(1).lower() not in READ_ONLY:
            raise Refused(f"{m.group(1)} is not a read-only report command; the accepted restart "
                          "race does not cover it")
    path = os.path.join(os.path.abspath(run_dir), f"script-{uuid.uuid4().hex}.ssc")
    with open(path, "w", newline="") as f:
        f.write("\n".join(lines) + "\n")
    boundary.dispatch(instance["exe"], path)


def _command_args(line):
    inner = line.strip()
    inner = inner[inner.index("(") + 1:]
    depth, quoted = 1, False
    for i, c in enumerate(inner):
        if c == '"':
            quoted = not quoted
        elif not quoted and c == "(":
            depth += 1
        elif not quoted and c == ")":
            depth -= 1
            if depth == 0:
                inner = inner[:i]
                break
    return [a.strip().strip('"') for a in next(csv.reader([inner], skipinitialspace=True), [])]


def assess_script(lines, mode):
    """Classify a script before any dispatch. Never dispatches and never touches SysCAD.

    Returns status refused (not allowed), blocked (allowed by spec #1 but not dispatchable under
    the unresolved binding blocker) or read-only (only report commands, to new files).
    """
    mode = (mode or "").strip().lower()
    if mode not in ("probal", "dynamic"):
        return {"status": "refused", "reason": "project mode must be ProBal or Dynamic"}
    asked, warnings, state_changing = [], [], False
    for line in lines:
        try:
            check_command(line)  # raises Refused for anything not covered
        except Refused as e:
            if not re.match(r"\w+ must be approved", str(e)):  # asked-every-time commands are classified below
                return {"status": "refused", "reason": str(e)}
    for line in lines:
        m = re.match(r"\s*([A-Za-z_]\w*)\(", line)
        if not m:
            continue
        name, args = m.group(1).lower(), _command_args(line)
        if name == "solve" and mode == "dynamic":
            return {"status": "refused", "reason": "Solve() may never stop on a Dynamic project; "
                                                   "use SolveUntilTime or SolveUntilCount"}
        if name in READ_ONLY:
            target = args[2] if name == "reporttags" and len(args) > 2 else (args[0] if args else "")
            if os.path.exists(target):
                return {"status": "refused", "reason": f"{m.group(1)} would write to an existing file: {target}"}
            continue
        state_changing = True
        if name in ("settag", "settags", "processsettags"):
            warnings.append("restoring values may not undo an action (buttons, reset-all, ownership "
                            "switches and PGM/PID overrides can act on the change)")
        elif name in ("solveuntiltime", "solveuntilcount") or (name == "solve" and mode == "dynamic"):
            warnings.append("bounded Dynamic runs can overshoot; restoring inputs does not restore "
                            "simulation time or inventories")
        elif name == "saveproject":
            asked.append({"command": "SaveProject", "warning": "no backup is made, and a save can prune "
                                                              "old database revisions"})
        elif name == "restarthistorian":
            asked.append({"command": "RestartHistorian", "warning": "asked every time"})
        elif name == "loadscenario":
            asked.append({"command": "LoadScenario", "warning": "asked every time"})
        elif name == "savescenario" and args and os.path.exists(args[0]):
            asked.append({"command": "SaveScenario", "warning": "would overwrite an existing file; asked every time"})
    if not state_changing:
        return {"status": "read-only"}
    return {"status": "blocked", "reason": STATE_BLOCKED, "asked_every_time": asked,
            "warnings": list(dict.fromkeys(warnings))}


def _report_script(run_dir, tags):
    """Write a TagList template; return the script lines (ReportTags, then a Conditions marker),
    the tag report path and the marker path."""
    for t in tags:
        if any(ord(c) < 32 or c in '"\x7f\x85\u2028\u2029' for c in t):
            raise Refused(f"tag name not accepted: {t!r}")
    if len(set(tags)) != len(tags):
        raise Refused("duplicate tag names requested; the report would be ambiguous")
    token = uuid.uuid4().hex
    run_dir = os.path.abspath(run_dir)  # SysCAD's working directory is not ours: every path is absolute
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


def _read_report(path, expected_tags):
    """Parse the Tag,Value report strictly: exact header, one two-column row per requested tag,
    no duplicates, no unrequested tags. Anything else is ambiguous and raises Uncertain."""
    try:
        with open(path, newline="") as f:
            rows = list(csv.reader(f, strict=True))
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        raise Uncertain(f"tag report unreadable after the final marker appeared: {e}")
    if not rows or rows[0] != ["Tag", "Value"]:
        raise Uncertain(f"tag report header is not Tag,Value: {rows[0] if rows else 'empty file'}")
    values = {}
    for r in rows[1:]:
        if len(r) != 2:
            raise Uncertain(f"tag report has a malformed row: {r}")
        if r[0] in values:
            raise Uncertain(f"tag report lists {r[0]!r} more than once")
        values[r[0]] = r[1]
    if set(values) != set(expected_tags) or len(values) != len(expected_tags):
        raise Uncertain(f"tag report has {len(values)} tags; expected exactly the {len(expected_tags)} requested")
    return values


def _norm_project(p):
    p = os.path.normcase(os.path.abspath(p.strip().strip('"')))
    return os.path.join(p, "project.spj") if p.endswith(".spf") else p


def _build(version):
    m = re.match(r"(\d+)\.(\d+)", version or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def _lock_path(state_dir, instance=None):
    """One machine-wide lock, not per instance: after an uncertain outcome a script may still be
    running in a SysCAD that has since been replaced, so any replacement instance stays blocked."""
    return os.path.join(state_dir, "syscad-live.lock")


def _read_lock(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"state": "unreadable"}


def _write_lock(path, info):
    with open(path, "w") as f:
        json.dump(info, f)


class _Owner:
    """Held for as long as a helper process is dispatching or waiting on a script.

    An OS byte-range lock on a sidecar file: it is released by the OS if the process dies, and it
    is what `clear_block` tests, so a block can never be cleared under an active owner.
    """

    def __init__(self, lock_path):
        os.makedirs(os.path.dirname(lock_path), exist_ok=True)
        self.fd = os.open(lock_path + ".owner", os.O_CREAT | os.O_RDWR)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(self.fd, msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(self.fd)
            raise Blocked(_read_lock(lock_path) if os.path.exists(lock_path) else {"state": "running"})

    def release(self):
        os.close(self.fd)  # closing the handle drops the OS lock


def _acquire(path, info):
    """Atomically claim the SysCAD instance (O_EXCL), shared by every helper process using this
    state dir. Any existing lock blocks: a script may still be running or its outcome is unknown."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise Blocked(_read_lock(path))
    with os.fdopen(fd, "w") as f:
        json.dump({"state": "running", **info}, f)


def _read_tags(boundary, instance, run_dir, tags, timeout, state_dir, copilot_session, exit_codes=None,
               expected_project=None):
    """Dispatch one script and wait for its final marker. None means the marker never appeared.

    The instance stays locked unless the script is refused before dispatch or completes cleanly;
    a timeout, failure or interruption leaves it blocked until a person verifies SysCAD is idle.
    A sender that exited non-zero is recorded in `exit_codes`; the marker and report still decide.
    """
    lock = _lock_path(state_dir, instance)
    owner = _Owner(lock)  # taken before the lock file exists, so clear_block cannot slip in between
    try:
        return _read_tags_owned(boundary, instance, run_dir, tags, timeout, lock, copilot_session,
                                exit_codes, expected_project)
    finally:
        owner.release()


def _same_instance(boundary, instance):
    """False if the process differs or cannot be discovered (fail closed)."""
    try:
        found = boundary.instances()
    except Exception:
        return False
    return (len(found) == 1 and found[0]["pid"] == instance["pid"]
            and found[0]["started"] == instance["started"])


def _read_tags_owned(boundary, instance, run_dir, tags, timeout, lock, copilot_session, exit_codes=None,
                     expected_project=None):
    _acquire(lock, {"copilot_session": copilot_session, "helper_pid": os.getpid(), "tags": tags[:5],
                    "started_at": time.strftime("%Y-%m-%dT%H:%M:%S")})

    CHANGED = ("the authorized SysCAD process changed after dispatch was attempted; a local report file may "
               "have been produced by another instance, so do not use it")

    def unresolved(reason):
        """Mark the shared lock uncertain. Identity is re-checked here, so every attempted dispatch
        (timeout, sender failure, open or unreadable report) gets the post-dispatch check.
        Returns True if the process changed (or could not be checked)."""
        try:
            changed = not _same_instance(boundary, instance)
        except Exception:
            changed = True
        _write_lock(lock, {**_read_lock(lock), "state": "uncertain",
                           "reason": f"{reason}; {CHANGED}" if changed else reason})
        return changed

    sender_exit = None

    def uncertain(reason):
        if sender_exit:
            reason = f"{reason}; {sender_exit}"
        raise Uncertain(f"{reason}; {CHANGED}" if unresolved(reason) else reason)

    try:
        lines, output, marker = _report_script(run_dir, tags)
        # Re-checked right before dispatch: SysCAD may have restarted since authorization. A restart
        # in the instant between this check and the sender is unavoidable; the check afterwards
        # reports it.
        if not _same_instance(boundary, instance):
            raise Refused("the authorized SysCAD process is no longer the only running instance; "
                          "nothing dispatched")
        dispatch_script(boundary, instance, run_dir, lines)
    except Refused:
        os.remove(lock)  # nothing was dispatched
        raise
    except DispatchTimeout as e:
        uncertain(f"{e}; the script may or may not be running in SysCAD")
    except DispatchError as e:
        # The sender exited (it did not time out). Its exit code does not establish completion
        # either way, so keep going: the unique marker and the validated report decide.
        sender_exit = f"sender exited with code {e.code}" if e.code is not None else str(e)
        if exit_codes is not None:
            exit_codes.append(e.code)
    suffix = f"; {sender_exit}" if sender_exit else ""
    if not boundary.wait_for_report(marker, timeout):
        if unresolved(f"final marker never appeared{suffix}; the script may still be running"):
            raise Uncertain(f"final marker never appeared{suffix}; {CHANGED}")
        if sender_exit:
            raise Uncertain(f"final marker never appeared; {sender_exit}")
        return None
    # The marker shows the last command ran; the tag report must also be closed before it is read.
    if not boundary.wait_for_report(output, timeout):
        uncertain("tag report still open or missing after the final marker appeared")
    try:
        values = _read_report(output, tags)
    except Uncertain as e:
        uncertain(str(e))
    if not _same_instance(boundary, instance):
        uncertain("the authorized SysCAD process changed while the script ran; the report cannot be trusted")
    if expected_project is not None and (
            _norm_project(values.get("PlantModel.System.PrjFile", "")) != _norm_project(expected_project)):
        uncertain("the loaded project changed during this dispatch; values withheld")
    os.remove(lock)
    return values


def _authorized_instance(boundary, authorization, copilot_session):
    """Return (instance, None) or (None, refusal result)."""
    if not authorization:
        return None, {"status": "refused", "reason": "no Live authorization flag; ask the user first"}
    found = boundary.instances()
    if not found:
        return None, {"status": "refused", "reason": "SysCAD is not running; this helper never starts it"}
    if len(found) > 1:
        return None, {"status": "refused",
                      "reason": f"{len(found)} SysCAD instances are open; exactly one is required"}
    inst = found[0]
    if (authorization.get("copilot_session") != copilot_session
            or authorization.get("syscad_pid") != inst["pid"]
            or authorization.get("syscad_started") != inst["started"]):
        return None, {"status": "needs-authorization",
                      "reason": "Copilot session or SysCAD session differs from the authorized one"}
    return inst, None


def clear_block(boundary, authorization, copilot_session, state_dir, verified_idle):
    """Clear an unresolved-script block after a person has verified SysCAD is idle.

    Never dispatches, times out and retries, kills or restarts anything. `verified_idle` is the
    person's statement of what they checked (for example the SysCAD window shows no script
    running and the solver idle); it is recorded and cannot be empty.
    """
    inst, refusal = _authorized_instance(boundary, authorization, copilot_session)
    if refusal:
        return refusal
    if not (verified_idle or "").strip():
        return {"status": "refused", "reason": "clearing needs the user's stated verification that "
                                               "SysCAD is idle and no script is running"}
    lock = _lock_path(state_dir, inst)
    try:
        owner = _Owner(lock)
    except Blocked as e:
        return {"status": "refused", "lock": e.info,
                "reason": "a helper is still dispatching or waiting on a script; "
                          "user verification cannot override an active owner"}
    try:
        if not os.path.exists(lock):
            return {"status": "nothing-to-clear"}
        previous = _read_lock(lock)
        os.remove(lock)
        return {"status": "cleared", "previous": previous, "verified_idle": verified_idle}
    finally:
        owner.release()


def report_tags(boundary, tags, run_dir, workspace_project, authorization, copilot_session,
                state_dir, timeout=120):
    exit_codes = []  # every non-zero sender exit seen across both scripts

    def result(status, **kw):
        out = {"status": status, **kw}
        if exit_codes:
            out["sender_exit_codes"] = list(exit_codes)
            if status != "ok" and out.get("reason"):
                out["reason"] += f"; sender exited non-zero earlier (exit code {', '.join(map(str, exit_codes))})"
        return out

    try:
        if len(set(tags)) != len(tags):
            raise Refused("duplicate tag names requested; the report would be ambiguous")
        inst, refusal = _authorized_instance(boundary, authorization, copilot_session)
        if refusal:
            return refusal

        identity = _read_tags(boundary, inst, run_dir,
                              ["PlantModel.System.PrjFile", "PlantModel.System.Version"], timeout,
                              state_dir, copilot_session, exit_codes)
        if identity is None:
            return result("timeout", reason="identity report not complete; not resubmitted")
        loaded = identity.get("PlantModel.System.PrjFile", "").strip()
        version = identity.get("PlantModel.System.Version", "").strip()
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

        identity_tags = ["PlantModel.System.PrjFile", "PlantModel.System.Version"]
        # The values report carries its own project and build, so values are only returned when the
        # report that produced them came from the authorized project (it may have been switched
        # since the identity read above).
        report_tags_ = identity_tags + [t for t in tags if t not in identity_tags]
        values = _read_tags(boundary, inst, run_dir, report_tags_, timeout, state_dir, copilot_session,
                            exit_codes, expected_project=authorization.get("project", ""))
        if values is None:
            return result("timeout", reason="tag report not complete; not resubmitted; instance blocked")
        values_build = values[identity_tags[1]].strip()
        values_project = values[identity_tags[0]]
        if _norm_project(values_project.strip()) != _norm_project(authorization.get("project", "")):
            return result("needs-authorization", loaded_project=values_project,
                          reason="the project in the values report differs from the authorized "
                                 "one (the project may have been switched); values withheld")
        # Build metadata comes from the report that produced the values, not the earlier identity read.
        version = values_build
        build = _build(version)
        if build is None or build < MIN_BUILD:
            return result("refused", build=version, reason="live control requires build 139.37057 or later; "
                                                           "values withheld")
        warnings = [] if build == TESTED_BUILD else [
            f"build {version} is untested; tested on {TESTED_BUILD[0]}.{TESTED_BUILD[1]}"]
        loaded = values_project.strip()
    except Refused as e:
        return result("refused", reason=str(e))
    except Blocked as e:
        return result("blocked", lock=e.info,
                      reason="another script is in progress, or an earlier script is unresolved "
                             "(timeout, failure or interruption); nothing was dispatched")
    except Uncertain as e:
        return result("uncertain", reason=f"{e}; not resubmitted, SysCAD not touched; instance blocked")

    out = {}
    for t in tags:
        v = values.get(t)
        if v is None or not v.strip() or NON_FINITE.match(v):
            out[t] = {"status": "failed", "value": None, "error": v} if v and v.strip() else \
                {"status": "failed", "value": None}
        elif ERROR_LIKE.search(v):
            out[t] = {"status": "failed", "value": None, "error": v}
        else:
            out[t] = {"status": "ok", "value": v}
    if exit_codes:
        warnings = warnings + [f"sender exited non-zero (exit code {', '.join(map(str, exit_codes))}); "
                               "the unique marker and report were validated instead, but the exit is "
                               "unexplained"]
    return result("ok", build=version, loaded_project=loaded, warnings=warnings, tags=out)


class StateDirUnavailable(Exception):
    pass


def _known_folder_program_data():
    """ProgramData as Windows reports it (SHGetKnownFolderPath), not from an environment variable."""
    if os.name != "nt":
        raise StateDirUnavailable("the machine-wide lock directory needs Windows (known folder API)")
    import ctypes
    from ctypes import wintypes
    folder_id = (ctypes.c_ubyte * 16).from_buffer_copy(
        uuid.UUID("62AB5D82-FDC1-4DC3-A9DD-070D1D495D97").bytes_le)  # FOLDERID_ProgramData
    out = ctypes.c_void_p()
    shell, ole = ctypes.windll.shell32, ctypes.windll.ole32
    shell.SHGetKnownFolderPath.argtypes = [ctypes.c_void_p, wintypes.DWORD, wintypes.HANDLE,
                                           ctypes.POINTER(ctypes.c_void_p)]
    shell.SHGetKnownFolderPath.restype = ctypes.c_long
    hr = shell.SHGetKnownFolderPath(ctypes.byref(folder_id), 0, None, ctypes.byref(out))
    try:
        path = ctypes.wstring_at(out.value) if hr == 0 and out.value else None
    finally:
        ole.CoTaskMemFree(out)
    if not path:
        raise StateDirUnavailable(f"could not resolve the ProgramData known folder (HRESULT {hr})")
    return path


def default_state_dir():
    """The one lock namespace for every production invocation on this machine.

    Resolved from the Windows ProgramData known folder, never from an environment variable (a
    process could set PROGRAMDATA, LOCALAPPDATA, TEMP, ... differently and so split the lock).
    Raises StateDirUnavailable if it cannot be resolved or written; callers must not fall back.
    `state_dir` arguments on the functions exist only so tests can stay out of this directory.
    """
    path = os.path.join(_known_folder_program_data(), "syscad-skills", "live-state")
    try:
        os.makedirs(path, exist_ok=True)
        probe = os.path.join(path, f".probe-{os.getpid()}")
        with open(probe, "w"):
            pass
        os.remove(probe)
    except OSError as e:
        raise StateDirUnavailable(f"lock directory {path} is not accessible: {e}")
    return path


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
    c = sub.add_parser("clear-block", help="after the USER has verified SysCAD is idle; never dispatches")
    c.add_argument("--live-authorized")
    c.add_argument("--copilot-session", required=True)
    c.add_argument("--user-verified-idle", required=True, help="what the user checked")
    k = sub.add_parser("check-script", help="classify a command script; never dispatches or contacts SysCAD")
    k.add_argument("--mode", required=True, help="ProBal or Dynamic (PrjSolverMode in Project.spj)")
    k.add_argument("--script", required=True)
    a = ap.parse_args(argv)

    if a.command == "check-script":
        with open(a.script) as f:
            r = assess_script(f.read().splitlines(), a.mode)
        print(json.dumps(r, indent=2))
        return 0 if r["status"] == "read-only" else 1

    auth = None
    if a.live_authorized:
        with open(a.live_authorized) as f:
            auth = json.load(f)
    try:
        state_dir = default_state_dir()
    except StateDirUnavailable as e:
        print(json.dumps({"status": "refused", "reason": f"{e}; nothing dispatched"}, indent=2))
        return 1
    if a.command == "clear-block":
        r = clear_block(SysCADBoundary(), auth, a.copilot_session, state_dir, a.user_verified_idle)
        print(json.dumps(r, indent=2))
        return 0 if r["status"] in ("cleared", "nothing-to-clear") else 1
    os.makedirs(a.run_dir, exist_ok=True)
    r = report_tags(SysCADBoundary(a.dispatch_timeout), a.tags, a.run_dir, a.project, auth,
                    a.copilot_session, state_dir, a.timeout)
    print(json.dumps(r, indent=2))
    return 0 if r["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
