---
gh_issue: 1704
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1704
title: Standalone horizontal coding-history app
status: Proposed (1-INBOX — not yet active)
created: 2026-11-29
doc_type: feedback
effort: 3
complexity: 3
risk: 2
phases: 1
---

Explore a separate app with horizontal left/right historical navigation as an alternative to T3 Code's vertical viewer. Filing only; implementation is not selected.

Assess reuse of Flightdeck's passive reader contracts and UI before adding another host, collector or data store. Clarify what chronological navigation represents, data coverage, identity, pagination and missing-history behavior. Produce a bounded synthetic mockup before planning implementation.

Acceptance: document user flow, Flightdeck fit/gaps, T3 read boundaries, standalone ownership and phased recommendation; distinguish simulated behavior from real integration.

Prior effort: [Flightdeck #494](https://github.com/HiQS-Labs/XYZ-forge/issues/494), PROJECT/3-COMPLETED/GH-494-FLIGHT-DASHBOARD.md, src/flightdeck/, web/flightdeck/.

Separate native-rename spike: [#1272](https://github.com/HiQS-Labs/XYZ-forge/issues/1272).

No direct app DB writes, agent control, new scheduler or Flightdeck rewrite. No PRS row until pickup.

## Merge evidence

- PR #1709 merged 2026-11-30 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
