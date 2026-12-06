---
gh_issue: 1821
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1821
title: "Gate attempt cap: settle published-but-unfinished bookings so successes stop using up the budget"
status: "Active (2-WORKING)"
created: 2026-12-05
updated: 2026-12-05
owner: start-task
doc_type: bugfix
effort: 1
complexity: 1
risk: 1
phases: 1
goal: "A human can tell unclosed publications from failures when the attempt cap refuses, and the publisher skills close the booking right after the final push."
---

# GH-1821 · Attempt-cap visibility and close-at-publish

## Status

| What was just completed | What's next |
|---|---|
| `gate_receipt.py attempt-status` lists a task's attempt rows read-only; `attempt-start` prints the same rows when the budget is exhausted; start-task, workhorse and anti-stall row d say to finish `completed` right after the final push. | Independent Codex plan and final QA, then a ready PR. Re-measure unclosed rows after two weeks of normal use before considering the issue's step 3 wrapper. |

## Rating (2026-12-05, existing `rated` vocabulary)

`pri 60 / sev 55 / appeal 50 / effort 80`. Appeal is the neutral 50 (PROJECT/PDDA.md: neutral unless the operator supplies a value); an earlier draft of this row said 55 without an operator source and was corrected with `roadmap rate --force`. Consequence: a task that published successfully is refused its next booking and a human is interrupted for it; the 49 live attempt files hold about 31 `active` rows against 3 `failed` (measured in the issue). Recoverable by an approved extra round, so severity stays middling. The change is small and reversible.

## Plan

The plan is the "Final plan (consult-reconciled)" section of issue #1821; this doc does not copy it. Scope delivered here is steps 1, 2 and 4 of that plan:

- `utils/py/rtl.py`: `lane_attempt_path` is the one place that turns a task name into its `.tick/attempts/<task>` path (extracted from `lane_attempt_reserve`, same behaviour). Counting, reserve and finish are unchanged; no network I/O.
- `utils/py/gate_receipt.py`: new read-only `attempt-status --task T [--accounting-root R]`; on exhaustion `attempt-start` prints the same per-row lines to stderr after its existing line. Each structured row carries a local-only `tip=` reading (the row's branch tip in its recorded checkout compared with `start_sha`: at start, N commits past, or unavailable) labelled UNPROVEN, plus a closing note that a branch tip past `start_sha` is informational. The rows are printed only if they are the ones the refusal counted (a record that existed before the call is a byte prefix of the listing and the row count equals the refusal's count; with no record to anchor on, nothing is listed); if another process archived or replaced the record in between, the output says the record changed instead. Diagnostics read local Git only (`GIT_NO_LAZY_FETCH=1`), so a partial clone is never fetched into. Exit codes unchanged (3 for exhausted).
- Skill text (no new authority): start-task and workhorse make `attempt-finish --outcome completed` the explicit last step right after the final intended push succeeds; anti-stall row d says an approved extra round that finishes `completed` archives the whole record.

Non-goals (from the issue): no auto-settle at booking, no change to the default cap of 2 or to counting, no approval rows in the attempt file, no edit of existing rows, no change to Jog's `GH-<n>-jog-publish` key, no wrapper yet (step 3 waits for data).

## Verification

- Existing suites as regression checks only: `test/lane-attempt-cap.sh` (Bash twins) and `test/gh280-jog-marathon-adapter.sh` (Jog).
- `TESTS-RESULTS/2026-12-05+GH-1821/`: one recorded manual check on copies of attempt files in a throwaway accounting root, with pre-fix red controls (the same commands against `origin/development`): two active rows refused with exit 3 and the rows listed; `[active, failed]` still refused; after `attempt-finish completed` the next booking is round 1; unfinished bookings stay consumed; `attempt-status` leaves the file hash unchanged; legacy timestamp rows do not crash; tip comparison distinguishes at-start from past-start and reports unavailable for a retired checkout; the publish boundary against a local bare origin (accepted push then finish gives round 1, rejected push then no finish stays consumed, with a control showing the assertion trips if a rejected push is finished); and clone probes for the archive, archive-and-rebook and archive-and-rebook-twice races.
- Skill edits get independent Codex plan QA and final QA; the published skill folders also run the gh620 and gh589 publisher suites.

Reversibility: Easy (revert the commit). Refs #1734.

## Merge evidence

- PR #1830 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
