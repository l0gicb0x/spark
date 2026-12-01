"""Provider boundary supporting connection testing, streaming chat, and tool calls."""

from collections.abc import Callable, Iterator, Sequence
from typing import Any, Protocol

from spark.core.chat import ChatMessage
from spark.core.tools import ToolCallRequest, ToolExecutionResult


class LLMProvider(Protocol):
    def test_connection(self, api_key: str, model: str, timeout: float = 15.0) -> str: ...

    def analyze_image(
        self,
        api_key: str,
        model: str,
        question: str,
        image_bytes: bytes,
        mime_type: str = "image/jpeg",
        timeout: float = 45.0,
    ) -> str: ...

    def stream_chat(
        self,
        api_key: str,
        model: str,
        messages: Sequence[ChatMessage],
        timeout: float = 30.0,
        tools: Sequence[dict[str, Any]] = (),
        on_tool_call: Callable[[ToolCallRequest], ToolExecutionResult] | None = None,
        enable_web_search: bool = False,
    ) -> Iterator[str]: ...
