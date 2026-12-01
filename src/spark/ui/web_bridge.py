"""Qt WebChannel bridge between the local React interface and SPARK."""

from PySide6.QtCore import QObject, Signal, Slot


class SparkWebBridge(QObject):
    event = Signal(str)

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window = window

    @Slot()
    def ready(self) -> None:
        self.window.ui_ready()

    @Slot(str)
    def sendMessage(self, text: str) -> None:
        self.window.send_message(text)

    @Slot()
    def openSettings(self) -> None:
        self.window.open_settings()

    @Slot(str)
    def openExternalUrl(self, url: str) -> None:
        self.window.openExternalUrl(url)

    @Slot()
    def stopMessage(self) -> None:
        self.window.stop_stream()

    @Slot(str)
    def copyText(self, text: str) -> None:
        self.window.copy_text(text)

    @Slot(str)
    def speakText(self, text: str) -> None:
        self.window.speak_text(text)

    @Slot()
    def stopSpeech(self) -> None:
        self.window.stop_speech()

    @Slot()
    def recordVoice(self) -> None:
        self.window.record_voice()

    @Slot()
    def showApps(self) -> None:
        self.window.show_apps()

    @Slot()
    def showWindows(self) -> None:
        self.window.show_windows()

    @Slot(bool)
    def toggleClipboard(self, enabled: bool) -> None:
        self.window.set_clipboard_history_enabled(enabled)

    @Slot()
    def clearChat(self) -> None:
        self.window.clear_chat()
