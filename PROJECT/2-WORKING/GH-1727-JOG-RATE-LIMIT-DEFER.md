---
gh_issue: 1727
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1727
title: "Jog: treat GitHub rate-limit and transient lookup failures as defer, not park; read issue state over REST first"
status: In progress (plan QA approved 2026-11-30; implementation)
created: 2026-11-30
updated: 2026-11-30
branch: feat/XYZ-forge-gh1727-jog-rate-limit-defer-2026-11-30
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

## Status

| What was just completed | What's next |
|---|---|
| Implemented (`utils/py/jog_run.py`, Jog + Kickstart SKILL.md). Existing `gh280` suite 270/0; manual overlay 36/36 on candidate, 7 pass / 28 fail on base (the 7 are unchanged-behaviour controls) (`TESTS-RESULTS/2026-11-30+GH-1727/SUMMARY.md`). | Final Codex QA ended Escalated at the cap (4 rounds, all Blocker findings on REST `merged_at` validation; the last revision `e0a4bbb79` is un-reviewed). Operator decides how to ship. |

## Quad Concepts

- A GraphQL quota error parks a healthy row as a hold and a human must `jog retry` → classify the failure and defer (no ledger write, named exit-2 stop).
- Hold checks burn the scarce GraphQL quota while REST has headroom → read issue state over REST first, GraphQL as fallback.

## Observed problem and recon

- `_gh_issue_json` (1838) runs `gh issue view --json` (GraphQL) and folds every failure into `None`; its only two callers are in `hold_refusal`.
- `hold_refusal` (1866): `None` → `"hold-check-unavailable: live issue lookup failed"` (1886). The dependency lookup (1904) is `_gh_issue_json(...) or {}`, so a failed `after #N` lookup counts as an open reference and parks the row as a real hold.
- Callers chain `hold_refusal(...) or stale_evidence_refusal(...)` and expect a string: `retry-build` (1156, parks, returns 0), `jog run` (3370, parks; checkpoint mode also `tasks_processed += 1; break`, then `checkpoint.finish()` at 3528), dry-run (3248, prints and sets `failed`).
- Non-checkpoint `jog run` after a park does `continue`; a deferral that leaves the row `pending` would be re-picked at once (loop at 3332), so a deferral must stop the wake in every mode.
- `checkpoint.begin()` (2609) opens the journal. `finish()` (2643) is the existing close-out, but it is not a no-op without a delta: it saves phase `committed`, fetches `origin`, fetches again, then saves phase `published` (2665-2703). So a deferred checkpoint wake leaves the journal in phase `published` (not deleted), pushes nothing of its own, and a fetch failure raises `ContractError` (1195-1200), which surfaces as the publication stop and keeps the recovery journal (plan QA r1 B1, confirmed by source).
- Startup recovery runs before row selection (3307-3316), so "writes nothing" is promised for the deferred task only, not for recovery of an earlier interrupted wake.
- Existing helpers to reuse: `github_slug_from_origin` (used at 1180), `subprocess`/`json` already imported. Kickstart's `issue_hold_reason` is unchanged.
- Stop list: `skills/2-daily/jog/SKILL.md` "At publication" list (closed list; the operator approved adding one entry on 2026-11-30). Kickstart `SKILL.md` Step 8 item 4 documents `retry-build`.

## Smallest bet (and what is not built)

Extend `jog_run.py` only: one failure classifier, REST-first read with a normalisation step, one deferral outcome threaded through the three existing call sites. Not built: backoff or sleep loops, a snapshot cache (issue step 7), a new module, a new queue status, new ledger columns, a pre-wake probe, new tests.

Alternatives rejected: go fully local (hold freshness and PR ops need GitHub); second token (new credential surface); retry-only (hides real failures); a new `deferred` queue status (a second writer for state the row already has — the row simply stays `pending`).

Rollback: revert the commit; the behavior change is confined to `hold_refusal`, `_gh_issue_json`, three callers and two doc paragraphs.

## Design

1. **Classify.** `_gh_issue_json(target, n, fields)` returns `(value, reason)`; `reason` is `None` on success, else one of `rate_limited | timeout | network | auth | other`, from the exception type (`TimeoutExpired` → `timeout`) and `gh`'s stderr/stdout text (`rate limit`, `RATE_LIMIT`, `HTTP 429` → `rate_limited`; `HTTP 401` / `gh auth login` → `auth`; `dial tcp`, `no such host`, `i/o timeout`, `tls:`, `connection` → `network`). Nothing matches → `other`. No header matching: plain `gh api` hides headers, and `gh` prints `API rate limit exceeded (HTTP 403)` / `(HTTP 429)` on stderr, which the text patterns cover (add `HTTP 429`, `secondary rate limit`). `other`, `auth` and unparseable output stay fail-closed (`hold-check-unavailable`, parks as today).
   **Both lookups fail:** the reported reason is the strongest of the two attempts, in this order: `auth` (fail closed) > `rate_limited` > `timeout` > `network` > `other`. So REST `rate limit exceeded` followed by GraphQL `Something went wrong` is `rate_limited` (defer), not `other` (park). A successful fallback always decides the hold, whatever REST said.
2. **REST first.** With a slug from `github_slug_from_origin`, call `gh api repos/{slug}/issues/N` and normalise to the GraphQL-shaped dict the caller already reads. Validate shape first; a malformed REST success counts as a failed REST read (so GraphQL answers): require `state` in `open|closed`, `labels` a list of objects with string `name`, and the `body` key present (string or `null`). Then map: `state` upper-cased, `MERGED` only when `pull_request.merged_at` is set; `body` `null` → `""` (key absent stays a malformed read, preserving today's "response incomplete" refusal); `url` ← `html_url`, never the API `url` (the API URL of a closed-unmerged PR contains `/issues/` and would resolve it at 1905). Dependencies need positive evidence to resolve: `MERGED`, or `CLOSED` with `html_url` containing `/issues/`. If REST fails, fall back to the existing GraphQL command. No slug → GraphQL only.
3. **Defer, never park.** `hold_refusal` returns a `str` subclass `HoldDeferred` for a deferrable reason (`rate_limited`, `timeout`, `network`). Order matters (plan QA r1 B2): after the issue read and capture read, first run the hold recognizer with an **empty** `open_refs` on the issue and each capture; any hold found that way is definitive (label, `HELD:`, `Blocked by #N` hold regardless of references) and parks as today. Only then look up the `after #N` references; a deferrable failure there returns `HoldDeferred` immediately (no fabricated open reference); otherwise run the recognizer again with the real `open_refs`. Real holds and non-deferrable failures stay plain strings, so `or stale_evidence_refusal(...)` chaining is unchanged. Message: `hold-check-deferred: <reason>; GH-N not started; no row changed`, plus `; resets <UTC time>` when known: for `rate_limited` only, one `gh api rate_limit` call (REST, not counted against quota, 10 s timeout, failure just omits the hint), reading the `resources` window of the quota that failed (`graphql` for `gh issue view`, `core` for `gh api`); no hint when that window is absent. Secondary limits have no reset in `rate_limit`, so they report none.
4. **Call sites.** All check `isinstance(held, HoldDeferred)` first:
   - `retry-build`: print `jog: retry-build GH-N deferred — <msg>` to stderr, `sys.exit(2)` before any ledger write or lease. This is also its bound: one attempt, no wait; the operator or supervisor re-invokes. Exit 2 already means other refusals here, so the named message is the discriminator. The guarantee covers lookup failures that reach the hold path; a full-origin outage may stop earlier at target alignment (1153-1156), as today.
   - `jog run`: no `jog_set_status`, no lease, no `tasks_processed` change; print the deferral line to stderr immediately (so it is visible even if publication then fails) and `break` in every mode (the break precedes the lease, so no pending-head spin). After the loop and after `checkpoint.finish()` (earlier tasks' own delta publishes as usual; a no-delta finish leaves the journal at phase `published`), `sys.exit(2)`: checkpoint mode `jog: checkpoint held: hold check deferred: <msg>`, otherwise `jog: held: hold check deferred: <msg>`. If `finish()` itself raises (for example a fetch failure), that publication stop wins, keeps the recovery journal, and the earlier deferral line has already been printed.
   - dry-run (3248): unchanged; it prints the string and already sets `failed` (exit 2). Bare dry-run and `--simulate` skip live hold checks.
5. **Docs.** Add `hold check deferred:` to the "At publication" stop list in `skills/2-daily/jog/SKILL.md` with its meaning (the deferred task wrote nothing; earlier owned work in the same wake still publishes; re-run the same wake: after the printed reset time when one is shown, otherwise once the cause clears and still inside the original `--supervise-until` deadline; no automatic redispatch) and one line for `retry-build` exit 2; add a sentence to Kickstart Step 8 item 3/4 that a deferred wake or `retry-build` is re-invoked unchanged (after the printed reset, or once the cause clears when none is shown), keeps the original deadline, is not a parked row, and `retry-build` stays an explicit operator decision.

## Acceptance and checks (no new tests — AGENTS.md GH-831; `/ponytail` decision)

Verification is the existing jog suites plus one retained manual run of the real `jog_run.py` against a stub `gh` on `PATH`, receipts in `TESTS-RESULTS/2026-11-30+GH-1727/` with `provenance.jsonl`. The stub and driver live in that receipt directory as evidence, not under `test/`, and are not registered in `validate.sh`.

All runs use a stub `gh` that appends each invocation (endpoint + fields) to a call log, in a disposable `-verify` clone with a throwaway primary; each case is run on the candidate and, as the red control, on `origin/development@ed2faea19`. Receipts mark any case not run as `[Unverified — needs clone run]`.
A "mutation" red control is run in addition to, not instead of, the base comparison where both are listed.

| Acceptance (issue §4) | Observation | Red control |
|---|---|---|
| Rate-limited lookup leaves row status, `attempt_count`, lease unchanged (`retry-build` and `jog run`) | `jog_queue` row dump before/after, exit 2, exact per-endpoint call counts (REST once, GraphQL once, optional `rate_limit` once) | base: row becomes `parked` |
| Rate-limited `after #N` lookup does not park | issue body `Notes after #42` (a conditional reference; a bare `after #42` is itself a hold in `build_queue.py`), no label; #42 fails transiently on both endpoints → deferred, #42 endpoints called | base: parks as a hold |
| Known hold survives a deferred dependency | same body `Notes after #42` plus label `status:held` → parks `hold: issue label status:held` with zero #42 calls; minus the label → deferred (#42 called); #42 resolved → hold check admits | return-immediately mutation turns the first case into a deferral |
| Distinct message, exact reset | stderr has `hold-check-deferred` and the exact UTC time from a stub `rate_limit` with different `core` and `graphql` resets (the `graphql` one is expected) | base prints `live issue lookup failed` |
| Dual failure precedence | REST 403 rate-limit text + GraphQL `Something went wrong` → deferred; REST failure + GraphQL auth error → fail closed; unknown-only → park; REST rate-limited + GraphQL success → decided by GraphQL | base parks on `other` |
| Real holds park; incomplete/unparseable refuse | `status:held`, `HELD:`, `Blocked by #N` fixtures park with their exact `hold: issue ...` strings; absent `body` key → `response incomplete`; garbage stdout → `hold-check-unavailable` | n/a (unchanged strings) |
| REST default, GraphQL fallback, one check per REST difference | merged PR (representative REST payload with `pull_request.merged_at`) resolves; closed-unmerged PR (both URL forms present) stays open; ordinary closed issue resolves; `body: null` accepted; `body` key absent or malformed REST → GraphQL answers; call log shows REST first | mapping the API `url` instead of `html_url` admits the closed-unmerged PR; dropping the MERGED mapping holds the merged PR |
| Classifier table | one `python3 -c` over real `gh` strings (rate limit 403 and 429, secondary limit, timeout, `dial tcp`, `tls:`, 401, unknown) → expected reasons | unknown text → `other` |
| Checkpoint deferred wake: nothing published for the deferred task, journal closed, named exit | equal local/remote HEAD, zero owned delta: queue and HEAD unchanged, zero pushes, journal phase `published`, exit 2 and `checkpoint held: hold check deferred:`; with an earlier owned change in the same wake only that change publishes; with `origin` unreachable the publication error stops the wake, journal retained, deferral line already printed | base: exit 0 with parked row |
| Non-checkpoint `jog run` stops, no spin | two pending rows; deferral on the first leaves both `pending`, no lease, no execution, stub records issue numbers, run under an external timeout: one lookup sequence for the first row, zero for the second, exit 2 within the bound | mutation that leaves the row pending and continues: the selector re-picks the lowest pending row, so the first row's lookups repeat (or the timeout fires) |
| `retry-build` bound and return code | one REST + one GraphQL attempt, exit 2, `jog: retry-build GH-N deferred` | base: returns 0 after parking |
| Docs | `jog/SKILL.md` list entry (exact marker `hold check deferred:`, exit 2, re-invocation condition with and without a reset hint, original deadline kept, no redispatch loop, deferred-task-only no-write scope) and Kickstart Step 8 text present; `pdda.sh run` clean | — |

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
