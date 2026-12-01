# Project SPARK Documentation

This folder contains the project plan, technical references, phase specifications, current verification record, and reusable project prompts.

## Start here

- [Project README](../README.md) — install, run, configure, and understand current capabilities.
- [Project status and verification](progress/STATUS.md) — what is implemented and what still needs verification.
- [Roadmap](ROADMAP.md) — phase order and planned work.
- The roadmap covers the first 10 existing phases and 20 scoped future phases (11-30). The future phases are planning entries; their specifications will be written before implementation.
- [Architecture](ARCHITECTURE.md) — application structure and data flow.

## Phase specifications

- [Phase 1: Desktop foundation](PHASE_1_SPEC.md)
- [Phase 2: Gemini chat](PHASE_2_SPEC.md)
- [Phase 3: Tool framework and safety](PHASE_3_SPEC.md)
- [Phase 4: System tools](PHASE_4_SPEC.md)
- [Phase 5: UI automation](PHASE_5_SPEC.md)
- [Phase 6: Screen understanding](PHASE_6_SPEC.md)
- [Phase 7: Memory and routines](PHASE_7_SPEC.md)
- [Phase 8: Web research and browser](PHASE_8_SPEC.md)
- [Phase 9: Packaging and hardening](PHASE_9_SPEC.md)
- [Phase 10: Voice](PHASE_10_SPEC.md)
- [Security review](SECURITY_REVIEW.md)
- [Cross-phase local access and web search](CROSS_PHASE_LOCAL_ACCESS_AND_WEB_SEARCH.md)

## Reference material

- [Progress review prompt](prompts/PROGRESS_REVIEW_PROMPT.md)
- [Phase 1 source prompt](prompts/PROJECT_SPARK_PHASE_1_PROMPT.md)
- [Changelog](../CHANGELOG.md)
- [Third-party notices](../THIRD_PARTY_NOTICES.md)

## Repository layout

```text
.
├── docs/                 Project documentation and prompts
│   ├── progress/         Verification records
│   └── prompts/          Reusable and historical prompts
├── src/spark/            Python application source
│   ├── core/             Settings, tools, providers, and system integrations
│   └── ui/               PySide6 desktop UI and bundled React client
├── tests/                Automated tests
├── README.md             Setup and user guide
├── CHANGELOG.md          Change history
├── pyproject.toml        Python package and tooling configuration
└── THIRD_PARTY_NOTICES.md Third-party license notices
```
