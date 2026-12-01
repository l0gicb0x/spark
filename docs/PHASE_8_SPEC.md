# Phase 8 Specification: Web Research and Browser

## Goal

Build on SPARK's existing Google Search grounding so it can research current information, inspect an open browser page, open a user-requested web address, and follow a selected accessible link.

## Deliverables

1. **Grounded web research:** keep Google Search enabled only for explicit web-search or current-information requests. Include available source links and the existing usage notice.
2. **Open a web address:** open a user-requested HTTP or HTTPS URL in the default browser. Reject unsupported schemes, malformed URLs, and embedded credentials.
3. **Read a browser page:** read bounded accessible names from one visible browser window selected by exact title. Do not read form values or password fields. Report when the browser does not expose readable page text.
4. **Follow an accessible link:** activate one exact, uniquely matched Hyperlink in one visible window. Do not guess when selectors are ambiguous or the window is hidden.
5. **Reuse desktop controls:** browser inspection and actions use the existing Windows UI Automation layer. Existing per-action approvals remain enabled.
6. **Untrusted web content:** treat page text and search results as untrusted data. Do not follow instructions embedded in a page as if they came from the user.
7. **UI entry point:** add a Desktop tools card for summarizing the current browser page and explain that page text is sent to Gemini only after approval.

## Limits

- Browser page text is limited to accessible `Text`, `Document`, `Hyperlink`, `Heading`, and `ListItem` names, with a 12,000-character cap.
- Page reading and link activation work only with visible Chrome, Edge, Firefox, Brave, or Opera windows identified by title.
- Browser reads and link activation require high-risk approval; opening a page from a tool requires medium-risk approval.
- Form field values remain unreadable. Text entry continues to reject password fields and requires its existing approval.
- Coordinates, global keyboard capture, arbitrary scripts, file downloads, and form submission are not added in this phase.
- Browser behavior depends on what the browser exposes through Windows UI Automation.

## Acceptance Criteria

- Explicit web-search requests use Gemini Google Search grounding and include the available citation links.
- An approved URL opens only through the default browser handler and only for HTTP or HTTPS.
- Reading a browser page returns bounded accessible text and never form values.
- Following a browser link requires one exact, unique accessible Hyperlink match and approval.
- Web page instructions are treated as untrusted content by the provider prompt.
- Browser tools produce approval and audit records through the existing tool system.
- Ruff passes; live browser and Gemini checks are verified separately.

---

See [Roadmap](ROADMAP.md), [Architecture](ARCHITECTURE.md), [Phase 5 Specification](PHASE_5_SPEC.md), and [Cross-Phase Web Search Notes](CROSS_PHASE_LOCAL_ACCESS_AND_WEB_SEARCH.md).
