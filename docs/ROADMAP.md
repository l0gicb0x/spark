# SPARK Roadmap

| Phase | Name | Status | Summary |
|---|---|---|---|
| 1 | Desktop Application Foundation | Complete (verified) | App shell, tray, settings, secure key storage, logging, Gemini connection test, local commands, tests, docs |
| 2 | Gemini Chat | Complete (verified) | Real conversation with Gemini: history, streaming, model setting, error and quota handling |
| 3 | Tool Framework and Safety | Implemented (offline tests verified) | Tool registry, JSON schemas, approval prompts, audit log, risk levels |
| 4 | System Tools | Planned (awaiting approval) | Open/switch apps, system info, app launcher, clipboard history |
| 5 | Desktop Automation | Planned | Windows UI Automation navigation and control |
| 6 | Screen Understanding | Planned | Screenshot and UI-tree reading, vision with Gemini |
| 7 | Memory and Routines | Planned | Local user-controllable memory, saved multi-step routines |
| 8 | Web Research and Browser | Planned | Search with cited sources, browser control via accessibility |
| 9 | Packaging and Hardening | Planned | `.exe` build, installer, crash reporting, security review |
| 10 | Voice (later version) | Planned | Speech-to-text and text-to-speech through the existing channel interfaces |

> **Phase gate:** Phases 4–10 have not started and require explicit written approval.

---

See [Architecture](ARCHITECTURE.md), [Phase 1 Specification](PHASE_1_SPEC.md), [Phase 2 Specification](PHASE_2_SPEC.md), and [Phase 3 Specification](PHASE_3_SPEC.md).
