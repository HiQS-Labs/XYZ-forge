---
gh_issue: 1876
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1876
title: "merge-cleanup: post-merge wave_reconcile ignores --integration-branch, so main-trunk consumers need hand cleanup every batch"
status: Captured (1-INBOX)
created: 2026-12-07
updated: 2026-12-07
owner: claude
doc_type: bug
complexity: 1
risk: 2
effort: 1
phases: 1
non_goals:
  - Make wave_reconcile catch-up, qualification, promotion or pre-merge flows branch-agnostic
  - Change any consumer's hosted wave-reconcile workflow
  - Add new tests or suites (GH-831)
goal: >
  A merge-cleanup batch run with --integration-branch main on a repository with the XYZ overlay
  completes its post-merge reconcile without hand cleanup, and Forge's development default is unchanged.
---

# GH-1876: merge-cleanup post-merge reconcile honours --integration-branch

## Observed problem

A consumer repository whose trunk is `main` reports that every `/merge-cleanup` batch needs hand
cleanup (four merge-batch issues over 53 days), citing `merge_cleanup.py:1980`.

Recon on `origin/development` @ `20bbce53d`:

- `merge_cleanup.py` accepts `--integration-branch` (default `development`) and threads it through
  landing clones, fast-forward, hosted-reconcile lookup and the Phase-5 push.
- `run_local_wave_reconcile()` (`merge_cleanup.py:1817`) runs `wave_reconcile.py --root R --pr N`
  without `--base`. It is the only caller that drops the branch.
- `wave_reconcile.py --base` defaults to `development`. On a `main` primary,
  `check_current_branch` exits 3 ("Active branch is 'main', but post-merge reconciliation requires
  'development'"); if skipped, the PR base check (~line 2949) exits 4. `run_post_merge_reconcile`
  returns False and the batch stops.
- The plain `--pr` path of `wave_reconcile.py` already uses `args.base` for the branch check, pull
  and PR base check. Its help text still says PR flows are development-only.
- `reconcile_changelog()` (`wave_reconcile.py:2257`) skips any PR whose base is not the literal
  `development`, so `CHANGELOG_WRITES=landing` silently writes nothing on a `main` trunk.
- `default_mode_preflight()` (`merge_cleanup.py:1980`) warns that post-merge `wave_reconcile.py`
  is development-only; after the fix that line is false.

Untraced: `changelog_catchup_candidates` and the catch-up/qualify paths (development-only by
design; merge-cleanup never calls them).

## Rating (2026-12-07)

`rated 70/80/50/90` (pri/sev/appeal/effort). Severity: every batch on a `main`-trunk consumer
stops at the governed reconcile step, which blocks work but is recoverable by hand. Recurrence:
four batch issues in 53 days as reported by the consumer (not independently counted here; no
same-class Forge issues in the last 28 days). Appeal neutral. Effort: about five lines in two
existing files.

## Preflight bet check

- Outcome: a main-trunk consumer's merge batch completes reconciliation with no hand fix.
- Smallest bet: forward the branch merge-cleanup already has to the reconciler it already calls.
- Rejected alternative: tell consumers to pass `--standalone`. It skips the RELEASES ledger gate and
  reconcile entirely, so the consumer loses governance instead of getting it.
- Rollback: revert one commit; Forge's default path receives `--base development`, which equals today's default.

## Plan

1. `merge_cleanup.py`: `run_local_wave_reconcile(pr_num, repo_path, integration_branch="development")`
   appends `--base <integration_branch>`; `run_post_merge_reconcile` passes its `integration_branch`.
2. `wave_reconcile.py`: `reconcile_changelog(..., base="development")` compares `baseRefName` to
   `base`; the `--pr` caller passes `args.base`. Fix the `--base` help text to say the plain
   `--pr` and `--commit` paths honour it, and catch-up/qualification stay development-only.
3. `merge_cleanup.py:1980`: remove the stale development-only preflight line.
4. `skills/2-daily/merge-cleanup/SKILL.md:451`: the documented local reconcile command becomes
   `wave_reconcile.py --pr <PR_NUM> --base <integration branch>`.

## Verification

- Focused: existing merge-cleanup and wave_reconcile suites (`bash test/<suite>.sh`).
- Manual check (GH-831, `TESTS-RESULTS/2026-12-07+GH-1876/`): in a throwaway repo whose branch is
  `main`, run `wave_reconcile.py --root R --pr N --base main --dry-run --skip-pull --offline <manifest>`
  and `--base development` on the same repo. Red control: without `--base`, the branch check exits 3.
  Main path: `--base main` passes the branch check. Adjacent path: Forge default `development` unchanged.
- Final gate per the changed-path classifier.

## Lessons Learned

(filled at handoff)
