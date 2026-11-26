# Phase 2 Specification: Gemini Chat

## Deliverables

1. **Session conversation history:** In-memory `ChatMessage` and `ChatSession` in `src/spark/core/chat.py` with atomic turn recording (`with_user_message`, `add_turn`, `clear`) so failed requests never leave dangling user turns.
2. **Provider streaming boundary:** Extend `LLMProvider` (`src/spark/providers/base.py`) with `stream_chat(api_key, model, messages, timeout)` and subclass `ConnectionTestError` from `ProviderError`.
3. **Gemini streaming implementation:** Implement `GeminiProvider.stream_chat` (`src/spark/providers/gemini.py`) using `google-genai` `models.generate_content_stream` with `types.Content` history and categorized error handling (missing key/model, invalid key, quota/rate limit, network/timeout, unknown model, region/transient outage, empty response).
4. **Background streaming worker:** Add `ChatStreamWorker` (`src/spark/ui/workers.py`) with `chunk`, `finished`, and `failed` signals plus cancellation support (`cancel()`) so the UI never blocks.
5. **Main window chat integration:** Update `MainWindow` (`src/spark/ui/main_window.py`) to stream Gemini responses into the transcript, disable concurrent sends while streaming, preserve multi-turn history, reset history on `/clear`, and keep local slash commands working without AI calls.
6. **Offline automated tests:** Unit and `pytest-qt` tests covering `ChatSession`, `GeminiProvider.stream_chat` (chunks, history, empty/error mapping), `MainWindow` missing key/model guidance, streaming + history + `/clear`, and error isolation.

## Explicit Non-goals

- Tool execution, JSON tool schemas, or approval prompts (Phase 3)
- System tools, app launching, or clipboard history (Phase 4)
- Windows UI Automation or screen capture (Phases 5–6)
- Persistent cross-session memory or routines (Phase 7)
- Web search or browser control (Phase 8)
- Installers or `.exe` packaging (Phase 9)
- Speech, audio, microphone input, or global hotkeys (Phase 10)

## Acceptance Criteria

- Ordinary (non-slash) messages stream Gemini responses into the transcript using the configured key and `gemini_model`.
- Multi-turn follow-up messages include prior session turns; `/clear` clears both the transcript and session history.
- Missing key/model, invalid key, quota/rate limit, network/timeout, and empty-stream errors surface clear messages without corrupting history.
- Local slash commands (`/help`, `/status`, `/settings`, `/clear`, `/version`, `/quit`) continue to execute locally.
- Offline test suite and Ruff lint checks pass without touching Windows Credential Manager or making live API calls.

---

See [Architecture](ARCHITECTURE.md), [Roadmap](ROADMAP.md), and [Progress & Verification](../How%20Much%20Is%20Done/README.md).
