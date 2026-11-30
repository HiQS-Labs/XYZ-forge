---
gh_issue: 1727
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1727
title: "Jog: treat GitHub rate-limit and transient lookup failures as defer, not park; read issue state over REST first"
status: Proposed (1-INBOX — not yet active)
created: 2026-11-30
updated: 2026-11-30
owner: noelsaw
doc_type: bugfix
goal: A GitHub quota or transient lookup failure delays a Jog task (no ledger change, named stop) instead of parking its row as a hold.
effort: 2
complexity: 2
risk: 2
phases: 1
rating: "pri/sev/appeal/effort 65/40/50/55 · calc 210"
non_goals: "removing the hold check; caching holds; changing caps or gates; moving PR create/merge off GitHub; adding tokens; identifying the burst client (noels-cross-project-tasks#113); the optional stale-snapshot fallback (issue step 7)"
---

# GH-1727 — Jog: defer, do not park, on GitHub quota / transient failures

Base: `origin/development@ed2faea19`. Seams re-verified on that base; line numbers below are `utils/py/jog_run.py`.

## Quad Concepts

- A GraphQL quota error parks a healthy row as a hold and a human must `jog retry` → classify the failure and defer (no ledger write, named exit-2 stop).
- Hold checks burn the scarce GraphQL quota while REST has headroom → read issue state over REST first, GraphQL as fallback.

## Observed problem and recon

- `_gh_issue_json` (1838) runs `gh issue view --json` (GraphQL) and folds every failure into `None`; its only two callers are in `hold_refusal`.
- `hold_refusal` (1866): `None` → `"hold-check-unavailable: live issue lookup failed"` (1886). The dependency lookup (1904) is `_gh_issue_json(...) or {}`, so a failed `after #N` lookup counts as an open reference and parks the row as a real hold.
- Callers chain `hold_refusal(...) or stale_evidence_refusal(...)` and expect a string: `retry-build` (1156, parks, returns 0), `jog run` (3370, parks; checkpoint mode also `tasks_processed += 1; break`, then `checkpoint.finish()` at 3528), dry-run (3248, prints and sets `failed`).
- Non-checkpoint `jog run` after a park does `continue`; a deferral that leaves the row `pending` would be re-picked at once (loop at 3332), so a deferral must stop the wake in every mode.
- `checkpoint.begin()` (2609) opens the journal; `finish()` (2643) closes it and publishes only the wake's own ledger delta. A deferral writes no ledger delta, so `finish()` is the existing journal close-out.
- Existing helpers to reuse: `github_slug_from_origin` (used at 1180), `subprocess`/`json` already imported. Kickstart's `issue_hold_reason` is unchanged.
- Stop list: `skills/2-daily/jog/SKILL.md` "At publication" list (closed list; the operator approved adding one entry on 2026-11-30). Kickstart `SKILL.md` Step 8 item 4 documents `retry-build`.

## Smallest bet (and what is not built)

Extend `jog_run.py` only: one failure classifier, REST-first read with a normalisation step, one deferral outcome threaded through the three existing call sites. Not built: backoff or sleep loops, a snapshot cache (issue step 7), a new module, a new queue status, new ledger columns, a pre-wake probe, new tests.

Alternatives rejected: go fully local (hold freshness and PR ops need GitHub); second token (new credential surface); retry-only (hides real failures); a new `deferred` queue status (a second writer for state the row already has — the row simply stays `pending`).

Rollback: revert the commit; the behavior change is confined to `hold_refusal`, `_gh_issue_json`, three callers and two doc paragraphs.

## Design

1. **Classify.** `_gh_issue_json(target, n, fields)` returns `(value, reason)`; `reason` is `None` on success, else one of `rate_limited | timeout | network | auth | other`, from the exception type (`TimeoutExpired` → `timeout`) and `gh`'s stderr/stdout text (`rate limit`, `RATE_LIMIT`, `HTTP 403` with `x-ratelimit-remaining: 0` → `rate_limited`; `HTTP 401` / `gh auth login` → `auth`; `dial tcp`, `no such host`, `i/o timeout`, `tls:`, `connection` → `network`). Nothing matches → `other`. `other`, `auth` and unparseable output stay fail-closed (`hold-check-unavailable`, parks as today).
2. **REST first.** With a slug from `github_slug_from_origin`, call `gh api repos/{slug}/issues/N` and normalise to the GraphQL-shaped dict the caller already reads: `state` upper-cased, with `MERGED` when `pull_request.merged_at` is set; `labels` as `[{name}]`; `body` `null` → `""`; `url` ← `html_url` (so a closed-unmerged PR keeps `/pull/` and stays open at 1905). If REST fails for any reason, fall back to the existing GraphQL command; the reason reported is the fallback's. No slug → GraphQL only.
3. **Defer, never park.** `hold_refusal` returns a `str` subclass `HoldDeferred` for a deferrable reason (`rate_limited`, `timeout`, `network`) from either the issue lookup or any dependency lookup (1904 returns immediately; it can no longer fabricate an open reference from a failed lookup). Real holds and non-deferrable failures stay plain strings, so `or stale_evidence_refusal(...)` chaining is unchanged. Message: `hold-check-deferred: <reason>; GH-N not started; no row changed` plus `; resets <UTC time>` when `gh api rate_limit` (free, REST) answers.
4. **Call sites.** All check `isinstance(held, HoldDeferred)` first:
   - `retry-build`: print `jog: retry-build GH-N deferred — <msg>` to stderr, `sys.exit(2)` before any ledger write or lease. This is also its bound: one attempt, no wait; the operator or supervisor re-invokes. Documented as the named code.
   - `jog run`: no `jog_set_status`, no lease, no `tasks_processed` change; record the message and `break` in every mode. After the loop and after `checkpoint.finish()` (which closes the journal and publishes only earlier tasks' own delta), print the stop to stderr and `sys.exit(2)`: checkpoint mode `jog: checkpoint held: hold check deferred: <msg>`, otherwise `jog: held: hold check deferred: <msg>`. A `finish()` stop still wins.
   - dry-run (3248): unchanged; it prints the string and already sets `failed`.
5. **Docs.** Add `hold check deferred:` to the "At publication" stop list in `skills/2-daily/jog/SKILL.md` with its meaning (nothing written; re-run the same wake after the reset) and one line for `retry-build` exit 2; add a sentence to Kickstart Step 8 item 3/4 that a deferred wake or `retry-build` is re-invoked unchanged after the reset and is not a parked row.

## Acceptance and checks (no new tests — AGENTS.md GH-831; `/ponytail` decision)

Verification is the existing jog suites plus one retained manual run of the real `jog_run.py` against a stub `gh` on `PATH`, receipts in `TESTS-RESULTS/2026-11-30+GH-1727/` with `provenance.jsonl`. The stub and driver live in that receipt directory as evidence, not under `test/`, and are not registered in `validate.sh`.

| Acceptance (issue §4) | Observation | Red control |
|---|---|---|
| Rate-limited lookup leaves row status, `attempt_count`, lease unchanged (`retry-build` and `jog run`) | `jog_queue` row dump before/after + exit 2 | run the same case on `origin/development`: row becomes `parked` |
| Rate-limited `after #N` lookup does not park | fixture issue body with `after #N`, stub rate-limits only the `#N` call | base: parks as a hold |
| Distinct message, reset time when known | stderr text contains `hold-check-deferred` and a UTC reset | base prints `live issue lookup failed` |
| Real holds park; incomplete/unparseable refuse | `status:held` label, `HELD:` line, `Blocked by #N` fixtures park with `hold: issue ...`; `body` missing → `response incomplete`; garbage stdout → `hold-check-unavailable` | n/a (unchanged strings) |
| REST default, GraphQL fallback, one check per REST difference | merged PR → done; closed-unmerged PR → open; `body: null` accepted; REST fails → GraphQL answers; stub log shows REST call first | stub with REST returning `state` only for a PR: missing `html_url` mapping would fail-open |
| Checkpoint deferred wake publishes nothing, closes journal, exits named code | journal file absent afterwards, `git status` of primary clean, exit 2 and `checkpoint held: hold check deferred:` | base: exit 0 with parked row |
| Non-checkpoint `jog run` stops, no spin | single stub call count, exit 2 | base: parks and continues |
| `retry-build` bound and return code | one stub call, exit 2 | base: returns 0 after parking |
| Classifier fixtures | one `python3 -c` over the fixture strings → reason table | unknown text → `other` (fail closed) |
| Docs | `jog/SKILL.md` list entry and Kickstart Step 8 text present | — |

Regression: `test/gh280-jog-marathon-adapter.sh` and every existing suite that drives `jog run` / `retry-build` (found by `git grep -l jog_run test/`) run unchanged; edit a suite only if it pins `live issue lookup failed` for a case that is now deferred. Final gate by changed-path classification; `./validate.sh` once from the push clone.

## Ordered implementation

1. Classifier + `_gh_issue_json` tuple return + REST-first normalisation (check: classifier table and normalisation cases in the manual run).
2. `HoldDeferred` in `hold_refusal`, including the dependency lookup (check: `after #N` case).
3. Three call sites and the post-loop stop (check: retry-build, checkpoint, non-checkpoint cases).
4. Docs: `jog/SKILL.md` stop entry, Kickstart Step 8 (check: `pdda.sh run`).
5. Existing suites, then manual receipt run with red controls on the base commit, then smoke (main path: checkpoint wake deferred; adjacent: re-run after quota returns, same wake proceeds and parks nothing).

## Rating (2026-11-30)

`rated 65/40/50/55`. Severity 40: no data loss, but a wasted ~30-minute flywheel stall and a ledger write a human must undo. Priority 65: blocks the active flywheel run family (`jog run` wakes end on a park). Appeal 50 (neutral, no operator value). Effort 55: one file plus two doc paragraphs, several call-site contracts. Recurrence: one incident (Run D Attempt 2, #1719) hit twice in one session (`retry-build` parked twice); prior 14-day history not searched, trend unknown.

## Decisions recorded

- 2026-11-30 operator: new exit-2 stop entry approved (not exit 0).
- 2026-11-30 operator: tests decided by `/ponytail`; result is no new test file, existing suites plus a retained manual run.
- Issue step 7 (stale snapshot) deferred by the issue's own recommendation.
