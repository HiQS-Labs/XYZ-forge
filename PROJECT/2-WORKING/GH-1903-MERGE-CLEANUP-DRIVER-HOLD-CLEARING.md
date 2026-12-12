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
| Recon on `ff8605c614d0` and this plan. | Codex plan review, then implementation in `scripts/merge_cleanup.py`, `SKILL.md` and `test/gh436-merge-cleanup.py`. |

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
  a repair slot and calls `resolve_ledger_conflict(clone, execute=not dry_run)` (`:2755-2811`). A
  successful repair pushes a new head to the PR branch and re-pins to it. For a Slow Path PR that new
  head is not the head the receipt covers. Standalone mode already hands a conflict off instead
  (`:2745-2754`).
- **Merge call:** `execute_pr_merge` (`:646-697`) runs `gh pr merge N --<strategy> --match-head-commit <pin>`
  and counts a landing only when GitHub reads `MERGED` with a merge commit. GitHub itself does not read
  the hold label: the label is a veto only because this driver skips on it. The alternative rung,
  `land_via_local_merge` (`:1381`, used at `:3083-3109`), lands the pinned head from the clone when GitHub
  reads `CONFLICTING` but the local merge is clean; it does not change the PR head.
- **Label writes:** the driver has no label write today. `_gh(["pr", "edit", ...])` is already used for
  retargeting (`:771`).
- **Existing test seam:** `test/gh436-merge-cleanup.py` drives the loop through `_drive_phase5` with
  scripted `refresh_values` (`test_held_predecessor_blocks_its_hard_dependent` `:1392`,
  `test_late_hold_label_prevents_the_merge` `:1406`). `test/gh534_phase_c_tests.py::TestParityGuard`
  requires every script-owned capability row in `SKILL.md` to pin a test method.
- **Skill text:** Slow Path section `SKILL.md:59-86`; capability table and provenance table further down.

Untraced: the hosted `wave-reconcile.yml` path and the group build were not traced further than
confirming they never call the two loop veto sites with the new flag.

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
   **Decision:** the refusal applies to every PR, not only flagged ones. At the first eligibility check
   and inside `_final_eligibility_veto`, a PR whose `reviewDecision` is `CHANGES_REQUESTED` is not
   merged: logged as `changes requested`, recorded in `failed` under that reason (a real handoff, exit 3,
   not an expected skip), and its hard dependents are blocked like any other failed predecessor. A
   missing or empty field (repositories without reviews, older fixtures) is not a refusal.
2. **The flag.** `--slow-path-receipt N@<sha>` (repeatable). Parse-time refusals (`parser.error`):
   the SHA is not 40 hex; N is not in `--prs`; the `--prs` pin for N is absent or differs; `--standalone`
   is not excluded (the flag works in both modes). The parsed map is stored on `args` beside `_pins`.
3. **Receipt check, one helper** `slow_path_receipt_problem(pr_num, head, repo_path) -> str` (empty
   string means the receipt is present). It runs `gh pr view N --json comments` and requires at least
   one comment whose body contains the marker line `SHA-Bound Slow Path Receipt` and the full 40-hex
   `head`. A failed or unparsable read is a problem (fail closed), never a pass. **Decision:** the driver
   checks only marker plus head; who posted it and whether the review was good stay with the caller
   recipe and the repository's policy.
4. **Waiving the veto for a flagged PR, at both veto sites.** New helper
   `slow_path_only_hold(info) -> Optional[str]`: returns the label name when every hold-token label on
   the PR contains `slow-path` and the title carries no hold marker; otherwise `None`. At each veto site,
   when `hold_label(info)` is set and the PR is flagged: land only if `slow_path_only_hold` names a label,
   the live head equals the flag's SHA, and `slow_path_receipt_problem` is empty. Any miss keeps today's
   skip, with the reason logged (`hold: <label> (slow-path receipt: <why>)`). A flagged PR that carries no
   hold at all is refused too (`slow-path receipt given but the PR is not held`): the flag never lands a
   PR that someone un-held by hand outside the driver.
5. **No repair of a flagged PR.** In the `prep["merge_rc"] != 0` branch, a flagged PR takes the same
   handoff the standalone branch takes (conflict set printed, `failed[p] = "handoff"`), before any repair
   slot is reserved and before `resolve_ledger_conflict` is called. This is the `--no-b1` requirement,
   scoped to the flagged PR instead of a global switch. The local-merge rung stays available: it lands the
   pinned head unchanged, so the receipt still covers what lands.
6. **Clearing the hold.** The merge call is unchanged and runs with the label still on the PR. After the
   landing is counted (`_MERGED_THIS_RUN.add`), a flagged PR gets one
   `gh pr edit N --remove-label <label>`; a failure is a `log_warn` naming the label to remove by hand and
   never changes the exit code, because the PR is already merged. In a dry run the loop prints
   `[DRY RUN] PR #N: held Slow Path PR; --execute would land it under the receipt at <sha10> and remove
   '<label>' after the merge`.
7. **`SKILL.md`.** In the Slow Path section replace the universal handoff (step 6, last bullet) and the
   continuation boundary (step 7): after the receipt and the read-only readiness check, and with the
   operator's explicit `--closes` confirmation, the caller runs the ordinary dry run and then
   `--prs N@H --slow-path-receipt N@H --closes <set|none> --execute`. The caller still never removes the
   label itself and never lands a held PR without the flag. Human-Mandatory Floor and Human Baseline
   routes keep the handoff. Add the capability row (owner `script`, pinned to the new test) and the
   provenance row; add one CLI usage example.
8. **Tests, in `test/gh436-merge-cleanup.py` beside `test_late_hold_label_prevents_the_merge`.**

## Bounded Test Scope & Acceptance Checks (GH-831 Compliant)

Each check names what an unchanged driver does, so a pass cannot come from the old behaviour.

| # | Check (existing suite, new method) | Unchanged driver | Required |
|---|---|---|---|
| A1 | flagged PR, sole `hold: slow-path` label, receipt comment for the pinned head | skipped, no merge | merged once; `pr edit --remove-label` issued after the merge call, never before |
| A2 | same, but no receipt comment, or a receipt for another SHA | skipped | not merged; label never touched |
| A3 | flagged PR with a second hold label (`do-not-merge`) or a title hold marker | skipped | not merged |
| A4 | unflagged PR, `reviewDecision: CHANGES_REQUESTED` at the final refresh only | merged | not merged, exit 3 |
| A5 | flagged PR whose landing merge conflicts | B1 repair runs | handoff; `resolve_ledger_conflict` not called |
| A6 | held PR without the flag (existing tests `:1392`, `:1406`) | skipped | still skipped, unchanged assertions |
| A7 | `TestParityGuard` + `TestGh623DriveLoopDocContract` | pass | pass with the new capability row |

Red control: A1 and A4 are run once against the unmodified driver in the disposable clone and must
fail; the output is recorded under `TESTS-RESULTS/2026-12-12+GH-1903/`. Smoke (manual, recorded there):
the real CLI dry run on a live open PR number with and without the flag (main path), and the parse-time
refusal for a short SHA (adjacent path). No hosted PR is merged by the smoke.

Test non-scope: no live GitHub mutation test, no fuzzing, no new suite.

## Dependencies, Risks & Rollback

- **Risk: the `CHANGES_REQUESTED` refusal is a behaviour change for every landing.** It only ever stops a
  merge; it is the same class as the draft and hold vetoes. Called out in the PR body.
- **Risk: a repository that blocks merging on the label through a required check.** `gh pr merge` then
  fails, nothing lands and the hold stays: fail closed.
- **Risk: a receipt comment is forgeable by anyone who can comment.** Accepted and stated: the driver's
  job is binding the landing to a head and refusing without a receipt; the review's substance is the
  recipe's.
- **Rollback:** revert the PR.
- **Dependencies:** none open. #1900 is merged (`f35a08a26`).
