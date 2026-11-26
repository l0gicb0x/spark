from unittest.mock import Mock

import pytest
from google.genai import errors

from spark.core.chat import ChatMessage
from spark.core.errors import ProviderError
from spark.core.tools import ToolCallRequest, ToolExecutionResult
from spark.providers.gemini import ConnectionTestError, GeminiProvider, classify_exception


def test_connection_test_no_key_and_no_model():
    provider = GeminiProvider()
    assert "No Gemini API key" in provider.test_connection("", "model")
    assert "No Gemini model" in provider.test_connection("key", "")


def test_provider_success(monkeypatch):
    models = Mock()
    models.generate_content.return_value = object()
    client = Mock(models=models)
    monkeypatch.setattr("spark.providers.gemini.genai.Client", Mock(return_value=client))
    assert GeminiProvider().test_connection("key", "chosen-model") == "Gemini connection succeeded."
    models.generate_content.assert_called_once_with(model="chosen-model", contents="Reply with OK.")


def test_sdk_error_mapping():
    assert (
        "rejected" in classify_exception(errors.APIError(401, {"message": "unauthorized"})).lower()
    )
    assert (
        "rejected"
        in classify_exception(
            errors.APIError(400, {"message": "API key not valid. Please pass a valid API key."})
        ).lower()
    )
    assert "quota" in classify_exception(errors.APIError(429, {"message": "limited"})).lower()
    assert "temporarily unavailable" in classify_exception(
        errors.APIError(503, {"message": "high demand"})
    ).lower()
    assert (
        "not found"
        in classify_exception(errors.APIError(404, {"message": "model not found"})).lower()
    )
    assert "timed out" in classify_exception(TimeoutError()).lower()
    assert "network unavailable" in classify_exception(ConnectionError()).lower()


def test_all_documented_connection_categories():
    assert (
        "region"
        in classify_exception(errors.APIError(403, {"message": "location not available"})).lower()
    )
    assert "unexpected" in classify_exception(RuntimeError("unexpected")).lower()
    bad_model = errors.APIError(
        400,
        {"error": {"message": "GenerateContentRequest.model: unexpected model name format"}},
    )
    assert "model" in classify_exception(bad_model).lower()


def test_provider_raises_safe_classified_error(monkeypatch):
    monkeypatch.setattr(
        "spark.providers.gemini.genai.Client", Mock(side_effect=ConnectionError("offline"))
    )
    try:
        GeminiProvider().test_connection("key", "model")
    except ConnectionTestError as exc:
        assert "Network unavailable" in str(exc)
    else:
        raise AssertionError("expected classified failure")


def test_stream_chat_validates_inputs():
    provider = GeminiProvider()
    msg = [ChatMessage(role="user", text="hi")]
    with pytest.raises(ProviderError, match="No Gemini API key"):
        list(provider.stream_chat("", "model", msg))
    with pytest.raises(ProviderError, match="No Gemini model"):
        list(provider.stream_chat("key", " ", msg))
    with pytest.raises(ProviderError, match="empty conversation"):
        list(provider.stream_chat("key", "model", []))


def test_stream_chat_yields_chunks_and_passes_history(monkeypatch):
    chunks = [
        Mock(text="Hello ", function_calls=None),
        Mock(text="", function_calls=None),
        Mock(text="world!", function_calls=None),
    ]
    models = Mock()
    models.generate_content_stream.return_value = iter(chunks)
    client = Mock(models=models)
    monkeypatch.setattr("spark.providers.gemini.genai.Client", Mock(return_value=client))

    history = [
        ChatMessage(role="user", text="Hi"),
        ChatMessage(role="model", text="Hello"),
        ChatMessage(role="user", text="How are you?"),
    ]
    result = list(GeminiProvider().stream_chat("key", "chosen-model", history))
    assert result == ["Hello ", "world!"]
    call_kwargs = models.generate_content_stream.call_args.kwargs
    assert call_kwargs["model"] == "chosen-model"
    assert [c.role for c in call_kwargs["contents"]] == ["user", "model", "user"]
    assert [c.parts[0].text for c in call_kwargs["contents"]] == ["Hi", "Hello", "How are you?"]


def test_stream_chat_maps_empty_and_sdk_errors(monkeypatch):
    models = Mock()
    models.generate_content_stream.return_value = iter([Mock(text="", function_calls=None)])
    client = Mock(models=models)
    monkeypatch.setattr("spark.providers.gemini.genai.Client", Mock(return_value=client))

    with pytest.raises(ProviderError, match="empty response"):
        list(GeminiProvider().stream_chat("key", "model", [ChatMessage(role="user", text="hi")]))

    models.generate_content_stream.side_effect = errors.APIError(429, {"message": "limited"})
    with pytest.raises(ProviderError, match="quota or rate limit"):
        list(GeminiProvider().stream_chat("key", "model", [ChatMessage(role="user", text="hi")]))


def test_stream_chat_executes_tool_calls_and_resumes(monkeypatch):
    fc = Mock()
    fc.name = "get_spark_info"
    fc.args = {}
    round_one = [Mock(text="", function_calls=[fc])]
    round_two = [Mock(text="SPARK 0.1.0", function_calls=None)]
    models = Mock()
    models.generate_content_stream.side_effect = [iter(round_one), iter(round_two)]
    client = Mock(models=models)
    monkeypatch.setattr("spark.providers.gemini.genai.Client", Mock(return_value=client))

    seen_requests = []

    def on_tool(req: ToolCallRequest) -> ToolExecutionResult:
        seen_requests.append(req)
        return ToolExecutionResult(name=req.name, ok=True, output={"version": "0.1.0"})

    chunks = list(
        GeminiProvider().stream_chat(
            "key",
            "chosen-model",
            [ChatMessage(role="user", text="What version?")],
            tools=[
                {
                    "name": "get_spark_info",
                    "description": "Info",
                    "parameters_json_schema": {"type": "object", "properties": {}},
                }
            ],
            on_tool_call=on_tool,
        )
    )
    assert chunks == ["SPARK 0.1.0"]
    assert seen_requests == [ToolCallRequest(name="get_spark_info", arguments={})]
    assert models.generate_content_stream.call_count == 2


def test_stream_chat_bounds_tool_rounds(monkeypatch):
    fc = Mock()
    fc.name = "loop_tool"
    fc.args = {}
    models = Mock()
    models.generate_content_stream.side_effect = lambda **_kwargs: iter(
        [Mock(text="", function_calls=[fc])]
    )
    client = Mock(models=models)
    monkeypatch.setattr("spark.providers.gemini.genai.Client", Mock(return_value=client))

    with pytest.raises(ProviderError, match="maximum tool-call rounds"):
        list(
            GeminiProvider().stream_chat(
                "key",
                "chosen-model",
                [ChatMessage(role="user", text="loop")],
                tools=[
                    {
                        "name": "loop_tool",
                        "description": "Loop",
                        "parameters_json_schema": {"type": "object", "properties": {}},
                    }
                ],
                on_tool_call=lambda req: ToolExecutionResult(name=req.name, ok=True, output={}),
            )
        )
