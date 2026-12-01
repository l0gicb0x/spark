"""Small, bounded Windows UI Automation operations for Phase 5."""

import os
from typing import Any

from spark.core.errors import ToolError
from spark.core.tools import RiskLevel, ToolRegistry, ToolSpec

MAX_TREE_DEPTH = 6
MAX_TREE_CONTROLS = 200
MAX_SELECTOR_LENGTH = 160
MAX_TEXT_LENGTH = 2000
MAX_BROWSER_TEXT_LENGTH = 12000


class WindowsUIAutomation:
    """Inspect accessible control metadata and perform targeted actions via UIA."""

    def __init__(self, desktop_factory=None) -> None:
        self.desktop_factory = desktop_factory

    def _desktop(self):
        if os.name != "nt":
            raise ToolError("Desktop UI Automation is available only on Windows.")
        if self.desktop_factory is not None:
            return self.desktop_factory()
        try:
            from pywinauto import Desktop

            return Desktop(backend="uia")
        except Exception as exc:
            raise ToolError("Windows UI Automation could not be initialized.") from exc

    def _window(self, title: str):
        title = title.strip()
        if not title or len(title) > MAX_SELECTOR_LENGTH:
            raise ToolError("Window title is empty or too long.")
        try:
            matches = [
                window
                for window in self._desktop().windows(visible_only=True)
                if window.window_text().strip().casefold() == title.casefold()
                and window.is_visible()
            ]
        except ToolError:
            raise
        except Exception as exc:
            raise ToolError("Windows could not inspect accessible windows.") from exc
        if len(matches) != 1:
            raise ToolError(
                "No visible window has that exact title."
                if not matches
                else "More than one visible window has that title; choose a unique title."
            )
        return matches[0]

    @staticmethod
    def _metadata(control, depth: int) -> dict[str, Any]:
        info = control.element_info
        try:
            enabled = bool(control.is_enabled())
        except Exception:
            enabled = False
        try:
            visible = bool(control.is_visible())
        except Exception:
            visible = False
        return {
            "depth": depth,
            "control_type": str(info.control_type or ""),
            "name": str(info.name or "")[:200],
            "automation_id": str(info.automation_id or "")[:160],
            "enabled": enabled,
            "visible": visible,
        }

    def inspect_window(self, window_title: str) -> dict[str, Any]:
        root = self._window(window_title)
        controls: list[dict[str, Any]] = []
        truncated = False

        def visit(parent, depth: int) -> None:
            nonlocal truncated
            if depth > MAX_TREE_DEPTH:
                truncated = True
                return
            try:
                children = parent.children()
            except Exception:
                truncated = True
                return
            for child in children:
                if len(controls) >= MAX_TREE_CONTROLS:
                    truncated = True
                    return
                metadata = self._metadata(child, depth)
                controls.append(metadata)
                if depth < MAX_TREE_DEPTH:
                    visit(child, depth + 1)

        visit(root, 1)
        return {"window_title": window_title, "controls": controls, "truncated": truncated}

    def read_window_text(self, window_title: str) -> dict[str, Any]:
        """Return bounded accessible names from a visible window, never field values."""
        inspected = self.inspect_window(window_title)
        page_types = {"Text", "Document", "Hyperlink", "Heading", "ListItem"}
        parts: list[str] = []
        size = 0
        truncated = inspected["truncated"]
        for control in inspected["controls"]:
            name = control["name"].strip()
            if control["control_type"] not in page_types or not name:
                continue
            if size + len(name) + 1 > MAX_BROWSER_TEXT_LENGTH:
                truncated = True
                break
            parts.append(name)
            size += len(name) + 1
        if not parts:
            raise ToolError(
                "This window did not expose readable page text through Windows accessibility."
            )
        return {
            "window_title": window_title,
            "text": "\n".join(parts),
            "truncated": truncated,
        }

    def _find_control(self, window_title: str, selector: str, match_by: str, control_type: str):
        selector = selector.strip()
        if not selector or len(selector) > MAX_SELECTOR_LENGTH:
            raise ToolError("Control selector is empty or too long.")
        if match_by not in ("name", "automation_id"):
            raise ToolError("Control matching must use name or automation_id.")
        root = self._window(window_title)
        matches = []
        count = 0
        incomplete = False

        def visit(parent, depth: int) -> None:
            nonlocal count, incomplete
            if depth > MAX_TREE_DEPTH or count >= MAX_TREE_CONTROLS:
                incomplete = True
                return
            try:
                children = parent.children()
            except Exception:
                incomplete = True
                return
            for child in children:
                if count >= MAX_TREE_CONTROLS:
                    incomplete = True
                    return
                count += 1
                info = child.element_info
                value = info.name if match_by == "name" else info.automation_id
                if (
                    str(value or "").casefold() == selector.casefold()
                    and str(info.control_type or "") == control_type
                ):
                    matches.append(child)
                if depth < MAX_TREE_DEPTH:
                    visit(child, depth + 1)

        visit(root, 1)
        if incomplete:
            raise ToolError(
                "The control tree is too large or incomplete; SPARK cannot verify a unique match."
            )
        if len(matches) != 1:
            raise ToolError(
                "No accessible control matched that selector."
                if not matches
                else "That selector matches multiple controls; use a unique automation ID."
            )
        control = matches[0]
        if not control.is_visible() or not control.is_enabled():
            raise ToolError("That control is hidden or disabled.")
        return control

    def click_button(
        self, window_title: str, selector: str, match_by: str, control_type: str
    ) -> dict[str, str]:
        if control_type != "Button":
            raise ToolError("Only accessible Button controls can be clicked in this phase.")
        control = self._find_control(window_title, selector, match_by, "Button")
        try:
            control.click_input()
        except Exception as exc:
            raise ToolError("Windows could not activate that button.") from exc
        return {"clicked": selector, "window_title": window_title}

    def click_hyperlink(
        self, window_title: str, selector: str, match_by: str
    ) -> dict[str, str]:
        """Activate one uniquely matched accessible Hyperlink in a visible window."""
        control = self._find_control(window_title, selector, match_by, "Hyperlink")
        try:
            control.click_input()
        except Exception as exc:
            raise ToolError("Windows could not activate that accessible link.") from exc
        return {"clicked_link": selector, "window_title": window_title}

    def set_text(
        self,
        window_title: str,
        selector: str,
        match_by: str,
        text: str,
        control_type: str,
    ) -> dict[str, str]:
        if control_type != "Edit":
            raise ToolError("Text can be entered only in accessible Edit controls.")
        if len(text) > MAX_TEXT_LENGTH:
            raise ToolError(f"Text is limited to {MAX_TEXT_LENGTH} characters.")
        control = self._find_control(window_title, selector, match_by, "Edit")
        element = getattr(control.element_info, "_element", None)
        try:
            is_password = bool(element.CurrentIsPassword)
        except Exception as exc:
            raise ToolError(
                "Windows did not confirm this is a non-password field; text entry stopped."
            ) from exc
        if is_password:
            raise ToolError("Text entry into password fields is blocked.")
        try:
            control.set_edit_text(text)
        except Exception as exc:
            raise ToolError("Windows could not set text in that field.") from exc
        return {"updated_control": selector, "window_title": window_title}


def register_ui_automation_tools(
    registry: ToolRegistry, automation: WindowsUIAutomation
) -> ToolRegistry:
    """Register read and action tools, all approval gated due to screen privacy."""
    registry.register(
        ToolSpec(
            name="inspect_window_controls",
            description=(
                "Inspect accessible control metadata in a visible window. "
                "Never returns field values."
            ),
            parameters_schema={
                "type": "object",
                "properties": {"window_title": {"type": "string"}},
                "required": ["window_title"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.HIGH,
            handler=lambda args: automation.inspect_window(args["window_title"]),
        )
    )
    selector_properties = {
        "window_title": {"type": "string"},
        "selector": {"type": "string"},
        "match_by": {"type": "string", "enum": ["name", "automation_id"]},
        "control_type": {"type": "string"},
    }
    registry.register(
        ToolSpec(
            name="click_accessible_button",
            description="Click one uniquely matched, enabled Button in a visible window.",
            parameters_schema={
                "type": "object",
                "properties": selector_properties,
                "required": ["window_title", "selector", "match_by", "control_type"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.HIGH,
            handler=lambda args: automation.click_button(
                args["window_title"], args["selector"], args["match_by"], args["control_type"]
            ),
        )
    )
    text_properties = {
        **selector_properties,
        "text": {"type": "string"},
    }
    registry.register(
        ToolSpec(
            name="set_accessible_text",
            description="Set user-provided text in one uniquely matched non-password Edit control.",
            parameters_schema={
                "type": "object",
                "properties": text_properties,
                "required": ["window_title", "selector", "match_by", "control_type", "text"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.HIGH,
            handler=lambda args: automation.set_text(
                args["window_title"],
                args["selector"],
                args["match_by"],
                args["text"],
                args["control_type"],
            ),
            sensitive_fields=frozenset({"text"}),
        )
    )
    return registry
