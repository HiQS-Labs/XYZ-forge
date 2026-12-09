---
title: Reconcile planner makes one gh call per ledger row (645) on every merge
status: Proposed (1-INBOX — not yet active)
created: 2026-12-08
owner: Noel Saw
gh_issue: 1891
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1891
report_url: https://github.com/HiQS-Labs/XYZ-forge/issues/1891
doc_type: bugfix
effort: 2
complexity: 2
risk: 2
phases: 4
non_goals:
  - Archiving, pruning or splitting Completed rows out of roadmap_items (the table is not the cost)
  - Redesigning the marathon planner's sequencing or wave logic
  - Touching other releases.db tables (doc_lines, legacy_lines, ...) — not measured here
---

# GH-1891 — Reconcile planner makes one gh call per ledger row on every merge

> **1-INBOX capture**, not the active-work doc — no `## Status` table yet. On promotion to
> `PROJECT/2-WORKING/`, add the status table + per-phase QA gates and carry `gh_issue` forward
> (`PROJECT/PDDA.md` → GitHub issue intake).

## Source report
- **Report:** https://github.com/HiQS-Labs/XYZ-forge/issues/1891
- **Tracking issue:** #1891 (origin issue, reused)
- **Reported by / date:** noelsaw1 — 2026-12-09T03:34Z
- **Scale:** one issue body, no comments; triaged with debug-mantra (plan pivots) + ponytail (full)

## Problem summary
Yes, it is real. Every post-merge `wave_reconcile.py` run calls `marathon-plan.sh`, and the planner
calls `gh issue view N` once per ledger row, one at a time (`utils/py/_marathon_plan.py:1192-1193` →
`_gh_state` at `:591-605`). The ledger has 645 rows, so a reconcile costs ~643 sequential GitHub
calls. The per-row call has been there since the initial public release (2026-08-15) and was cheap
at 91 rows. The ledger has grown about 140 rows a month since, so the cost grew with it until
the hourly GraphQL budget ran out on 2026-12-08.

The table is not bloated. 645 rows and 2.2 MB is small for SQLite. What is bloated is the
**work per reconcile**: the planner re-checks all of history on every merge, and the reconciler
then **throws away** every finding that is not about the issues it just merged
(`utils/py/wave_reconcile.py:1944-1983`, `handle_marathon_plan_result`: unrelated findings are only
logged as a WARNING). So ~640 of the ~643 calls feed one warning line.

## Why it wasn't caught sooner
1. **Tests never pay the cost.** `_resolve_gh` switches to `stub` mode whenever `gh_state_file` is
   set (`_marathon_plan.py:570-574`), and the suites drive the planner that way
   (`test/test_python_layer.py`, `test/lib/vendored-fixture.sh`). CI never makes a live call, so
   cost per row is invisible.
2. **Cost grew linearly, with no step change.** Ledger rows by `first_seen` month: Aug 91,
   Sep 205, Oct 153, Nov 137, Dec 59 (so far). Nothing broke on any single day; reconciles just got slower.
3. **Rate-limit failure is silent (adjacent defect, needs Phase 2 proof).** `_gh_state` catches
   `CalledProcessError` and returns `None` (`:603-605`). The `gh-unverified` flag is set only when
   `GH_MODE == "off"` (`:1195`), and live mode stays `"live"`. So when the budget runs out mid-run,
   later rows quietly get `ghState=None`. `already-closed` detection turns off and nothing flags it.
   The #1877 reconcile failure showed up through another `gh` caller, not the planner.
4. **The GH-496 fingerprint skip can't help after a merge**, because the reconcile writes the
   ledger first (`wave_reconcile.py:2419-2420`). The report says the same.

## Validation — first pass (light)

| # | Claim from report | First-pass read | Evidence |
|---|---|---|---|
| 1 | Planner calls `gh issue view` once per row, sequentially | Confirmed | `_marathon_plan.py:591-605`, `:1192-1193` |
| 2 | 645 rows, 643 with an issue; Completed 499 / Queue 85 / In progress 51 / Deferred 10 | Confirmed | `sqlite3 releases.db "select section,count(*),sum(gh_number is not null) from roadmap_items group by section"` → 499/497, 85/85, 51/51, 10/10 |
| 3 | Only `already-closed` consumes `ghState`; Completed lookups are "for nothing" | **Partly wrong** | `:1203-1206` also uses it: a Completed row whose issue is OPEN raises a `drift` warn. Fix option 1 (skip terminal sections) would silently delete that check. Option 2 (bulk read) keeps it. |
| 4 | Fingerprint doesn't help post-merge | Confirmed | Reconcile mutates the ledger before planning (`wave_reconcile.py:2405-2420`) |
| 5 | #1877 reconcile failed with graphql 0/5000 | Not-yet-verified | From the report; no log captured here |
| 6 | Several minutes of wall clock per reconcile | Not-yet-verified | Plausible at ~643 sequential subprocesses; not timed |
| 7 | (new) Rate-limit exhaustion silently disables `already-closed` | Plausible | `:603-605` swallow + `:1195` flags only in `off` mode |
| 8 | (new) Reconcile discards findings for issues it didn't merge | Confirmed | `wave_reconcile.py:1965-1983` |

## Ponytail read on the design
Smallest change that works, in ladder order:
- **Rung 1: does the machinery need to exist?** The full re-plan on every merge exists to catch
  drift on the merged items. Only checking those items needs to happen per merge. A history-wide
  drift audit (Completed but OPEN) is a daily job, not a per-merge one.
- **Rung 4: existing code covers it.** Stub mode already reads a `{number: state}` dict
  (`GH_STATE`). One `gh issue list --state all --limit 5000 --json number,state` call (paginated
  inside `gh` at 100 per page, so roughly 10–20 GraphQL pages instead of 643 calls; measure in Phase 2) fills that same dict. That is about 10 lines in
  `_resolve_gh`, keeps both the `already-closed` and `drift` checks, and needs no new mode.
- **Recommendation:** do the bulk read (report option 2), **not** the section skip (option 1).
  Option 1 is the same size but silently drops the Completed-but-OPEN drift check. If the bulk call
  fails, the run should switch to `GH_MODE="off"` so `gh-unverified` is raised, which also fixes #7.
- **Skip:** archiving Completed rows, a cache file with a TTL, async or parallel `gh` calls. Add those only if
  a single bulk call ever measures too slow.

## Remediation checklist

### Phase 1 — Triage & confirm scope  (this pass)
- [x] Distill report into discrete defects/asks (Problem summary)
- [x] Light validation pass (table above)
- [ ] Confirm severity + triage ratings with operator

### Phase 2 — Deeper exploration / reproduction  (spike)
> Discovery phase: its findings must be written **back into this doc** (fill the Validation table +
> notes below) before this phase's gate can pass (`PROJECT/PDDA.md` → Discovery & spike phases).
- [ ] Time one live `marathon-plan.sh --format json --dry-run` in a disposable clone and record
      wall clock + `gh api rate_limit` before/after (claims 5, 6)
- [ ] Prove or reject claim 7: run with an exhausted or invalid token and see whether
      `already-closed` and `gh-unverified` go quiet
- [ ] Confirm no other planner path calls `gh` per row (grep `subprocess.run(["gh"` in `utils/py/_marathon_plan.py`)
- [ ] Check other `gh` fan-out callers in `wave_reconcile.py` that share the hourly budget

### Phase 3 — Fix
- [ ] Bulk-load issue state once into `GH_STATE` in live mode (defect 1)
- [ ] Bulk-load failure → `GH_MODE="off"` so `gh-unverified` fires (defect 7, if confirmed)

### Phase 4 — Verify
- [ ] Existing marathon-plan suites pass (`already-closed` + Completed-OPEN `drift` unchanged), no new test files (`AGENTS.md`, GH-831)
- [ ] Before/after wall clock + GraphQL points for one reconcile recorded in `TESTS-RESULTS/`
- [ ] Red control: point the bulk call at a bad repo/token and confirm `gh-unverified` is reported
- [ ] `utils/pdda/pdda.sh run` (or the narrower relevant check) is clean
- [ ] Link the fix commit(s) back to #1891
