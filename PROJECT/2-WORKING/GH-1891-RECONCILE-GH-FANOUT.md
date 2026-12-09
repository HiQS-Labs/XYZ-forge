---
title: Reconcile planner makes one gh call per ledger row on every merge
status: In progress — plan written, awaiting Codex plan QA
created: 2026-12-08
updated: 2026-12-08
owner: Noel Saw
gh_issue: 1891
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1891
report_url: https://github.com/HiQS-Labs/XYZ-forge/issues/1891
doc_type: bugfix
branch: fix/XYZ-forge-gh1891-reconcile-gh-fanout-2026-12-08
effort: 2
complexity: 2
risk: 2
phases: 4
goal: >
  The marathon planner's live mode looks up GitHub issue state with one bulk call per run instead of
  one `gh issue view` per ledger row. A failed bulk read is reported as unverified instead of being
  silently treated as "no state". Planner decisions (`already-closed`, Completed-but-OPEN `drift`,
  unregistered discovery) are unchanged.
non_goals:
  - Archiving, pruning or splitting Completed rows out of roadmap_items
  - Any change to roadmap_items schema, writers, wave_reconcile.py, or the ledger rethink (separate /idea issue)
  - The frozen Bash fallback in utils/marathon-plan.sh (it only runs when XYZ_PYTHON=0)
  - Caching GitHub state across runs, parallel gh calls, or a TTL cache
  - New test files or validate.sh entries (AGENTS.md, GH-831)
---

# GH-1891 — Reconcile planner makes one gh call per ledger row on every merge

## Status

| What was just completed | What's next |
|---|---|
| Triaged; first-pass validation; plan written (this doc) | Codex plan QA via relay-xyz; then implement Phase 3 |

## Table of contents

- [Problem summary](#problem-summary)
- [Why it wasn't caught sooner](#why-it-wasnt-caught-sooner)
- [Validation](#validation)
- [Preflight bet check](#preflight-bet-check)
- [Plan](#plan)
- [Phase 1 — Triage & scope](#phase-1--triage--scope)
- [Phase 2 — Recon](#phase-2--recon)
- [Phase 3 — Fix](#phase-3--fix)
- [Phase 4 — Verify](#phase-4--verify)
- [Rating](#rating)

## Problem summary

Every post-merge `wave_reconcile.py` run calls `marathon-plan.sh`, whose Python engine calls
`gh issue view N --json state` once per ledger row, one at a time (`utils/py/_marathon_plan.py:1192-1193`
→ `_gh_state` at `:591-605`). The ledger has 646 rows, 644 with an issue number, so one reconcile costs
about 644 sequential GitHub calls. On 2026-12-08 that drove the GraphQL budget to 0/5000 and failed the
#1877 reconcile. The reconciler then discards every planner finding not about the merged issues
(`utils/py/wave_reconcile.py:1944-1983`), so nearly all of those calls feed one warning line.

## Why it wasn't caught sooner

1. **Tests never pay the cost.** Every suite drives the planner in stub mode
   (`QUEUE_PLAN_GH_STATE_FILE`, `test/marathon-plan.sh:52`) or `QUEUE_PLAN_GH=off`
   (`test/gh418-planner-ledger-source.sh:75`). CI never makes a live call.
2. **Cost grew linearly.** The per-row call shipped in the 2026-08-15 initial release at 91 rows. The
   ledger has added about 140 rows a month since (by `first_seen`).
3. **Failure is silent.** `_gh_state` swallows `CalledProcessError` and returns `None` (`:603-605`).
   `gh-unverified` is flagged only when `GH_MODE == "off"` (`:1195`). So when the budget runs out
   mid-run, later rows quietly lose `already-closed` detection.

## Validation

| # | Claim | Read | Evidence |
|---|---|---|---|
| 1 | Per-row sequential `gh issue view` | Confirmed | `_marathon_plan.py:591-605`, `:1192-1193` |
| 2 | 644 rows with an issue number; Completed 499 | Confirmed | `sqlite3 releases.db "select section,count(*),sum(gh_number is not null) from roadmap_items group by section"` |
| 3 | Completed lookups are "for nothing" | **Wrong** | `:1203-1206` raises `drift` for Completed + OPEN. The report's option 1 (skip terminal sections) would delete that check. |
| 4 | Report option 2: bulk read "into the existing `GH_STATE` dict" | **Unsafe as written** | `_discover_unregistered` (`:1035-1045`) turns every OPEN key in `GH_STATE` that has no ledger row into a discovered record. Live GitHub has 284 open issues absent from the ledger, so filling `GH_STATE` would inject 284 new planner records. The bulk result must use its own map. |
| 5 | Fingerprint skip can't help post-merge | Confirmed | Reconcile writes the ledger before planning (`wave_reconcile.py:2405-2420`) |
| 6 | Silent degradation on rate limit | Plausible; reproduced in Phase 4 | `:603-605` + `:1195` |

## Preflight bet check

- **Outcome sought:** a post-merge reconcile no longer spends ~644 GitHub calls, and a GitHub failure is
  visible instead of silent.
- **Smallest viable bet:** one lazy bulk `gh issue list` per planner run, held in a private map that only
  `_gh_state` reads. **Not built:** a cross-run cache, parallelism, schema or reconcile changes, Bash-twin
  edits.
- **Alternatives rejected:**
  - Skip terminal sections (report option 1). It is the same size, but silently drops the Completed+OPEN `drift` check.
  - Fill `GH_STATE` (report option 2 as written). It injects 284 discovered records (validation row 4).
  - Scope the planner to reconciled issues only. That is a larger change to planner and reconcile contracts, and belongs to the ledger rethink.
- **Rollback / containment:** one function in one file. Reverting the commit restores the per-row path.
  No data or schema changes.

## Plan

Extends the existing live-mode lookup in `utils/py/_marathon_plan.py` (`Engine._resolve_gh` /
`Engine._gh_state`). There is no new module, writer or mode.

1. **Bulk map, private to `_gh_state`.**
   - In `_resolve_gh`, initialise `self._gh_bulk = None`.
   - In `_gh_state`'s live branch, on the first call, run once:
     `gh issue list --state all --limit 10000 --json number,state` with `cwd=self.ROOT`.
   - Store `{number: STATE}` in `self._gh_bulk`.
   - Look up `n` there.
   - `GH_STATE` stays untouched, so `_discover_unregistered` behaves exactly as today.
   - `# ponytail: one bulk read per run; 10000 cap covers ~1.9k issues, revisit near the cap.`
2. **Miss handling.** If the bulk map loaded but `n` is absent (a PR number, or beyond the cap), fall back
   to today's single `gh issue view` for that `n`. The fallback is bounded by the handful of such rows,
   and it preserves today's results exactly.
3. **Bulk failure → visible.** If the bulk call fails (non-zero exit, OSError, or unparseable JSON):
   - set `self.GH_MODE = "off"` and return `None`;
   - the existing `gh-unverified` flag (`:1195`) then fires for every remaining row;
   - `REQUIRE_GH` exit 6 (`:1435`) applies as it already does for `off`.

   No per-row retries against an exhausted budget.

## Phase 1 — Triage & scope
- [x] Distill report; light validation
- [x] Rating recorded via `roadmap pickup` (see [Rating](#rating))
- **QA gate:** Codex plan QA (relay-xyz, gpt-6.2-astra) Approved before Phase 3.

## Phase 2 — Recon
- [x] Trace `_gh_state` callers: only `:1193` (`rg -n "_gh_state\(" utils/py/_marathon_plan.py`)
- [x] Trace `GH_STATE` consumers: `:597` (stub lookup) and `:1036` (discovery). This drives the private-map decision.
- [x] Covering suites: `test/marathon-plan.sh` (stub: `already-closed`, sequencing),
      `test/gh418-planner-ledger-source.sh`, `test/gh698-planner-db-ratings.sh`,
      `test/gh202-wave-reconcile-issue-state.sh`
- [x] Bash twin `utils/marathon-plan.sh` runs only with `XYZ_PYTHON=0` (`:19`), so it is out of scope
- **QA gate:** recon table above cited in plan QA.

## Phase 3 — Fix
- [ ] Plan steps 1–3 in `utils/py/_marathon_plan.py` only
- **QA gate:** focused suites green: `bash test/marathon-plan.sh`, `bash test/gh418-planner-ledger-source.sh`,
  `bash test/gh698-planner-db-ratings.sh`, `bash test/gh202-wave-reconcile-issue-state.sh`

## Phase 4 — Verify

Manual checks go under `TESTS-RESULTS/2026-12-08+GH-1891/` with provenance (no new tests, GH-831).

- [ ] **Call count (main path).** Put a fake `gh` first on `PATH` that logs each invocation and answers
      `issue list` with a JSON fixture for the real ledger's numbers, then run
      `QUEUE_PLAN_GH= python3 utils/py/marathon_plan.py --format json --dry-run` in a disposable clone.
      - Pass: `issue list` is called exactly 1 time, and `issue view` is called ≤ the count of ledger numbers absent from the fixture.
      - Red control: the same run on the base commit `010f39c80` logs ~644 `issue view` calls.
- [ ] **Decisions unchanged.**
      - The same fixture, run through stub mode (`QUEUE_PLAN_GH_STATE_FILE`) on the base and through the fake `gh` on the fix, produces identical `already-closed` and `drift` findings.
      - The number of `unregistered` / discovered records equals the base live-mode count, not +284.
- [ ] **Failure is visible (adjacent path).** The fake `gh` exits 1 on `issue list`.
      - Pass: the JSON output carries `gh-unverified` flags, and the log shows zero `issue view` calls.
      - Red control: base commit, fake `gh` failing every call → no `gh-unverified` flag (claim 6 reproduced).
- [ ] **Live measurement.** In a disposable clone, run `gh api rate_limit` before and after one live
      `marathon_plan.py --dry-run` on base and fix, and record the wall clock and GraphQL points used.
- [ ] Final gate per the changed-path classifier; `utils/pdda/pdda.sh run` clean for the doc
- [ ] Link fix commit(s) to #1891

## Rating

`rated 72/70/50/85` (pri/sev/appeal/effort), 2026-12-08.
- **Severity 70:** it blocks every reconcile once the hourly budget is gone and silently disables `already-closed` detection. It recovers after the hour, and no data is lost.
- **Priority 72:** it recurs on every multi-PR merge batch and shares the budget with other sessions.
- **Appeal 50:** neutral; no operator preference given.
- **Effort 85:** one function, existing suites cover it.
- **Recurrence:** first reported incident 2026-12-08. Trend unknown, because earlier exhaustion would have been silent (claim 6).
