# SPARK Security Review

This review describes the current local desktop build. It is not a penetration test or a release certification.

## Data and services

- Gemini API keys are stored through Windows Credential Manager. Local settings do not contain the key.
- Settings, memories, routines, logs, and tool-audit records live in `%LOCALAPPDATA%\SPARK`.
- Memories and routines are readable JSON and are not encrypted by SPARK. Users should not save passwords or API keys as memories.
- Chat history is held in memory for the current session. Explicit web searches and approved screen/page reads send their requested content to Gemini; Google Search use may incur API charges.
- Crash messages and Qt diagnostics are written to the redacted rotating log. There is no remote crash upload.
- Read-aloud speech is user-triggered and uses the configured Windows speech plugin. SPARK does not send this text to a speech service. Voice input records up to 60 seconds in memory, then asks before sending the clip to Gemini; SPARK does not save the audio file. The transcript is placed in the composer for review.

## Tool boundaries

- System-changing tool calls use the existing risk and approval flow. Personal-data reads and writes require approval.
- Browser reading is limited to accessible names in one visible, exact-title Chrome, Edge, Firefox, Brave, or Opera window. It does not read form values.
- Browser link activation uses an exact accessible link selector and requires approval. Opening a URL accepts only HTTP or HTTPS and requires approval.
- Text entry rejects password fields and requires approval. Screen capture and upload requires approval for each request.
- Web pages, local files, and screen text are treated as untrusted information by the provider prompt.

## Build and release

- The PyInstaller bundle and installer are unsigned. Distribute only to people who understand this limitation until signing and reputation checks are complete.
- Release bundles should be built from reviewed source on a clean, supported Windows build machine. Keep the build output out of source control unless a release artifact is deliberately prepared.
- Automated tests, live Windows browser/tool checks, install/uninstall checks, malware scanning, dependency auditing, code signing, and a formal security assessment remain release work.
