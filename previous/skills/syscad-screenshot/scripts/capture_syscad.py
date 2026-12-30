"""Capture a selected existing SysCAD window without interacting with it."""

from __future__ import annotations

import argparse
import ctypes
import json
import os
from datetime import datetime, timezone
from pathlib import Path, PureWindowsPath


def windows_api():
    if os.name != "nt":
        raise RuntimeError("Window capture requires Windows.")
    import win32api
    import win32gui
    import win32process
    import win32ui

    return win32api, win32gui, win32process, win32ui


def set_dpi_awareness() -> str:
    context = ctypes.windll.user32.SetThreadDpiAwarenessContext
    context.argtypes = [ctypes.c_void_p]
    context.restype = ctypes.c_void_p
    if context(ctypes.c_void_p(-4)):
        return "per-monitor-v2 thread"
    result = ctypes.windll.shcore.SetProcessDpiAwareness(2)
    if result == 0:
        return "per-monitor process"
    raise RuntimeError("Cannot establish DPI awareness; capture refused.")


def visible_windows() -> list[dict]:
    win32api, win32gui, win32process, _ = windows_api()
    records = []

    def visit(hwnd, _context):
        if not win32gui.IsWindowVisible(hwnd):
            return
        title = win32gui.GetWindowText(hwnd)
        if not title:
            return
        _, process_id = win32process.GetWindowThreadProcessId(hwnd)
        try:
            process = win32api.OpenProcess(0x410, False, process_id)
            try:
                executable = win32process.GetModuleFileNameEx(process, 0)
            finally:
                process.Close()
        except win32api.error:
            return
        if PureWindowsPath(executable).name.casefold() != "syscad93.exe":
            return
        records.append({
            "hwnd": hwnd,
            "pid": process_id,
            "title": title,
            "executable": executable,
            "rect": list(win32gui.GetWindowRect(hwnd)),
            "minimized": bool(win32gui.IsIconic(hwnd)),
        })

    win32gui.EnumWindows(visit, None)
    return records


def select_window(records, process_id=None, hwnd=None, foreground=None):
    matches = [record for record in records
               if (process_id is None or record["pid"] == process_id)
               and (hwnd is None or record["hwnd"] == hwnd)
               and (foreground is None or record["hwnd"] == foreground)]
    if len(matches) != 1:
        raise ValueError(f"Expected one visible SysCAD window; found {len(matches)}. Use --list and select PID/HWND.")
    selected = matches[0]
    if selected["minimized"]:
        raise ValueError("Selected window is minimized; ask the user to reveal it.")
    return selected


def verify_identity(before, after):
    for field in ("hwnd", "pid", "title", "executable", "rect", "minimized"):
        if before[field] != after[field]:
            raise RuntimeError(f"Window {field} changed during capture; rediscover and retry.")


def capture_window(selected):
    from PIL import Image

    _, win32gui, _, win32ui = windows_api()
    hwnd = selected["hwnd"]
    left, top, right, bottom = selected["rect"]
    width, height = right - left, bottom - top
    if width <= 0 or height <= 0:
        raise ValueError("Window has no drawable area.")
    window_dc = win32gui.GetWindowDC(hwnd)
    source = memory = bitmap = previous = None
    try:
        source = win32ui.CreateDCFromHandle(window_dc)
        memory = source.CreateCompatibleDC()
        bitmap = win32ui.CreateBitmap()
        bitmap.CreateCompatibleBitmap(source, width, height)
        previous = memory.SelectObject(bitmap)
        print_window = ctypes.windll.user32.PrintWindow
        print_window.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
        print_window.restype = ctypes.c_bool
        if not print_window(hwnd, memory.GetSafeHdc(), 2):
            raise RuntimeError("PrintWindow failed; no desktop fallback was attempted.")
        image = Image.frombuffer("RGB", (width, height), bitmap.GetBitmapBits(True),
                                 "raw", "BGRX", 0, 1).copy()
    finally:
        if memory is not None:
            if previous is not None:
                memory.SelectObject(previous)
            memory.DeleteDC()
        if bitmap is not None:
            win32gui.DeleteObject(bitmap.GetHandle())
        if source is not None:
            source.DeleteDC()
        win32gui.ReleaseDC(hwnd, window_dc)
    verify_identity(selected, select_window(visible_windows(), selected["pid"], hwnd))
    return image


def save_capture(image, output: Path, metadata: dict):
    from PIL import ImageStat

    if output.suffix.casefold() != ".png":
        raise ValueError("Output must be a PNG path.")
    if max(ImageStat.Stat(image.convert("RGB")).stddev) < 0.1:
        raise RuntimeError("Capture is uniformly blank; reveal the window and inspect again.")
    metadata_path = output.with_suffix(output.suffix + ".json")
    if output.exists() or metadata_path.exists():
        raise FileExistsError("Output or metadata already exists; choose a new evidence path.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        image.save(stream, format="PNG")
    metadata = dict(metadata, captured_utc=datetime.now(timezone.utc).isoformat(),
                    size=list(image.size), image=str(output.resolve()))
    with metadata_path.open("x", encoding="utf-8") as stream:
        json.dump(metadata, stream, indent=2)
    return metadata


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--pid", type=int)
    parser.add_argument("--hwnd", type=lambda value: int(value, 0))
    parser.add_argument("--foreground", action="store_true")
    parser.add_argument("--desktop", action="store_true", help="Explicitly requested full desktop capture only")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        _, win32gui, _, _ = windows_api()
        dpi = set_dpi_awareness()
        if args.list:
            print(json.dumps(visible_windows(), indent=2))
            return 0
        if args.output is None:
            parser.error("--output is required for capture")
        if args.desktop:
            if args.pid is not None or args.hwnd is not None or args.foreground:
                parser.error("--desktop cannot be combined with a window selector")
            from PIL import ImageGrab

            image = ImageGrab.grab(all_screens=True)
            metadata = {"backend": "desktop ImageGrab", "dpi": dpi}
        else:
            foreground = win32gui.GetForegroundWindow() if args.foreground else None
            selected = select_window(visible_windows(), args.pid, args.hwnd, foreground)
            image = capture_window(selected)
            metadata = dict(selected, backend="PrintWindow", dpi=dpi)
        print(json.dumps(save_capture(image, args.output, metadata), indent=2))
        return 0
    except (OSError, RuntimeError, ValueError, ImportError) as error:
        parser.exit(1, f"Capture refused: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())