import json

import pytest

from spark.core.audit import AuditLogger, AuditRecord
from spark.core.errors import ToolError
from spark.core.paths import audit_log_path
from spark.core.tools import (
    RiskLevel,
    ToolRegistry,
    ToolSpec,
    create_default_registry,
    validate_tool_arguments,
)


def test_tool_registry_and_schema_validation():
    registry = ToolRegistry()
    spec = ToolSpec(
        name="echo_item",
        description="Echo a string item.",
        parameters_schema={
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "count": {"type": "integer"},
            },
            "required": ["text"],
            "additionalProperties": False,
        },
        risk_level=RiskLevel.MEDIUM,
        handler=lambda args: {"echo": args["text"], "count": args.get("count", 1)},
    )
    registry.register(spec)
    assert spec.requires_approval is True
    assert registry.schemas()[0]["name"] == "echo_item"

    with pytest.raises(ToolError, match="already registered"):
        registry.register(spec)

    with pytest.raises(ToolError, match="Missing required"):
        validate_tool_arguments(spec.parameters_schema, {})
    with pytest.raises(ToolError, match="Unexpected argument"):
        validate_tool_arguments(spec.parameters_schema, {"text": "ok", "extra": 1})
    with pytest.raises(ToolError, match="must be integer"):
        validate_tool_arguments(spec.parameters_schema, {"text": "ok", "count": True})

    ok_result = registry.execute("echo_item", {"text": "hello", "count": 2})
    assert ok_result.ok is True
    assert ok_result.output == {"echo": "hello", "count": 2}

    bad_result = registry.execute("missing_tool", {})
    assert bad_result.ok is False
    assert "Unknown tool" in (bad_result.error or "")


def test_default_registry_has_low_risk_spark_info():
    registry = create_default_registry()
    spec = registry.get("get_spark_info")
    assert spec.risk_level == RiskLevel.LOW
    assert spec.requires_approval is False
    result = registry.execute("get_spark_info", {})
    assert result.ok is True
    assert result.output["app"] == "SPARK"


def test_audit_logger_redacts_secrets(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    path = audit_log_path()
    logger = AuditLogger(path, secret="my-secret-token")
    logger.record(
        AuditRecord(
            tool_name="echo_item",
            risk_level="medium",
            decision="approved",
            outcome="error",
            arguments={"text": "use my-secret-token and AIza12345678901234567890"},
            error="failed with my-secret-token",
        )
    )
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert "my-secret-token" not in entry["arguments"]["text"]
    assert "AIza" not in entry["arguments"]["text"]
    assert "my-secret-token" not in entry["error"]
    assert "[REDACTED]" in entry["error"]
