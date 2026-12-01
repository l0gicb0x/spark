# SPARK Architecture

## Context and Principles

SPARK is a text-first Windows 10/11 desktop assistant using the user's own Google Gemini API key. Assistant replies can also be read aloud through the system speech engine. Future speech input will connect through the existing channel boundaries.

Core design principles:

- **Reliability over spectacle:** small, predictable capabilities that work consistently.
- **Safe by default:** system-changing actions are excluded from Phase 1 and approval-gated in later phases.
- **Local and transparent:** configuration and logs live in user-owned `%LOCALAPPDATA%\SPARK\`; secrets live only in Windows Credential Manager.
- **Honest limits:** acknowledge Windows boundaries (such as UAC and protected apps) without fabricating success.
- **Swappable provider boundary:** AI providers sit behind `LLMProvider` (`src/spark/providers/base.py`).

## Technology Stack

- **Runtime:** Python 3.12 (64-bit), `src/` layout packaged with `pyproject.toml` (`setuptools==80.9.0`)
- **UI & Lifecycle:** `PySide6==6.12.0`
- **Desktop presentation:** local React bundle in `PySide6-WebEngine`, connected to Python through Qt WebChannel; remote URL access is disabled. The shell is styled from a colour-token layer with dark and warm-paper light themes, a collapsible sidebar, and per-reply tool-step summaries; theme and rail preferences persist in `localStorage`.
- **UI Automation:** `pywinauto==0.6.9` using the Windows UIA backend.
- **Secrets:** `keyring==25.7.0` (Windows Credential Manager)
- **AI SDK:** `google-genai==2.34.0` (connection test, streaming chat, and approved image analysis)
- **Windows packaging:** PyInstaller one-folder bundle (`packaging/spark.spec`) and optional Inno Setup per-user installer (`packaging/spark.iss`)
- **Speech output:** Qt TextToSpeech; playback is user-triggered from a completed assistant reply and can be stopped from the interface.
- **Testing & Linting:** `pytest==9.2.0`, `pytest-qt==4.5.0`, `ruff==0.17.3`

## Layered Module Structure

Dependencies point inward. `spark.core` never imports `spark.ui` or `spark.providers`.

```text
src/spark/
  __init__.py          # Package version
  __main__.py          # CLI entry point (python -m spark)
  app.py               # QApplication setup, single-instance lock, tray, global error hook
  core/
    channels.py        # InputChannel / OutputChannel protocols + TextChannel
    chat.py            # In-memory ChatMessage and ChatSession history
    commands.py        # Local slash-command handler (no AI)
    errors.py          # Typed boundary exceptions (ConfigError, SecretError, ProviderError, PathError, ToolError)
    logging_setup.py   # Rotating file logger + SecretRedactionFilter
    paths.py           # %LOCALAPPDATA%\SPARK path resolution and creation
    secrets.py         # keyring wrapper for Windows Credential Manager
    settings.py        # Atomic JSON load/save, validation, corruption backup
    tools.py           # Tool registry, ToolSpec, RiskLevel, JSON argument validation
    audit.py           # Append-only JSONL tool audit logger with secret redaction
    system_tools.py    # Start Menu app catalog, system information, foreground switching
    file_tools.py      # Bounded list/read/edit tools for user text files
    ui_automation.py  # Bounded UIA inspection and approved control actions
    screen_understanding.py # High-risk, approval-gated Gemini visual analysis tool
    memory.py          # Local user-controlled memories and saved routines
    browser_tools.py   # Approval-gated accessible web research and browser actions
  providers/
    base.py            # LLMProvider protocol (connection test + streaming chat + tool calls)
    gemini.py          # Gemini chat, tool calls, image analysis, explicit web search, and error classification
  ui/
    main_window.py     # Main transcript window, streaming chat, tool approvals, desktop tools, screen capture
    web_bridge.py      # Local-only Qt WebChannel bridge: send, stop, copy, settings, desktop tools
    screen_capture.py  # Bounded in-memory primary-display capture broker
    browser_control.py # Opens requested web addresses through Qt on the GUI thread
    settings_dialog.py # Settings form, masked key input, and Test connection action
    tray.py            # Runtime-drawn icon and system tray menu
    workers.py         # QRunnable background workers (ConnectionWorker, ChatStreamWorker with tool approval)
tests/                 # Offline unit and pytest-qt UI tests
src/spark/ui/web_client/ # React source, ReactBits Dither accent, and bundled local UI
docs/                  # Architecture, roadmap, and phase specifications
```

## Data and Security

- **User data directory:** `%LOCALAPPDATA%\SPARK\` containing `settings.json` and `logs\spark.log` (rotating, 1 MB cap, 3 backups).
- **Secrets:** Stored exclusively through `keyring` in Windows Credential Manager under service `SPARK` and username `gemini_api_key`.
- **Redaction:** `SecretRedactionFilter` redacts the active key and common API-key patterns from log messages, exception tracebacks, and tool audit records.

## Desktop Lifecycle

1. On startup, `spark.app.run()` probes a per-user `QLocalServer` socket (`SPARK-<sha256_user_prefix>`). If an existing instance responds, it sends `show` to raise/activate the existing window and exits.
2. Settings are loaded atomically; corrupted JSON is backed up to `settings.json.bad`, defaults are restored, and a recovery warning dialog is shown.
3. Closing the main window hides it to the system tray when a Gemini key is configured and the tray is available; otherwise it exits cleanly so first-run guidance remains reachable.
4. Tray actions are **Show**, **Settings**, and **Quit**. **Quit** (or `/quit`) waits for active thread-pool workers and shuts down cleanly.

---

Phase 4 system tools are defined in [Phase 4 Specification](PHASE_4_SPEC.md). Clipboard capture is opt-in, in-memory, and cleared when disabled; sensitive reads and system-changing actions use the Phase 3 approval flow.

Phase 5 UI Automation tools are defined in [Phase 5 Specification](PHASE_5_SPEC.md). Window inspection, button clicks, and text entry use a visible window, exact selectors, and individual high-risk approval. Text entered into a field is excluded from the audit record. The UI assets load locally and do not fetch remote content.

Phase 6 screen understanding is defined in [Phase 6 Specification](PHASE_6_SPEC.md). The primary display is captured only after per-request high-risk approval, resized and encoded in memory, and sent to Gemini without saving the image to disk. The tool question is redacted in audit records.

Phase 7 memory and routine tools are defined in [Phase 7 Specification](PHASE_7_SPEC.md). They store only facts and routines the user explicitly asks SPARK to save in `%LOCALAPPDATA%\SPARK\memories.json` and `routines.json`. Memories are not added to prompts automatically. Personal-data operations require approval, and memory text and routine steps are excluded from audit records. Retrieving a routine requires high-risk approval; actions in its steps keep their existing approvals.

Phase 8 browser tools are defined in [Phase 8 Specification](PHASE_8_SPEC.md). Explicit Google Search requests use Gemini grounding. Browser page reading is bounded to accessible text names, and opening a URL or activating a page link uses the default browser and exact UI Automation selectors. Reads and link actions require high-risk approval; URL opening requires approval. Web content remains untrusted input.

The local React shell renders assistant replies as formatted markdown (headings, lists, quotes, inline code, and fenced code blocks with copy), keeps a caret at the end of streaming text, and exposes a Stop control for the active reply. Autoscroll follows the transcript only while the reader is at the bottom; otherwise a **Jump to latest** control appears. Message and code copying go through `SparkWebBridge.copyText` -> `MainWindow.copy_text` so they work from the local `file://` page. Shortcuts: `Ctrl+K` new conversation, `Ctrl+,` settings, `Ctrl+L` focus composer, `Esc` stop reply. The page is loaded from a build-stamped URL (`...dist/index.html?v=<bundle mtime>`) so Qt WebEngine never serves a stale bundle after the frontend is rebuilt.

Phase 4 file tools list one directory level at a time and read or edit only user-requested text files in the user's profile or Windows known folders. Reads are sent to Gemini only to answer the user's request; edits create a timestamped backup and audit records redact file paths and contents. Indexed app launches and window switches are low-risk and do not prompt each time.

An explicit-request Google Search prototype and local file access were added as cross-phase usability improvements after Phase 6 feedback. They do not change the roadmap sequence or count as Phase 8 completion. Search uses Gemini grounding and displays source links; it does not control the user's browser. Search use may incur Google API charges. See [cross-phase local access and web search notes](CROSS_PHASE_LOCAL_ACCESS_AND_WEB_SEARCH.md).

See [README](../README.md), [Roadmap](ROADMAP.md), [Phase 1 Specification](PHASE_1_SPEC.md), [Phase 4 Specification](PHASE_4_SPEC.md), [Phase 6 Specification](PHASE_6_SPEC.md), [Phase 7 Specification](PHASE_7_SPEC.md), [Phase 8 Specification](PHASE_8_SPEC.md), and [cross-phase local access and web search notes](CROSS_PHASE_LOCAL_ACCESS_AND_WEB_SEARCH.md).

Phase 9 packages the Python app and local React bundle as a one-folder Windows distribution. `scripts/package_windows.ps1` builds it and compiles the Inno Setup script when `ISCC.exe` is available. Runtime thread exceptions and Qt messages are written to the local redacted rotating log; crash data is not uploaded. See [Phase 9 Specification](PHASE_9_SPEC.md) and [Security Review](SECURITY_REVIEW.md).

Phase 10 adds user-triggered speech output through Qt TextToSpeech and short push-to-talk recording through Qt Multimedia. A clip is sent to Gemini only after a separate confirmation; transcription returns to the editable composer. Raw audio is held in memory only. See [Phase 10 Specification](PHASE_10_SPEC.md).
