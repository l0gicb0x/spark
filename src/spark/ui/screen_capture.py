"""Request one bounded screen capture on the Qt GUI thread."""

import threading
from typing import Any

from PySide6.QtCore import QObject, Qt, Signal

from spark.core.errors import ToolError

CAPTURE_TIMEOUT_SECONDS = 5


class ScreenCaptureBroker(QObject):
    """Bridge a worker-thread screen-analysis request to the GUI thread."""

    requested = Signal(object)

    def __init__(self, window) -> None:
        super().__init__(window)
        self.requested.connect(
            window.capture_screen_request, Qt.ConnectionType.QueuedConnection
        )

    def capture_primary_screen(self) -> bytes:
        completed = threading.Event()
        result: dict[str, Any] = {}
        self.requested.emit((completed, result))
        if not completed.wait(CAPTURE_TIMEOUT_SECONDS):
            raise ToolError("SPARK could not capture the screen in time.")
        if "error" in result:
            raise ToolError(result["error"])
        image = result.get("image")
        if not isinstance(image, bytes) or not image:
            raise ToolError("SPARK could not capture the primary display.")
        return image
