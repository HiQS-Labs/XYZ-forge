---
gh_issue: 1726
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1726
title: "Prune merged-PR merge-cleanup scratch safely (#1578) and stop gh388 /tmp/rtl-wt.* test worktree leaks"
status: "In progress (2-WORKING — plan QA pending)"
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
| Fresh clone, intake, recon, both leaks reproduced (red) on `origin/development` e71aacd0d, plan drafted. | Independent plan QA (Codex relay), then implement, focused suites, smoke, final relay QA, gate, ready PR. |

## Acceptance

- [ ] A retained `merge-cleanup-*` holder whose `pr-<N>-<sha8>-*` child is a PR proven MERGED and reconciled on `origin/<integration>` is pruned even inside `keep=3` and under the 1 h floor; an unmerged/failed one is untouched.
- [ ] A retained clone whose HEAD or any local branch has a commit no remote ref contains (and that is not the landed PR head) is kept, inside and outside `keep=3` (#1578); an otherwise identical fully published holder is still pruned (not immortal).
- [ ] `--reconcile-pr` and the landing `finally` pass the primary + integration branch so the merged children are pruned; dry run still prunes nothing (GH-1626).
- [ ] `lsof`, dirty/untracked/stash/linked-worktree, and tool-shape guards unchanged.
- [ ] `test/gh388-run-log-durability.sh` leaves zero `rtl-wt.*`, `.seedsig`, `claude-turn-shadow.*`, `marathon-adjudicated.*` entries in the inherited temp dir; red before, green after.
- [ ] Zero `SKILL.md` edits.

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

## Plan (smallest change, existing subsystems only)

1. `_scratch_keep_reason`: per clone found by the existing glob, add one `git rev-list --max-count=1 HEAD --branches --not --remotes [<pr-head>]` probe (pr-head = the dir's `pr-<N>-<sha8>` prefix resolved with `rev-parse` when the clone sits in such a child). Any output, or a git error, returns a keep reason ("unpublished commits in …"). This is the existing function and existing keep-reason path (#1578's ask), no second cleanup system.
2. `prune_retained_scratch(current=None, primary_repo=None, integration_branch=None)`: when primary and branch are given, before the existing keep/age loop, for each tool-shaped `merge-cleanup-*` holder and each `pr-<N>-<sha8>-<rand8>` child: if PR N is proven merged (cached per N: `refresh_pr` state MERGED, base == branch, merge commit an ancestor of the primary's `origin/<branch>`), remove the child with the existing `_remove_own_scratch(child, f"pr-{N}-", root=holder)`; then remove a holder left empty. No age or keep floor for merged children. Unmerged/unknown PRs, `verify-*`, `merge-check-*`, and any lookup failure fall through to today's logic unchanged.
3. Wire: the landing `finally` and the `--reconcile-pr` success path (not dry run) pass `primary_repo` and `integration_branch`.
4. `test/gh388-run-log-durability.sh`: before Part C's launch, `mkdir -p "$WORK/rtl-tmp"` and `export TMPDIR="$WORK/rtl-tmp"`; add a short end-of-file assertion that the scope is `$WORK`-owned and that the inherited temp dir gained no `rtl-wt.*`/`.seedsig` entries during the run.
5. Evidence under `TESTS-RESULTS/2026-11-30+GH-1726/`: red-before and green-after logs for both leaks, a #1578 keep/prune matrix, and a smoke of the real `prune_retained_scratch` on fixture holders.

**Non-goals:** SKILL.md edits (Part 2), changes to keep count / age floor / lsof / tool-shape rules, pruning `merge-check-*` or `verify-*` by merge state, GitHub queries when no primary is given, new suites or `validate.sh` entries (GH-831).

**Tests (GH-831 position):** no new test file or registry entry. Pinned-behavior cases are added as one small class to the existing `test/gh436-merge-cleanup.py` and one assertion block to the existing `test/gh388-run-log-durability.sh`, plus retained red/green receipts. Plan QA is asked to rule on this.

**Preflight Bet Check:** *Outcome:* retained merged-PR scratch stops pinning ~1 GiB, with no loss of unpublished repair work, and the gate stops leaving temp worktrees. *Smallest bet:* above; *not built:* pruning by age alone, a new cleanup tool, per-test TMPDIR plumbing in `_setup.sh`. *Rejected:* lowering `keep` (does not prove merge, still immortal-ish), scoping `TMPDIR` globally in `_setup.sh` (changes every suite's temp semantics for one leaker). *Rollback:* revert the PR; behavior returns to GH-1475 pruning.

## Rating rationale

Per-issue rows, both written via `roadmap pickup` on 2026-11-30: #1726 `rated 55/60/50/60` (sum 225); #1578 `rated 55/70/50/60` (sum 235, severity raised because it is the irreversible-loss path). Both point at this doc.

- Severity 60: #1578 can delete an unpushed repair (rare, irreversible); the leak costs ~1 GiB of disk and /tmp litter per run, recoverable by hand.
- Priority 55: the leak recurs on every gate run; the data-loss path is latent. Recurrence window 2026-11-16..11-30 vs prior 14 days: same-area issues #1625, #1626 (closed) plus #1578 (open since 2026-11-21); counts are issue evidence only, trend otherwise unknown.
- Appeal 50: neutral (no operator score supplied).
- Effort 60: two functions plus a launch-env change and evidence.

## Lessons Learned

NO_ENTRY pending final review.
