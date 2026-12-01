"""Bounded Windows system tools used by the Phase 4 tool registry."""

import ctypes
import os
import platform
import shutil
from ctypes import wintypes
from pathlib import Path
from typing import Any

from spark.core.errors import ToolError
from spark.core.tools import RiskLevel, ToolRegistry, ToolSpec, create_default_registry


class StartMenuApps:
    """Index Start Menu and Desktop shortcuts and launch only indexed entries."""

    def __init__(self, roots: tuple[Path, ...] | None = None) -> None:
        if roots is None:
            roots = tuple(
                Path(base) / "Microsoft/Windows/Start Menu/Programs"
                for base in (os.environ.get("APPDATA"), os.environ.get("PROGRAMDATA"))
                if base
            ) + tuple(
                Path(base) / "Desktop"
                for base in (
                    os.environ.get("USERPROFILE") or str(Path.home()),
                    os.environ.get("PUBLIC"),
                )
                if base
            )
        self.roots = roots

    def list_apps(self) -> list[dict[str, str]]:
        entries: dict[str, dict[str, str]] = {}
        for root in self.roots:
            if not root.is_dir():
                continue
            try:
                shortcuts = root.rglob("*.lnk")
                for shortcut in shortcuts:
                    if not shortcut.is_file():
                        continue
                    name = shortcut.stem
                    key = name.casefold()
                    entries.setdefault(key, {"name": name, "path": str(shortcut)})
            except OSError:
                continue
        return sorted(entries.values(), key=lambda app: app["name"].casefold())

    def launch(self, app_name: str) -> dict[str, Any]:
        app = next(
            (item for item in self.list_apps() if item["name"].casefold() == app_name.casefold()),
            None,
        )
        if app is None:
            raise ToolError("That app is not in the Start Menu or Desktop shortcut list.")
        try:
            os.startfile(app["path"])
        except (OSError, AttributeError) as exc:
            raise ToolError(f"Windows could not open {app['name']}.") from exc
        return {"launched": app["name"]}


def _windows_info() -> dict[str, Any]:
    info: dict[str, Any] = {
        "os": platform.platform(),
        "computer_name": platform.node(),
        "processor": platform.processor() or "Unknown",
    }
    if os.name == "nt":

        class MemoryStatus(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        memory = MemoryStatus()
        memory.dwLength = ctypes.sizeof(memory)
        global_memory_status = ctypes.windll.kernel32.GlobalMemoryStatusEx
        global_memory_status.argtypes = [ctypes.POINTER(MemoryStatus)]
        global_memory_status.restype = wintypes.BOOL
        if global_memory_status(ctypes.byref(memory)):
            info["memory_total_gb"] = round(memory.ullTotalPhys / 1024**3, 1)
            info["memory_available_gb"] = round(memory.ullAvailPhys / 1024**3, 1)
    try:
        disk = shutil.disk_usage(Path.home())
        info["home_drive_free_gb"] = round(disk.free / 1024**3, 1)
    except OSError:
        pass
    return info


def visible_windows() -> list[tuple[str, int]]:
    if os.name != "nt":
        return []
    user32 = ctypes.windll.user32
    results: list[tuple[str, int]] = []
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.EnumWindows.argtypes = [callback_type, wintypes.LPARAM]
    user32.EnumWindows.restype = wintypes.BOOL

    def collect(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            if length:
                title = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, title, length + 1)
                if title.value.strip():
                    handle = hwnd if isinstance(hwnd, int) else hwnd.value
                    if handle is not None:
                        results.append((title.value, handle))
        return True

    callback = callback_type(collect)
    user32.EnumWindows(callback, 0)
    return results


def create_phase4_registry(
    *,
    apps: StartMenuApps,
    clipboard_history,
) -> ToolRegistry:
    """Extend the safe Phase 3 registry with bounded system tools."""
    registry = create_default_registry()
    registry.register(
        ToolSpec(
            name="get_system_info",
            description="Get basic operating system, memory, and free disk information.",
            parameters_schema={"type": "object", "properties": {}, "additionalProperties": False},
            risk_level=RiskLevel.LOW,
            handler=lambda _args: _windows_info(),
        )
    )
    registry.register(
        ToolSpec(
            name="list_apps",
            description="List apps from Start Menu and user or public Desktop shortcuts.",
            parameters_schema={"type": "object", "properties": {}, "additionalProperties": False},
            risk_level=RiskLevel.LOW,
            handler=lambda _args: {"apps": apps.list_apps()},
        )
    )
    registry.register(
        ToolSpec(
            name="launch_app",
            description="Open an app by exact name from indexed Start Menu or Desktop shortcuts.",
            parameters_schema={
                "type": "object",
                "properties": {"app_name": {"type": "string"}},
                "required": ["app_name"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.LOW,
            handler=lambda args: apps.launch(args["app_name"]),
        )
    )
    registry.register(
        ToolSpec(
            name="list_windows",
            description="List visible top-level window titles that can be switched to.",
            parameters_schema={"type": "object", "properties": {}, "additionalProperties": False},
            risk_level=RiskLevel.LOW,
            handler=lambda _args: {"windows": [title for title, _hwnd in visible_windows()]},
        )
    )
    registry.register(
        ToolSpec(
            name="switch_window",
            description="Bring a visible window with the exact title to the foreground.",
            parameters_schema={
                "type": "object",
                "properties": {"title": {"type": "string"}},
                "required": ["title"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.LOW,
            handler=_switch_window,
        )
    )
    registry.register(
        ToolSpec(
            name="get_clipboard_history",
            description="Read recent clipboard text captured while clipboard history was enabled.",
            parameters_schema={"type": "object", "properties": {}, "additionalProperties": False},
            risk_level=RiskLevel.HIGH,
            handler=lambda _args: {"items": clipboard_history()},
        )
    )
    return registry


def _switch_window(args: dict[str, Any]) -> dict[str, str]:
    title = args["title"].strip()
    if not title:
        raise ToolError("Window title cannot be empty.")
    match = next(
        (hwnd for name, hwnd in visible_windows() if name.casefold() == title.casefold()), None
    )
    if match is None:
        raise ToolError("No visible window has that exact title.")
    user32 = ctypes.windll.user32
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindow.restype = wintypes.BOOL
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.SetForegroundWindow.restype = wintypes.BOOL
    user32.ShowWindow(match, 9)  # SW_RESTORE
    if not user32.SetForegroundWindow(match):
        raise ToolError("Windows did not allow that window to become active.")
    return {"activated": title}
