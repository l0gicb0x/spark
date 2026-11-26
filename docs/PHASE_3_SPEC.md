# Phase 3 Specification: Tool Framework and Safety

## Deliverables

1. **Core tool interface and risk levels:** `ToolSpec` with name, description, JSON parameter schema, `RiskLevel` (`low`, `medium`, `high`), and callable handler (`src/spark/core/tools.py`). Low-risk tools auto-execute; medium and high require user approval.
2. **Tool registry:** In-memory `ToolRegistry` with `register`, `get`, `list_tools`, `schemas` (for Gemini function declarations), `execute` (with schema validation), and a `create_default_registry` factory (`src/spark/core/tools.py`).
3. **JSON argument validation:** `validate_tool_arguments` checks required fields, type constraints, and disallows unexpected arguments when `additionalProperties` is false (`src/spark/core/tools.py`).
4. **Gemini function-calling loop:** `GeminiProvider.stream_chat` accepts `tools` and `on_tool_call` parameters, converts tool schemas to `FunctionDeclaration`, handles up to `MAX_TOOL_ROUNDS` (5) rounds of `function_call` → `function_response` exchanges, and raises `ProviderError` if rounds are exceeded (`src/spark/providers/gemini.py`).
5. **Approval-gated background worker:** `ChatStreamWorker` integrates with `ToolRegistry` and `AuditLogger`, requests user approval via `approval_requested` signal for medium/high-risk tools, blocks the worker thread until `provide_approval` is called, and supports cancellation (`src/spark/ui/workers.py`).
6. **UI approval prompt:** `MainWindow` shows a `QMessageBox.question` dialog with tool name, risk level, and arguments when approval is requested, and routes the decision back to the worker (`src/spark/ui/main_window.py`).
7. **Append-only audit log:** `AuditLogger` writes redacted JSONL records (tool name, risk, decision, outcome, arguments, error) to `%LOCALAPPDATA%\SPARK\logs\tool_audit.jsonl` with API-key redaction (`src/spark/core/audit.py`).
8. **Built-in read-only tool:** `get_spark_info` (low risk, auto-allowed) returns application version and UTC timestamp.
9. **Offline automated tests:** Unit and `pytest-qt` tests for registry, schema validation, audit redaction, provider tool-call loop/bounds, and UI approval-flow with deny/allow paths (`tests/test_tools_audit.py`, `tests/test_provider.py`, `tests/test_ui.py`).

## Explicit Non-goals

- Concrete system tools (open/switch apps, clipboard, system info) — Phase 4
- Windows UI Automation or screen capture — Phases 5–6
- Persistent memory or routines — Phase 7
- Web search or browser control — Phase 8
- Installers or `.exe` packaging — Phase 9
- Speech, audio, or global hotkeys — Phase 10

## Acceptance Criteria

- Tools are registered with typed schemas and risk levels; unknown tools and invalid arguments return clear errors.
- Low-risk tools auto-execute without user prompts; medium and high-risk tools show an approval dialog before execution.
- Denied tool calls return a denial result to Gemini without corrupting state.
- Tool-call rounds are bounded to prevent infinite loops.
- All tool actions (approved, denied, auto-allowed, errors) are recorded in `tool_audit.jsonl` with secrets redacted.
- Streaming chat, local slash commands, and all Phase 1–2 functionality continue to work.
- Offline test suite and Ruff lint pass.

---

See [Architecture](ARCHITECTURE.md), [Roadmap](ROADMAP.md), and [Phase 2 Specification](PHASE_2_SPEC.md).
