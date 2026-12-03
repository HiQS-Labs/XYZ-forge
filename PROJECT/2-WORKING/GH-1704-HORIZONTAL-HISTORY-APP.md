---
gh_issue: 1704
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1704
title: Standalone horizontal coding-history app
status: Active (2-WORKING — synthetic mockup)
created: 2026-11-29
updated: 2026-12-02
owner: operator
goal: Validate a glanceable cross-repository prompt history before choosing a native app implementation.
doc_type: feedback
branch: feat/gh1704-liquid-glass-history
effort: 3
complexity: 3
risk: 2
phases: 1
---

## Status

| What was just completed | What's next |
|---|---|
| The mockup now includes spawned sessions, T3/native identity, independent repository scrolling, and a lock toggle that aligns and synchronizes rows. | Run focused interaction checks, independent final QA and the classified publication gate. |

## Scope

Explore a separate app with horizontal left/right historical navigation as an alternative to T3 Code's vertical viewer. T3 Code remains the owner of threads and execution; the app is a read-only consumer.

The bounded mockup is `docs/mockups/flight-dashboard/liquid-glass.html`. It uses synthetic activity and demonstrates:

- one row per repository and one card per prompt, ordered oldest to latest;
- prompt summaries paired with reported outcomes and issue/PR evidence;
- smaller spawned-session cards linked to their initiating prompt through T3 parent lineage;
- distinct T3 and IDE/native title labels plus provider-native references for thread correlation;
- repository multi-select, date/time filters, keyword search and horizontal navigation;
- independent per-repository scrolling when unlocked, synchronized offsets when locked, and active-row alignment on re-lock;
- explicit live, stale, unavailable, pending and in-progress states;
- no assumption that a completed agent run proves completed work.

## Reuse and ownership

Flightdeck already owns source-neutral connector aggregation, repo identity and coverage. Reuse those contracts when live integration is selected rather than adding another store or reader stack. Focus 5 Float is the reuse candidate for the macOS panel lifecycle, Liquid Glass-compatible SwiftUI presentation, cache and polling.

The T3 read boundary is its local projection: thread title, parent/root lineage, provider identity, native thread reference, prompt/run timestamps and linked PR metadata. A native provider title is shown separately only when the provider actually supplies one; a T3-generated title must not be mislabeled as native.

## Acceptance

- A horizontal-history concept and intended user flow are documented.
- Existing Flightdeck capabilities are mapped to reuse/missing requirements.
- T3 read boundaries, identity, pagination and history coverage remain explicit; missing history is not empty history.
- Standalone app ownership and non-invasive integration are explicit.
- Synthetic behavior is visually labeled and no private activity snapshot is published.
- A follow-on recommendation distinguishes verified facts, simulated behavior and unresolved choices.

## Non-goals for this mockup

No T3 database writes, title renames, live agent control, scheduler, new collector, Flightdeck rewrite or Swift implementation. Remote-device pairing is omitted; shared T3 history can be considered only where the existing local projection exposes it.

Prior effort: [Flightdeck #494](https://github.com/HiQS-Labs/XYZ-forge/issues/494), `PROJECT/3-COMPLETED/GH-494-FLIGHT-DASHBOARD.md`, `src/flightdeck/`, `web/flightdeck/`.

Separate native-rename spike: [#1272](https://github.com/HiQS-Labs/XYZ-forge/issues/1272).

## Merge evidence

- PR #1709 merged 2026-11-30 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
