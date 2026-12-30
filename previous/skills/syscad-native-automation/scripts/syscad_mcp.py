"""Optional stdio MCP adapter. Starting the server never connects to SysCAD."""

from dataclasses import dataclass
import importlib.util
import math
import os
from pathlib import Path
import tempfile
from typing import Any

import run_syscad as runner


@dataclass
class LiveContext:
    pid: int
    hwnd: int
    caption: str
    project_loaded: bool
    stopped_idle: bool
    reviewed: bool


def helper_module(skill: str, filename: str):
    script = Path(__file__).resolve().parents[2] / skill / "scripts" / filename
    spec = importlib.util.spec_from_file_location(script.stem, script)
    if spec is None or spec.loader is None:
        raise RuntimeError("Bundled helper is unavailable.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inspect_project(project: str, model: str | None = None) -> dict[str, Any]:
    """Inspect saved state read-only; missing CFG/database produces explicit partial evidence."""
    inspector = helper_module("syscad-project-inspector", "inspect_syscad_project.py")
    return inspector.collect(inspector.find_project(Path(project)), model)


def list_windows() -> list[dict[str, Any]]:
    """Discover existing visible SysCAD windows. Does not activate or launch them."""
    capture = helper_module("syscad-screenshot", "capture_syscad.py")
    capture.set_dpi_awareness()
    return capture.visible_windows()


def capture_window(project: str, pid: int, hwnd: int, output: str) -> dict[str, Any]:
    """Capture one selected SysCAD window to a fresh project-local image; never the desktop."""
    destination = runner.project_path(Path(project).resolve(), output)
    capture = helper_module("syscad-screenshot", "capture_syscad.py")
    dpi = capture.set_dpi_awareness()
    selected = capture.select_window(capture.visible_windows(), pid, hwnd)
    image = capture.capture_window(selected)
    return capture.save_capture(image, destination, dict(selected, backend="PrintWindow", dpi=dpi))


def operation(kind: str, project: str, script: str, marker: str, *,
              approved_scope: str = "", baseline: str | None = None,
              recovery: str | None = None, report_workbooks: list[str] | None = None,
              execute: bool = False, live: LiveContext | None = None,
              timeout: float = 3600) -> dict[str, Any]:
    if kind not in {"report", "inputs", "solve", "save"}:
        raise ValueError("Unsupported operation.")
    if kind != "report" and not approved_scope.strip():
        raise ValueError("Obtain explicit human task/batch approval; saving needs separately explicit approval.")
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Timeout must be positive and finite.")
    plan = runner.preflight(Path(project), Path(script), Path(marker),
                            baseline=baseline, recovery=recovery,
                            allow_write=kind == "inputs", allow_solve=kind == "solve",
                            allow_save=kind == "save", report_workbooks=report_workbooks or ())
    if plan["reloads"]:
        raise ValueError("Explicit reload is not part of the MCP operation contract.")
    if kind == "inputs" and not plan["write_tags"]:
        raise ValueError("Use the report tool for scripts without input changes.")
    if kind in {"solve", "save"} and not plan[kind + "s"]:
        raise ValueError(f"This script has no {kind} operation.")
    if not execute:
        return dict(plan, dry_run=True, approved_scope=approved_scope,
                    approval_evidence="Caller attestation, not independent proof of human consent")
    if os.name != "nt":
        raise RuntimeError("Live tools require the Windows host running the intended SysCAD instance.")
    if live is None or not all((live.project_loaded, live.stopped_idle, live.reviewed)):
        raise ValueError("Current project, stopped-idle state and reviewed operation must be confirmed.")
    identity = runner.live_identity(live.pid, live.hwnd, live.caption, plan["minimum_build"])
    lock = Path(tempfile.gettempdir()) / "syscad-native-runner" / f"{live.pid}.json"
    return runner.dispatch(plan, identity, lock, timeout)


def export_report(project: str, script: str, marker: str,
                  report_workbooks: list[str] | None = None, execute: bool = False,
                  live: LiveContext | None = None, timeout: float = 3600) -> dict[str, Any]:
    """Export CSV/approved XLSX copies without model mutation; preflight by default. No solve/save/import."""
    return operation("report", project, script, marker, report_workbooks=report_workbooks,
                     execute=execute, live=live, timeout=timeout)


def apply_inputs(project: str, script: str, marker: str, approved_scope: str,
                 baseline: str, recovery: str, execute: bool = False,
                 live: LiveContext | None = None, timeout: float = 3600) -> dict[str, Any]:
    """Requires explicit human approval for these inputs/values and restoration. No solve or model save."""
    return operation("inputs", project, script, marker, approved_scope=approved_scope,
                     baseline=baseline, recovery=recovery, execute=execute, live=live, timeout=timeout)


def solve_case(project: str, script: str, marker: str, approved_scope: str,
               execute: bool = False, live: LiveContext | None = None,
               timeout: float = 3600) -> dict[str, Any]:
    """Requires explicit human solve approval for this case/batch. Runs controllers; no input imports or save."""
    return operation("solve", project, script, marker, approved_scope=approved_scope,
                     execute=execute, live=live, timeout=timeout)


def save_project(project: str, script: str, marker: str, approved_scope: str,
                 execute: bool = False, live: LiveContext | None = None,
                 timeout: float = 3600) -> dict[str, Any]:
    """Requires separately explicit human model-save approval; never inferred from solve or report approval."""
    return operation("save", project, script, marker, approved_scope=approved_scope,
                     execute=execute, live=live, timeout=timeout)


def create_server():
    from mcp.server.fastmcp import FastMCP
    from mcp.types import ToolAnnotations

    server = FastMCP("syscad-assistant", instructions=(
        "Read-only inspection and exports are available for requested tasks. "
        "Input changes and solves require human task/batch approval; model saves separately explicit approval. "
        "Approval strings are attestations, not proof. No construction or application lifecycle tools. "
        "Native operations default to preflight; never blindly retry after a timeout."))
    for function in (inspect_project, list_windows):
        server.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))(function)
    for function in (capture_window, export_report):
        server.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                                                idempotentHint=False, openWorldHint=False))(function)
    for function in (apply_inputs, solve_case, save_project):
        server.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                                idempotentHint=False, openWorldHint=False))(function)
    return server


if __name__ == "__main__":
    create_server().run(transport="stdio")