# Phase 1 Specification: Desktop Application Foundation

## Deliverables

1. **Project skeleton:** Pinned dependencies, `dev` extras, CLI entry point (`spark`), `src/` layout, `.gitignore`, Ruff/pytest config in `pyproject.toml`, virtual environment, and editable install.
2. **Paths and storage:** `%LOCALAPPDATA%\SPARK\` storage with `logs\` and `settings.json`; created on demand with clear reporting for unwritable paths.
3. **Logging:** Size-capped rotating log (`logs\spark.log`) with backups, configurable level, and API-key redaction; never log secrets or full prompts.
4. **Settings:** Validated JSON settings (`gemini_model`, `log_level`, `start_minimized`), atomic writes, corrupt-file backup to `settings.json.bad`, default restoration, and user notice.
5. **Secure key storage:** Gemini API key stored only in Windows Credential Manager via `keyring` (`set_key`, `get_key`, `delete_key`, `is_configured`, `masked_key`).
6. **Single instance:** Qt-native single-instance enforcement via `QLocalServer`/`QLocalSocket` that activates the existing window on a second launch.
7. **System tray:** Runtime-generated original window/tray icon, **Show** / **Settings** / **Quit** actions, close-to-tray when configured, and clean shutdown.
8. **Main window:** Scrolling text transcript and multiline input (`Enter` sends, `Shift+Enter` newline) routed through `InputChannel`/`OutputChannel`; non-slash messages state that AI chat arrives in Phase 2.
9. **Local slash commands:** `/help`, `/status`, `/settings`, `/clear`, `/version`, `/quit`, plus helpful errors for unknown commands.
10. **Settings dialog:** Masked key input, key deletion with confirmation, editable model name, log level selector, start-minimized checkbox, and **Test connection** button.
11. **Connection test:** One minimal Gemini request executed off the UI thread with timeout and categorized user-facing outcomes (success, missing key/model, invalid key, network unavailable, timeout, quota/rate limit, region/unsupported, unknown model, transient service error, unexpected error).
12. **Global error handling:** Installed `sys.excepthook` and worker failure signals so unhandled errors are logged and surfaced.
13. **First-run experience:** Transcript welcome directing users to Google AI Studio and current Google policy.
14. **Automated tests:** Offline coverage for settings, paths, logging/redaction, mocked secrets, slash commands, single-instance signaling, provider error mapping, and Qt UI behavior.
15. **Documentation:** `README.md`, `CHANGELOG.md`, `docs/ARCHITECTURE.md`, `docs/ROADMAP.md`, and this specification.

## Explicit Non-goals

- Real AI conversation, streaming, or chat history (Phase 2)
- Tool execution, UI automation, screen capture, clipboard history, or app launching (Phases 3–6)
- Memory, routines, web search, or browser control (Phases 7–8)
- Installers or `.exe` packaging (Phase 9)
- Speech, audio, microphone input, or global hotkeys (Phase 10 / later)

## Acceptance Criteria

- `python -m spark` opens the main window and tray icon.
- A second `python -m spark` launch exits without creating a second window and raises/activates the existing window.
- Closing the window hides to tray when a key is configured; **Quit** exits cleanly.
- Settings persist across restarts; corrupted `settings.json` backs up to `settings.json.bad` and recovers with a notice.
- API keys can be saved, replaced, and deleted in Windows Credential Manager without appearing in settings or log files.
- **Test connection** distinguishes missing key, invalid key, offline/timeout, and success.
- All local slash commands work.
- Full test suite and linter pass without weakening tests or touching real Credential Manager in automated tests.
- No speech/audio or later-phase implementation code is present.

---

See [Architecture](ARCHITECTURE.md), [Roadmap](ROADMAP.md), and [Progress & Verification](../How%20Much%20Is%20Done/README.md).
