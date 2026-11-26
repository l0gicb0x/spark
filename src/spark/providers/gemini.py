"""Gemini connection test and streaming chat with categorized SDK errors and tool calling."""

from collections.abc import Callable, Iterator, Sequence
from typing import Any

import httpx
from google import genai
from google.genai import errors, types

from spark.core.chat import ChatMessage
from spark.core.errors import ProviderError
from spark.core.tools import ToolCallRequest, ToolExecutionResult

MAX_TOOL_ROUNDS = 5


def classify_exception(exc: Exception) -> str:
    """Map installed SDK and common transport exceptions to user-facing outcomes."""
    if isinstance(exc, (TimeoutError, httpx.TimeoutException)):
        return "The connection timed out. Check your network and try again."
    if isinstance(exc, errors.APIError):
        code = getattr(exc, "code", None)
        message = str(exc).lower()
        if code in (400, 401, 403):
            if "region" in message or "location" in message or "not available" in message:
                return (
                    "Gemini is unavailable in this region or for this account. "
                    "Check Google's current availability."
                )
            if any(marker in message for marker in ("api key", "api_key", "apikey")):
                return "Google rejected the API key. Check it in Settings."
        if code == 401 or code == 403:
            return "Google rejected the API key. Check it in Settings."
        if code == 429:
            return "Gemini reported a quota or rate limit. Check your Google AI Studio account."
        if code in (408, 500, 502, 503, 504):
            return "Gemini is temporarily unavailable. Try again later."
        if code == 404 or (
            "model" in message
            and any(
                marker in message
                for marker in (
                    "not found",
                    "unknown",
                    "unexpected model name format",
                    "unsupported model",
                )
            )
        ):
            return "The configured Gemini model was not found. Check the model name in Settings."
        if code in (400, 422) and ("location" in message or "region" in message):
            return (
                "Gemini is unavailable in this region or for this account. "
                "Check Google's current availability."
            )
        return "Gemini returned an unexpected error. See the log for details."
    if isinstance(exc, (ConnectionError, OSError, httpx.ConnectError, httpx.NetworkError)):
        return "Network unavailable. Check your connection and try again."
    return "Gemini request failed unexpectedly. See the log for details."


class ConnectionTestError(ProviderError):
    """A classified, safe-to-display connection test failure."""


class GeminiProvider:
    def _build_client(self, api_key: str, timeout: float) -> genai.Client:
        http_options = types.HttpOptions(
            timeout=int(timeout * 1000),
            retry_options=types.HttpRetryOptions(attempts=1),
        )
        return genai.Client(api_key=api_key, http_options=http_options)

    def test_connection(self, api_key: str, model: str, timeout: float = 15.0) -> str:
        if not api_key:
            return "No Gemini API key is configured. Add one in Settings."
        if not model.strip():
            return "No Gemini model is configured. Set a model name in Settings first."
        try:
            client = self._build_client(api_key, timeout)
            client.models.generate_content(model=model, contents="Reply with OK.")
            return "Gemini connection succeeded."
        except Exception as exc:
            raise ConnectionTestError(classify_exception(exc)) from exc

    def stream_chat(
        self,
        api_key: str,
        model: str,
        messages: Sequence[ChatMessage],
        timeout: float = 30.0,
        tools: Sequence[dict[str, Any]] = (),
        on_tool_call: Callable[[ToolCallRequest], ToolExecutionResult] | None = None,
    ) -> Iterator[str]:
        """Stream text chunks for a conversation, handling bounded tool-call rounds."""
        if not api_key:
            raise ProviderError("No Gemini API key is configured. Add one in Settings.")
        if not model.strip():
            raise ProviderError(
                "No Gemini model is configured. Set a model name in Settings first."
            )
        if not messages:
            raise ProviderError("Cannot send an empty conversation.")
        contents: list[types.Content] = [
            types.Content(role=message.role, parts=[types.Part.from_text(text=message.text)])
            for message in messages
        ]
        config = None
        if tools and on_tool_call is not None:
            declarations = [types.FunctionDeclaration(**schema) for schema in tools]
            config = types.GenerateContentConfig(
                tools=[types.Tool(function_declarations=declarations)]
            )

        yielded = False
        try:
            client = self._build_client(api_key, timeout)
            for _round in range(MAX_TOOL_ROUNDS):
                function_calls = []
                stream = (
                    client.models.generate_content_stream(
                        model=model, contents=contents, config=config
                    )
                    if config is not None
                    else client.models.generate_content_stream(model=model, contents=contents)
                )
                for chunk in stream:
                    text = getattr(chunk, "text", None)
                    if text:
                        yielded = True
                        yield text
                    chunk_calls = getattr(chunk, "function_calls", None)
                    if chunk_calls:
                        function_calls.extend(chunk_calls)
                if not function_calls or on_tool_call is None:
                    break
                contents.append(
                    types.Content(
                        role="model",
                        parts=[
                            types.Part.from_function_call(
                                name=fc.name, args=dict(fc.args or {})
                            )
                            for fc in function_calls
                        ],
                    )
                )
                response_parts = []
                for fc in function_calls:
                    result = on_tool_call(
                        ToolCallRequest(name=fc.name, arguments=dict(fc.args or {}))
                    )
                    payload = result.output if result.ok else {"error": result.error or "Failed"}
                    response_parts.append(
                        types.Part.from_function_response(name=result.name, response=payload)
                    )
                contents.append(types.Content(role="user", parts=response_parts))
            else:
                raise ProviderError("Gemini exceeded the maximum tool-call rounds.")
        except ProviderError:
            raise
        except Exception as exc:
            raise ProviderError(classify_exception(exc)) from exc
        if not yielded:
            raise ProviderError("Gemini returned an empty response. Try again.")
