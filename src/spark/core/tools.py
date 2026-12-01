"""Core tool registry, JSON schema validation, and risk-level contracts."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from spark import __version__
from spark.core.errors import ToolError


class RiskLevel(StrEnum):
    """Risk classification governing whether user approval is required."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True)
class ToolSpec:
    """Registered tool metadata, JSON parameter schema, and handler."""

    name: str
    description: str
    parameters_schema: dict[str, Any]
    risk_level: RiskLevel
    handler: Callable[[dict[str, Any]], dict[str, Any]]
    sensitive_fields: frozenset[str] = frozenset()

    @property
    def requires_approval(self) -> bool:
        return self.risk_level in (RiskLevel.MEDIUM, RiskLevel.HIGH)


@dataclass(frozen=True)
class ToolCallRequest:
    name: str
    arguments: dict[str, Any]


@dataclass(frozen=True)
class ToolExecutionResult:
    name: str
    ok: bool
    output: dict[str, Any]
    error: str | None = None


_JSON_TYPE_MAP: dict[str, type | tuple[type, ...]] = {
    "string": str,
    "integer": int,
    "number": (int, float),
    "boolean": bool,
    "array": list,
    "object": dict,
}


def validate_tool_arguments(schema: dict[str, Any], arguments: object) -> dict[str, Any]:
    """Validate tool arguments against a JSON object schema."""
    if not isinstance(arguments, dict):
        raise ToolError("Tool arguments must be a JSON object.")
    properties = schema.get("properties", {})
    required = schema.get("required", [])
    for key in required:
        if key not in arguments:
            raise ToolError(f"Missing required argument: {key}")
    if schema.get("additionalProperties", True) is False:
        unknown = [key for key in arguments if key not in properties]
        if unknown:
            raise ToolError(f"Unexpected argument(s): {', '.join(unknown)}")
    for key, value in arguments.items():
        if key not in properties:
            continue
        expected_type = properties[key].get("type")
        if expected_type in _JSON_TYPE_MAP:
            py_type = _JSON_TYPE_MAP[expected_type]
            # bool is a subclass of int in Python; reject booleans for integer/number.
            if expected_type in ("integer", "number") and isinstance(value, bool):
                raise ToolError(f"Argument '{key}' must be {expected_type}.")
            if not isinstance(value, py_type):
                raise ToolError(f"Argument '{key}' must be {expected_type}.")
    return dict(arguments)


class ToolRegistry:
    """In-memory registry of available tools and their JSON schemas."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolSpec] = {}

    def register(self, spec: ToolSpec) -> None:
        name = spec.name.strip()
        if not name:
            raise ToolError("Tool name cannot be empty.")
        if name in self._tools:
            raise ToolError(f"Tool '{name}' is already registered.")
        self._tools[name] = spec

    def get(self, name: str) -> ToolSpec:
        if name not in self._tools:
            raise ToolError(f"Unknown tool: {name}")
        return self._tools[name]

    def list_tools(self) -> tuple[ToolSpec, ...]:
        return tuple(self._tools.values())

    def schemas(self) -> list[dict[str, Any]]:
        return [
            {
                "name": spec.name,
                "description": spec.description,
                "parameters_json_schema": spec.parameters_schema,
            }
            for spec in self._tools.values()
        ]

    def execute(self, name: str, arguments: object) -> ToolExecutionResult:
        try:
            spec = self.get(name)
            validated = validate_tool_arguments(spec.parameters_schema, arguments)
            output = spec.handler(validated)
            return ToolExecutionResult(name=spec.name, ok=True, output=dict(output))
        except ToolError as exc:
            return ToolExecutionResult(name=name, ok=False, output={}, error=str(exc))
        except Exception as exc:
            return ToolExecutionResult(
                name=name, ok=False, output={}, error=f"Tool execution failed: {exc}"
            )


def create_default_registry() -> ToolRegistry:
    """Create the Phase 3 registry with safe read-only app metadata tools."""
    registry = ToolRegistry()
    registry.register(
        ToolSpec(
            name="get_spark_info",
            description="Return SPARK application version and current UTC timestamp.",
            parameters_schema={
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
            risk_level=RiskLevel.LOW,
            handler=lambda _args: {
                "app": "SPARK",
                "version": __version__,
                "utc_time": datetime.now(UTC).isoformat(),
            },
        )
    )
    return registry
