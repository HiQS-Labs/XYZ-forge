---
gh_issue: 1726
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1726
title: "Prune merged-PR merge-cleanup scratch safely (#1578) and stop gh388 rtl-wt test worktree leaks"
status: "In progress (2-WORKING — plan QA Approved in round 4; implemented; final QA, gate and PR next)"
created: 2026-11-30
updated: 2026-11-30
owner: start-task (Part 1 of 2)
doc_type: bugfix
effort: 3
complexity: 3
risk: 3
phases: 1
goal: >
  merge_cleanup.py prunes retained landing scratch for PRs proven merged without ever deleting a
  clone that holds commits no remote has (#1578), and test/gh388-run-log-durability.sh leaves no
  rtl-wt.* worktree, .seedsig, or sibling temp entry outside its own $WORK. Zero SKILL.md edits.
---

# GH-1726 · Merged-aware scratch pruning + gh388 temp leak

Also closes #1578 (same function, same safety gap).

## Status

| What was just completed | What's next |
|---|---|
| Plan QA Approved (round 4, operator-authorized confirmation of the two revised items); implemented; gh436 241 OK, gh388 25/25 with empty outer TMPDIR, 32/32 manual controls (base 5/32). Evidence: `TESTS-RESULTS/2026-11-30+GH-1726/`. | Final relay QA, full gate in a `-gate` clone, ready PR. |

## Acceptance

- [x] **Merged fast path.** A retained `merge-cleanup-*` holder's `pr-<N>-<sha8>-*` child is pruned even inside `keep=3` and under the 1 h floor only when ALL hold: N was merged AND reconciled successfully in this process (overlay mode only, never `--standalone`: the landing loop's `reconciled_prs` set, filled at both completion points, or a successful `--reconcile-pr N`); the child's `origin` and the primary's `origin` both pass the strict canonical-GitHub check (`scan_clones.canonical_github_slug`, the anchored regex now inlined in `published_pr_head`, extracted unchanged) and yield the same owner/repo; live `refresh_pr(N)` is `MERGED`, its returned `url` equals `https://github.com/<slug>/pull/<N>` exactly (case-folded), as `published_pr_head` already requires, base == integration branch, its `mergeCommit` is an ancestor of the primary's `origin/<branch>`, and its full `headRefOid` equals the child's full `HEAD` (the folder name only supplies N); the holder passes today's open-handle check; and the child passes the shared `_scratch_keep_reason`. Anything else (unmerged, unreconciled, other repo, lookup failure, stale branch, `verify-*`, `merge-check-*`) gets today's `keep`/age treatment, unchanged.
- [x] **#1578 keep (landing clones only).** For `pr-*/repo` landing clones and `verify-*` clones, `_scratch_keep_reason` keeps a clone whose HEAD or any local branch holds a commit reachable from no remote-tracking ref, inside and outside `keep=3`; a git error keeps; a fully published idle clone is still pruned. A `verify-*` clone's local branches get the same probe; its HEAD may be judged published only by a present sibling `pr-*/repo` in the same holder whose remote-tracking refs contain that exact OID's history, otherwise it is kept (also when removed directly, and when it is the holder's only clone). `merge-check-*` clones (whose `origin` is the local primary) keep today's policy. A new landing clone records its fetched PR head as a remote-tracking ref so a fork PR's detached head counts as published; no folder-name evidence anywhere.
- [x] Dry run still prunes nothing (GH-1626); `lsof`, dirty/untracked/stash/linked-worktree and tool-shape guards unchanged.
- [x] **gh388.** With a dedicated empty outer `TMPDIR`, the suite exits 0 and the outer dir is empty afterwards (no `rtl-wt.*`, `.seedsig`, `claude-turn-shadow.*`, `marathon-adjudicated.*`); red on base, green after; a planted entry of each family makes the leak check fail.
- [x] Zero `SKILL.md` edits.

## Recon note

- **Base:** `origin/development` e71aacd0d (2026-11-30).
- **Prior art (prior_art_recon.py):** #1651 (GH-1626, dry run skips prune), #1629 (GH-1625, suite temp dir), #1490/GH-1475 (introduced pruning). None implement #1578 or merged-aware pruning; #1578 and #1726 both OPEN. Confirmed not already fixed.
- **Prune seam:** `_scratch_keep_reason` (`merge_cleanup.py:308`) checks lsof, untracked, stash, dirty-outside-MERGE_HEAD, linked worktrees; it never asks whether HEAD/local branches are published. `_remove_own_scratch` (`:336`) is the only deleter. `prune_retained_scratch` (`:390`) has no knowledge of PR state: it keeps the newest `MERGE_CLEANUP_KEEP_WORKDIRS` (3) holders and anything under `SCRATCH_MIN_AGE_S`. Called only from the landing `finally` (`:2866`, not on dry run) with `current=workdir`; `--reconcile-pr` (`:3217`) never prunes.
- **Clone shape:** `prepare_landing_clone` (`:1117`) makes `<holder>/pr-<N>-<headsha8>-<rand8>/repo` from the origin URL, fetches the PR head, checks it out detached, then `merge --no-ff --no-commit origin/<branch>`. So the detached HEAD is the PR head, which GitHub holds as `pull/N/head` but remote-tracking refs may not (the #1578 care point). `validate_head_in_second_clone` makes `<holder>/verify-<sha8>`. `run_isolated_check` makes `merge-check-*/repo`, a `--no-local` clone of primary.
- **Default merge strategy is squash** (`--strategy` help), so a merged PR's head is generally NOT an ancestor of `origin/<integration>`; proof of "merged" must come from GitHub PR state, with the merge commit checked reachable from the primary's `origin/<integration>`.
- **Existing helper reused:** `refresh_pr(n, repo)` (`:590`) already returns `state`, `baseRefName`, `mergeCommit`.
- **Test leak (red, reproduced):** `env TMPDIR=<empty dir> bash test/gh388-run-log-durability.sh` passes 25/25 and leaves `rtl-wt.MNEWPY/`, `rtl-wt.MNEWPY.seedsig`, `claude-turn-shadow.*`, `marathon-adjudicated.*` in that dir. `_setup.sh` only removes `$WORK`. Parts C and D launch real turns under the inherited `TMPDIR`; `rtl_worktree_begin` (`relay-turn-lib.sh:778`) roots the worktree at `${TMPDIR:-/tmp}` unless it falls inside `RTL_ROOT` (`$A`), then relocates to `$A/.git/rtl-worktrees`. A `$WORK/rtl-tmp` sibling of `$A` avoids that relocation.
- **Sibling audit:** the other tests that `kill` mid-flight (gh371, gh478, gh518, gh528, agent-chorus-bridge) each left their isolated `TMPDIR` empty. Only gh388 leaks. `gh534_phase_a_tests.py` is Python and not shell-driven here; not run.
- **Untraced:** full `validate.sh` tree for other `rtl-wt` leakers (will be observed in the gate clone's temp dir).

## Plan (smallest change, existing subsystems only) — revised after plan QA round 1

1. `_scratch_keep_reason` (existing): for each clone the existing glob finds whose folder is `pr-*/repo` or `verify-*`, probe `git rev-list --max-count=1 --branches --not --remotes` (any output or a git error keeps) and `git rev-list --max-count=1 HEAD --not --remotes`. A non-empty HEAD probe in a `verify-*` clone is cleared only if some sibling `<holder>/pr-*/repo` answers `git rev-list --max-count=1 <exact HEAD oid> --not --remotes` with empty output and exit 0 (the repair was pushed there); otherwise it keeps. `merge-check-*` clones are skipped (existing policy). No folder-name evidence.
2. `prepare_landing_clone` (`:1152`): fetch the PR head as `pull/N/head:refs/remotes/origin/pull/N/head` so the detached head is a real remote-tracking ref (the existing branch-name fallback is unchanged). Clones made before this change that hold a fork-PR head stay kept; they age out with the temp dir.
3. `prune_retained_scratch(current=None, primary_repo=None, integration_branch=None, reconciled=())`. With `primary_repo` and a non-empty `reconciled`, before the existing keep/age loop and only after the existing process, owner, current and tool-shape filters: if `inspect_open_handles(holder)` is verified idle, then for each `pr-<N>-<sha8>-<rand>` child with N in `reconciled` apply the Acceptance conditions (strict slug equality for child and primary origins; one `refresh_pr` per N, its `url` compared exactly with `https://github.com/<slug>/pull/<N>`; one `git merge-base --is-ancestor` of the merge commit; full-HEAD equality), then `_remove_own_scratch(child, f"pr-{N}-", root=holder)`; an emptied holder is removed with `rmdir`. Everything else falls through to the unchanged loop.
4. Wire: in `_land_prs_loop` keep a local `reconciled_prs` set (independent of the optional `track`), filled only when not `standalone`, at the two points where reconciliation completes: the non-intermediate branch beside `track["reconciled"].update(deferred_sync_prs | {p_num})` and the batch finalizer after its sync commit succeeds (`deferred_sync_prs`). The `finally` passes it with `primary_repo` and `branch`. `--reconcile-pr` passes `{N}` after `commit_and_push_phase5_writes` succeeds and before the QA-pending return. Both stay behind `not dry_run`; the `current=workdir` exclusion is unchanged. The exit-3 release of `landed_scratch` (`finally`) checks and removes a PR's `verify-*` entry BEFORE its `pr-*` landing child, so the sibling that proves a pushed repair is still present when the verify clone is judged; the whole-holder clean path already scans both together.
5. `test/gh388-run-log-durability.sh`: before Part C, `mkdir -p "$WORK/rtl-tmp"; export TMPDIR="$WORK/rtl-tmp"` (Parts A/B unchanged), (fixture correction only; the leak assertions live in the manual evidence).
6. Evidence only (GH-831, no new test file, no new gh436 class): `TESTS-RESULTS/2026-11-30+GH-1726/` holds a manual fixture script run on base (red) and on the fix (green) with `provenance.jsonl`: merged fast path vs. cross-repo same-N, failed-reconcile, head-mismatch, holder-cwd-occupied controls; #1578 matrix (unpublished repair kept inside/outside keep=3; refused-push verify clone as sole holder kept; published verify HEAD plus an independent never-pushed branch kept, also through the direct deleter; same R after a successful push eligible in landing and verify clones; fully published holder still pruned; git error keeps; stale-tracking-ref and local-source check-clone cases recorded as known limits), plus the round-1 holder-cwd probe (exit 1 on base: holder process invisible to a child-only check) and a pruner replay proving the holder and child survive; and the gh388 outer-dir check with a planted entry per leak family. Existing suites run unchanged: `test/gh436-merge-cleanup.sh`, `test/gh388-run-log-durability.sh`.

**Non-goals:** SKILL.md edits (Part 2); changes to keep count, age floor, lsof or tool-shape rules; fast-pathing `merge-check-*`/`verify-*` or older runs' PRs not reconciled in this process; live remote queries for stale tracking refs (a commit once pushed and later rewritten away is not the #1578 never-pushed case); guarding `merge-check-*` clones, whose tracked `origin` is the local primary; new test files, a new gh436 class, or `validate.sh` entries.

**Preflight Bet Check:** *Outcome:* merged, reconciled PR scratch stops pinning ~1 GiB; no unpublished repair is lost; the gate stops leaving temp worktrees. *Smallest bet:* above. *Rejected:* lowering `keep`; a folder-name exemption for the PR head (reviewer showed it forgeable and a number-only PR key crosses repositories); a global `_setup.sh` TMPDIR change. *Rollback:* revert the PR; behavior returns to GH-1475 pruning.

## Rating rationale

Per-issue rows, both written via `roadmap pickup` on 2026-11-30: #1726 `rated 55/60/50/60` (sum 225); #1578 `rated 55/70/50/60` (sum 235, severity raised because it is the irreversible-loss path). Both point at this doc.

- Severity 60: #1578 can delete an unpushed repair (rare, irreversible); the leak costs ~1 GiB of disk and /tmp litter per run, recoverable by hand.
- Priority 55: the leak recurs on every gate run; the data-loss path is latent. Recurrence window 2026-11-16..11-30 vs prior 14 days: same-area issues #1625, #1626 (closed) plus #1578 (open since 2026-11-21); counts are issue evidence only, trend otherwise unknown.
- Appeal 50: neutral (no operator score supplied).
- Effort 60: two functions plus a launch-env change and evidence.

## Lessons Learned

NO_ENTRY pending final review.
