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

---

See [Architecture](ARCHITECTURE.md), [Phase 1 Specification](PHASE_1_SPEC.md), [Phase 2 Specification](PHASE_2_SPEC.md), [Phase 3 Specification](PHASE_3_SPEC.md), [Phase 4 Specification](PHASE_4_SPEC.md), [Phase 5 Specification](PHASE_5_SPEC.md), [Phase 6 Specification](PHASE_6_SPEC.md), [Phase 7 Specification](PHASE_7_SPEC.md), [Phase 8 Specification](PHASE_8_SPEC.md), [Phase 9 Specification](PHASE_9_SPEC.md), [Phase 10 Specification](PHASE_10_SPEC.md), [Security Review](SECURITY_REVIEW.md), and [cross-phase local access and web search notes](CROSS_PHASE_LOCAL_ACCESS_AND_WEB_SEARCH.md).
