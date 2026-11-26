# SPARK Architecture

## Context and Principles

SPARK is a text-first Windows 10/11 desktop assistant using the user's own Google Gemini API key. Version 1 is text-only; future input/output channels (such as voice) will plug into the same small channel interfaces without rewriting core logic.

Core design principles:

- **Reliability over spectacle:** small, predictable capabilities that work consistently.
- **Safe by default:** system-changing actions are excluded from Phase 1 and approval-gated in later phases.
- **Local and transparent:** configuration and logs live in user-owned `%LOCALAPPDATA%\SPARK\`; secrets live only in Windows Credential Manager.
- **Honest limits:** acknowledge Windows boundaries (such as UAC and protected apps) without fabricating success.
- **Swappable provider boundary:** AI providers sit behind `LLMProvider` (`src/spark/providers/base.py`).

## Technology Stack

- **Runtime:** Python 3.12 (64-bit), `src/` layout packaged with `pyproject.toml` (`setuptools==80.9.0`)
- **UI & Lifecycle:** `PySide6==6.12.0`
- **Secrets:** `keyring==25.7.0` (Windows Credential Manager)
- **AI SDK:** `google-genai==2.34.0` (connection test and streaming chat)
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
  providers/
    base.py            # LLMProvider protocol (connection test + streaming chat + tool calls)
    gemini.py          # GeminiProvider connection test, streaming chat, tool-call loop, and error classification
  ui/
    main_window.py     # Main transcript window, streaming chat, tool approval prompts, and multiline input
    settings_dialog.py # Settings form, masked key input, and Test connection action
    tray.py            # Runtime-drawn icon and system tray menu
    workers.py         # QRunnable background workers (ConnectionWorker, ChatStreamWorker with tool approval)
tests/                 # Offline unit and pytest-qt UI tests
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

See [README](../README.md), [Roadmap](ROADMAP.md), and [Phase 1 Specification](PHASE_1_SPEC.md).
