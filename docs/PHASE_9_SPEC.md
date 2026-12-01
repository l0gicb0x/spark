# Phase 9 Specification: Packaging and Hardening

## Goal

Package SPARK for Windows as a self-contained application, provide a per-user installer, and keep crash diagnostics local and redacted.

## Deliverables

1. **Windows application bundle:** a PyInstaller one-folder build containing the Python runtime, Qt dependencies, and bundled React interface.
2. **Per-user installer:** an Inno Setup installer that installs without administrator privileges and preserves user data when the app is updated or removed.
3. **Build instructions:** pinned packaging dependency and a repeatable PowerShell build command.
4. **Crash diagnostics:** uncaught main-thread and background-thread exceptions and Qt messages are recorded in the existing rotating, secret-redacted local log. No crash data is sent to a remote service.
5. **Security review:** document data handling, tool approvals, browser behavior, local storage, build limitations, and known release gaps.

## Acceptance Criteria

- The bundle starts SPARK without requiring a separate Python install.
- The local React interface and Qt WebEngine resources are present in the bundle.
- The installer is per-user and does not request administrator rights.
- Existing settings, memories, routines, and logs remain in `%LOCALAPPDATA%\SPARK` and are not removed by uninstall.
- Crash logging uses the configured redaction filter and stays local.
- Build and installer instructions work on 64-bit Windows with Python 3.12.
- Ruff passes; packaged app launch and install/uninstall behavior are manually verified.

## Release Limitations

- Builds are unsigned; Windows SmartScreen may show an unknown-publisher warning.
- Automatic updates and remote crash reporting are not included.
- A signed release and Windows Defender/SmartScreen review remain separate release tasks.

---

See [Roadmap](ROADMAP.md), [Architecture](ARCHITECTURE.md), and [Security Review](SECURITY_REVIEW.md).
