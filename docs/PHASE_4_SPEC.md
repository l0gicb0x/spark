# Phase 4 Specification: System Tools

## Deliverables

1. Basic OS, computer, memory, and available home-drive information through a read-only low-risk tool.
2. An app catalog from current-user and all-users Start Menu shortcuts plus user and public Desktop shortcuts. Exact-name launches from this index are low-risk and do not prompt on each launch.
3. Visible-window listing and exact-title foreground switching. Bringing a visible window forward is low-risk and does not prompt each time.
4. Optional, in-memory clipboard text history. Capture stays off until enabled in the window; disabling it clears captured text. Reading it through Gemini requires high-risk approval. History is capped at 20 items and 10,000 characters per item.
5. A visible Start Menu app list and clipboard-history toggle in the main window.
6. Offline tests for catalog indexing, system tool results, approval levels, clipboard opt-in and bounds, and UI behavior.
7. Bounded user file tools for listing one named folder, reading one text file, and creating or editing a text file in the user's profile or known folders. Edits create a timestamped backup and use a content hash to avoid replacing a file that changed after it was read.

## Safety and Limits

- Apps are launched only from indexed `.lnk` entries in the user's or machine's Start Menu and user or public Desktop. SPARK does not accept executable paths or command-line arguments from Gemini.
- File tools work only in the user's profile and Windows known folders, list one directory level at a time, and handle only `.txt`, `.text`, `.md`, `.csv`, and `.log` files up to 250 KB. They do not delete files or crawl recursively. Reads and edits run only for an explicit user request; edits create a backup before replacing an existing file.
- Window matching uses an exact, case-insensitive title and only visible top-level windows.
- Clipboard history stays in memory, is not written to disk, and clears when disabled or SPARK exits. Only text is captured.
- Apps may be absent from the Start Menu; protected windows and Windows foreground-focus rules can prevent switching.

## Acceptance Criteria

- Read-only system information and app listing are available as low-risk tools.
- Indexed app launch and exact-title window switching are low-risk and auto-allowed; failures are reported honestly.
- Explicitly requested, bounded user text-file listing, reading, and editing work without a per-call popup; edits are recoverable from the timestamped backup.
- Clipboard capture requires an explicit user toggle, retains no more than the documented bounds, and clipboard reads require approval.
- The project suite and Ruff pass without regressions.

---

See [Architecture](ARCHITECTURE.md), [Roadmap](ROADMAP.md), and [Phase 3 Specification](PHASE_3_SPEC.md).
