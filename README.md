# Project SPARK

SPARK is a text-first Windows desktop assistant built with Python and PySide6. It provides a Qt desktop shell, system tray controls, single-instance activation, local slash commands, validated JSON settings, Windows Credential Manager key storage, rotating redacted logs, Gemini connection testing, and streaming Gemini chat with session history.

Desktop tools and automation are not implemented yet (planned for Phase 3 and beyond).

## Status

- **Phase 1 (Desktop Application Foundation):** Complete and verified.
- **Phase 2 (Gemini Chat):** Complete and verified.
- **Phase 3 (Tool Framework and Safety):** Implemented and verified with offline automated tests (`45 passed`, Ruff clean).
- **Phase 4+:** Not started; awaits explicit written approval.

See [How Much Is Done](How%20Much%20Is%20Done/README.md) for the full verification record.

## Requirements

- Windows 10 or 11
- Python 3.12 (64-bit)

## Pinned Dependencies

- `PySide6==6.12.0` — Qt desktop window, system tray, local socket, and worker threads.
- `google-genai==2.34.0` — Official Google Gemini SDK (used for the connection test only in Phase 1).
- `keyring==25.7.0` — Windows Credential Manager integration.
- `setuptools==80.9.0` — Build backend (`pyproject.toml`).
- `pytest==9.2.0` and `pytest-qt==4.5.0` — Automated core and Qt test suite (`dev` extra).
- `ruff==0.17.3` — Linting and formatting (`dev` extra).

## Setup, Run, and Test

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m spark
```

Run tests and linter:

```powershell
python -m pytest -q
ruff check .
```

> **Note:** Do not set `QT_QPA_PLATFORM=offscreen` when launching the visible desktop application; that mode is only for headless/offscreen tests. Quit SPARK from the system tray menu (**Quit**) or via `/quit`.

## First Run

1. Open **Settings** (from the tray menu or by typing `/settings`).
2. Enter a Gemini API key created in Google AI Studio.
3. Enter a Gemini model name supported by your Google account (check Google's current documentation for supported models and policy).
4. Click **Save** and optionally **Test connection** to verify connectivity with one minimal request.

## Local Data and Security

- **Settings and logs:** stored under `%LOCALAPPDATA%\SPARK\` (`settings.json` and `logs\spark.log`).
- **API key storage:** stored exclusively in Windows Credential Manager via `keyring` (`SPARK` / `gemini_api_key`), never written to `settings.json` or logs.
- **Log redaction:** logging filters redact the stored API key and common API-key patterns. Do not paste secrets into ordinary chat messages.

## Current Limitations (Phase 3)

Phase 3 provides the tool framework with risk-gated approval prompts and an audit log, but no concrete system tools are registered yet (open/switch apps, system info, clipboard). Chat history is in-memory only. Tool execution, desktop automation, screen capture, web browsing, persistent memory, and voice/audio remain in later phases.

## Documentation & Prompts

| Document | Purpose |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | Layers, modules, data locations, and desktop lifecycle |
| [Roadmap](docs/ROADMAP.md) | 10-phase roadmap and current phase status |
| [Phase 1 Specification](docs/PHASE_1_SPEC.md) | Phase 1 deliverables, non-goals, and acceptance criteria |
| [Phase 2 Specification](docs/PHASE_2_SPEC.md) | Phase 2 Gemini chat deliverables, non-goals, and acceptance criteria |
| [Phase 3 Specification](docs/PHASE_3_SPEC.md) | Phase 3 tool framework deliverables, non-goals, and acceptance criteria |
| [Changelog](CHANGELOG.md) | Version and change history |
| [Progress & Verification](How%20Much%20Is%20Done/README.md) | Detailed Phase 1 verification log and desktop checklist |
| [Progress Review Prompt](How%20Much%20Is%20Done/PROGRESS_REVIEW_PROMPT.md) | Reusable prompt for evidence-based progress audits |
| [Phase 1 Implementation Prompt](Project%20Prompt/PROJECT_SPARK_PHASE_1_PROMPT.md) | Approved source-of-truth prompt for Phase 1 |
