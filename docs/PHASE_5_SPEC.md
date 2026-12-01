# Phase 5 Specification: Desktop Automation

## Proposed Implementation

Use the Windows UI Automation (`uia`) backend from `pywinauto` to inspect accessible controls and perform a small set of targeted actions. Phase 4's window list remains the entry point for selecting a target window.

The desktop presentation layer uses a local React bundle inside the existing PySide6 window via Qt WebEngine and Qt WebChannel. Python remains responsible for provider calls, app state, settings, tool execution, and approval dialogs. The Dither component is a low-contrast, non-animated accent on the welcome screen.

## Deliverables

1. Inspect an exact-title visible window and return a bounded tree of accessible control metadata: control type, name, automation ID, enabled state, and depth. Do not return control values or text contents.
2. Click a uniquely selected button by exact name or automation ID within the exact-title window.
3. Set text in a uniquely selected, enabled, non-password Edit control within the exact-title window.
4. Register all automation tools with high risk so every read or action requires user approval. Record decisions and results through the existing audit logger.
5. Bound UI-tree traversal to 6 levels and 200 controls per inspection; cap selector lengths and reject ambiguous matches.
6. Offline tests using a fake UIA adapter, plus manual Windows checks using a harmless test window.
7. A redesigned desktop shell with clear conversation/tools navigation, compact desktop controls, accessible keyboard behavior, reduced-motion support, and a bundled local UI that works without network access.

## Safety and Limits

- No coordinate-based input, arbitrary keyboard shortcuts, keylogging, password-field access, or background input.
- No control values or user-entered text are read back from the target window.
- Every tool call acts on one exact-title, visible window and one exact matched control. Each action needs separate approval.
- The tool reports when an app does not expose usable accessibility controls. It cannot control UAC prompts, the lock screen, or protected apps.

## Acceptance Criteria

- Accessible control metadata can be inspected within the documented bounds.
- Exact button selection and safe Edit control text entry work only after approval; ambiguous, disabled, password, or unsupported controls fail without acting.
- Audit records capture approvals, denials, and failures without recording field values.
- Offline tests and Ruff pass; harmless Windows UI Automation behavior is manually verified.

## Approved Dependencies

Approved: `pywinauto==0.6.9` for Windows UI Automation and ReactBits for the interface. Runtime pins also include `PySide6-WebEngine==6.12.0.140`, `comtypes==1.5.0`, `pywin32==312`, and `six==1.17.0`. The frontend pins React, ReactDOM, Vite, and the React plugin in `package.json` and `package-lock.json`.

ReactBits' Dither component is included under its MIT + Commons Clause terms; see [Third-party notices](../THIRD_PARTY_NOTICES.md). The Commons Clause does not allow redistributing the component itself, including in a bundle.

## Interface Update (2026-11-28)

A refinement pass on the delivered React shell added readability and control improvements without changing Phase 5 scope or the approval model:

- Assistant replies render as formatted markdown, with fenced code blocks that carry a language label and a copy button.
- A **Stop** control (button or `Esc`) cancels the active reply, keeps the partial text, and stores that partial turn in conversation history.
- Autoscroll follows only while the reader is at the bottom; otherwise a **Jump to latest** control appears. Streaming text scrolls instantly rather than restarting a smooth-scroll animation per chunk.
- Per-reply copy actions run through `SparkWebBridge.copyText` and the Qt clipboard, so copying works from the local `file://` page.
- Provider failures render as a distinct error block instead of inline `[Error]` text, and the composer shows a connecting placeholder until the WebChannel bridge attaches.
- Shortcuts: `Ctrl+K` new conversation, `Ctrl+,` settings, `Ctrl+L` focus composer, `Esc` stop reply.

A second pass reworked the visual system and added interaction without changing scope:

- Colours come from a token layer, giving a deeper dark theme and a warm paper light theme; the top-bar sun/moon control or `Ctrl+Shift+L` switches between them.
- The sidebar collapses to a 66 px icon rail from the brand-row toggle or `Ctrl+B`; both theme and rail state persist in `localStorage` (dark and expanded when storage is unavailable).
- Distinct `toolStatus` values are collected while a reply streams and attach to the finished reply as a collapsed **N steps completed** summary, so the transcript shows what ran without adding noise.
- Clipboard and stop actions report through a toast; the finished turn's tool line is cleared from the composer.
- Hover, focus, and pressed states were added across prompt cards, tool cards, buttons, and rail items; failing to render still degrades to the plain transcript because no new runtime dependency was introduced.

Phase 5 verification status is unchanged: automated coverage for the UI automation tools and a manual Windows UI Automation pass remain pending.

---

See [Roadmap](ROADMAP.md), [Phase 4 Specification](PHASE_4_SPEC.md), and [Phase 3 Specification](PHASE_3_SPEC.md).
