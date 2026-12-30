"""Preflight and dispatch a restricted SSC to one verified existing SysCAD instance."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path, PureWindowsPath
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZipFile

from excel_reports import inspect_workbook


ARITY = {"SetTag": 2, "SetTags": 2, "ReportTags": 3, "ReportConditions": 1,
         "Solve": 0, "SolveUntilCount": 1, "SolveUntilTime": 1, "SaveProject": 0,
         "GenerateTagReport": 2, "GenerateTrendReport": 2, "SaveAndCloseReport": 1}
ARGUMENT = r'(?:"[^"\r\n]*"|[A-Za-z_][A-Za-z_0-9]*|[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)'
ARGUMENTS = re.compile(rf"\s*{ARGUMENT}(?:\s*,\s*{ARGUMENT})*\s*")


def parse_script(path: Path):
    if path.suffix.casefold() != ".ssc":
        raise ValueError("A native .ssc script is required.")
    commands = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith(";"):
            continue
        match = re.fullmatch(r"([A-Za-z]+)\((.*)\)", line)
        if not match or match[1] not in ARITY:
            raise ValueError(f"Unsupported command at {path.name}:{line_number}.")
        text = match[2]
        if text.strip() and not ARGUMENTS.fullmatch(text):
            raise ValueError(f"Use simple double-quoted strings, numeric values and one command per line at {line_number}.")
        args = next(csv.reader([text], skipinitialspace=True, strict=True)) if text.strip() else []
        if any(value != value.strip() for value in args):
            raise ValueError("Leading/trailing parameter whitespace is unsupported; values will not be silently trimmed.")
        if len(args) != ARITY[match[1]]:
            raise ValueError(f"Wrong parameter count for {match[1]} at line {line_number}.")
        commands.append((match[1], args))
    if not commands:
        raise ValueError("Script contains no commands.")
    return commands


def project_path(project: Path, value: str) -> Path:
    value = re.sub(r"^\$(?:PrjFiles|Prj)(?=[\\/]|$)", str(project).replace("\\", "/"), value, flags=re.I)
    if "$" in value:
        raise ValueError(f"Unresolved environment token in path: {value}")
    path = Path(value.replace("\\", "/"))
    path = (path if path.is_absolute() else project / path).resolve()
    if not path.is_relative_to(project):
        raise ValueError("Runner files must remain inside the selected project.")
    return path


def read_taglist(path: Path) -> dict[str, str]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream, strict=True))
    if len(rows) < 2 or len(rows[0]) != 2:
        raise ValueError(f"Expected a two-column TagList with a reserved heading: {path.name}")
    values = {}
    for row in rows[1:]:
        if len(row) != 2 or not row[0].strip() or not row[1].strip():
            raise ValueError(f"Blank/malformed input in {path.name}.")
        if any(value != value.strip() for value in row):
            raise ValueError("TagList whitespace would change the exact input contract; use a separately reviewed workflow.")
        tag, value = row
        if tag in values:
            raise ValueError(f"Duplicate input tag: {tag}")
        validate_value(value)
        values[tag] = value
    return values


def validate_value(value: str):
    if not value or value.casefold() in {"nan", "inf", "+inf", "-inf", "infinity", "null"} or value.startswith("#"):
        raise ValueError(f"Invalid input value: {value!r}")
    try:
        numeric = float(value)
    except ValueError:
        return
    if not math.isfinite(numeric):
        raise ValueError("Non-finite numeric input.")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def preflight(project: Path, script: Path, marker: Path, *, baseline=None,
              recovery=None, reload_owners=(), allow_write=False, allow_solve=False,
              allow_save=False, report_workbooks=()):
    project = project.resolve()
    if not (project / "Project.spj").is_file():
        raise ValueError("Selected directory does not contain Project.spj.")
    script = project_path(project, str(script))
    marker = project_path(project, str(marker))
    files = {script}
    approved = {}
    if baseline is not None:
        baseline = project_path(project, str(baseline))
        approved = read_taglist(baseline)
        files.add(baseline)
    commands = parse_script(script)
    outputs = []
    writes = set()
    write_values = {}
    workbooks = {}
    open_workbooks = set()
    reviewed_workbooks = {project_path(project, str(path)) for path in report_workbooks}
    solves = saves = reloads = False
    for name, args in commands:
        if name == "SetTag":
            tag, value = args
            validate_value(value)
            if tag in {owner + ".Reload" for owner in reload_owners} and value == "1":
                reloads = True
            else:
                writes.add(tag)
                write_values.setdefault(tag, []).append(value)
        elif name == "SetTags":
            if args[0] != "TagList":
                raise ValueError("Only reviewed two-column TagList imports are supported.")
            source = project_path(project, args[1])
            values = read_taglist(source)
            writes.update(values)
            for tag, value in values.items():
                write_values.setdefault(tag, []).append(value)
            files.add(source)
        elif name in {"GenerateTagReport", "GenerateTrendReport"}:
            workbook = project_path(project, args[0])
            if workbook not in reviewed_workbooks or workbook in workbooks:
                raise ValueError("Declare each disposable report copy with --report-workbook; one export per workbook per script.")
            inspect_workbook(workbook)
            workbooks[workbook] = {"sha256": digest(workbook), "mtime_ns": workbook.stat().st_mtime_ns}
            open_workbooks.add(workbook)
        elif name == "SaveAndCloseReport":
            workbook = project_path(project, args[0])
            if workbook not in open_workbooks:
                raise ValueError("SaveAndCloseReport must follow export of the same reviewed workbook.")
            open_workbooks.remove(workbook)
        elif name in {"ReportTags", "ReportConditions"}:
            if name == "ReportTags":
                if args[0] not in {"TagList", "TagTable"}:
                    raise ValueError("Only TagList/TagTable reports are supported.")
                files.add(project_path(project, args[1]))
            output = project_path(project, args[-1])
            if output.suffix.casefold() != ".csv" or not output.parent.is_dir():
                raise ValueError("Prepare the report directory and use a .csv output.")
            if output.exists() or output in outputs:
                raise ValueError(f"Report output must be fresh and unique: {output.name}")
            outputs.append(output)
        elif name.startswith("Solve"):
            solves = True
            if args:
                count = float(args[0])
                if not math.isfinite(count) or count <= 0 or (name == "SolveUntilCount" and not count.is_integer()):
                    raise ValueError("Solve cutoff must be positive; iteration counts must be integers.")
        elif name == "SaveProject":
            saves = True
    if not commands[-1][0].startswith("Report") or not outputs or outputs[-1] != marker:
        raise ValueError("The final command must report to the specified fresh completion marker.")
    if open_workbooks:
        raise ValueError("Each Excel export requires SaveAndCloseReport before the final CSV marker.")
    if writes and not allow_write:
        raise ValueError("Input changes require explicit --allow-write for the approved task/batch.")
    if writes - approved.keys():
        raise ValueError(f"Unapproved write tags: {sorted(writes - approved.keys())}")
    if any(tag.casefold().endswith(".reload") for tag in writes):
        raise ValueError("Reload is an action, not a captured input; use explicit --reload-owner and SetTag.")
    if writes:
        if baseline is None or recovery is None:
            raise ValueError("Writes require captured original inputs and a separate recovery script.")
        recovery = project_path(project, str(recovery))
        recovery_commands = parse_script(recovery)
        if recovery == script or len(recovery_commands) != 1:
            raise ValueError("Recovery must be a separate single SetTags(TagList, baseline) script.")
        name, args = recovery_commands[0]
        if name != "SetTags" or args[0] != "TagList" or project_path(project, args[1]) != baseline:
            raise ValueError("Recovery must import the captured original inputs, without other actions.")
        files.add(recovery)
    if solves and not allow_solve:
        raise ValueError("Solving requires explicit --allow-solve; it executes model controllers.")
    if saves and (not allow_save or writes or solves or reloads):
        raise ValueError("Save requires --allow-save and a separate script after case acceptance.")
    return {"project": str(project), "script": str(script), "marker": str(marker),
            "commands": commands, "write_tags": sorted(writes), "reloads": reloads,
            "write_values": write_values, "outputs": [str(path) for path in outputs],
            "workbooks": {str(path): record for path, record in workbooks.items()},
            "minimum_build": [139, 37057 if any(name in {"ReportConditions", "SolveUntilCount", "SolveUntilTime"} for name, _ in commands) else 37043],
            "solves": solves, "saves": saves,
            "sha256": {str(path): digest(path) for path in sorted(files)}}


def verify_files(plan):
    for filename, expected in plan["sha256"].items():
        if digest(Path(filename)) != expected:
            raise RuntimeError(f"Reviewed file changed: {filename}")


def live_identity(process_id: int, hwnd: int, caption: str, minimum_build=(139, 37057), *, allow_minimized=False):
    import psutil
    import win32gui
    import win32process

    instances = [process for process in psutil.process_iter(["name"])
                 if (process.info["name"] or "").casefold() == "syscad93.exe"]
    if len(instances) != 1 or instances[0].pid != process_id:
        raise RuntimeError("Exactly one SysCAD process matching the selected PID is required.")
    executable = instances[0].exe()
    if PureWindowsPath(executable).name.casefold() != "syscad93.exe":
        raise RuntimeError("Unexpected executable.")
    if not win32gui.IsWindow(hwnd) or (win32gui.IsIconic(hwnd) and not allow_minimized):
        raise RuntimeError("Selected native window is missing or minimized.")
    if win32process.GetWindowThreadProcessId(hwnd)[1] != process_id or win32gui.GetWindowText(hwnd) != caption:
        raise RuntimeError("Native window identity changed; rediscover it.")
    version = re.search(r"Build\s+(\d+)\.(\d+)", caption)
    if not version or tuple(map(int, version.groups())) < tuple(minimum_build):
        raise RuntimeError(f"These commands require verified Build {minimum_build[0]}.{minimum_build[1]} or later.")
    identity = {"pid": process_id, "hwnd": hwnd, "caption": caption,
                "executable": executable, "process_created": instances[0].create_time()}
    if allow_minimized:
        identity["allow_minimized"] = True
    return identity


def recheck_identity(identity, minimum_build):
    current = live_identity(identity["pid"], identity["hwnd"], identity["caption"], minimum_build,
                            allow_minimized=identity.get("allow_minimized", False))
    if current != identity:
        raise RuntimeError("Instance changed since review; rediscover the current project and process.")


def acquire_lock(path: Path, record: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2)


def closed_bytes(path: Path, started: float, limit=16 * 1024 * 1024):
    import win32file

    if not path.exists():
        return None
    if path.stat().st_mtime < started - 2:
        raise RuntimeError("Completion file is older than dispatch.")
    try:
        handle = win32file.CreateFile(str(path), 0x80000000, 0, None, 3, 0, None)
    except win32file.error as error:
        if error.winerror in {2, 32, 33}:
            return None
        raise
    try:
        size = win32file.GetFileSize(handle)
        if not size or size > limit:
            raise RuntimeError("Completion report is empty or too large; use a small final report.")
        _, content = win32file.ReadFile(handle, size)
    finally:
        handle.Close()
    return content


def closed_csv(path: Path, started: float):
    content = closed_bytes(path, started)
    if content is None:
        return None
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("mbcs")
    rows = list(csv.reader(io.StringIO(text), strict=True))
    if not rows or not any(cell.strip() for cell in rows[0]):
        raise RuntimeError("Completion report has no CSV heading.")
    return rows


def taglist_diagnostics(rows):
    if not rows or [cell.strip().casefold() for cell in rows[0]] != ["tag", "value"]:
        return {"checked": False, "reason": "Only a two-column Tag,Value marker is inspected."}
    seen = set()
    blanks = []
    duplicates = []
    malformed = []
    for line_number, row in enumerate(rows[1:], 2):
        if len(row) != 2 or not row[0].strip():
            malformed.append(line_number)
            continue
        tag, value = row
        if tag in seen:
            duplicates.append(tag)
        seen.add(tag)
        if not value.strip():
            blanks.append(tag)
    return {"checked": True, "blank_value_tags": blanks,
            "duplicate_tags": duplicates, "malformed_rows": malformed,
            "note": "Blanks may be valid strings or unresolved tags. Check expected tags, values and native messages; this is not engineering acceptance."}


def verify_workbooks(plan, started):
    for filename, original in plan["workbooks"].items():
        path = Path(filename)
        content = closed_bytes(path, started, 64 * 1024 * 1024)
        if content is None or path.stat().st_mtime_ns == original["mtime_ns"]:
            raise RuntimeError("Excel output is not freshly saved and closed; completion is unresolved.")
        with ZipFile(io.BytesIO(content)) as archive:
            if "xl/workbook.xml" not in archive.namelist() or archive.testzip() is not None:
                raise RuntimeError("Excel output is not a valid complete workbook.")


class ReportWatcher:
    def __init__(self, marker: Path):
        import win32file

        self.marker = marker
        self.handle = win32file.FindFirstChangeNotification(str(marker.parent), False, 0x1 | 0x8 | 0x10)

    def wait(self, started: float, timeout: float):
        import win32event
        import win32file

        deadline = time.monotonic() + timeout
        while True:
            win32file.FindNextChangeNotification(self.handle)
            rows = closed_csv(self.marker, started)
            if rows is not None:
                return rows
            remaining = deadline - time.monotonic()
            if remaining <= 0 or win32event.WaitForSingleObject(self.handle, max(1, int(remaining * 1000))) != win32event.WAIT_OBJECT_0:
                raise TimeoutError("Completion is unresolved. SysCAD was NOT cancelled; inspect it before any new dispatch.")

    def close(self):
        import win32file

        win32file.FindCloseChangeNotification(self.handle)


def dispatch(plan, identity, lock: Path, timeout: float, *, watcher_factory=ReportWatcher,
             launch=subprocess.Popen, identity_check=recheck_identity):
    record = dict(plan, identity=identity, started=time.time())
    acquire_lock(lock, record)
    watcher = None
    started = complete = False
    try:
        verify_files(plan)
        identity_check(identity, plan["minimum_build"])
        for filename, original in plan["workbooks"].items():
            if digest(Path(filename)) != original["sha256"]:
                raise RuntimeError("Reviewed workbook changed before dispatch.")
        if any(Path(filename).exists() for filename in plan["outputs"]):
            raise RuntimeError("A report output appeared before dispatch.")
        marker = Path(plan["marker"])
        if marker.exists():
            raise RuntimeError("Completion marker appeared before dispatch.")
        watcher = watcher_factory(marker)
        started = True
        sender = launch([identity["executable"], "--sendrequired", "--script", plan["script"]],
                        cwd=plan["project"])
        rows = watcher.wait(record["started"], timeout)
        sender.wait(timeout=10)
        verify_workbooks(plan, record["started"])
        verify_files(plan)
        final_name, final_args = plan["commands"][-1]
        diagnostics = taglist_diagnostics(rows) if final_name == "ReportTags" and final_args[0] == "TagList" else None
        complete = True
        return {"script_completed": True, "report_rows": len(rows), "marker": plan["marker"],
                "sender_exit_code": sender.returncode,
            "taglist_diagnostics": diagnostics,
                "engineering_accepted": False, "note": "Inspect report values, native messages, convergence and balances separately."}
    finally:
        if watcher is not None:
            watcher.close()
        if complete or not started:
            lock.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--script", required=True, type=Path)
    parser.add_argument("--marker", required=True, type=Path)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--recovery", type=Path)
    parser.add_argument("--reload-owner", action="append", default=[])
    parser.add_argument("--allow-write", action="store_true")
    parser.add_argument("--report-workbook", action="append", default=[], type=Path)
    parser.add_argument("--allow-solve", action="store_true")
    parser.add_argument("--allow-save", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--pid", type=int)
    parser.add_argument("--hwnd", type=lambda value: int(value, 0))
    parser.add_argument("--caption")
    parser.add_argument("--confirm-project-loaded", action="store_true")
    parser.add_argument("--confirm-stopped-idle", action="store_true")
    parser.add_argument("--confirm-reviewed", action="store_true")
    parser.add_argument("--timeout", type=float, default=3600)
    args = parser.parse_args()
    try:
        if not math.isfinite(args.timeout) or args.timeout <= 0:
            raise ValueError("Timeout must be finite and positive.")
        plan = preflight(args.project, args.script, args.marker, baseline=args.baseline,
                         recovery=args.recovery, reload_owners=args.reload_owner,
                         allow_write=args.allow_write, allow_solve=args.allow_solve,
                         allow_save=args.allow_save, report_workbooks=args.report_workbook)
        if not args.execute:
            print(json.dumps(dict(plan, dry_run=True), indent=2))
            return 0
        if os.name != "nt":
            raise RuntimeError("Native dispatch requires Windows.")
        if not all((args.pid, args.hwnd, args.caption, args.confirm_project_loaded,
                    args.confirm_stopped_idle, args.confirm_reviewed)):
            raise ValueError("Execution requires PID/HWND/caption and explicit project, stopped-idle and review confirmations.")
        identity = live_identity(args.pid, args.hwnd, args.caption, plan["minimum_build"])
        lock = Path(tempfile.gettempdir()) / "syscad-native-runner" / f"{args.pid}.json"
        print(f"Run lock: {lock}", flush=True)
        print(json.dumps(dispatch(plan, identity, lock, args.timeout), indent=2))
        return 0
    except (OSError, ValueError, RuntimeError, ImportError, csv.Error, BadZipFile, ParseError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"Runner stopped: {error}\nNo automatic restoration, cancellation or resubmission was performed.\n")


if __name__ == "__main__":
    raise SystemExit(main())