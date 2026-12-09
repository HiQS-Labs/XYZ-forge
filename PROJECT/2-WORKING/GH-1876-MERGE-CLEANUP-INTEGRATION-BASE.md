---
gh_issue: 1876
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1876
title: "merge-cleanup: post-merge wave_reconcile ignores --integration-branch, so main-trunk consumers need hand cleanup every batch"
status: in-progress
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

## Status

| What was just completed | What's next |
|---|---|
| Plan QA and final QA approved (Codex, r4 each); full gate 408/408; PR #1877 open against `development`, merged with `origin/development` (ledger union with GH-1874). | Merge PR #1877 (operator); consumers that run the writer from `.xyz/` re-vendor after merge. |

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

## Plan (revised after plan QA round 1)

1. `merge_cleanup.py`: `run_local_wave_reconcile(pr_num, repo_path, integration_branch="development")`
   appends `--base <integration_branch>`; `run_post_merge_reconcile` passes its `integration_branch`
   (both entry points, batch ~3124 and `--reconcile-pr` ~3655, already supply it).
2. `wave_reconcile.py`:
   - `reconcile_changelog(..., base="development")` compares `baseRefName` to `base`; the plain
     post-merge caller (~3083) passes `args.base`.
   - `fetch_pr_metadata(..., base="development")`: the dry-run synthetic fallback (~449) uses `base`
     instead of the literal; the plain loop (~2936) passes `args.base`. Live/offline metadata keeps
     GitHub's base, so a mismatched real PR still exits 4.
   - `--base` help text: the plain `--pr` and `--commit` paths honour it; catch-up, qualification and
     promotion stay development-only.
3. `merge_cleanup.py`: remove the stale preflight line (~1980) and the now-unused `integration`
   parameter of `default_mode_preflight` (~1970), its caller (~3492), and the registered fixture
   call `test/gh436-merge-cleanup.py:1917` (`mc.default_mode_preflight(clone)`).
4. Docs: `skills/2-daily/merge-cleanup/SKILL.md` ~52 and ~54 (drop the development-only failure
   statement), ~451 and ~454 (local command gains `--base <integration branch>`);
   `skills/2-daily/merge-cleanup/STANDALONE.md` ~17 (default mode: any integration branch).
   State that a consumer needs both the corrected driver and the corrected writer at the resolved
   location: the writer is taken from the host checkout, then its `.xyz/` overlay
   (`ledger_merge.py:262-272`), so a stale vendored `wave_reconcile.py` must be re-vendored.
5. Existing fixture `test/gh645-merge-cleanup-xyz-tools.sh`: accept `--base` in the stub's known
   flags and assert the default call carries `--base development` (no new test method, file or
   registry entry).

## Verification

- Focused (existing suites): `bash test/gh645-merge-cleanup-xyz-tools.sh`, `bash test/gh436-merge-cleanup.sh`, plus the existing
  merge-cleanup and wave_reconcile suites the classifier selects.
- Manual smoke (GH-831, `TESTS-RESULTS/2026-12-07+GH-1876/`), in a throwaway repo:
  - **Caller (red/green):** call `run_post_merge_reconcile(7, repo, integration_branch="main",
    dry_run=False)` against a `.xyz/` stub writer that records argv. Required: argv contains
    `--root <repo> --pr 7 --base main`. Red control: the unchanged caller records no `--base`.
  - **Writer, changelog (red/green):** a `main` checkout, `CHANGELOG_WRITES=landing` and
    `CHANGELOG_CUTOVER=2026-12-06T00:00:00Z` (PR merged after it), offline
    manifest with one merged PR, base `main`, a 40-hex merge OID, no prior marker; run
    `wave_reconcile.py --pr N --base main --dry-run --offline M --skip-pull`. Required: exit 0 and
    `Dry-run: would prepend 1 entry/entries to CHANGELOG.md`. Red control: unchanged writer prints
    `no new entries to write`.
  - **Writer, synthetic preview:** `--pr 7 --base main --dry-run` with a `gh` stub that fails only
    `gh pr view 7` and returns `{"state":"OPEN"}` for `gh issue view 7 --json state`. Required: exit 0
    and the synthetic-preview message; red control: unchanged writer exits 4. Offline metadata with
    base `development` under `--base main` still exits 4.
  - Writer smokes use the downstream tool setup of `test/gh358-wave-reconcile-vendored-paths.sh:39-69`
    so later dry-run steps do not fail after the preview line.
  - **Adjacent/default:** omitted `--base` on a `main` checkout still exits 3; the default run on a
    `development` checkout is unchanged.
- Final gate per the changed-path classifier.

Overlay note: merge-cleanup resolves `releases_app.py` through `tool_path` (host, then `.xyz/`) and
runs it with the consumer checkout as CWD (`merge_cleanup.py:2166-2169`); its Phase-5 `issue-doc-sync`
runs only when the host-root `utils/pdda/pdda.sh` exists (`:2176-2182`, `:3177-3182`); the writer's own
PDDA gate resolves overlay tools (`wave_reconcile.py:2493-2502`). None depends on the branch; all are
out of scope.

## Lessons Learned

(filled at handoff)
