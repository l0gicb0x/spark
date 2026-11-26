"""In-memory conversation history for Phase 2 chat."""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class ChatMessage:
    """A single turn in a model conversation."""

    role: Literal["user", "model"]
    text: str


class ChatSession:
    """Session-scoped conversation history."""

    def __init__(self) -> None:
        self._messages: list[ChatMessage] = []

    @property
    def messages(self) -> tuple[ChatMessage, ...]:
        return tuple(self._messages)

    def with_user_message(self, text: str) -> list[ChatMessage]:
        """Return a snapshot of history with a pending user turn appended."""
        return [*self._messages, ChatMessage(role="user", text=text)]

    def add_turn(self, user_text: str, model_text: str) -> None:
        """Commit a completed user/model turn pair to history."""
        self._messages.append(ChatMessage(role="user", text=user_text))
        self._messages.append(ChatMessage(role="model", text=model_text))

    def clear(self) -> None:
        """Reset all stored conversation turns."""
        self._messages.clear()
