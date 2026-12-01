"""React desktop shell, Gemini streaming, local commands, and tool approvals."""

import json
import os
import re
from pathlib import Path
from urllib.parse import quote_plus

from PySide6.QtCore import QBuffer, QIODevice, QProcess, Qt, QThreadPool, QUrl, Slot
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtTextToSpeech import QTextToSpeech
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QDialog, QMainWindow, QMessageBox

from spark import __version__
from spark.core.audit import AuditLogger
from spark.core.browser_tools import BrowserTools, register_browser_tools
from spark.core.channels import TextChannel
from spark.core.chat import ChatSession
from spark.core.commands import CommandHandler
from spark.core.file_tools import UserTextFiles, register_user_file_tools
from spark.core.logging_setup import configure_logging
from spark.core.memory import PersonalDataStore, register_personal_data_tools
from spark.core.paths import (
    audit_log_path,
    log_path,
    memories_path,
    routines_path,
    settings_path,
)
from spark.core.screen_understanding import (
    ScreenUnderstanding,
    register_screen_understanding_tool,
)
from spark.core.secrets import get_key, is_configured
from spark.core.settings import Settings, save_settings
from spark.core.system_tools import StartMenuApps, create_phase4_registry, visible_windows
from spark.core.tools import ToolRegistry
from spark.core.ui_automation import WindowsUIAutomation, register_ui_automation_tools
from spark.providers.gemini import GeminiProvider
from spark.ui.browser_control import BrowserOpenBroker
from spark.ui.screen_capture import ScreenCaptureBroker
from spark.ui.settings_dialog import SettingsDialog
from spark.ui.tray import make_icon
from spark.ui.voice_input import VoiceInputDialog
from spark.ui.web_bridge import SparkWebBridge
from spark.ui.workers import AudioTranscriptionWorker, ChatStreamWorker

MAX_SCREEN_IMAGE_BYTES = 3_000_000
MAX_SCREEN_DIMENSION = 1600
_WEB_SEARCH_TRIGGERS = (
    "search for ",
    "search on chrome",
    "search in chrome",
    "chrome search",
    "search the web",
    "search web",
    "web search",
    "search online",
    "look online",
    "look it up",
    "search google",
    "on the internet",
    "find online sources",
    "find web sources",
    "latest information",
    "latest news",
    "current news",
)


def _web_search_requested(text: str) -> bool:
    normalized = text.casefold()
    return any(trigger in normalized for trigger in _WEB_SEARCH_TRIGGERS) or (
        "search" in normalized and "chrome" in normalized
    )


def _chrome_search_query(text: str) -> str:
    query = text.strip()
    query = re.sub(r"^please\s+", "", query, flags=re.IGNORECASE)
    query = re.sub(
        r"^(?:can you\s+)?(?:search(?:\s+(?:the web|web|online|google|on chrome|in chrome))?"
        r"\s+(?:for\s+)?|"
        r"look\s+up|look\s+for|find\s+online)\s+",
        "",
        query,
        flags=re.IGNORECASE,
    )
    query = re.sub(r"\s+(?:on|in)\s+chrome\s*$", "", query, flags=re.IGNORECASE)
    query = re.sub(r"\s+on\s+google\s*$", "", query, flags=re.IGNORECASE)
    return query.strip() or text.strip()


class MainWindow(QMainWindow):
    """Own the Python app state and expose a local-only React presentation layer."""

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
        self.speech = QTextToSpeech(self)
        self.app_catalog = StartMenuApps()
        self._clipboard_history_enabled = False
        self._clipboard_items: list[str] = []
        self.chat_log: list[dict[str, str]] = []
        self.welcome_hint = ""
        self._ui_ready = False
        self.screen_capture_broker = ScreenCaptureBroker(self)
        self.browser_open_broker = BrowserOpenBroker(self)
        self.ui_automation = WindowsUIAutomation()
        self.tray_available = True
        self.chat_session = ChatSession()
        self.personal_data = PersonalDataStore(memories_path(), routines_path())
        self.active_worker: ChatStreamWorker | None = None
        self.voice_worker: AudioTranscriptionWorker | None = None
        self._stream_has_output = False
        self._pending_user_text = ""
        self.setWindowTitle("SPARK")
        self.setWindowIcon(make_icon())
        self.resize(1120, 760)
        self.setMinimumSize(820, 600)

        self.web_view = QWebEngineView(self)
        self.web_view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.web_view.settings().setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, False
        )
        self.web_channel = QWebChannel(self.web_view.page())
        self.bridge = SparkWebBridge(self)
        self.web_channel.registerObject("spark", self.bridge)
        self.web_view.page().setWebChannel(self.web_channel)
        ui_file = Path(__file__).with_name("web_client") / "dist" / "index.html"
        ui_url = QUrl.fromLocalFile(str(ui_file))
        try:
            # A fresh URL per build stops Qt WebEngine serving a cached bundle.
            ui_url.setQuery(f"v={int(ui_file.stat().st_mtime)}")
        except OSError:
            pass
        self.web_view.setUrl(ui_url)
        self.setCentralWidget(self.web_view)

        self.clipboard = QGuiApplication.clipboard()
        self.clipboard.dataChanged.connect(self.capture_clipboard)
        self.commands = CommandHandler(
            version=__version__,
            log_path=str(log_path()),
            settings_path=str(settings_path()),
            key_configured=is_configured,
            model=lambda: self.settings.gemini_model,
            open_settings=self.open_settings,
            clear=self.clear_chat,
            quit_app=self._quit_requested,
        )
        self.channel = TextChannel(self.process_input, lambda text: self.append("SPARK", text))
        if registry is None:
            self.registry = register_browser_tools(
                register_personal_data_tools(
                    register_user_file_tools(
                        register_screen_understanding_tool(
                            register_ui_automation_tools(
                                create_phase4_registry(
                                    apps=self.app_catalog,
                                    clipboard_history=self.clipboard_history,
                                ),
                                self.ui_automation,
                            ),
                            ScreenUnderstanding(
                                provider=self.provider,
                                api_key=get_key,
                                model=lambda: self.settings.gemini_model,
                                capture=self.screen_capture_broker.capture_primary_screen,
                            ),
                        ),
                        UserTextFiles(),
                    ),
                    self.personal_data,
                ),
                BrowserTools(self.browser_open_broker.open_url, self.ui_automation),
            )
        else:
            self.registry = registry
        if not is_configured():
            self.welcome_hint = (
                "Welcome to SPARK. Add your Gemini API key and model in Settings (/settings) to "
                "start chatting. Create a key in Google AI Studio and check Google's current "
                "policy for availability and terms. Until a key is configured, closing this "
                "window exits SPARK."
            )
        elif not self.settings.gemini_model.strip():
            self.welcome_hint = (
                "SPARK is almost ready. Set a Gemini model in Settings (/settings) to start "
                "chatting, or type /help for commands."
            )

    def _emit_ui(self, event_type: str, **data) -> None:
        if self._ui_ready:
            self.bridge.event.emit(json.dumps({"type": event_type, **data}, ensure_ascii=False))

    def ui_ready(self) -> None:
        self._ui_ready = True
        self._emit_ui("history", messages=self.chat_log)
        self._emit_ui(
            "status",
            model=self.settings.gemini_model.strip() or "Gemini",
            clipboardEnabled=self._clipboard_history_enabled,
            welcomeHint=self.welcome_hint,
        )

    def append(self, speaker: str, text: str) -> None:
        message = {"role": "user" if speaker == "You" else "assistant", "text": text}
        self.chat_log.append(message)
        self._emit_ui("message", message=message)

    def show_apps(self) -> None:
        apps = self.app_catalog.list_apps()
        if not apps:
            self.append("SPARK", "No Start Menu apps were found on this PC.")
            return
        self.append(
            "SPARK",
            "Apps from Start Menu and Desktop shortcuts (ask me to open one):\n"
            + "\n".join(app["name"] for app in apps),
        )

    def show_windows(self) -> None:
        titles = [title for title, _hwnd in visible_windows()]
        self.append(
            "SPARK",
            "Visible windows (ask me to switch to one; SPARK will request approval):\n"
            + ("\n".join(titles) if titles else "No switchable windows were found."),
        )

    def set_clipboard_history_enabled(self, enabled: bool) -> None:
        self._clipboard_history_enabled = enabled
        if enabled:
            self.capture_clipboard()
        else:
            self._clipboard_items.clear()
        self._emit_ui(
            "status",
            model=self.settings.gemini_model.strip() or "Gemini",
            clipboardEnabled=enabled,
        )

    def capture_clipboard(self) -> None:
        if not self._clipboard_history_enabled or not self.clipboard.mimeData().hasText():
            return
        text = self.clipboard.text().strip()[:10000]
        if not text or (self._clipboard_items and self._clipboard_items[0] == text):
            return
        self._clipboard_items.insert(0, text)
        del self._clipboard_items[20:]

    @Slot(str)
    def openExternalUrl(self, url: str) -> None:
        parsed = QUrl(url)
        if (
            parsed.isValid()
            and parsed.scheme().casefold() in {"https", "http"}
            and parsed.host()
            and not parsed.userInfo()
        ):
            QDesktopServices.openUrl(parsed)

    @Slot(object)
    def open_browser_url_request(self, request: object) -> None:
        """Handle a worker-thread browser launch request on Qt's GUI thread."""
        completed, result, url = request
        try:
            result["opened"] = QDesktopServices.openUrl(QUrl(url))
        except Exception:
            result["opened"] = False
        finally:
            completed.set()

    def _open_chrome_search(self, text: str) -> bool:
        """Open a Google results page in Chrome for an explicit web search."""
        query = quote_plus(_chrome_search_query(text))
        url = f"https://www.google.com/search?q={query}"
        roots = (
            os.environ.get("LOCALAPPDATA"),
            os.environ.get("PROGRAMFILES"),
            os.environ.get("PROGRAMFILES(X86)"),
        )
        for root in roots:
            if not root:
                continue
            executable = Path(root) / "Google" / "Chrome" / "Application" / "chrome.exe"
            if executable.is_file():
                result = QProcess.startDetached(str(executable), [url])
                return result[0] if isinstance(result, tuple) else bool(result)
        return False

    def clipboard_history(self) -> list[str]:
        return list(self._clipboard_items) if self._clipboard_history_enabled else []

    @Slot(object)
    def capture_screen_request(self, request: object) -> None:
        """Capture the primary display on Qt's GUI thread and return JPEG bytes in memory."""
        completed, result = request
        try:
            screen = QGuiApplication.primaryScreen()
            if screen is None:
                raise RuntimeError("Windows did not provide a primary display.")
            pixmap = screen.grabWindow(0)
            if pixmap.isNull():
                raise RuntimeError("Windows returned an empty screen image.")
            image = pixmap.toImage()
            if max(image.width(), image.height()) > MAX_SCREEN_DIMENSION:
                image = image.scaled(
                    MAX_SCREEN_DIMENSION,
                    MAX_SCREEN_DIMENSION,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            for quality in (82, 68, 54):
                payload = QBuffer()
                payload.open(QIODevice.OpenModeFlag.WriteOnly)
                saved = image.save(payload, "JPEG", quality)
                image_bytes = bytes(payload.data())
                payload.close()
                if saved and image_bytes and len(image_bytes) <= MAX_SCREEN_IMAGE_BYTES:
                    result["image"] = image_bytes
                    return
            raise RuntimeError("The captured image is too large to send safely.")
        except Exception:
            result["error"] = "SPARK could not capture the primary display."
        finally:
            completed.set()

    def process_input(self, text: str) -> str:
        if text.startswith("/"):
            return self.commands.handle(text) or ""
        return ""

    def copy_text(self, text: str) -> None:
        """Copy text the user selected or a message they chose into the clipboard."""
        self.clipboard.setText(str(text)[:200_000])

    def speak_text(self, text: str) -> None:
        """Read a selected assistant reply aloud with the system speech engine."""
        spoken_text = str(text).strip()[:20_000]
        if not spoken_text:
            return
        self.speech.stop()
        self.speech.say(spoken_text)

    def stop_speech(self) -> None:
        self.speech.stop()

    def record_voice(self) -> None:
        """Record one short clip, confirm its upload, and return only its transcript."""
        if self.voice_worker is not None:
            return
        key = get_key()
        if not key:
            QMessageBox.information(
                self, "Voice input", "Add a Gemini API key in Settings before transcribing voice."
            )
            return
        model = self.settings.gemini_model.strip()
        if not model:
            QMessageBox.information(
                self, "Voice input", "Set a Gemini model in Settings before transcribing voice."
            )
            return

        dialog = VoiceInputDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted or not dialog.recording_wav:
            return
        answer = QMessageBox.question(
            self,
            "Send recording for transcription?",
            "This short recording will be sent to Google Gemini for transcription. "
            "SPARK keeps it in memory and does not save it to disk. Google API usage "
            "limits or charges may apply. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        worker = AudioTranscriptionWorker(self.provider, key, model, dialog.recording_wav)
        self.voice_worker = worker
        worker.signals.finished.connect(self._on_voice_transcribed)
        worker.signals.failed.connect(self._on_voice_transcription_failed)
        self._emit_ui("voiceStatus", busy=True)
        QThreadPool.globalInstance().start(worker)

    def _on_voice_transcribed(self, transcript: str) -> None:
        self.voice_worker = None
        self._emit_ui("voiceStatus", busy=False)
        self._emit_ui("voiceDraft", text=transcript)

    def _on_voice_transcription_failed(self, message: str) -> None:
        self.voice_worker = None
        self._emit_ui("voiceStatus", busy=False)
        QMessageBox.warning(self, "Voice transcription", message)

    def stop_stream(self) -> None:
        """Cancel the active reply and keep whatever text already arrived."""
        worker = self.active_worker
        if worker is None:
            return
        worker.cancel()
        self.active_worker = None
        partial = ""
        if self.chat_log and self.chat_log[-1]["role"] == "assistant":
            partial = self.chat_log[-1]["text"]
        if partial.strip():
            self.chat_session.add_turn(self._pending_user_text, partial)
            self._insert_stream_text("\n\n[Stopped] Reply stopped. Partial answer kept.")
        else:
            self._insert_stream_text("[Stopped] Reply cancelled before any text arrived.")
        self._emit_ui("working", value=False)
        self._emit_ui("toolStatus", text="")

    def clear_chat(self) -> None:
        if self.active_worker is not None:
            self.active_worker.cancel()
            self.active_worker = None
            self._emit_ui("working", value=False)
            self._emit_ui("toolStatus", text="")
        self.chat_session.clear()
        self.chat_log.clear()
        self._emit_ui("clear")

    def _quit_requested(self) -> None:
        if self.active_worker is not None:
            self.active_worker.cancel()
            self.active_worker = None
        self.on_quit()

    def _insert_stream_text(self, text: str) -> None:
        if not self.chat_log or self.chat_log[-1]["role"] != "assistant":
            self.chat_log.append({"role": "assistant", "text": ""})
        self.chat_log[-1]["text"] += text
        self._emit_ui("updateLast", text=self.chat_log[-1]["text"])

    def _on_stream_chunk(self, worker: ChatStreamWorker, piece: str) -> None:
        if worker is not self.active_worker:
            return
        self._stream_has_output = True
        self._insert_stream_text(piece)

    def _on_tool_status(self, worker: ChatStreamWorker, status: str) -> None:
        if worker is self.active_worker:
            self._emit_ui("toolStatus", text=status)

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
        if tool_name == "analyze_primary_screen":
            prompt = (
                "SPARK wants to capture the primary display and send the image to Google Gemini "
                f"({self.settings.gemini_model}) for analysis.\n\n"
                f"Question: {arguments.get('question', '')}\n\n"
                "The image may contain private information. SPARK keeps it in memory and does not "
                "save it to disk. Allow this capture and upload?"
            )
        elif tool_name == "read_browser_page":
            prompt = (
                "SPARK wants to read accessible page text from this browser window and send it "
                f"to Google Gemini for your answer:\n\n{arguments.get('window_title', '')}\n\n"
                "Web pages can contain private information. Their text is treated as untrusted "
                "content. Allow this page read and upload?"
            )
        elif tool_name == "click_browser_link":
            prompt = (
                "SPARK wants to activate this accessible browser link. It may navigate to a "
                "different page:\n\n"
                f"Window: {arguments.get('window_title', '')}\n"
                f"Link: {arguments.get('selector', '')}\n\n"
                "Allow this navigation?"
            )
        elif tool_name == "open_web_page":
            prompt = (
                "SPARK wants to open this web address in your default browser:\n\n"
                f"{arguments.get('url', '')}\n\nAllow this navigation?"
            )
        else:
            prompt = (
                f"SPARK wants to run '{tool_name}' (risk: {risk_level}).\n\n"
                f"Arguments:\n{args_text}\n\nAllow this action?"
            )
        answer = QMessageBox.question(
            self,
            "Tool Approval Required",
            prompt,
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
        self._emit_ui("working", value=False)
        self._emit_ui("toolStatus", text="")

    def _on_stream_failed(self, worker: ChatStreamWorker, message: str) -> None:
        if worker is not self.active_worker:
            return
        prefix = "\n\n[Error] " if self._stream_has_output else "[Error] "
        self._insert_stream_text(f"{prefix}{message}")
        self.active_worker = None
        self._emit_ui("working", value=False)
        self._emit_ui("toolStatus", text="")

    def send_message(self, text: str) -> None:
        text = text.strip()
        if not text:
            return
        if text.startswith("/"):
            self.append("You", text)
            response = self.channel.receive(text)
            if response and response != "Transcript cleared.":
                self.channel.send(response)
            return
        if self.active_worker is not None:
            return
        self.append("You", text)
        key = get_key()
        if not key:
            self.channel.send("No Gemini API key is configured. Add one in /settings.")
            return
        model = self.settings.gemini_model.strip()
        if not model:
            self.channel.send("No Gemini model is configured. Set a model name in /settings.")
            return
        enable_web_search = _web_search_requested(text)
        if enable_web_search and not self._open_chrome_search(text):
            self.append(
                "SPARK",
                "I couldn't find or open Chrome on this PC. I'll still search through Gemini "
                "and include available source links.",
            )
        self._stream_has_output = False
        self._pending_user_text = text
        self.append("SPARK", "")
        self._emit_ui("working", value=True)
        pending_messages = self.chat_session.with_user_message(text)
        audit_logger = AuditLogger(audit_log_path(), secret=key)
        worker = ChatStreamWorker(
            self.provider,
            key,
            model,
            pending_messages,
            registry=self.registry,
            audit_logger=audit_logger,
            enable_web_search=enable_web_search,
        )
        self.active_worker = worker
        worker.signals.chunk.connect(lambda piece, w=worker: self._on_stream_chunk(w, piece))
        worker.signals.tool_status.connect(lambda status, w=worker: self._on_tool_status(w, status))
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
            self._emit_ui(
                "status",
                model=self.settings.gemini_model.strip() or "Gemini",
                clipboardEnabled=self._clipboard_history_enabled,
                welcomeHint=self.welcome_hint,
            )

    def closeEvent(self, event) -> None:
        if not is_configured() or not self.tray_available:
            event.accept()
            self._quit_requested()
        else:
            event.ignore()
            self.hide()
