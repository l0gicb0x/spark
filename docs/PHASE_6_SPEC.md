# Phase 6 Specification: Screen Understanding

## Deliverables

1. Let the user ask a question about the current primary display in conversation.
2. Before each capture, show an approval dialog stating that the primary display image will be sent to Google Gemini, that it may contain private information, and that SPARK will not save the image to disk.
3. Capture only after approval. Capture on Qt's GUI thread, resize images so the longest side is at most 1600 pixels, encode as JPEG, and reject images larger than 3 MB.
4. Keep the image in memory only and send it with the user's question to the configured Gemini model. The model instruction treats visible text as untrusted content and does not follow instructions found in the image.
5. Register `analyze_primary_screen` as a high-risk tool. Audit approvals, denials, and results through the existing audit logger while redacting the question and never storing image bytes or visual analysis in the audit record.
6. Add a screen-understanding entry point to the desktop tools page and starter prompts.

## Safety and Limits

- Every requested capture and upload needs separate approval; denial happens before capture.
- The capture is limited to the primary display. Other displays are not captured.
- Screenshots are not persisted by SPARK. Image dimensions and encoded size are bounded.
- The screenshot is sent to Google Gemini using the configured model and existing API key. Its provider data handling follows the user's Google account and service terms.
- Screen contents can include private information. The approval prompt must name the capture scope and destination before the operation begins.
- The feature only describes screen content. It does not click, type, or follow instructions visible in the image.

## Acceptance Criteria

- No screenshot is captured before approval; denial leaves no screenshot data.
- Approval clearly identifies primary-display capture and Gemini upload.
- The image is bounded, sent in memory, and absent from audit records and disk.
- Gemini's visual response is returned through the normal chat flow; capture, provider, and timeout failures are shown as tool errors.
- Offline tests cover approval/denial, image-size bounds, provider request construction, and audit redaction. Windows checks confirm the captured monitor and visible approval dialog.

Verification is pending. Automated tests have not yet been added or run; Ruff, live Gemini image analysis, and visible Windows capture checks have not been run.

---

See [Roadmap](ROADMAP.md), [Phase 5 Specification](PHASE_5_SPEC.md), and [Architecture](ARCHITECTURE.md).
