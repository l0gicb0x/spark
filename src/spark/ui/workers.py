"""Background task objects for slow provider operations."""

import logging
import threading

from PySide6.QtCore import QObject, QRunnable, Signal, Slot

logger = logging.getLogger("spark")


class WorkerSignals(QObject):
    finished = Signal(object)
    failed = Signal(str)


class ChatStreamSignals(QObject):
    chunk = Signal(str)
    finished = Signal(str)
    failed = Signal(str)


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


class ChatStreamWorker(QRunnable):
    def __init__(self, provider, api_key: str, model: str, messages):
        super().__init__()
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.messages = list(messages)
        self.signals = ChatStreamSignals()
        self._cancelled = threading.Event()

    def cancel(self) -> None:
        self._cancelled.set()

    @Slot()
    def run(self) -> None:
        parts: list[str] = []
        try:
            for piece in self.provider.stream_chat(self.api_key, self.model, self.messages):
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
