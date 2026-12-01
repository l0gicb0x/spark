# Cross-Phase Improvements: Local Access and Web Search

This document records work completed in response to usability issues raised during
Phase 6. It describes the original cross-phase Google Search prototype and local
file/app-access improvements that predate their numbered roadmap phases.

## Local files and app discovery

- App discovery includes shortcuts from the current-user and all-users Start Menus
  and Desktops. Launching is limited to indexed shortcuts.
- File tools can list one requested folder and read or edit one requested text file
  (`.txt`, `.text`, `.md`, `.csv`, or `.log`) in the user's profile or Windows known
  folders. Folder listings are shallow and capped; file reads and writes are capped
  at 250 KB.
- Editing an existing file requires its previously read SHA-256 value, creates a
  timestamped backup, and replaces the file atomically. File paths and contents are
  excluded from audit arguments.
- These tools apply to explicit user requests. No recursive disk scan or arbitrary
  executable launch is provided.

## Web search prototype

- Gemini Google Search grounding is enabled only for explicit search or current-
  information requests. Grounding source links are included in the answer and can
  be opened from the UI.
- Web content is treated as untrusted input. SPARK does not control or automate the
  user's browser as part of this work.
- Search may incur Google API usage charges; the UI discloses this.

## Status

The Google Search prototype is part of the foundation for Phase 8; browser page
reading, URL opening, and accessible link activation are defined in
[Phase 8 Specification](PHASE_8_SPEC.md). Automated coverage and live Windows/Gemini
checks for the cross-phase improvements remain pending.
