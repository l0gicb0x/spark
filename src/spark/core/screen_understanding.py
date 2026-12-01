"""Approval-gated screen capture and Gemini visual analysis."""

from collections.abc import Callable

from spark.core.errors import ProviderError, ToolError
from spark.core.tools import RiskLevel, ToolRegistry, ToolSpec

MAX_SCREEN_QUESTION_LENGTH = 1000


class ScreenUnderstanding:
    """Capture the primary display and ask the configured provider about it."""

    def __init__(
        self,
        provider,
        api_key: Callable[[], str | None],
        model: Callable[[], str],
        capture,
    ):
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.capture = capture

    def analyze(self, question: str) -> dict[str, str]:
        question = question.strip()
        if not question:
            raise ToolError("Ask a question about the screen before requesting analysis.")
        if len(question) > MAX_SCREEN_QUESTION_LENGTH:
            raise ToolError(
                f"Screen analysis questions are limited to {MAX_SCREEN_QUESTION_LENGTH} characters."
            )

        image = self.capture()
        if not image:
            raise ToolError("SPARK could not capture the primary display.")
        try:
            analysis = self.provider.analyze_image(
                api_key=self.api_key() or "",
                model=self.model().strip(),
                question=question,
                image_bytes=image,
                mime_type="image/jpeg",
            )
        except ProviderError as exc:
            raise ToolError(str(exc)) from exc
        if not isinstance(analysis, str) or not analysis.strip():
            raise ToolError("Gemini returned no screen analysis.")
        return {"analysis": analysis.strip()}


def register_screen_understanding_tool(
    registry: ToolRegistry, screen_understanding: ScreenUnderstanding
) -> ToolRegistry:
    """Register screen capture as a high-risk action requiring explicit approval."""
    registry.register(
        ToolSpec(
            name="analyze_primary_screen",
            description=(
                "Capture the current primary display and ask Gemini to analyze the image "
                "to answer the user's question. Requires explicit approval each time."
            ),
            parameters_schema={
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": MAX_SCREEN_QUESTION_LENGTH,
                    }
                },
                "required": ["question"],
                "additionalProperties": False,
            },
            risk_level=RiskLevel.HIGH,
            handler=lambda args: screen_understanding.analyze(args["question"]),
            sensitive_fields=frozenset({"question"}),
        )
    )
    return registry
