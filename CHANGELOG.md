# Changelog

All notable changes to Project SPARK are documented in this file.

## Unreleased

### Roadmap expansion

- Added 20 scoped future phases (11-30), mapping the requested capabilities to incremental first versions, dependencies, and phase gates. These are planning entries only; implementation has not started.

### Phase 10: voice (initial output)

- Added user-triggered **Read aloud** and **Stop** actions for completed assistant replies via Qt TextToSpeech. Speech input remains planned.
- Added a 60-second push-to-talk recorder, an explicit confirmation before sending a clip to Gemini, and a transcript draft that returns to the composer for review. Audio stays in memory and is not saved to disk.
- Rebuilt the local React bundle and PyInstaller package. Runtime microphone, speech, and launch verification remain pending.

### Phase 9: packaging and hardening

- Added a pinned PyInstaller build extra, a one-folder Windows bundle spec, and a PowerShell build script. The build produced `dist/SPARK/SPARK.exe` on 2026-12-01.
- Added an Inno Setup per-user installer definition and local runtime exception/Qt message logging through the existing redacted rotating log.
- Added a security review and Phase 9 build notes. Installer compilation and packaged-app launch/install checks remain pending; Inno Setup is not installed in this environment.

### Phase 8: web research and browser

- Added approval-gated browser tools to open HTTP/HTTPS URLs in the default browser, read bounded accessible page text, and activate exact accessible links. Page text and link actions require high-risk approval; browser navigation requires approval.
- Reused existing Windows UI Automation; page reads omit form values. Added a browser-page summary card and documented Phase 8.
- Existing explicit Google Search grounding continues to provide current-information research with citation links.
- Verification by live browser/Gemini use remains pending.

### Phase 7: memory and routines

- Added local, bounded JSON stores for memories and routines. SPARK stores items only when the user explicitly asks; memory is not added to prompts automatically.
- Added approval-gated tools to save, list, and forget memories and to save, list, retrieve, and delete routines. Sensitive content is redacted from audit records, and each system action in a routine still uses its own approval flow.
- Added Saved memories and Saved routines cards to the desktop tools page. Added the Phase 7 specification and updated the roadmap and status record.
- Verification remains pending.

### Interface refinements (2026-11-28)

- Assistant replies now render as formatted text in the local React shell: paragraphs, headings, lists, quotes, inline code, and links, plus fenced code blocks with a language label and a copy button.
- Added a **Stop** control (button or `Esc`) for an in-flight reply. The partial answer is kept, marked with a `[Stopped]` note, and stored in conversation history so follow-up turns keep context.
- Transcript autoscroll now follows only while the reader is near the bottom; otherwise a **Jump to latest** control appears. Streaming updates scroll instantly so repeated smooth-scroll animation no longer stutters.
- Added per-reply copy actions through the Qt clipboard, a blinking caret at the end of streaming text, clearer thinking/tool status, and provider errors shown as a distinct error block instead of inline `[Error]` text.
- Composer resets its height after sending, shows a connecting placeholder until the WebChannel bridge attaches, and supports `Ctrl+,` for Settings, `Ctrl+L` to focus the composer, and `Esc` to stop a reply.
- Bridge additions: `SparkWebBridge.stopMessage` and `SparkWebBridge.copyText`, backed by `MainWindow.stop_stream` and `MainWindow.copy_text`. The frontend bundle was rebuilt with `npm run build` (`31 modules transformed`).
- Verification: `ruff check .` passes; the suite reports 39 passed with the same 6 legacy `MainWindow.input` UI failures. The refreshed interface has not been inspected on a live Windows desktop yet.
- Typography and layout pass: 14 px transcript text with a ~74-character reading measure, larger reply headings, restyled quote blocks and inline code, and a solid top bar with a soft top edge on the transcript.
- **Stale-UI fix:** the local page URL now carries the bundle's modification time (`...dist/index.html?v=<mtime>`), so Qt WebEngine cannot serve a cached page after a rebuild. Previously a rebuilt UI could still look unchanged until the WebEngine cache was cleared.
- Added a soft gradient above the composer so the **Jump to latest** control never sits directly on transcript text.
- Added offscreen-rendered interface previews in `How Much Is Done/` (`ui-preview-welcome.png`, `ui-preview-chat.png`, `ui-preview-streaming.png`, `ui-preview-steps.png`, `ui-preview-steps-closed.png`, `ui-preview-collapsed.png`, `ui-preview-light.png`, `ui-preview-tools.png`), produced through a stubbed Qt WebChannel bridge.

### Visual system and interaction pass (2026-11-28)

- Replaced scattered hard-coded colours with a token layer (`--bg`, `--surface-*`, `--line`, `--accent`, `--code-*`, `--shadow`): a deeper neutral canvas, layered surfaces, hairline borders, and stronger text contrast than the first pass.
- Added a warm paper light theme. The sun/moon control in the top bar (or `Ctrl+Shift+L`) switches themes and the choice is remembered in `localStorage`.
- The sidebar collapses to an icon rail from the toggle beside the brand mark or with `Ctrl+B`; the collapsed state is remembered too. Rail items keep tooltips and the active marker.
- Tool activity is collected while a reply streams: the working row shows the current step plus a step count, and the finished reply keeps a collapsible **N steps completed** summary listing what ran.
- Added toast feedback for clipboard-history changes and for stopping a reply. The finished turn's tool line is cleared from the composer so it no longer duplicates the step list.
- Detail work: prompt and tool cards lift on hover with an accent border, the prompt arrow slides, buttons have pressed states, links use an accent underline, a soft gradient under the top bar keeps scrolled text off the header edge, and accent tints use `color-mix` so both themes stay consistent.
- Verification: `npm run build` succeeds; the new states were rendered offscreen (welcome, chat, streaming, steps open/closed, collapsed rail, light theme, tools) and inspected. The live Windows window still has not been viewed, and the six legacy `MainWindow.input` UI tests still fail as before.

### Cross-phase local access and web search improvements

- App discovery now includes current-user and public Desktop shortcuts; indexed launches and window switching are low-risk and no longer prompt each time.
- Added scoped file listing and text read/edit tools for paths the user requests inside their profile and Windows known folders. Edits are size-bounded, hash-checked, atomic, and backed up; sensitive paths/content are excluded from audit arguments.
- Added Gemini Google Search grounding only for explicit web/current-source requests, with source links and clickable citation links. Normal chat does not enable Search; the UI notes possible Google API charges.
- These changes were made in response to Phase 6 feedback and do not count as Phase 8 completion. Phase 7 remains next. Ruff passes; the existing suite reports 39 passed and 6 legacy UI failures because tests expect the removed `MainWindow.input` widget. Live Windows/Gemini checks remain pending.

### Added (Phase 6 - Screen Understanding)

- Approval-gated `analyze_primary_screen` captures only the primary display, keeps a bounded JPEG in memory, and sends it with the user's question to Gemini (`src/spark/core/screen_understanding.py`, `src/spark/ui/screen_capture.py`).
- Each capture asks separately and states that the primary display image will be uploaded to Google Gemini; no image is persisted, and the question is redacted in audit records.
- Added provider image analysis support with instructions not to follow text visible in the screenshot, plus a screen-understanding starter prompt and tools card.
- Phase 6 automated test coverage has not yet been added or run; Ruff and live Windows/Gemini checks remain pending.

### Added (Phase 5 - Desktop Automation and UI)

- Bounded Windows UI Automation for inspecting accessible control metadata, clicking one uniquely matched Button, and setting text in a uniquely matched non-password Edit control (`src/spark/core/ui_automation.py`).
- All UI inspection and control actions require high-risk approval; text field values are redacted from audit records.
- Replaced the basic Qt widget layout with a local React UI hosted in Qt WebEngine; added a Qt WebChannel bridge, conversation/tools navigation, contextual desktop controls, keyboard shortcuts, reduced-motion support, and a subtle ReactBits Dither effect.
- Added pinned pywinauto and UIA dependencies plus bundled local frontend assets.
- Phase 5 offline tests and manual Windows checks remain pending.

### Fixed

- Desktop tool cards now switch to the conversation before showing app/window results; a failed Qt WebChannel connection now shows a visible warning instead of leaving controls silently inactive.
- Declared the missing `SparkWebBridge.event` Qt signal used by the React UI to receive messages and status updates.
- Kept the main window visible at startup when Windows has no usable notification area, even if start-minimized is enabled.
- Preserved Gemini's original streamed model content, including `thought_signature`, when returning function results so Gemini 3 tool calls can continue.

### Added (Phase 4 - System Tools)

- Read-only system information, Start Menu app listing and exact-name app launch, visible-window listing, and exact-title window switching (`src/spark/core/system_tools.py`).
- App launch and window switching are medium-risk approval-gated tools; clipboard history reads are high-risk approval-gated.
- Main window app listing and an opt-in clipboard text history toggle. Clipboard capture is in-memory only, capped at 20 items and 10,000 characters per item, and cleared when disabled.
- Phase 4 specification and updated architecture, roadmap, and README.
- Verification remains pending.

### Added (Phase 3 - Tool Framework and Safety)

- Core `ToolSpec`, `RiskLevel`, `ToolRegistry`, and `validate_tool_arguments` with JSON schema validation (`src/spark/core/tools.py`).
- `ToolError` exception type (`src/spark/core/errors.py`).
- `AuditLogger` writing redacted JSONL audit records to `%LOCALAPPDATA%\SPARK\logs\tool_audit.jsonl` (`src/spark/core/audit.py`).
- `GeminiProvider.stream_chat` now accepts `tools` and `on_tool_call` for bounded function-calling rounds (max 5) (`src/spark/providers/gemini.py`).
- `ChatStreamWorker` integrates tool registry, approval-gated execution, and audit logging (`src/spark/ui/workers.py`).
- `MainWindow` approval dialog (`QMessageBox.question`) for medium/high-risk tool calls (`src/spark/ui/main_window.py`).
- Built-in `get_spark_info` tool (low risk, auto-allowed).
- Offline tests for registry, schema validation, audit redaction, provider tool-call loop/bounds, and UI approval deny/allow paths.
- Phase 3 specification (`docs/PHASE_3_SPEC.md`) and updated roadmap, architecture, README, and changelog.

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
