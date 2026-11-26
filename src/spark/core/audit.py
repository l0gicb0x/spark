"""Append-only JSONL audit logging for tool approvals and executions."""

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from spark.core.logging_setup import KEY_PATTERN


def _redact_value(value: Any, secret: str | None = None) -> Any:
    if isinstance(value, str):
        text = value.replace(secret, "[REDACTED]") if secret else value
        return KEY_PATTERN.sub("[REDACTED]", text)
    if isinstance(value, dict):
        return {k: _redact_value(v, secret) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact_value(item, secret) for item in value]
    return value


@dataclass(frozen=True)
class AuditRecord:
    tool_name: str
    risk_level: str
    decision: str
    outcome: str
    arguments: dict[str, Any]
    error: str | None = None


class AuditLogger:
    """Writes redacted tool-execution audit events to a JSONL file."""

    def __init__(self, path: Path, secret: str | None = None) -> None:
        self.path = path
        self.secret = secret

    def record(self, event: AuditRecord) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "timestamp": datetime.now(UTC).isoformat(),
            "tool_name": event.tool_name,
            "risk_level": event.risk_level,
            "decision": event.decision,
            "outcome": event.outcome,
            "arguments": _redact_value(event.arguments, self.secret),
            "error": _redact_value(event.error, self.secret) if event.error else None,
        }
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
