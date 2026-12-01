# SPARK Roadmap

| Phase | Name | Status | Summary |
|---|---|---|---|
| 1 | Desktop Application Foundation | Complete (verified) | App shell, tray, settings, secure key storage, logging, Gemini connection test, local commands, tests, docs |
| 2 | Gemini Chat | Complete (verified) | Real conversation with Gemini: history, streaming, model setting, error and quota handling |
| 3 | Tool Framework and Safety | Implemented (offline tests verified) | Tool registry, JSON schemas, approval prompts, audit log, risk levels |
| 4 | System Tools and Local Files | Implemented (verification pending) | Start Menu/Desktop app shortcuts, low-prompt launching, bounded user-folder text-file tools, system info, windows and clipboard |
| 5 | Desktop Automation | Implemented (verification pending) | Bounded UIA inspection, approved button actions and safe text entry; refreshed local React interface |
| 6 | Screen Understanding | Implemented (verification pending) | Approval-gated primary-display capture and Gemini visual analysis |
| 7 | Memory and Routines | Implemented (verification pending) | Local user-controlled memories and saved multi-step routines |
| 8 | Web Research and Browser | Implemented (verification pending) | Google Search grounding, bounded accessible browser reading, approved URL opening and link activation |
| 9 | Packaging and Hardening | Implemented; verification pending | PyInstaller one-folder bundle, per-user Inno Setup installer script, local redacted crash diagnostics, security review |
| 10 | Voice (later version) | Implemented; verification pending | User-triggered system speech, capped push-to-talk, approved transcription, editable transcript draft |

> **Phase gate:** Phases 4-10 are implemented; verification is pending where indicated. The Phase 9 one-folder build succeeded; installer compilation requires Inno Setup. Phase 10 includes speech output and approved push-to-talk transcription; desktop and microphone verification remain. Cross-phase local access and the original web-search prototype are documented separately; Phase 8 adds accessible browser research and controls.

## Next 20 Phases (11-30)

These are deliberately scoped as small, reviewable first versions. Each phase should get its own specification and acceptance criteria before implementation. Phases 11-30 are planned, not implemented.

| Phase | Feature from request | First scoped version |
|---|---|---|
| 11 | Robust web and DOM interaction | Add DOM-backed targeting for supported browsers, with bounded page scope, clear target previews, and confirmation before page-changing actions. |
| 12 | Multi-step planning and execution | Turn a high-level request into a visible plan, resolve essential missing details, and run one approved step at a time. |
| 13 | Background operation | Start with user-created schedules and local reminders, visible status, pause, and delete controls; no continuous inbox or message monitoring. |
| 14 | App integrations and plugins | Establish an integration framework and add one official API connector at a time, beginning with limited read-only scopes and OS-protected tokens. |
| 15 | Advanced vision and UI understanding | Support user-requested snapshots of a selected monitor and point out candidate controls; no continuous screen capture. |
| 16 | Clipboard and contextual awareness | Build on the existing opt-in, temporary clipboard history; add context only when the user selects or shares it, with no keystroke monitoring. |
| 17 | Credential and vault management | Connect to a supported vault without exposing or storing passwords in SPARK; begin with user-mediated sign-in and vault handoff. |
| 18 | Terminal and command-line tools | Add a restricted command runner for approved project folders; preview commands and require approval for writes, installs, and network access. |
| 19 | File-system semantic search | Index only folders the user selects, start with a small set of document formats, and provide controls to pause, rebuild, and erase the index. |
| 20 | Real-time audio conversation | Extend push-to-talk to streamed turn-taking with clear mute/stop controls; keep microphone use user-initiated and explain any cloud processing. |
| 21 | Cross-device synchronization | Pair one companion device, begin with status and user-submitted requests, and require local approval before a request changes the PC or contacts another person. |
| 22 | Self-correction and recovery | Add bounded retries for safe, reversible actions; show the failure and proposed retry, and stop before repeating an external or irreversible action. |
| 23 | Sandboxed execution | Evaluate a Windows-compatible isolation layer, then run a narrowly scoped prototype with resource limits and no host access by default. |
| 24 | Calendar and scheduling | Start with read-only calendar lookup and event drafts; require review before creating, moving, or inviting anyone to an event. |
| 25 | Personalization and learning | Let the user save or review preferences explicitly, with edit and forget controls; do not infer habits from passive monitoring. |
| 26 | Document creation and editing | Start with one Office format, preview changes, preserve the original, and add spreadsheet and presentation support in separate increments. |
| 27 | Email and communication | Begin with read-only message summaries and drafts through one official API; the user reviews and sends every message. |
| 28 | Offline model fallback | Add a provider interface for a user-selected local model, measure CPU/RAM use, and keep downloads and model execution opt-in. |
| 29 | Hardware and system control | Add read-only device status first, then one reversible setting at a time with a preview and confirmation. |
| 30 | Delegated authority and trusted scopes | Add expiring, revocable permissions for individual capabilities; keep sending, purchasing, account changes, and destructive actions separately gated. |

### Phase gates for the next roadmap

- Keep background triggers off until the user enables and can pause them.
- Prefer read-only access before adding changes; use short-lived, narrow credentials for integrations.
- Show plans, targets, and command previews before execution; stop and ask when a critical detail is missing.
- Avoid passive monitoring of typing, screens, microphones, messages, and personal habits.
- Require a clear user confirmation before sending messages, uploading personal content, purchasing, changing accounts, or deleting data.
- Give every integration and background feature a visible status, recent activity record, and simple disable/revoke control.

---

See [Architecture](ARCHITECTURE.md), [Phase 1 Specification](PHASE_1_SPEC.md), [Phase 2 Specification](PHASE_2_SPEC.md), [Phase 3 Specification](PHASE_3_SPEC.md), [Phase 4 Specification](PHASE_4_SPEC.md), [Phase 5 Specification](PHASE_5_SPEC.md), [Phase 6 Specification](PHASE_6_SPEC.md), [Phase 7 Specification](PHASE_7_SPEC.md), [Phase 8 Specification](PHASE_8_SPEC.md), [Phase 9 Specification](PHASE_9_SPEC.md), [Phase 10 Specification](PHASE_10_SPEC.md), [Security Review](SECURITY_REVIEW.md), and [cross-phase local access and web search notes](CROSS_PHASE_LOCAL_ACCESS_AND_WEB_SEARCH.md).
