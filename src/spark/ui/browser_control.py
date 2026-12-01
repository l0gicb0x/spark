"""Run default-browser launches on Qt's GUI thread."""

import threading

from PySide6.QtCore import QObject, Qt, Signal

from spark.core.errors import ToolError

OPEN_TIMEOUT_SECONDS = 10


class BrowserOpenBroker(QObject):
    """Bridge approved tool requests from a worker to Qt's URL handler."""

    requested = Signal(object)

    def __init__(self, window) -> None:
        super().__init__(window)
        self.requested.connect(
            window.open_browser_url_request,
            Qt.ConnectionType.QueuedConnection,
        )

    def open_url(self, url: str) -> bool:
        completed = threading.Event()
        result: dict[str, object] = {}
        self.requested.emit((completed, result, url))
        if not completed.wait(OPEN_TIMEOUT_SECONDS):
            raise ToolError("SPARK could not open the browser in time.")
        if not result.get("opened"):
            raise ToolError("Windows could not open the web address in the default browser.")
        return True
