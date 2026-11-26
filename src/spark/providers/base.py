"""Provider boundary supporting connection testing and streaming chat."""

from collections.abc import Iterator, Sequence
from typing import Protocol

from spark.core.chat import ChatMessage


class LLMProvider(Protocol):
    def test_connection(self, api_key: str, model: str, timeout: float = 15.0) -> str: ...

    def stream_chat(
        self,
        api_key: str,
        model: str,
        messages: Sequence[ChatMessage],
        timeout: float = 30.0,
    ) -> Iterator[str]: ...
