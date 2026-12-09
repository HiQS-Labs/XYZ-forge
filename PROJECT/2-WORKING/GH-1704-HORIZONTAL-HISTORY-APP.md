---
gh_issue: 1704
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1704
title: Standalone horizontal coding-history app
status: Active (2-WORKING — live Flightdeck timeline)
created: 2026-11-29
updated: 2026-12-06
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
| Live horizontal prompt timeline wired at `web/flightdeck/timeline.html` (`timeline.css` + `timeline.js`) reusing Flightdeck's standalone `tokens.css`, loopback server, unchanged CSP and `/flightdeck.json` snapshot, backed by the read-only `t3_code` SQLite connector (`orchestration_v2_projection_*`, schema v2 guard, exact `subagents`→`runs.userMessageId` lineage). Public synthetic mockup preserved at `docs/mockups/flight-dashboard/liquid-glass.html`. | Independent final QA review, pre-push gate, PR publication to `development`, and operator review of the live timeline before any Swift app decision. |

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

## Live integration spike

The standalone mockup originally depended on preview-only CSS variables and embedded synthetic prompts. The correction reuses Flightdeck's existing loopback server, `tokens.css`, base styles, `/flightdeck.json` snapshot and connector registry. It does not add another server, data store, collector scheduler or source of truth.

The only new production seam is a small read-only T3 connector in Flightdeck. Rebalance's existing T3 collector intentionally retains per-day/provider rollups, while this view needs individual prompt timestamps, run state, assistant-result evidence and parent lineage. The connector reads the existing T3 projection directly and emits Flightdeck's existing lane shape; it does not persist another copy.

Each prompt lane receives the stable ID `t3:<message_id>`, so multiple prompts in one thread survive aggregation as distinct cards. Each carries prompt text/timestamp, thread/native identity, run state, latest assistant-response evidence, issue/PR references and parent lineage. `FlightdeckAggregator` remains the identity/dedup owner. Its existing 30-lane per-repository cap is retained; the timeline reads the snapshot's `truncated`/coverage fields and displays partial-history wording rather than implying complete history.

Implementation order:

1. Move the mockup into Flightdeck's existing web root and consume its standalone tokens/base styles. Extract the inline style/script into same-origin `timeline.css` and `timeline.js` so the existing CSP remains unchanged. -> Safari receives all variables and the page retains Liquid Glass styling without CSP violations.
2. Add a read-only T3 connector using the established schema guard, bounded reads and existing repo identity aggregation. Use `t3:<message_id>` prompt identity and explicit per-prompt lineage fields. -> `/flightdeck.json` exposes distinct prompt lanes and spawned lineage without a new store.
3. Bind the existing timeline UI to the shared snapshot, including its partial/truncated coverage flags. -> Real prompts replace embedded mock rows; unavailable or capped history is visible rather than empty/complete-looking.
4. Re-run interaction checks plus three targeted controls: unresolved token names fail the CSS check; embedded activity fails the live-data check; inline style/script fail the CSP asset check. Smoke the existing server on its main timeline route and the existing overview route. -> The new view works without regressing the current dashboard.

Outcome text remains labeled as latest assistant-reported evidence, not verified completion. Linked issues/PRs and run state stay separate so synthesis cannot upgrade intent into delivery.

### T3 connector contract

The existing Rebalance evidence is `rebalanceOS/src/rebalance/ingest/t3_code.py`: its `_RUNS_SQL`/`_MESSAGES_SQL` aggregate T3 runs/messages by UTC day and provider. This timeline needs the underlying rows, not another aggregation.

- **Configuration:** add optional `ConnectorConfig.t3_db`, default `~/.t3/userdata/statev2.sqlite`, with `FLIGHTDECK_T3_DB` override. Register `read_t3_code` as `t3_code` in the existing `REGISTRY`, **opt-in only** (name it in `FLIGHTDECK_CONNECTORS` or the config `connectors` list): it serves private prompt and reply excerpts from an unauthenticated loopback endpoint (PR #1802 review). Missing/unreadable stores produce an unavailable source, never synthetic lanes.
- **Schema guard:** require `thread-projections` schema version 2 in `orchestration_v2_projection_metadata`; probe the existing `projection_projects`, `orchestration_v2_projection_threads`, `orchestration_v2_projection_provider_threads`, `orchestration_v2_projection_subagents`, `..._runs` and `..._messages` columns used by the query with `SELECT … LIMIT 0`. Unsupported/missing schema fails the source with a named drift error.
- **Read bounds:** reuse Flightdeck's `query_only`, busy-timeout and progress-deadline pattern, but never open a live T3 file directly: `mode=ro` can still create a `-shm` sidecar, so a database with a live WAL, shared-memory or journal file is read from a private temporary copy (re-checked for a concurrent checkpoint), and a sidecar-free database is opened `immutable=1`. Nothing is created in the T3 directory. Read the newest at most 5,000 user/assistant messages ordered by `created_at`, with nonempty payload text. Text, timestamps and result excerpts are bounded; source coverage remains partial.
- **Lane identity:** `id=t3:<message_id>`, `session_id=<thread_id>`, `last_prompt_at=<message.created_at>`, `task=<bounded prompt>`, `agent=<run provider or thread default>`, `source_ref='t3_code'`. Add `t3_thread_id`, `thread_title`, `native_thread_ref`, `run_status`, `run_completed_at`, `outcome`, `outcome_basis`, `parent_thread_id`, `relationship_to_parent` and `parent_prompt_id` as optional evidence fields.
- **Response association:** for each user prompt, select assistant text in the same `run_id` after that prompt and before the next user prompt in that thread/run. If none exists, show run status only. Never borrow a later run's result.
- **Lineage:** use T3's `lineage.parentThreadId`/`relationshipToParent` for thread lineage and derive `parent_prompt_id = t3:<userMessageId>` solely from exact T3 evidence via `orchestration_v2_projection_subagents` (`child_thread_id` → initiating `run_id`) joined to `orchestration_v2_projection_runs` (`json_extract(payload_json, '$.userMessageId')`). Never infer `parent_prompt_id` from temporal proximity or titles; when the exact subagent→run→`userMessageId` link is absent, ambiguous or outside the observed window, retain `parent_thread_id`/`relationship_to_parent`, keep `parent_prompt_id` null, and display the child as an unlinked child lane.
- **Repo identity:** local identity from `repo_key(Path(workspace_root).name)`; a linked PR in thread `payload_json` never relabels the project (a same-name fork could hijack every thread) and instead rides on the lane as `pr_targets` with its own `owner/repo`; the timeline links it to that repository. Original design note, superseded: prefer canonical GitHub identity from a linked PR via `canonical_github_key`, otherwise local identity from `repo_key(Path(workspace_root).name)` (not the full path, whose `/GitHub/<repo>` suffix would falsely match `REPO_RE`) with basename aliases. `FlightdeckAggregator` owns subsequent canonicalization/deduplication.
- **Acceptance:** missing DB → unavailable/zero lanes; unsupported schema → named drift/zero lanes; two prompts in one thread → two stable IDs with their own result windows; older parent prompt A spawns a child (via subagent run A), parent prompt B follows, and the child's first prompt arrives after B → `parent_prompt_id` binds to A (or stays null if subagent/run evidence is absent), never B; child without an evidenced observed initiating prompt → visible unlinked child with null `parent_prompt_id`; capped read → snapshot/UI partial coverage. No case falls back to mock data.

## Non-goals for this mockup

No T3 database writes, title renames, live agent control, scheduler, new persistent collector, Flightdeck rewrite or Swift implementation. Remote-device pairing is omitted; shared T3 history can be considered only where the existing local projection exposes it.

Prior effort: [Flightdeck #494](https://github.com/HiQS-Labs/XYZ-forge/issues/494), `PROJECT/3-COMPLETED/GH-494-FLIGHT-DASHBOARD.md`, `src/flightdeck/`, `web/flightdeck/`.

Separate native-rename spike: [#1272](https://github.com/HiQS-Labs/XYZ-forge/issues/1272).

## Merge evidence

- PR #1709 merged 2026-11-30 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
