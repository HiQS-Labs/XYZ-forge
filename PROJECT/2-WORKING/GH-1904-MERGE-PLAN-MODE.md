---
title: merge-cleanup read-only --plan mode and thin merge-prepare skill (Delivery 1)
status: In progress — plan drafted, awaiting plan QA
created: 2026-12-12
updated: 2026-12-12
owner: Noel Saw
gh_issue: 1904
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1904
report_url: https://github.com/HiQS-Labs/XYZ-forge/issues/1904
doc_type: feature
branch: feat/XYZ-forge-gh1904-merge-plan-mode-2026-12-12
effort: 3
complexity: 3
risk: 2
phases: 4
goal: >
  `merge_cleanup.py --plan` prints, read-only, every open PR with readiness facts, one of four mechanical
  verdicts and its reasons, the merge sequence, the pinned `--prs` line for READY PRs and the existing
  group proposal with a stable key. A thin `merge-prepare` skill owns the caller's judgment steps.
non_goals:
  - Delivery 2 of #1904 (`--publish`, the plan issue, the snapshot and delta)
  - Any change to `--execute`, pins, batch records, teardown or the group build
  - Judging whether a review is independent or cross-model; top-3 ranking; milestones; linked issues
  - Moving code or prose out of merge-cleanup
  - New test files, suites or validate.sh entries (AGENTS.md, GH-831)
---

# GH-1904 — merge-cleanup read-only `--plan` mode (Delivery 1)

## Status

| What was just completed | What's next |
|---|---|
| Issue #1904 filed with evidence from 10 merge-batch and 9 plan issues and a two-advisor consult. Recon and this plan written at `development@ff8605c61`. | Codex plan QA, then build steps 1–6. |

## Table of contents

- [Problem summary](#problem-summary)
- [Recon](#recon)
- [Preflight bet check](#preflight-bet-check)
- [Plan](#plan)
- [Verdict rules](#verdict-rules)
- [Verification](#verification)
- [Rating](#rating)

## Problem summary

The daily "Merge plan" issue for XYZ-forge and LTVera-Pandas is mostly hand work. In all nine daily plans
read for #1904, the per-PR verdict, the check that a review covers the current head, the staging groups
and the unknowns were worked out by the agent; `merge_cleanup.py` supplied only the order and the pin
line. The full evidence table (E1–E12) is in the issue body and is not repeated here.

## Recon

All paths under `skills/2-daily/merge-cleanup/scripts/`, read at `ff8605c61`.

| Seam | Finding |
|---|---|
| `toposort_prs.py:30 fetch_open_prs` | One `gh pr list`. No `reviews`, `comments`, `commits`, `reviewDecision` or `author`. Honors `MERGE_CLEANUP_GH_BIN`, so saved output can be replayed. |
| `toposort_prs.py:85 toposort_prs` | Returns every open PR ordered, with `_hard_deps`. |
| `merge_cleanup.py:909 deferred_closure` | Drops PRs that hard-depend on a PR outside an eligible set. Reused for "waiting on #N". |
| `merge_cleanup.py:3341 group_eligibility_problem` | Draft, fork, other base, hold label, missing head. Reused as the HOLD rule. |
| `merge_cleanup.py:3428 run_propose_groups` | Fetch, sort, eligibility, deferral, forecast with `propose_files`, print. Already covers NOT READY PRs, because eligibility ignores reviews. No group key. |
| `merge_cleanup.py:3935-3957` | The Jog primary warning prints before any mode dispatch. |
| `merge_cleanup.py:3997` | `--propose-groups` returns before Phase 0 and the checkout scan. `--plan` goes beside it. |
| Live sample, LTVera #1542 | `reviews[].commit.oid` is filled. Review receipts are ordinary PR comments naming a full head SHA with a verdict word in the first lines ("BLOCK (1)", "PASS (0 Blockers)"). They are posted from the operator's account, which in XYZ-forge is also the PR author's account. Fix announcements also name a SHA but carry no verdict word. `statusCheckRollup` entries are `CheckRun` with `status` and `conclusion`. |
| Skill registration | The last new skill (`review-merged-xyz`, `689eb2f5d`) needed its `SKILL.md` and one `ARCHITECTURE.md` line. |

Untraced: how `gh pr view --json commits` behaves past 100 commits. Containment is reported as unknown
for a PR at that size rather than guessed.

Triangulate (applied inline, skill file not loaded): recon above; disproof — the consult showed
`latestReviews` has no commit id and that same-account receipts cannot prove independence, both now in
the rules; smallest — Delivery 1 only, no GitHub write, no new fetch path for other modes.

## Preflight bet check

- **Outcome sought:** the daily run reads verdicts and reasons from one command instead of deriving them
  from raw PR pages.
- **Smallest viable bet:** a pure module that turns PR data into facts, verdicts and text, plus about
  60 lines in `merge_cleanup.py` to fetch and dispatch. **Not built:** the plan issue writer, snapshot,
  delta, review-quality judgment, a config key for receipt patterns.
- **Alternatives rejected:** a section in the merge-cleanup `SKILL.md` telling the agent how to judge
  readiness (keeps the hand work); a separate script with its own PR discovery (second copy of the sort
  and grouping).
- **Rollback / containment:** additive mode and a new file. Reverting the commits removes it. No data,
  ledger or schema change.

## Plan

Extends the existing read-only planning path (`run_propose_groups`). No new writer of any kind.

1. **`merge_plan.py` (new, pure, no subprocess).**
   - `ci_bucket(rollup)` → `pass | fail | pending | none`.
   - `review_facts(pr, detail)` → current and stale reviews, standing changes-requested, receipts
     (author, current or stale, verdict word), and whether the review data was readable.
   - `contained_in(prs, details, integration)` → for two integration-based PRs, `A` is contained in `B`
     when `A`'s head SHA is in `B`'s commit list. Unknown when `B` reports 100 or more commits.
   - `verdict(pr, facts, hold_reason, contained)` → state and reasons, per [Verdict rules](#verdict-rules).
   - `render_markdown(...)` and `render_json(...)`.
2. **Per-PR detail fetch in `merge_cleanup.py`.** `gh pr view N --json author,reviewDecision,reviews,comments,commits`
   through `MERGE_CLEANUP_GH_BIN`, with the existing transient-retry rule. A read that still fails marks
   that PR "review data unreadable"; it never fails the run and never counts as clean. The existing
   `gh pr list` call is untouched.
3. **`run_plan(primary, integration, fmt)` beside `run_propose_groups`.** Fetch, sort every open PR, facts
   and verdicts, then pins: READY PRs minus `deferred_closure` over the READY set. Print the table, the
   sequence with verdicts, `--prs N@sha,...` (or "no READY PRs"), the existing forecast when 3 or more PRs
   are pinned, and the group proposal.
4. **Group proposal reuse.** Move the body of `run_propose_groups` that builds the proposal into one
   helper used by both modes. `--propose-groups` output stays byte-identical. In `--plan`, each group
   line gains `key: pr<a>-pr<b>-…` (sorted member numbers). A forecast failure prints "groups: incomplete"
   with the reason and the plan still exits 0.
5. **Dispatch.** `--plan` and `--plan-format md|json`; refused (exit 2 via `parser.error`) with every flag
   `--propose-groups` refuses; the Jog primary warning is skipped for `--plan`.
6. **Docs.** `skills/2-daily/merge-prepare/SKILL.md` (checks the driver's help lists `--plan`, else one
   line and stop; then the caller steps: rule on NEEDS RULING rows and on independence, apply
   repository-specific rules and standing holds, rank the top 3 and write the ASK, name groups and their
   QA sweeps, consult on code conflicts, write the plan issue by hand until Delivery 2). One pointer
   paragraph, the two flags in the CLI list and one capability row in the merge-cleanup `SKILL.md`. One
   `ARCHITECTURE.md` line.

## Verdict rules

Evaluated in this order; the first state that applies wins, and every matching reason in that state is
listed.

| State | Reasons |
|---|---|
| HOLD | Any `group_eligibility_problem` (draft, hold label, fork, not based on the integration branch, no head SHA). |
| NOT READY | Changes requested (GitHub decision, or a reviewer's latest decisive review). CI failing. CI pending. CI absent. The latest verdict-bearing receipt on the current head is a block. No review or receipt on the current head: "stale review only, covered `<sha>`" when older evidence exists, else "no review or receipt on the current head". |
| NEEDS RULING | Review data unreadable. The only current-head evidence is a passing receipt posted by the PR author's account. Head contained in #N. |
| READY | None of the above, and a current-head approval or passing receipt from a non-bot account other than the PR author's. |

Evidence rules:

- A review counts when its state is `APPROVED` and its author is neither the PR author nor a bot.
  `COMMENTED` and `DISMISSED` reviews are listed, not counted.
- A receipt is a non-bot PR comment that names the head (a hex token of 7 or more characters that is a
  prefix of the head SHA) for "current", or of an older PR commit for "stale".
- Verdict word, read from the first 600 characters, block checked first:
  block `\b(BLOCK|NO-GO|Not approved|CHANGES REQUESTED)\b`, pass `\b(PASS|Approved|APPROVED|LGTM)\b`.
  A comment with no verdict word is listed and is not evidence.
- Conflict state is never read.

## Verification

No new test file or suite. Manual checks, recorded under `TESTS-RESULTS/2026-12-12+GH-1904/` with the
commands, output and a verdict. GitHub is replayed by a small stub named by `MERGE_CLEANUP_GH_BIN` that
serves saved JSON and logs every call.

| # | Check | Detects |
|---|---|---|
| V1 | Replay the saved LTVera queue behind plan #1557. Table of script verdict against hand verdict; each difference named as a caller-owned ruling or fixed. | A verdict rule that disagrees with nine days of hand rulings. |
| V2 | Red control: saved PR whose only approval covers an older head → NOT READY "stale review only". Edit the saved commit id to the head → READY. | A stale check that always passes or always fails. |
| V3 | Current-head BLOCK receipt → NOT READY. Author-account PASS receipt only → NEEDS RULING. Fix announcement naming the head, no verdict → not evidence. | Receipt parsing that counts any SHA mention. |
| V4 | READY PR that hard-depends on a NOT READY PR → "waiting on #N", absent from `--prs`. | Pinning a child ahead of its prerequisite. |
| V5 | Two integration-based PRs, one containing the other's head → NEEDS RULING. Stacked child → not flagged. | A fold rule that holds stacks. |
| V6 | Draft row is HOLD, exit 0. Zero READY → exit 0, no `--prs` line. | The `nothing pinned` refusal seen in #1878. |
| V7 | Stub call log shows only `pr list` and `pr view`; no file under `.tick/`. | A hidden write. |
| V8 | `--plan` with `--execute`, `--prs`, `--landing-plan`, `--build` → exit 2. | A mixed mode. |
| V9 | `--propose-groups` output before and after the refactor, same replayed input → identical. | Step 4 changing existing behaviour. |
| V10 | Smoke, main path: live `--plan` from a fresh clone of XYZ-forge. Adjacent path: live run on LTVera-Pandas (no overlay, 20+ PRs), and `--plan-format json` parses. | A mode that only works on saved data. |
| V11 | Existing suites: `test/gh436-merge-cleanup.py` and the gate selected for the final diff. | Regression in other modes. |

## Rating

`rated 60/35/50/55` (pri/sev/appeal/effort), 2026-12-12.

- **Severity 35:** no defect and no data at risk. The cost is daily agent time and plans that differ
  from day to day (duplicate issues #1556/#1557, group names changing across four plans).
- **Priority 60:** recurs every day in two repositories (9 of 9 plans hand-computed), and the operator
  asked for it directly.
- **Appeal 50:** neutral; none stated.
- **Effort 55:** one new pure module, one dispatch branch, one small refactor, three doc edits.
- Recurrence window: 2026-12-06 to 2026-12-12, nine daily plans. No earlier window compared; trend unknown.
