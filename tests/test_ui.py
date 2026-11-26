from unittest.mock import Mock

from PySide6.QtCore import Qt
from PySide6.QtNetwork import QLocalServer
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox

from spark.core.errors import ProviderError
from spark.core.paths import audit_log_path
from spark.core.settings import Settings
from spark.core.tools import RiskLevel, ToolCallRequest, ToolRegistry, ToolSpec
from spark.ui.main_window import MainWindow
from spark.ui.settings_dialog import SettingsDialog
from spark.ui.tray import Tray


def test_second_instance_detected(qtbot, monkeypatch):
    from spark.app import activate_existing

    name = "spark-test-instance"
    server = QLocalServer()
    assert server.listen(name)
    assert activate_existing(name)
    assert server.waitForNewConnection(500)
    client = server.nextPendingConnection()
    assert client is not None
    client.disconnectFromServer()
    server.close()
    QLocalServer.removeServer(name)


def test_window_send_and_help(qtbot, tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr("spark.ui.main_window.is_configured", lambda: True)
    window = MainWindow(Settings("", "INFO", False), None, lambda: None)
    qtbot.addWidget(window)
    window.show()
    window.input.setPlainText("/help")
    window.send_message()
    assert "/help" in window.transcript.toPlainText()
    assert "Commands:" in window.transcript.toPlainText()


def test_window_chat_requires_key_and_model(qtbot, tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr("spark.ui.main_window.is_configured", lambda: False)
    monkeypatch.setattr("spark.ui.main_window.get_key", lambda: None)
    window = MainWindow(Settings("", "INFO", False), None, lambda: None)
    qtbot.addWidget(window)
    window.input.setPlainText("hello")
    window.send_message()
    assert "No Gemini API key is configured" in window.transcript.toPlainText()

    monkeypatch.setattr("spark.ui.main_window.get_key", lambda: "test-key")
    window.input.setPlainText("hello")
    window.send_message()
    assert "No Gemini model is configured" in window.transcript.toPlainText()


def test_window_streams_chat_and_preserves_history(qtbot, tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr("spark.ui.main_window.is_configured", lambda: True)
    monkeypatch.setattr("spark.ui.main_window.get_key", lambda: "test-key")

    seen_histories = []

    class FakeProvider:
        def stream_chat(self, api_key, model, messages, timeout=30.0, **kwargs):
            seen_histories.append(list(messages))
            if len(seen_histories) == 1:
                yield "Hello "
                yield "world!"
            else:
                yield "Second reply."

    window = MainWindow(
        Settings("gemini-test-model", "INFO", False), None, lambda: None, provider=FakeProvider()
    )
    qtbot.addWidget(window)

    window.input.setPlainText("Hi")
    window.send_message()
    qtbot.waitUntil(lambda: window.send_button.isEnabled(), timeout=3000)
    assert "Hello world!" in window.transcript.toPlainText()
    assert len(window.chat_session.messages) == 2

    window.input.setPlainText("Follow up")
    window.send_message()
    qtbot.waitUntil(lambda: window.send_button.isEnabled(), timeout=3000)
    assert "Second reply." in window.transcript.toPlainText()
    assert [m.text for m in seen_histories[1]] == ["Hi", "Hello world!", "Follow up"]

    window.input.setPlainText("/clear")
    window.send_message()
    assert window.chat_session.messages == ()
    assert window.transcript.toPlainText() == ""


def test_window_chat_error_does_not_corrupt_history(qtbot, tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr("spark.ui.main_window.is_configured", lambda: True)
    monkeypatch.setattr("spark.ui.main_window.get_key", lambda: "test-key")

    class FailingProvider:
        def stream_chat(self, api_key, model, messages, timeout=30.0, **kwargs):
            raise ProviderError("Gemini reported a quota or rate limit.")
            yield  # pragma: no cover

    window = MainWindow(
        Settings("gemini-test-model", "INFO", False), None, lambda: None, provider=FailingProvider()
    )
    qtbot.addWidget(window)
    window.input.setPlainText("Hi")
    window.send_message()
    qtbot.waitUntil(lambda: window.send_button.isEnabled(), timeout=3000)
    assert "quota or rate limit" in window.transcript.toPlainText()
    assert window.chat_session.messages == ()


def test_window_tool_approval_and_audit(qtbot, tmp_path, monkeypatch):
    import json

    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr("spark.ui.main_window.is_configured", lambda: True)
    monkeypatch.setattr("spark.ui.main_window.get_key", lambda: "test-key")

    executed = []
    registry = ToolRegistry()
    registry.register(
        ToolSpec(
            name="sample_action",
            description="Sample gated action",
            parameters_schema={
                "type": "object",
                "properties": {"target": {"type": "string"}},
                "required": ["target"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.HIGH,
            handler=lambda args: executed.append(args) or {"done": True},
        )
    )

    class ToolUsingProvider:
        def stream_chat(self, api_key, model, messages, timeout=30.0, tools=(), on_tool_call=None):
            res = on_tool_call(ToolCallRequest(name="sample_action", arguments={"target": "demo"}))
            yield "Denied." if not res.ok else "Approved and done."

    window = MainWindow(
        Settings("gemini-test-model", "INFO", False),
        None,
        lambda: None,
        provider=ToolUsingProvider(),
        registry=registry,
    )
    qtbot.addWidget(window)

    monkeypatch.setattr(
        QMessageBox, "question", lambda *args, **kwargs: QMessageBox.StandardButton.No
    )
    window.input.setPlainText("run action")
    window.send_message()
    qtbot.waitUntil(lambda: window.send_button.isEnabled(), timeout=3000)
    assert executed == []
    assert "denied by user" in window.transcript.toPlainText()

    monkeypatch.setattr(
        QMessageBox, "question", lambda *args, **kwargs: QMessageBox.StandardButton.Yes
    )
    window.input.setPlainText("run action again")
    window.send_message()
    qtbot.waitUntil(lambda: window.send_button.isEnabled(), timeout=3000)
    assert executed == [{"target": "demo"}]
    assert "Approved and done." in window.transcript.toPlainText()

    records = [
        json.loads(line) for line in audit_log_path().read_text(encoding="utf-8").splitlines()
    ]
    assert [r["decision"] for r in records] == ["denied", "approved"]
    assert [r["outcome"] for r in records] == ["denied", "success"]


def test_enter_sends_and_shift_enter_adds_newline(qtbot, tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr("spark.ui.main_window.is_configured", lambda: True)
    monkeypatch.setattr("spark.ui.main_window.get_key", lambda: None)
    window = MainWindow(Settings("", "INFO", False), None, lambda: None)
    qtbot.addWidget(window)
    window.input.setFocus()
    qtbot.keyClicks(window.input, "first")
    qtbot.keyPress(window.input, Qt.Key.Key_Return, Qt.KeyboardModifier.ShiftModifier)
    qtbot.keyClicks(window.input, "second")
    assert "first" in window.input.toPlainText()
    assert "second" in window.input.toPlainText()
    qtbot.keyPress(window.input, Qt.Key.Key_Return)
    assert window.input.toPlainText() == ""
    assert "first" in window.transcript.toPlainText()
    assert "second" in window.transcript.toPlainText()


def test_settings_dialog_key_is_masked(qtbot, monkeypatch, tmp_path):
    monkeypatch.setattr("spark.ui.settings_dialog.secrets.masked_key", lambda: "••••6789")
    dialog = SettingsDialog(Settings("", "INFO", False), tmp_path / "settings.json", None)
    qtbot.addWidget(dialog)
    assert dialog.key.echoMode() == dialog.key.EchoMode.Password
    assert dialog.key.text() == ""
    assert dialog.key.placeholderText() == "••••6789"


def test_settings_dialog_opens(qtbot, tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr("spark.ui.main_window.is_configured", lambda: True)
    monkeypatch.setattr("spark.ui.main_window.configure_logging", lambda *args: None)
    monkeypatch.setattr("spark.ui.main_window.get_key", lambda: None)
    monkeypatch.setattr("spark.ui.settings_dialog.secrets.masked_key", lambda: "Not configured")
    window = MainWindow(Settings("", "INFO", False), None, lambda: None)
    qtbot.addWidget(window)
    opened = []
    was_visible = []
    from spark.ui.main_window import SettingsDialog as OriginalDialog

    class TrackingDialog(OriginalDialog):
        def exec(self):
            opened.append(self)
            self.show()
            QApplication.processEvents()
            was_visible.append(self.isVisible())
            self.close()
            return QDialog.DialogCode.Accepted if was_visible[-1] else QDialog.DialogCode.Rejected

    monkeypatch.setattr("spark.ui.main_window.SettingsDialog", TrackingDialog)
    window.open_settings()
    assert len(opened) == 1
    assert was_visible == [True]


def test_tray_actions_show_settings_and_quit(qtbot):
    window = Mock()
    open_settings = Mock()
    quit_app = Mock()
    tray = Tray(window, open_settings, quit_app, QApplication.instance())
    qtbot.addWidget(tray.contextMenu())

    actions = {action.text(): action for action in tray.contextMenu().actions() if action.text()}
    actions["Show"].trigger()
    actions["Settings"].trigger()
    actions["Quit"].trigger()

    window.showNormal.assert_called_once_with()
    window.raise_.assert_called_once_with()
    window.activateWindow.assert_called_once_with()
    open_settings.assert_called_once_with()
    quit_app.assert_called_once_with()
    tray.hide()
    tray.deleteLater()


def test_close_hides_when_key_configured(qtbot, monkeypatch, tmp_path):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr("spark.ui.main_window.is_configured", lambda: True)
    quit_app = Mock()
    window = MainWindow(Settings("", "INFO", False), None, quit_app)
    qtbot.addWidget(window)
    window.show()
    window.close()
    assert not window.isVisible()
    quit_app.assert_not_called()


def test_close_exits_when_no_key(qtbot, monkeypatch, tmp_path):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr("spark.ui.main_window.is_configured", lambda: False)
    quit_app = Mock()
    window = MainWindow(Settings("", "INFO", False), None, quit_app)
    qtbot.addWidget(window)
    window.show()
    window.close()
    quit_app.assert_called_once()
