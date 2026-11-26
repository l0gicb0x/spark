# How Much Is Done: Project SPARK

## Assessment

- **Phase 1 (Desktop Application Foundation):** **Complete and verified.**
- **Phase 2 (Gemini Chat):** **Complete and verified.**
- **Phase 3 (Tool Framework and Safety):** **Implemented and verified with offline automated tests** (`ToolRegistry`, `ToolSpec`, `RiskLevel`, `validate_tool_arguments`, `AuditLogger`, `GeminiProvider` tool-calling loop, `ChatStreamWorker` approval-gated execution, `MainWindow` approval dialog). The built-in `get_spark_info` tool is registered.
- **Phase 4+:** **Not started.** Keep all follow-up work within Phase 3 until explicit written approval is given to begin Phase 4.

---

## Acceptance Criteria Status

| Area | Status | Verified Evidence |
|---|---|---|
| Source tree & scope | **VERIFIED** | Phase 1 modules under `src/spark/`, tests under `tests/`, pinned `pyproject.toml`; no audio/speech or Phase 2+ code present. |
| Python 3.12 runtime & automated tests | **VERIFIED** | `.venv312\Scripts\python.exe -m pytest -q` reported `33 passed in 16.17s` (offline, mocked `keyring`, no live API calls). |
| Lint checks | **VERIFIED** | `.venv312\Scripts\ruff.exe check .` reported `All checks passed!`. |
| Windows Credential Manager CRUD | **VERIFIED** | `WinVaultKeyring` create, read, replace, delete, and original credential restoration tested without printing or leaking secrets (2026-11-04). |
| Secret absence | **VERIFIED** | Restored key text confirmed absent from `%LOCALAPPDATA%\SPARK\settings.json` and `logs\spark.log`. |
| Gemini connection outcomes | **VERIFIED** | Live `gemini-3.5-flash-lite` succeeded (`Gemini connection succeeded.`); dummy key returned invalid-key message; unreachable proxy returned network/timeout messages; HTTP 503 mapped to temporary unavailability. |
| Visible desktop & tray behavior | **VERIFIED** | User-confirmed on Windows desktop: window & tray icon visible, **Show** / **Settings** / **Quit**, close-to-tray when configured, restore, and clean shutdown (`SPARK shutting down` logged). |
| Single-instance activation | **VERIFIED** | User-confirmed on Windows desktop: second launch exits without a second window and raises/activates the existing window. |
| Corrupt-settings recovery | **VERIFIED** | User-confirmed visible recovery dialog identifying `settings.json.bad` and restoring defaults; original settings restored afterward. |

---

## Verification History

### 2026-11-26 — Phase 3 (Tool Framework and Safety) implementation & offline verification

- **Implemented:** `src/spark/core/tools.py` (`ToolSpec`, `RiskLevel`, `ToolRegistry`, `validate_tool_arguments`, `create_default_registry`), `src/spark/core/audit.py` (`AuditLogger`), `src/spark/core/errors.py` (`ToolError`), `src/spark/core/paths.py` (`audit_log_path`), `GeminiProvider.stream_chat` tool-calling loop, `ChatStreamWorker` approval-gated execution, `MainWindow` `QMessageBox` approval dialog, and `docs/PHASE_3_SPEC.md`.
- **Automated suite (`Python 3.12.10`):** `.\.venv312\Scripts\python.exe -m pytest -q` → `45 passed in 4.00s`.
- **Lint:** `.\.venv312\Scripts\ruff.exe check .` → `All checks passed!`.

### 2026-11-26 — Phase 2 (Gemini Chat) implementation & offline verification

- **Implemented:** `src/spark/core/chat.py` (`ChatMessage`, `ChatSession`), `LLMProvider.stream_chat` and `GeminiProvider.stream_chat`, `ChatStreamWorker` (`src/spark/ui/workers.py`), `MainWindow` streaming chat & `/clear` history reset (`src/spark/ui/main_window.py`), and `docs/PHASE_2_SPEC.md`.
- **Offline tests (`tests/test_core.py`, `tests/test_provider.py`, `tests/test_ui.py`):** Verified `ChatSession`, `GeminiProvider.stream_chat` (chunks, history conversion, empty/SDK error mapping), `MainWindow` missing key/model guidance, streaming + multi-turn history + `/clear`, and error isolation.

### 2026-11-26 — Phase 1 test isolation & documentation organization

- **UI test isolation fix:** Updated `tests/test_ui.py::test_settings_dialog_opens` to mock `spark.ui.settings_dialog.secrets.masked_key` so automated UI tests never touch the real Windows Credential Manager.
- **Automated suite (`Python 3.12.10`):** `.\.venv312\Scripts\python.exe -m pytest -q` -> `33 passed in 16.17s`.
- **Lint:** `.\.venv312\Scripts\ruff.exe check .` -> `All checks passed!`.
- **Markdown organization:** Streamlined and cross-linked `README.md`, `CHANGELOG.md`, `docs/ARCHITECTURE.md`, `docs/ROADMAP.md`, `docs/PHASE_1_SPEC.md`, and `How Much Is Done/README.md`, and removed duplicate untracked `Project Prompt/PROJECT_SPARK_FULL_PROMPT.txt`.

### 2026-11-04 — Provider hardening, live checks, and desktop acceptance

- **Provider & tray hardening:** Added HTTP 503 transient-outage classification (`Gemini is temporarily unavailable. Try again later.`), tray action regression coverage (`Show`, `Settings`, `Quit`), and single/double-click tray activation.
- **Credential Manager & secret absence:** Verified live `WinVaultKeyring` set/read/replace/delete/restore with non-secret sentinels and confirmed no key text appeared in settings or log files.
- **Live Gemini & failure paths:** Verified `gemini-3.5-flash-lite` connection success, invalid-key rejection (`Google rejected the API key. Check it in Settings.`), and unreachable-proxy offline/timeout outcomes.
- **Clean shutdown & desktop acceptance:** Confirmed clean `spark.app.run()` exit (`0`), `SPARK shutting down` log entry, and user-confirmed visible tray, second-instance activation, and corrupt-settings recovery on Windows.

### 2026-11-03 — Initial Phase 1 build & HTTP 400 classification fix

- Built Phase 1 foundation (`src/spark/`, `tests/`, `docs/`) and mapped Gemini HTTP 400 `API key not valid` to the distinct invalid-key error (`tests/test_provider.py`).
- Verified Python `3.12.10` in `.venv312`, `WinVaultKeyring` backend, offscreen Qt shell actions/icons, and offline `settings.json.bad` recovery.

---

## Run & Desktop Verification Reference

### Launch the visible desktop app

From PowerShell in `C:\Programs\spark`:

```powershell
Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue
.\.venv312\Scripts\python.exe -m spark
```

> Do not set `QT_QPA_PLATFORM=offscreen` for the visible app; that setting is only for automated headless tests. Quit via the tray menu (**Quit**) or `/quit`.

### Repeatable desktop acceptance checks

1. **Tray & close-to-tray:** Launch SPARK, confirm window and tray icon are visible, test **Show** and **Settings**, close the window (hides to tray when a key is configured), reopen via **Show**, and exit via **Quit**.
2. **Single instance:** Minimize the running SPARK window, then run `.\.venv312\Scripts\python.exe -m spark` from a second PowerShell window. Confirm the second process exits and the first window raises/activates.
3. **Corrupt-settings recovery:** Quit SPARK, back up `settings.json`, write invalid JSON `{`, and relaunch:

   ```powershell
   $sp = Join-Path $env:LOCALAPPDATA 'SPARK'
   $settings = Join-Path $sp 'settings.json'
   $backup = Join-Path $sp 'settings.json.phase1-backup'
   Copy-Item $settings $backup -Force
   [System.IO.File]::WriteAllText($settings, '{', [System.Text.UTF8Encoding]::new($false))
   .\.venv312\Scripts\python.exe -m spark
   ```

   Confirm the recovery dialog mentions `settings.json.bad` and restored defaults, then quit and restore:

   ```powershell
   Remove-Item $settings -Force
   Move-Item $backup $settings -Force
   Remove-Item (Join-Path $sp 'settings.json.bad') -Force -ErrorAction SilentlyContinue
   ```

---

See [README](../README.md), [Roadmap](../docs/ROADMAP.md), [Phase 1 Specification](../docs/PHASE_1_SPEC.md), and [Progress Review Prompt](PROGRESS_REVIEW_PROMPT.md).
