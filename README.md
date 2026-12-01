# Project SPARK

SPARK is a text-first Windows desktop assistant built with Python, PySide6, and a local React interface. It provides system tray controls, single-instance activation, validated settings, Windows Credential Manager key storage, redacted logs, streaming Gemini chat, optional read-aloud replies, approval-gated Windows tools, bounded UI Automation, and approved screen understanding.

Desktop tools cover Phase 4 system actions, Phase 5 accessible-control automation, and Phase 6 screen understanding. Phase 7 adds local user-controlled memories and saved routines.

## Status

- **Phase 1 (Desktop Application Foundation):** Complete and verified.
- **Phase 2 (Gemini Chat):** Complete and verified.
- **Phase 3 (Tool Framework and Safety):** Implemented and verified with offline automated tests (`45 passed`, Ruff clean).
- **Phase 4 (System Tools):** Implemented; verification pending.
- **Phase 5 (Desktop Automation and UI):** Implemented; verification pending.
- **Phase 6 (Screen Understanding):** Implemented; verification pending.
- **Phase 7 (Memory and Routines):** Implemented; verification pending.
- **Phase 8 (Web Research and Browser):** Implemented; verification pending.
- **Phase 9 (Packaging and Hardening):** Implemented; one-folder build succeeded, packaged launch and installer verification pending.
- **Phase 10 (Voice):** Implemented; verification pending. Optional read-aloud, short push-to-talk recording, approved Gemini transcription, and an editable transcript draft.
- **Cross-phase improvements:** Local file access and an explicit-request web-search prototype were added from Phase 6 feedback. They do not count as Phase 8 completion; see [cross-phase notes](docs/CROSS_PHASE_LOCAL_ACCESS_AND_WEB_SEARCH.md).
- **Interface refinement (2026-11-28):** The local React shell renders markdown replies with copyable code blocks, offers a Stop control for in-flight answers, keeps autoscroll tied to the reader's position, and adds per-reply copy actions and shortcuts.
- **Visual system and interaction pass (2026-11-28):** Colour tokens now drive both a deeper dark theme and a warm paper light theme (toggle in the top bar or `Ctrl+Shift+L`); the sidebar collapses to an icon rail (`Ctrl+B`); streaming tool steps are collected into a collapsible summary on the finished reply; and clipboard/stop actions report through a toast. Both preferences are remembered between launches. See the [changelog](CHANGELOG.md) and [progress record](docs/progress/STATUS.md).

See [Project Status & Verification](docs/progress/STATUS.md) for the full verification record.

## Requirements

- Windows 10 or 11
- Python 3.12 (64-bit)

## Pinned Dependencies

- `PySide6-WebEngine==6.12.0.140` — local React interface host.
- `pywinauto==0.6.9` — Windows UI Automation backend.
- `comtypes==1.5.0`, `pywin32==312`, and `six==1.17.0` — pinned UI Automation dependencies.
- Frontend pins: React/ReactDOM `19.2.0`, Vite `7.2.2`, and `@vitejs/plugin-react` `5.0.4` in `src/spark/ui/web_client/package-lock.json`.

- `PySide6==6.12.0` Ã¢â‚¬â€ Qt desktop window, system tray, local socket, and worker threads.
- `google-genai==2.34.0` Ã¢â‚¬â€ Official Google Gemini SDK (used for the connection test only in Phase 1).
- `keyring==25.7.0` Ã¢â‚¬â€ Windows Credential Manager integration.
- `setuptools==80.9.0` Ã¢â‚¬â€ Build backend (`pyproject.toml`).
- `pytest==9.2.0` and `pytest-qt==4.5.0` Ã¢â‚¬â€ Automated core and Qt test suite (`dev` extra).
- `ruff==0.17.3` Ã¢â‚¬â€ Linting and formatting (`dev` extra).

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
- **Memories and routines:** stored as readable JSON files under `%LOCALAPPDATA%\SPARK\`; SPARK saves them only when you ask. These files are not encrypted, so do not store passwords or API keys as memories.
- **API key storage:** stored exclusively in Windows Credential Manager via `keyring` (`SPARK` / `gemini_api_key`), never written to `settings.json` or logs.
- **Log redaction:** logging filters redact the stored API key and common API-key patterns. Do not paste secrets into ordinary chat messages.

## Current Limitations (Phase 9)

Phase 4 indexes Start Menu and Desktop app shortcuts and includes low-prompt app launching, visible-window listing/switching, system information, clipboard history, and bounded user-folder text-file tools. File tools work only on text files in your user profile or Windows known folders; reads are used only for the file you asked about, and edits save a backup. Phase 5 adds approval-gated accessible-control inspection, Button clicks, and text entry in non-password fields. Phase 6 can capture the primary display and send it to Gemini after separate approval for each request; SPARK keeps the resized JPEG in memory only. Phase 7 provides local, user-requested memories and saved routines; memories are not added to prompts automatically, and routine actions retain their individual approvals. Phase 8 adds approval-gated browser page reading, link activation, and URL opening on top of explicit Google Search. Search may incur Google API usage charges. Phase 9 adds a one-folder Windows bundle, an installer script, and local redacted crash diagnostics; the bundle built successfully, while launch verification is pending. Inno Setup is required to compile the installer. Builds are unsigned. Phase 10 adds optional read-aloud and capped push-to-talk transcription; a recording is sent to Gemini only after confirmation, then placed in the editable composer. See [Phase 9 specification](docs/PHASE_9_SPEC.md), [Phase 10 specification](docs/PHASE_10_SPEC.md), [security review](docs/SECURITY_REVIEW.md), and [cross-phase notes](docs/CROSS_PHASE_LOCAL_ACCESS_AND_WEB_SEARCH.md).

To build the Windows bundle from PowerShell with Python 3.12:

```powershell
python -m pip install -e ".[build]"
.\scripts\package_windows.ps1
```

If Inno Setup's `ISCC.exe` is installed and available on `PATH`, the script also compiles the per-user installer.

To rebuild the bundled React interface during development, use Node.js 20 or newer:

```powershell
cd src/spark/ui/web_client
npm ci
npm run build
```

## Project Documentation

See the [documentation index](docs/README.md) for the project map, technical references, phase specifications, and prompts.

## Key References

| Document | Purpose |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | Layers, modules, data locations, and desktop lifecycle |
| [Roadmap](docs/ROADMAP.md) | 30-phase roadmap: completed foundation and 20 scoped future phases |
| [Phase 1 Specification](docs/PHASE_1_SPEC.md) | Phase 1 deliverables, non-goals, and acceptance criteria |
| [Phase 2 Specification](docs/PHASE_2_SPEC.md) | Phase 2 Gemini chat deliverables, non-goals, and acceptance criteria |
| [Phase 3 Specification](docs/PHASE_3_SPEC.md) | Phase 3 tool framework deliverables, non-goals, and acceptance criteria |
| [Phase 4 Specification](docs/PHASE_4_SPEC.md) | Phase 4 system tools, safety limits, and acceptance criteria |
| [Phase 5 Specification](docs/PHASE_5_SPEC.md) | Phase 5 UI Automation and interface design |
| [Phase 6 Specification](docs/PHASE_6_SPEC.md) | Approval-gated screen capture and Gemini visual analysis |
| [Phase 7 Specification](docs/PHASE_7_SPEC.md) | Local user-controlled memories and saved routines |
| [Phase 8 Specification](docs/PHASE_8_SPEC.md) | Web research and accessible browser controls |
| [Phase 9 Specification](docs/PHASE_9_SPEC.md) | Windows bundle and installer build |
| [Phase 10 Specification](docs/PHASE_10_SPEC.md) | Speech input and output |
| [Security Review](docs/SECURITY_REVIEW.md) | Current data handling and release gaps |
| [Cross-Phase Local Access and Web Search](docs/CROSS_PHASE_LOCAL_ACCESS_AND_WEB_SEARCH.md) | Usability improvements made outside the roadmap phase sequence |
| [Third-party notices](THIRD_PARTY_NOTICES.md) | ReactBits and pywinauto license notices |
| [Changelog](CHANGELOG.md) | Version and change history |
| [Project Status & Verification](docs/progress/STATUS.md) | Detailed Phase 1 verification log and desktop checklist |
| [Progress Review Prompt](docs/prompts/PROGRESS_REVIEW_PROMPT.md) | Reusable prompt for evidence-based progress audits |
| [Phase 1 Source Prompt](docs/prompts/PROJECT_SPARK_PHASE_1_PROMPT.md) | Approved source-of-truth prompt for Phase 1 |
