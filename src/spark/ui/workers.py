"""Background task objects for slow provider and tool operations."""

import logging
import threading
import uuid
from typing import Any

from PySide6.QtCore import QObject, QRunnable, Signal, Slot

from spark.core.audit import AuditLogger, AuditRecord
from spark.core.errors import ToolError
from spark.core.tools import (
    ToolCallRequest,
    ToolExecutionResult,
    ToolRegistry,
    validate_tool_arguments,
)

logger = logging.getLogger("spark")


class WorkerSignals(QObject):
    finished = Signal(object)
    failed = Signal(str)


class ChatStreamSignals(QObject):
    chunk = Signal(str)
    finished = Signal(str)
    failed = Signal(str)
    tool_status = Signal(str)
    approval_requested = Signal(str, str, str, object)


class ConnectionWorker(QRunnable):
    def __init__(self, provider, api_key: str, model: str):
        super().__init__()
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.signals = WorkerSignals()

    @Slot()
    def run(self) -> None:
        try:
            self.signals.finished.emit(self.provider.test_connection(self.api_key, self.model))
        except Exception as exc:
            logger.exception("Connection test worker failed")
            self.signals.failed.emit(str(exc))


class AudioTranscriptionWorker(QRunnable):
    def __init__(self, provider, api_key: str, model: str, audio_bytes: bytes):
        super().__init__()
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.audio_bytes = audio_bytes
        self.signals = WorkerSignals()

    @Slot()
    def run(self) -> None:
        try:
            transcript = self.provider.transcribe_audio(
                self.api_key,
                self.model,
                self.audio_bytes,
            )
            self.signals.finished.emit(transcript)
        except Exception as exc:
            logger.exception("Voice transcription worker failed")
            self.signals.failed.emit(str(exc))


class ChatStreamWorker(QRunnable):
    def __init__(
        self,
        provider,
        api_key: str,
        model: str,
        messages,
        registry: ToolRegistry | None = None,
        audit_logger: AuditLogger | None = None,
        enable_web_search: bool = False,
    ):
        super().__init__()
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.messages = list(messages)
        self.registry = registry
        self.audit_logger = audit_logger
        self.enable_web_search = enable_web_search
        self.signals = ChatStreamSignals()
        self._cancelled = threading.Event()
        self._lock = threading.Lock()
        self._pending_approvals: dict[str, threading.Event] = {}
        self._approval_decisions: dict[str, bool] = {}

    def provide_approval(self, request_id: str, approved: bool) -> None:
        with self._lock:
            self._approval_decisions[request_id] = approved
            event = self._pending_approvals.get(request_id)
        if event is not None:
            event.set()

    def cancel(self) -> None:
        self._cancelled.set()
        with self._lock:
            events = list(self._pending_approvals.values())
        for event in events:
            event.set()

    def _write_audit(self, record: AuditRecord) -> None:
        if self.audit_logger is None:
            return
        try:
            self.audit_logger.record(record)
        except Exception:
            logger.exception("Failed to write tool audit log")

    def _handle_tool_call(self, request: ToolCallRequest) -> ToolExecutionResult:
        if self.registry is None:
            return ToolExecutionResult(
                name=request.name, ok=False, output={}, error="No tool registry configured."
            )
        spec = None
        try:
            spec = self.registry.get(request.name)
            validate_tool_arguments(spec.parameters_schema, request.arguments)
        except ToolError as exc:
            self._write_audit(
                AuditRecord(
                    tool_name=request.name,
                    risk_level="unknown",
                    decision="invalid",
                    outcome="error",
                    arguments=self._audit_arguments(spec, request.arguments),
                    error=str(exc),
                )
            )
            self.signals.tool_status.emit(f"{request.name}: {exc}")
            return ToolExecutionResult(name=request.name, ok=False, output={}, error=str(exc))

        decision = "auto_allowed"
        if spec.requires_approval:
            request_id = str(uuid.uuid4())
            event = threading.Event()
            with self._lock:
                self._pending_approvals[request_id] = event
            self.signals.approval_requested.emit(
                request_id, spec.name, spec.risk_level.value, dict(request.arguments)
            )
            event.wait()
            with self._lock:
                self._pending_approvals.pop(request_id, None)
                approved = self._approval_decisions.pop(request_id, False)
            if self._cancelled.is_set() or not approved:
                self._write_audit(
                    AuditRecord(
                        tool_name=spec.name,
                        risk_level=spec.risk_level.value,
                        decision="denied",
                        outcome="denied",
                        arguments=self._audit_arguments(spec, request.arguments),
                    )
                )
                if not self._cancelled.is_set():
                    self.signals.tool_status.emit(f"{spec.name}: denied by user")
                return ToolExecutionResult(
                    name=spec.name,
                    ok=False,
                    output={},
                    error="Tool execution was denied by the user.",
                )
            decision = "approved"

        result = self.registry.execute(spec.name, request.arguments)
        self._write_audit(
            AuditRecord(
                tool_name=spec.name,
                risk_level=spec.risk_level.value,
                decision=decision,
                outcome="success" if result.ok else "error",
                arguments=self._audit_arguments(spec, request.arguments),
                error=result.error,
            )
        )
        self.signals.tool_status.emit(
            f"{spec.name}: {'ok' if result.ok else (result.error or 'error')}"
        )
        return result

    @staticmethod
    def _audit_arguments(spec, arguments: object) -> dict[str, Any]:
        if not isinstance(arguments, dict):
            return {}
        safe = dict(arguments)
        if spec is not None:
            for field_name in spec.sensitive_fields:
                if field_name in safe:
                    safe[field_name] = "[REDACTED]"
        return safe

    @Slot()
    def run(self) -> None:
        parts: list[str] = []
        try:
            kwargs: dict[str, Any] = {}
            if self.enable_web_search:
                self.signals.tool_status.emit("Searching the web and checking cited sources…")
                kwargs["enable_web_search"] = True
            if self.registry is not None and self.registry.list_tools():
                kwargs["tools"] = self.registry.schemas()
                kwargs["on_tool_call"] = self._handle_tool_call
            for piece in self.provider.stream_chat(
                self.api_key, self.model, self.messages, **kwargs
            ):
                if self._cancelled.is_set():
                    return
                parts.append(piece)
                self.signals.chunk.emit(piece)
            if not self._cancelled.is_set():
                self.signals.finished.emit("".join(parts))
        except Exception as exc:
            logger.exception("Chat stream worker failed")
            if not self._cancelled.is_set():
                self.signals.failed.emit(str(exc))
