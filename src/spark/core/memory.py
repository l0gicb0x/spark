"""Local, user-controlled memories and saved routines for Phase 7."""

import json
import os
import tempfile
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from spark.core.errors import ToolError
from spark.core.tools import RiskLevel, ToolRegistry, ToolSpec

MAX_MEMORIES = 200
MAX_MEMORY_CHARS = 1000
MAX_ROUTINES = 50
MAX_ROUTINE_STEPS = 20
MAX_STEP_CHARS = 500
MAX_ROUTINE_NAME_CHARS = 80
MAX_STORE_BYTES = 3_000_000


@dataclass(frozen=True)
class Memory:
    id: str
    text: str
    created_at: str


@dataclass(frozen=True)
class Routine:
    id: str
    name: str
    steps: tuple[str, ...]
    created_at: str
    updated_at: str


def _write_records(path: Path, key: str, records: list[dict[str, Any]]) -> None:
    """Atomically write a versioned data file, preserving it on write failure."""
    temporary: str | None = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=path.parent, delete=False
        ) as file:
            temporary = file.name
            json.dump({"version": 1, key: records}, file, ensure_ascii=False, indent=2)
            file.flush()
            os.fsync(file.fileno())
        Path(temporary).replace(path)
    except OSError as exc:
        raise ToolError(f"SPARK could not save {path.name}: {exc}") from exc
    finally:
        if temporary and Path(temporary).exists():
            Path(temporary).unlink(missing_ok=True)


class PersonalDataStore:
    """Stores only items the user explicitly asks SPARK to remember or save."""

    def __init__(self, memories_path: Path, routines_path: Path) -> None:
        self.memories_path = memories_path
        self.routines_path = routines_path

    @staticmethod
    def _load(path: Path, key: str, fields: dict[str, type]) -> list[dict[str, Any]]:
        if not path.exists():
            return []
        try:
            if path.stat().st_size > MAX_STORE_BYTES:
                raise ToolError(f"{path.name} is larger than the supported local data limit.")
            document = json.loads(path.read_text(encoding="utf-8"))
        except ToolError:
            raise
        except (OSError, json.JSONDecodeError) as exc:
            raise ToolError(
                f"SPARK could not read {path.name}. It was left unchanged; "
                "repair or remove the file before trying again."
            ) from exc
        if not isinstance(document, dict) or document.get("version") != 1:
            raise ToolError(f"{path.name} has an unsupported format and was left unchanged.")
        records = document.get(key)
        if not isinstance(records, list):
            raise ToolError(f"{path.name} has an invalid format and was left unchanged.")
        record_limit = MAX_MEMORIES if key == "memories" else MAX_ROUTINES
        if len(records) > record_limit:
            raise ToolError(f"{path.name} has too many records and was left unchanged.")
        for record in records:
            if not isinstance(record, dict) or any(
                not isinstance(record.get(name), expected)
                for name, expected in fields.items()
            ):
                raise ToolError(f"{path.name} has an invalid record and was left unchanged.")
            if "steps" in record and (
                not isinstance(record["steps"], list)
                or any(not isinstance(step, str) for step in record["steps"])
            ):
                raise ToolError(f"{path.name} has invalid routine steps and was left unchanged.")
            if key == "memories" and (
                not record["text"]
                or len(record["text"]) > MAX_MEMORY_CHARS
                or not record["id"]
            ):
                raise ToolError(f"{path.name} has an invalid memory and was left unchanged.")
            if key == "routines" and (
                not record["name"]
                or len(record["name"]) > MAX_ROUTINE_NAME_CHARS
                or not record.get("steps")
                or len(record["steps"]) > MAX_ROUTINE_STEPS
                or any(not step or len(step) > MAX_STEP_CHARS for step in record["steps"])
                or not record["id"]
            ):
                raise ToolError(f"{path.name} has an invalid routine and was left unchanged.")
        return records

    def memories(self) -> list[Memory]:
        rows = self._load(
            self.memories_path,
            "memories",
            {"id": str, "text": str, "created_at": str},
        )
        return [Memory(row["id"], row["text"], row["created_at"]) for row in rows]

    def remember(self, text: str) -> dict[str, str]:
        value = text.strip()
        if not value or len(value) > MAX_MEMORY_CHARS:
            raise ToolError(f"A memory must contain 1 to {MAX_MEMORY_CHARS} characters.")
        records = self._load(
            self.memories_path,
            "memories",
            {"id": str, "text": str, "created_at": str},
        )
        duplicate = next(
            (row for row in records if row["text"].casefold() == value.casefold()), None
        )
        if duplicate:
            return {"id": duplicate["id"], "text": duplicate["text"], "status": "already_saved"}
        if len(records) >= MAX_MEMORIES:
            raise ToolError(f"SPARK can store up to {MAX_MEMORIES} memories.")
        record = {
            "id": uuid.uuid4().hex[:8],
            "text": value,
            "created_at": datetime.now(UTC).isoformat(),
        }
        records.append(record)
        _write_records(self.memories_path, "memories", records)
        return {"id": record["id"], "text": value, "status": "saved"}

    def forget(self, memory_id: str, expected_text: str) -> dict[str, str]:
        records = self._load(
            self.memories_path,
            "memories",
            {"id": str, "text": str, "created_at": str},
        )
        target = next((row for row in records if row["id"] == memory_id), None)
        if target is None:
            raise ToolError(f"No memory found with id '{memory_id}'.")
        if target["text"] != expected_text:
            raise ToolError("The memory text did not match; nothing was deleted.")
        filtered = [row for row in records if row["id"] != memory_id]
        _write_records(self.memories_path, "memories", filtered)
        return {"deleted_id": memory_id}

    def routines(self) -> list[Routine]:
        rows = self._load(
            self.routines_path,
            "routines",
            {
                "id": str,
                "name": str,
                "created_at": str,
                "updated_at": str,
            },
        )
        result: list[Routine] = []
        for row in rows:
            if "steps" not in row or not isinstance(row["steps"], list) or any(
                not isinstance(step, str) for step in row["steps"]
            ):
                raise ToolError(
                    f"{self.routines_path.name} has invalid routine steps and was left unchanged."
                )
            result.append(
                Routine(
                    row["id"],
                    row["name"],
                    tuple(row["steps"]),
                    row["created_at"],
                    row["updated_at"],
                )
            )
        return result

    def save_routine(self, name: str, steps: list[str]) -> dict[str, str]:
        clean_name = name.strip()
        if not clean_name or len(clean_name) > MAX_ROUTINE_NAME_CHARS:
            raise ToolError(
                f"Routine names must contain 1 to {MAX_ROUTINE_NAME_CHARS} characters."
            )
        if not isinstance(steps, list) or not 1 <= len(steps) <= MAX_ROUTINE_STEPS:
            raise ToolError(f"A routine must have 1 to {MAX_ROUTINE_STEPS} steps.")
        if any(not isinstance(step, str) for step in steps):
            raise ToolError("Routine steps must be text.")
        clean_steps = [step.strip() for step in steps]
        if any(not step or len(step) > MAX_STEP_CHARS for step in clean_steps):
            raise ToolError(f"Each routine step must contain 1 to {MAX_STEP_CHARS} characters.")

        records = self._load(
            self.routines_path,
            "routines",
            {
                "id": str,
                "name": str,
                "created_at": str,
                "updated_at": str,
            },
        )
        existing = next(
            (row for row in records if row["name"].casefold() == clean_name.casefold()),
            None,
        )
        if existing is None and len(records) >= MAX_ROUTINES:
            raise ToolError(f"SPARK can store up to {MAX_ROUTINES} routines.")
        now = datetime.now(UTC).isoformat()
        routine_id = existing["id"] if existing else uuid.uuid4().hex[:8]
        created_at = existing["created_at"] if existing else now
        routine = {
            "id": routine_id,
            "name": clean_name,
            "steps": clean_steps,
            "created_at": created_at,
            "updated_at": now,
        }
        records = [row for row in records if row is not existing]
        records.append(routine)
        _write_records(self.routines_path, "routines", records)
        return {
            "id": routine_id,
            "name": clean_name,
            "step_count": str(len(clean_steps)),
        }

    def get_routine(self, routine_id: str) -> dict[str, Any]:
        routine = next((row for row in self.routines() if row.id == routine_id), None)
        if routine is None:
            raise ToolError(f"No routine found with id '{routine_id}'.")
        return {
            "id": routine.id,
            "name": routine.name,
            "steps": list(routine.steps),
        }

    def delete_routine(self, routine_id: str, expected_name: str) -> dict[str, str]:
        records = self._load(
            self.routines_path,
            "routines",
            {
                "id": str,
                "name": str,
                "created_at": str,
                "updated_at": str,
            },
        )
        target = next((row for row in records if row["id"] == routine_id), None)
        if target is None:
            raise ToolError(f"No routine found with id '{routine_id}'.")
        if target["name"] != expected_name:
            raise ToolError("The routine name did not match; nothing was deleted.")
        filtered = [row for row in records if row["id"] != routine_id]
        _write_records(self.routines_path, "routines", filtered)
        return {"deleted_id": routine_id}


def register_personal_data_tools(
    registry: ToolRegistry, store: PersonalDataStore
) -> ToolRegistry:
    """Add explicit memory and routine tools with approval for personal data."""
    empty_schema: dict[str, Any] = {
        "type": "object",
        "properties": {},
        "additionalProperties": False,
    }
    registry.register(
        ToolSpec(
            name="list_memories",
            description="List saved memories only when the user asks what SPARK remembers.",
            parameters_schema=empty_schema,
            risk_level=RiskLevel.MEDIUM,
            handler=lambda _args: {
                "memories": [
                    {"id": item.id, "text": item.text, "created_at": item.created_at}
                    for item in store.memories()
                ]
            },
        )
    )
    registry.register(
        ToolSpec(
            name="save_memory",
            description=(
                "Save a short fact only when the user explicitly asks SPARK to remember it."
            ),
            parameters_schema={
                "type": "object",
                "properties": {"text": {"type": "string"}},
                "required": ["text"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.MEDIUM,
            handler=store.remember,
            sensitive_fields=frozenset({"text"}),
        )
    )
    registry.register(
        ToolSpec(
            name="forget_memory",
            description=(
                "Forget one saved memory when the user asks. Include its exact text from the "
                "memory list so the approval prompt shows which item will be deleted."
            ),
            parameters_schema={
                "type": "object",
                "properties": {
                    "memory_id": {"type": "string"},
                    "memory_text": {"type": "string"},
                },
                "required": ["memory_id", "memory_text"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.MEDIUM,
            handler=lambda args: store.forget(args["memory_id"], args["memory_text"]),
            sensitive_fields=frozenset({"memory_text"}),
        )
    )
    registry.register(
        ToolSpec(
            name="list_routines",
            description="List saved routine names when the user asks about routines.",
            parameters_schema=empty_schema,
            risk_level=RiskLevel.MEDIUM,
            handler=lambda _args: {
                "routines": [
                    {"id": item.id, "name": item.name, "step_count": len(item.steps)}
                    for item in store.routines()
                ]
            },
        )
    )
    registry.register(
        ToolSpec(
            name="save_routine",
            description=(
                "Save or replace a named ordered routine only when the user asks. If a routine "
                "with that name already exists, confirm the user wants to replace it first."
            ),
            parameters_schema={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "steps": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["name", "steps"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.MEDIUM,
            handler=lambda args: store.save_routine(args["name"], args["steps"]),
            sensitive_fields=frozenset({"steps"}),
        )
    )
    registry.register(
        ToolSpec(
            name="run_saved_routine",
            description=(
                "Retrieve a saved routine only when the user explicitly asks to run it. "
                "After approval, guide the user through its steps in order. Any system action "
                "must still use its own existing approval-gated tool."
            ),
            parameters_schema={
                "type": "object",
                "properties": {"routine_id": {"type": "string"}},
                "required": ["routine_id"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.HIGH,
            handler=lambda args: store.get_routine(args["routine_id"]),
        )
    )
    registry.register(
        ToolSpec(
            name="delete_routine",
            description=(
                "Delete a saved routine only when the user asks. Include its exact name from "
                "the routine list so the approval prompt identifies the item being deleted."
            ),
            parameters_schema={
                "type": "object",
                "properties": {
                    "routine_id": {"type": "string"},
                    "routine_name": {"type": "string"},
                },
                "required": ["routine_id", "routine_name"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.MEDIUM,
            handler=lambda args: store.delete_routine(args["routine_id"], args["routine_name"]),
            sensitive_fields=frozenset({"routine_name"}),
        )
    )
    return registry
