# Phase 10 Specification: Voice

## Goal

Add optional speech input and output through SPARK's existing UI and provider boundaries.

## Current implementation

- Completed assistant replies expose **Read aloud** and **Stop** controls.
- Speech output uses Qt TextToSpeech and the system's configured speech engine. The user starts playback per reply; speech does not start automatically.
- The full reply is capped at 20,000 characters before it is passed to the speech engine.
- The composer has a push-to-talk flow capped at 60 seconds. A stop/cancel dialog keeps raw microphone samples in memory and wraps them as WAV without creating a recording file.
- Before upload, SPARK asks whether to send that clip to Google Gemini and explains that API usage limits or charges may apply. If approved, only that clip is sent for transcription.
- The returned transcript is placed into the composer for review and editing. It is not sent as a chat message automatically.

## Remaining deliverables

1. Add clear recovery for missing microphone devices, unsupported recording formats, and unavailable speech engines.
2. Verify recording, transcription, playback, cancellation, and the packaged runtime on Windows.
3. Document audio retention, external processing, and package dependencies.

## Acceptance criteria

- Voice output is started only by the user and can be stopped immediately.
- Speech input requires an explicit recording action, has a visible recording indicator, and stops within 60 seconds.
- Audio is not written to disk; any external transcription request is clearly described and separately approved.
- Transcribed text is editable before it is submitted as a normal chat message.
- Accessibility controls have labels, and keyboard navigation works.
- Windows package build includes the required Qt multimedia components.
- Ruff and frontend build pass; microphone, speech playback, and packaged behavior are manually verified.

---

See [Roadmap](ROADMAP.md) and [Architecture](ARCHITECTURE.md).
