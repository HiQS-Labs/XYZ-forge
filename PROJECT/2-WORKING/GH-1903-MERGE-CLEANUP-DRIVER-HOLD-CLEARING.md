---
gh_issue: 1903
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1903
title: "merge-cleanup: driver-enforced hold clearing for Slow Path PRs (follow-up to GH-1898)"
status: In progress
created: 2026-12-12
updated: 2026-12-12
owner: operator
doc_type: feature
complexity: 3
risk: 3
effort: 2
phases: 1
non_goals:
  - Any LLM call, model orchestration or review-quality judgement in `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`
  - Any new test file or registry entry (`AGENTS.md` No new tests / GH-831); existing suites are extended
  - Changing `HOLD_LABEL_TOKENS` or the default veto: a held PR without the new flag is skipped exactly as today
  - Letting held PRs into `--propose-groups` / `--build` (`group_eligibility_problem` is unchanged)
  - Judging who may post a receipt, or parsing the receipt's fields beyond its marker line and head SHA
  - Automatic Skills Army HQ deployment before this PR merges
goal: >
  Let the Slow Path AI recipe mode land a held Slow Path PR through the driver itself: the driver
  refuses on a standing CHANGES_REQUESTED, checks a SHA-bound receipt comment against the live pinned
  head, never repairs the held PR's head, merges with the hold label still on, and removes the label
  only after GitHub reads MERGED, so no interruption can leave an open PR unheld.
---

# GH-1903 · merge-cleanup: driver-enforced hold clearing for Slow Path PRs

## Status

| What was just completed | What's next |
|---|---|
| Recon on `ff8605c614d0`, this plan, and plan review rounds 1 to 3 (changes requested, all dispositioned). | The restricted fourth verification review, then implementation in `scripts/merge_cleanup.py`, `SKILL.md` and `test/gh436-merge-cleanup.py`. |

## Problem

GH-1898 asked for a Slow Path AI recipe mode that clears `hold: slow-path` after a complete SHA-bound
receipt. PR #1900 delivered the recipe but, under operator-selected Option A, stops at a human handoff
(`skills/2-daily/merge-cleanup/SKILL.md:85-86`): the caller may not remove the label and may not run
`--execute` on the held PR. Three driver gaps made caller-side clearing unsafe; they are the four
checkboxes of #1903.

## Recon (base `ff8605c614d0`)

All paths are `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` unless named.

- **Fresh PR read:** `refresh_pr` (`:700-713`) asks `gh pr view` for
  `number,state,isDraft,title,body,mergeable,headRefOid,headRefName,baseRefName,labels,mergeCommit,url`.
  There is no `reviewDecision`, so nothing in the landing loop can see a human `CHANGES_REQUESTED`.
- **Hold veto, two sites in the landing loop** (`_land_prs_loop`, `:2573`): the first eligibility check
  (`:2673-2681`) and the final eligibility check right before the merge (`_final_eligibility_veto`,
  `:2487-2492`, used at `:3035-3049`). Both call `hold_label` (`:781-792`), which matches any label
  containing a `HOLD_LABEL_TOKENS` token (`:69`) or a hold word in the title. A third caller,
  `group_eligibility_problem` (`:3341-3354`), keeps held PRs out of groups.
- **Head pin:** `--prs N@sha` pins the head; the loop defers a PR whose live head is not the pin at
  `:2711-2717` and again at `:3053-3060`.
- **In-process ledger repair (B1):** when the landing merge conflicts in overlay mode the loop reserves
  a repair slot and calls `resolve_ledger_conflict(clone, execute=not dry_run)` (`:2755-2811`), which
  resolves locally; the loop then validates and pushes the repaired head to the PR branch
  (`:2846-2854`) and re-pins only after the new head's checks and a base/head revalidation
  (`:2973-3004`). For a Slow Path PR that new head is not the head the receipt covers. B1 is the only
  push to a PR's own head in the loop. Standalone mode already hands a conflict off instead
  (`:2745-2754`).
- **Merge call:** `execute_pr_merge` (`:646-697`) runs `gh pr merge N --<strategy>`, adding
  `--match-head-commit <pin>` when a match head is set (`:663-666`; the landing loop always sets it,
  `:3110-3115`), and counts a landing only when GitHub reads `MERGED` with a merge commit. GitHub itself does not read
  the hold label: the label is a veto only because this driver skips on it. The alternative rung,
  `land_via_local_merge` (`:1381`, used at `:3083-3109`), lands the pinned head from the clone when GitHub
  reads `CONFLICTING` but the local merge is clean; it does not change the PR head.
- **Label writes:** the driver has no label write today. `_gh(["pr", "edit", ...])` is already used for
  retargeting (`:771`).
- **Existing test seam:** `test/gh436-merge-cleanup.py` drives the loop through `_drive_phase5` with
  scripted `refresh_values` (`test_held_predecessor_blocks_its_hard_dependent` `:1392`,
  `test_late_hold_label_prevents_the_merge` `:1406`, whose late marker is a title marker). The seam
  stubs the landing preparation as clean, stubs the merge helper and raises on unexpected GitHub calls
  (`:491-521`). `test/gh534_phase_c_tests.py::TestParityGuard`
  checks test pins only for the rows named in that module's `REQUIRED_CAPABILITIES` (`:592-607`); a new
  row is documentation, not a checked pin.
- **Skill text:** Slow Path section `SKILL.md:59-86`; capability table and provenance table further down.

Untraced: the hosted `wave-reconcile.yml` path. The group build (`run_group_build`, `:3544`) was read
only far enough to see that it selects members through `group_eligibility_problem` and never enters
the landing loop's veto sites.

## Triangulate Routing

Recon applies (existing driver, traced above). Debug-mantra applies to the acceptance checks (each
names the unfixed behaviour it must reject). Ponytail applies to the design: the mechanism is needed
(the issue's three gaps are real code gaps at the lines above), and the smallest form is one flag plus
checks at the two existing veto sites, with no new module, no new record type and no new subcommand.

## Preflight Bet Check (Solution-Fit)

- **Outcome sought:** after a complete receipt, the recipe mode lands the held PR without a human
  removing a label by hand, and no failure or interruption leaves an open Slow Path PR without its hold.
- **Smallest viable bet:** one opt-in flag, `--slow-path-receipt N@<full-sha>`; a `reviewDecision` read;
  a conflict handoff for the flagged PR; label removal after `MERGED`. Not built: receipt field parsing,
  author checks, a receipt store, any change to the default veto.
- **Alternative rejected:** remove the label first, then run `--execute` and re-apply the label on
  failure. Rejected because a killed process between the two steps leaves the PR open and unheld, which
  is the third gap in the issue. Merging with the label on removes that window entirely.
- **Rollback / containment:** the flag is opt-in; without it behaviour is unchanged except the
  `CHANGES_REQUESTED` refusal. Reverting the PR restores #1900's human handoff.

## PRS Task Rating Rationale (2026-12-12)

- **Rating:** `60/55/50/60` (sum `225`, no operator `ovr`).
- **Severity (`55`):** without it the recipe mode cannot finish its own landing, and the driver can land
  any PR over a standing human `CHANGES_REQUESTED`. No data loss; a human gate is the workaround.
- **Priority (`60`):** explicit operator go on 2026-12-12 to deliver the rest of GH-1898.
- **Appeal (`50`):** neutral default.
- **Effort/cheapness (`60`):** one script, one skill section, one existing suite; touches the landing loop's
  veto sites, which carry the highest review cost in this driver.
- **Recurrence (2026-11-28 to 2026-12-12 against the 14 days before):** one related issue (GH-1898) in
  the window, none before; unknown trend.

## Surgical Implementation Plan

Decisions the reviewer should challenge are marked **Decision**.

1. **`reviewDecision` in the fresh read.** Add `reviewDecision` to the `refresh_pr` field list.
   **Decision:** the refusal applies to every PR the direct landing loop evaluates, flagged or not. It
   does not reach group-build members: `group_eligibility_problem` reads the discovery list, a member's
   review state is not the aggregate PR's, and changing group policy is outside the issue (the existing
   group hold veto is untouched). In the loop, at the first eligibility check (before any landing
   preparation) and at final eligibility, a PR whose `reviewDecision` is `CHANGES_REQUESTED` is not
   merged. It has its own outcome branch, separate from the `hold:` handling: logged as
   `changes requested`, `failed[p] = "changes requested"` (a real handoff, exit 3, not an expected
   skip), hard dependents blocked. A missing or empty field is not a refusal. Draft and hold rows keep
   their existing outcomes.
2. **The flag.** `--slow-path-receipt N@<sha>` (repeatable). Parse-time refusals (`parser.error`, each
   with its own message): the SHA is not 40 hex; N is not in `--prs`; the `--prs` pin for N is absent or
   differs. It works in overlay and standalone mode. The parsed map is stored on `args` beside `_pins`.
3. **Receipt check, one helper** `slow_path_receipt_problem(pr_num, head, repo_path) -> str` (empty
   string means a receipt for `head` is present). It runs `gh pr view N --json comments` and requires at
   least one comment where (a) the first non-blank line, after removing leading `#` characters and
   surrounding spaces and `*`, is exactly `SHA-Bound Slow Path Receipt` (trailing text such as
   `(TEMPLATE — not issued)` does not match), and (b) exactly one line of the form `Head SHA: <40 hex>`
   (backticks around the SHA allowed, nothing else on the line) exists and its SHA equals `head`. A
   comment that merely mentions `head` elsewhere, quotes a template, or declares another head does not
   count. A failed or unparsable read is a problem (fail closed). **Decision:** two fields only; who
   posted it and whether the review was good stay with the recipe and the repository's policy.
4. **One shared eligibility helper, used at every snapshot the loop acts on.** The loop has three
   fresh snapshots: the first read (`:2660`), the snapshot the mergeability poll substitutes
   (`_await_mergeable`, `:2466-2474`, assigned at `:2694`), and the final read (`:3031`). The initial
   vetoes (draft, `changes requested`, hold, and for a flagged PR the helper below) are re-applied to
   the post-poll snapshot before landing preparation, so a head, label or review decision that changed
   during the poll takes the same refusal as at the first read. In a dry run `args._pins` is unset
   (`:3980-3983`), so the flagged PR's own `--slow-path-receipt` SHA is the pin the helper compares
   against at every snapshot.
   `slow_path_landing_problem(info, receipt_sha, repo_path) -> str` returns empty only when all hold:
   the PR's hold-token labels (by the existing `HOLD_LABEL_TOKENS` rule) are exactly one label whose
   name, lowercased and stripped, is `hold: slow-path`; the title carries no hold marker (existing
   regex); the live head equals `receipt_sha`; and `slow_path_receipt_problem` is empty. Any second
   veto label (`blocked: slow-path`, `hold: slow-path human signoff`, `do-not-merge`), a title marker,
   or no hold label at all is a problem. Both sites call it for a flagged PR whether or not
   `hold_label` is truthy, so a flagged PR that someone un-held by hand is refused, not landed. A
   problem on an explicitly flagged PR is not an expected skip: it is logged with the specific reason,
   recorded as `failed[p] = "slow-path receipt: <why>"` (no `hold:` prefix, so the end-of-loop filter at
   `:3219-3237` counts it), blocks hard dependents, and the run exits 3 without merging, editing a label
   or entering teardown as a completed run. An unflagged held PR keeps the existing expected skip.
5. **No repair and no local rung for a flagged PR.** In the `prep["merge_rc"] != 0` branch a flagged PR
   is handed off (conflict set printed, `failed[p] = "handoff"`) before any repair slot is reserved and
   before `resolve_ledger_conflict` is called. This is the `--no-b1` requirement, scoped to the flagged
   PR; no global switch. A flagged PR that GitHub reads `CONFLICTING` is handed off the same way under
   every strategy: on execute at final eligibility, before the strategy guard at `:3067-3072` and
   instead of `land_via_local_merge`; in the dry run at the post-check decision (`:3006-3030`), where it
   prints the handoff, records `dry_unlanded`, and is never recorded as a previewed parent in
   `landing_heads`. The flagged path therefore has exactly one landing rung, `execute_pr_merge` at the
   pinned head.
6. **Clearing the hold.** The merge call is unchanged and runs with the label on. Only after
   `execute_pr_merge` returns a confirmed landing and `_record_merge_outcome` has run does a flagged PR
   get one `gh pr edit N --remove-label "hold: slow-path"` (the canonical label name as it appears on the
   PR). An unsuccessful or unconfirmed merge issues no label edit. A failed removal is a `log_warn`
   that names the label to remove by hand on the already-merged PR and does not change the exit code.
   For a flagged `MERGEABLE` PR the dry run prints one forecast in place of the generic would-merge
   line (`:3006-3008`): with green checks, `held Slow Path PR; --execute would land it under the receipt
   at <sha10> and remove the hold after the merge`; with pending checks, the same forecast as a whole
   made conditional (`would land ... once its checks pass`); with unreadable checks (`unknown`), a
   deferred forecast (`cannot forecast until its checks are readable and green`). Neither non-green
   state prints an unconditional would-merge.
7. **`SKILL.md`.** The Phase 5 eligibility summary (`:517`, any hold label skips the PR) gains a pointer
   to the Slow Path rules for the one flagged exception, without restating the receipt predicates.
   Slow Path section: line 61 says the driver skips held PRs unless the flag and a valid
   receipt are given; the Human-Mandatory Floor and Human Baseline routes (line 65-66) keep a human
   approval and say the human lands through the same flagged command rather than removing the label by
   hand; step 6's last bullet and step 7 become the driver path: after the receipt (now with a
   `Head SHA: <H>` line and the marker as its first line) and the readiness check, and with the
   operator's explicit `--closes` confirmation, run the dry run and then
   `--prs N@H --slow-path-receipt N@H --closes <set|none> --execute`. Nobody removes an open PR's hold by
   hand; the only manual removal is on a PR already confirmed `MERGED` after a removal warning. Exits:
   `changes requested` goes to the human who requested them, not the repair ladder; a flagged conflict
   handoff needs a new head, a new review, a new receipt and a fresh pin; a `slow-path receipt:` refusal
   goes back to receipt and hold revalidation. These three exit-3 reasons are named as exceptions where
   the Drive loop and the wrapper table route a generic exit 3 to the repair ladder (`:576-581`,
   `:657-665`, `:783-785`), keeping the Drive loop's guarded phrases intact. Add one CLI usage example, a
   capability row marked as documentation only (not a checked pin) and a provenance row.
8. **Tests, in `test/gh436-merge-cleanup.py` beside `test_late_hold_label_prevents_the_merge`**, with
   the flag supplied as parsed arguments at the loop seam, comments and label edits stubbed at the
   `_gh` seam, and one shared ordered action trace.

## Bounded Test Scope & Acceptance Checks (GH-831 Compliant)

Each row names what the unchanged loop does with the same input and what the check observes.

| # | Input | Unchanged loop | Required observation |
|---|---|---|---|
| A1 | flagged, sole `hold: slow-path`, canonical receipt for the pin | hold skip, no merge | merge helper called once; exactly one `--remove-label` in the trace, after the confirmed merge |
| A1b | as A1, merge helper returns `(False, "")` | hold skip | helper called once, exit 2, zero label edits; in A1 the trace shows the confirmed result and `_record_merge_outcome` before the single edit |
| A2 | as A1 but the only receipt declares `Head SHA:` of another head and mentions the pin elsewhere; and a first line `SHA-Bound Slow Path Receipt (TEMPLATE — not issued)` with the right head | hold skip, exit 0 | not merged, reason `slow-path receipt:`, exit 3, teardown not entered; paired with A1 (same input, exact marker as plain line and as a Markdown heading, merges) |
| A2b | valid receipt at the first read, gone at the final read | hold skip, exit 0 | not merged, no label edit, exit 3 |
| A3 | flagged, labels `hold: slow-path` + `hold: slow-path human signoff`; and `blocked: slow-path` alone; and sole label plus title `DNM: human signoff`; and a second veto arriving only at the final refresh | hold skip | each not merged, no label edit; reason names the hold |
| A3b | flagged, no hold label | merged | not merged, exit 3 |
| A4 | unflagged, `CHANGES_REQUESTED` at the final refresh only | merged | not merged, exit 3 |
| A4b | unflagged, `CHANGES_REQUESTED` at the first refresh | merged | not merged, exit 3, landing preparation never called |
| A4c | flagged with a valid receipt and `CHANGES_REQUESTED` | hold skip | not merged, reason `changes requested`, exit 3 |
| A5 | flagged, valid receipt, overlay mode, preparation returns a conflict | hold skip | `failed` reason `handoff`, no repair slot reserved, resolver not called |
| A5b | flagged, valid receipt, merge strategy, `MERGEABLE` at the first read and `CONFLICTING` only at the final read | hold skip | handoff; neither `execute_pr_merge` nor `land_via_local_merge` called; no label edit |
| A5c | dry run, flagged, valid receipt, `CONFLICTING` | hold skip | prints the handoff; the PR's branch is not in `landing_heads` |
| A8 | dry run, flagged, valid receipt for head A; first read `UNKNOWN` at A, poll refresh `MERGEABLE` at head B | hold skip | flagged refusal, landing preparation not called, no would-land line, no `landing_heads` entry; paired control with the head unchanged previews |
| A8b | flagged, same head across the poll, but the poll snapshot carries a second veto label; and separately `CHANGES_REQUESTED` | hold skip | the respective refusal before landing preparation |
| A9 | dry run, flagged, valid receipt, `MERGEABLE`, checks `pending`; and checks `unknown` | hold skip | conditional forecast for pending, deferred forecast for unknown, no unconditional would-merge; green control forecasts the pinned landing |
| A6 | held, unflagged (existing `:1392`, `:1406`) | skip | unchanged assertions: preservation only |
| A7 | `TestParityGuard` + `TestGh623DriveLoopDocContract` | pass | pass: doc compatibility only, admission not acceptance |

Red controls, run in the disposable clone and recorded under `TESTS-RESULTS/2026-12-12+GH-1903/` with
provenance: the new methods run against the unmodified driver (A1, A3b, A4, A4b must fail on the
decision, not on argument parsing); then, on the new driver, single-predicate mutations each turn the
named check red: final-site receipt check disabled (A2b), sole-label rule relaxed to substring (A3),
final-site hold predicate bypassed with the initial one intact (A3's late-only case), flagged conflict
handoff disabled (A5 reaches the resolver), flagged local-rung guard removed (A5b calls the local
rung), label edit moved before the merge helper's success check (A1b), post-poll recheck bypassed
(A8 prepares head B). Smoke (manual, same
folder): the real CLI dry run on an open PR with and without the flag, and the parse-time refusals,
asserting the specific message for a short SHA rather than an unknown option. The smoke merges nothing.

Test non-scope: no live GitHub mutation test, no fuzzing, no new suite or registry entry.

## Dependencies, Risks & Rollback

- **Risk: the `CHANGES_REQUESTED` refusal is a behaviour change for every direct landing.** It only ever stops a
  merge; it is the same class as the draft and hold vetoes. Called out in the PR body.
- **Risk: a repository that blocks merging on the label through a required check.** `gh pr merge` then
  fails, nothing lands and the hold stays: fail closed.
- **Risk: a receipt comment is forgeable by anyone who can comment.** Accepted and stated: the driver's
  job is binding the landing to a head and refusing without a receipt; the review's substance is the
  recipe's.
- **Rollback:** revert the PR.
- **Dependencies:** none open. #1900 is merged (`f35a08a26`).
