"""Text chat window with streaming Gemini conversation, local commands, and tool approvals."""

import json

from PySide6.QtCore import Qt, QThreadPool, Signal
from PySide6.QtGui import QKeyEvent, QTextCursor
from PySide6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from spark import __version__
from spark.core.audit import AuditLogger
from spark.core.channels import TextChannel
from spark.core.chat import ChatSession
from spark.core.commands import CommandHandler
from spark.core.logging_setup import configure_logging
from spark.core.paths import audit_log_path, log_path, settings_path
from spark.core.secrets import get_key, is_configured
from spark.core.settings import Settings, save_settings
from spark.core.tools import ToolRegistry, create_default_registry
from spark.providers.gemini import GeminiProvider
from spark.ui.settings_dialog import SettingsDialog
from spark.ui.tray import make_icon
from spark.ui.workers import ChatStreamWorker


class MessageInput(QPlainTextEdit):
    send_requested = Signal()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if (
            event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
            and not event.modifiers() & Qt.KeyboardModifier.ShiftModifier
        ):
            self.send_requested.emit()
            return
        super().keyPressEvent(event)


class MainWindow(QMainWindow):
    def __init__(
        self,
        settings: Settings,
        logger,
        on_quit,
        provider=None,
        registry: ToolRegistry | None = None,
    ):
        super().__init__()
        self.settings = settings
        self.logger = logger
        self.on_quit = on_quit
        self.provider = provider or GeminiProvider()
        self.registry = registry if registry is not None else create_default_registry()
        self.tray_available = True
        self.chat_session = ChatSession()
        self.active_worker: ChatStreamWorker | None = None
        self._stream_has_output = False
        self.setWindowTitle("SPARK")
        self.setWindowIcon(make_icon())
        self.resize(720, 560)
        self.transcript = QTextBrowser()
        self.input = MessageInput()
        self.input.setPlaceholderText("Type a message or /help…")
        self.input.setMaximumHeight(120)
        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self.send_message)
        self.input.send_requested.connect(self.send_message)
        row = QHBoxLayout()
        row.addWidget(self.input, 1)
        row.addWidget(self.send_button)
        layout = QVBoxLayout()
        layout.addWidget(self.transcript, 1)
        layout.addLayout(row)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)
        self.dialog = None
        self.commands = CommandHandler(
            version=__version__,
            log_path=str(log_path()),
            settings_path=str(settings_path()),
            key_configured=is_configured,
            model=lambda: self.settings.gemini_model,
            open_settings=self.open_settings,
            clear=self._clear_chat,
            quit_app=self._quit_requested,
        )
        self.channel = TextChannel(self.process_input, lambda text: self.append("SPARK", text))
        if not is_configured():
            self.append(
                "SPARK",
                "Welcome to SPARK. Add your Gemini API key and model in Settings (/settings) to "
                "start chatting. Create a key in Google AI Studio and check Google's current "
                "policy for availability and terms. Until a key is configured, closing this "
                "window exits SPARK.",
            )
        elif not self.settings.gemini_model.strip():
            self.append(
                "SPARK",
                "SPARK is almost ready. Set a Gemini model in Settings (/settings) to start "
                "chatting, or type /help for commands.",
            )
        else:
            self.append(
                "SPARK",
                "SPARK is ready. Type a message to chat with Gemini, or /help for commands.",
            )

    def append(self, speaker: str, text: str) -> None:
        escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        escaped = escaped.replace("\n", "<br>")
        self.transcript.append(f"<b>{speaker}</b><br>{escaped}")

    def process_input(self, text: str) -> str:
        if text.startswith("/"):
            return self.commands.handle(text) or ""
        return ""

    def _clear_chat(self) -> None:
        if self.active_worker is not None:
            self.active_worker.cancel()
            self.active_worker = None
            self.send_button.setEnabled(True)
        self.chat_session.clear()
        self.transcript.clear()

    def _quit_requested(self) -> None:
        if self.active_worker is not None:
            self.active_worker.cancel()
            self.active_worker = None
        self.on_quit()

    def _insert_stream_text(self, text: str) -> None:
        cursor = self.transcript.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(text)
        self.transcript.setTextCursor(cursor)
        self.transcript.ensureCursorVisible()

    def _on_stream_chunk(self, worker: ChatStreamWorker, piece: str) -> None:
        if worker is not self.active_worker:
            return
        self._stream_has_output = True
        self._insert_stream_text(piece)

    def _on_tool_status(self, worker: ChatStreamWorker, status: str) -> None:
        if worker is not self.active_worker:
            return
        prefix = "\n" if self._stream_has_output else ""
        self._insert_stream_text(f"{prefix}[Tool] {status}\n")
        self._stream_has_output = True

    def _on_approval_requested(
        self,
        worker: ChatStreamWorker,
        request_id: str,
        tool_name: str,
        risk_level: str,
        arguments: dict,
    ) -> None:
        if worker is not self.active_worker:
            worker.provide_approval(request_id, False)
            return
        args_text = json.dumps(arguments, indent=2, ensure_ascii=False)
        answer = QMessageBox.question(
            self,
            "Tool Approval Required",
            f"SPARK wants to run '{tool_name}' (risk: {risk_level}).\n\n"
            f"Arguments:\n{args_text}\n\nAllow this action?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        worker.provide_approval(request_id, answer == QMessageBox.StandardButton.Yes)

    def _on_stream_finished(
        self, worker: ChatStreamWorker, user_text: str, full_reply: str
    ) -> None:
        if worker is not self.active_worker:
            return
        self.chat_session.add_turn(user_text, full_reply)
        self.active_worker = None
        self.send_button.setEnabled(True)

    def _on_stream_failed(self, worker: ChatStreamWorker, message: str) -> None:
        if worker is not self.active_worker:
            return
        prefix = "\n\n[Error] " if self._stream_has_output else "[Error] "
        self._insert_stream_text(f"{prefix}{message}")
        self.active_worker = None
        self.send_button.setEnabled(True)

    def send_message(self) -> None:
        text = self.input.toPlainText().strip()
        if not text:
            return
        if text.startswith("/"):
            self.input.clear()
            self.append("You", text)
            response = self.channel.receive(text)
            if response and response != "Transcript cleared.":
                self.channel.send(response)
            return
        if self.active_worker is not None:
            return
        self.input.clear()
        self.append("You", text)
        key = get_key()
        if not key:
            self.channel.send("No Gemini API key is configured. Add one in /settings.")
            return
        model = self.settings.gemini_model.strip()
        if not model:
            self.channel.send("No Gemini model is configured. Set a model name in /settings.")
            return
        self._stream_has_output = False
        self.transcript.append("<b>SPARK</b><br>")
        self.send_button.setEnabled(False)
        pending_messages = self.chat_session.with_user_message(text)
        audit_logger = AuditLogger(audit_log_path(), secret=key)
        worker = ChatStreamWorker(
            self.provider,
            key,
            model,
            pending_messages,
            registry=self.registry,
            audit_logger=audit_logger,
        )
        self.active_worker = worker
        worker.signals.chunk.connect(lambda piece, w=worker: self._on_stream_chunk(w, piece))
        worker.signals.tool_status.connect(
            lambda status, w=worker: self._on_tool_status(w, status)
        )
        worker.signals.approval_requested.connect(
            lambda rid, name, risk, args, w=worker: self._on_approval_requested(
                w, rid, name, risk, args
            )
        )
        worker.signals.finished.connect(
            lambda full, w=worker, u=text: self._on_stream_finished(w, u, full)
        )
        worker.signals.failed.connect(lambda msg, w=worker: self._on_stream_failed(w, msg))
        QThreadPool.globalInstance().start(worker)

    def open_settings(self) -> None:
        self.dialog = SettingsDialog(self.settings, settings_path(), self.logger, self)
        if self.dialog.exec():
            self.settings = self.dialog.settings
            self.logger = configure_logging(log_path(), self.settings.log_level, get_key())
            save_settings(settings_path(), self.settings)

    def closeEvent(self, event) -> None:
        if not is_configured() or not self.tray_available:
            event.accept()
            self._quit_requested()
        else:
            event.ignore()
            self.hide()
