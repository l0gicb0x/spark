# Changelog

All notable changes to Project SPARK are documented in this file.

## Unreleased

### Added (Phase 2 - Gemini Chat)

- In-memory `ChatMessage` and `ChatSession` history (`src/spark/core/chat.py`).
- `LLMProvider.stream_chat` and `GeminiProvider.stream_chat` using `google-genai` `generate_content_stream` with categorized error handling (`src/spark/providers/base.py`, `src/spark/providers/gemini.py`).
- `ChatStreamWorker` with chunk/completion/failure signals and cancellation support (`src/spark/ui/workers.py`).
- Streaming Gemini chat integration in `MainWindow` with session history, `/clear` history reset, concurrent-send guard, and missing-key/model guidance (`src/spark/ui/main_window.py`).
- Offline unit and `pytest-qt` tests for `ChatSession`, `GeminiProvider.stream_chat`, and `MainWindow` streaming/error behavior.
- Phase 2 specification (`docs/PHASE_2_SPEC.md`) and updated roadmap, architecture, and README documentation.

### Fixed

- Fixed `tests/test_ui.py::test_settings_dialog_opens` to mock `spark.ui.settings_dialog.secrets.masked_key` so automated UI tests never access Windows Credential Manager.
- Reorganized and tightened project markdown documentation across `README.md`, `CHANGELOG.md`, `docs/`, and `How Much Is Done/`, and removed the duplicate untracked prompt copy (`Project Prompt/PROJECT_SPARK_FULL_PROMPT.txt`).

## 0.1.0 - Phase 1

### Added

- Windows PySide6 desktop shell (`src/spark/ui/main_window.py`) with scrolling transcript, multiline input (`Enter` sends, `Shift+Enter` inserts newline), and first-run welcome guidance.
- System tray icon and menu (`Show`, `Settings`, `Quit`) with close-to-tray behavior when a key is configured and clean shutdown (`src/spark/ui/tray.py`, `src/spark/app.py`).
- Qt-native single-instance enforcement using `QLocalServer`/`QLocalSocket` that raises and activates the running window on a second launch.
- Local slash-command handler (`/help`, `/status`, `/settings`, `/clear`, `/version`, `/quit`) routed through `InputChannel`, `OutputChannel`, and `TextChannel` (`src/spark/core/commands.py`, `src/spark/core/channels.py`).
- Validated atomic JSON settings with corruption backup (`settings.json.bad`) and recovery notice (`src/spark/core/settings.py`, `src/spark/core/paths.py`).
- Rotating file logging under `%LOCALAPPDATA%\SPARK\logs\spark.log` with API-key redaction (`src/spark/core/logging_setup.py`).
- Windows Credential Manager API-key helpers (`set_key`, `get_key`, `delete_key`, `is_configured`, `masked_key`) via `keyring` (`src/spark/core/secrets.py`).
- Settings dialog and background worker for non-blocking Gemini connection testing (`src/spark/ui/settings_dialog.py`, `src/spark/ui/workers.py`, `src/spark/providers/gemini.py`).
- Automated test suite (`tests/`) and Phase 1 documentation (`docs/`, `README.md`, `How Much Is Done/`).

### Fixed

- Classified Gemini HTTP 400 `API key not valid` responses as invalid-key errors (`src/spark/providers/gemini.py`).
- Classified transient Gemini service-outage codes (including HTTP 503) and covered tray activation callbacks (`Show`, `Settings`, `Quit`, single/double-click).
