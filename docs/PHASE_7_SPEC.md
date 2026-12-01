 # Phase 7 Specification: Memory and Routines

## Goal

Add a small, local, user-controlled store for facts the user explicitly asks SPARK to remember and for saved multi-step routines. This phase does not monitor writing, speech, searches, or activity outside the conversation and tools the user explicitly invokes in SPARK.

## Deliverables

1. **Local memory store:** persist short user-requested memories in `%LOCALAPPDATA%\SPARK\memories.json`; provide list and forget operations.
2. **Saved routines:** persist named, ordered steps in `%LOCALAPPDATA%\SPARK\routines.json`; provide list, save/update, retrieve to run, and delete operations.
3. **Safe persistence:** bounded records, stable IDs, atomic writes, and clear errors for invalid/corrupt files without silently replacing existing user data.
4. **Approval and audit:** personal-data reads and writes require approval. Memory contents and routine steps are redacted from the tool audit log. Delete approvals show the exact memory text or routine name and verify it still matches the selected record.
5. **Assisted routine runs:** SPARK can retrieve a routine and guide the user through it. Any system action described by a step must still use its existing tool and separate approval.
6. **No implicit recall:** memories are not automatically added to prompts. SPARK reads them only when the user asks.

## Data Limits

- Up to 200 memories, each no longer than 1,000 characters.
- Up to 50 routines, each with 1 to 20 steps.
- Routine names are limited to 80 characters; steps to 500 characters.
- Memory and routine files contain only those records. Chat transcripts and web search results are not persisted by this phase.
- The files are readable UTF-8 JSON under the user's local SPARK data folder; SPARK does not encrypt them. Do not save passwords, API keys, or other secrets as memories.

## Acceptance Criteria

- Explicit user requests can save, list, and forget memories across launches.
- Explicit user requests can save/update, list, retrieve, and delete routines across launches.
- Oversized or malformed data is rejected without losing existing records.
- Writes are atomic and records have stable IDs.
- Memories are never silently added to a Gemini prompt.
- Personal data operations require approval and do not write private text to the audit log.
- Retrieving a routine requires high-risk approval; its actions retain their existing individual approval flow.
- Existing app features continue to work.

---

See [Architecture](ARCHITECTURE.md), [Roadmap](ROADMAP.md), and [Project Status](progress/STATUS.md).
