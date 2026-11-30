# GH-1729 smoke receipt (manual check, no suite — GH-831)

Date: 2026-11-30 · Base `373470f7bb529b7f8dd1e5f8478180563e6d8e2c` · Raw output `smoke-run.log`, script `smoke-gh1729.sh.txt` (paths shortened to `<GH-Repos>`).
Driver: this branch's `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `--primary` = the operator's maintained primary (read-only use).
This is the pre-QA walkthrough: the helpers bind to an independent open non-draft PR (#1706, head `0ece46dfb99e822f3e3e54c91ee554638d545015`), not this task's PR.
The post-publication retirement of this task's own checkouts is separate follow-up evidence (final handoff).

## Main path — start-task Step 9 verified-synthetic repro ref (`-verify` helper)

| Observation | Result |
|---|---|
| `git rev-list <PR head>..synthetic-repro-1729` | exactly the one manifest-recorded generated commit |
| Preview, helper at the PR head with that local-only ref | `PRESERVE_UNPUSHED`, "Unlanded local refs: refs/heads/synthetic-repro-1729", rc=1 (red control: the helper lingers) |
| Red control: a linked worktree has the ref checked out | `git worktree list --porcelain` showed 2 entries and the ref was untouched (rule: preserve before any state change); after a native `git worktree remove`, 1 entry |
| Revised rule: `git switch --detach --no-overwrite-ignore <PR head>`, then `git update-ref -d refs/heads/synthetic-repro-1729 <recorded SHA>` | rc=0, rc=0 |
| Fresh preview | `SAFE_REMOVE_CLONE`, "Would remove verified standalone clone", rc=0 |
| `--execute` | "Moved clone ... to Trash (~/.Trash/...)", rc=0; helper gone from the workspace, recoverable |

## Adjacent path — flywheel `jog-preserved-*` retry refs (`-gate` helper) and scratch

| Observation | Result |
|---|---|
| Ref A at merged PR #1722's fetched head | `merge-base --is-ancestor` yes; already in `origin/development` history, so the driver did not count it |
| Ref B: whitespace-only variant of that head (a retry the rule must not delete) | not an ancestor of the merged PR head nor of `origin/development`; `git cherry` printed `+`; preview `PRESERVE_UNPUSHED` naming B, rc=1 |
| Compare-and-delete of A only | rc=0; preview still `PRESERVE_UNPUSHED` naming only B, rc=1 (unproven work stays preserved) |
| B was this smoke's own manifest-recorded fixture: removed by compare-and-delete after `--no-overwrite-ignore` detach | preview `SAFE_REMOVE_CLONE`; `--execute` moved it to Trash, rc=0 |
| Scratch rule, nested checkout (negative control) | `find <dir> -name .git -print -quit` rc=0 and printed the inner `.git`: the directory is preserved in place; it was still present at the end of the check |
| Scratch rule, failed traversal (negative control) | `find` on a missing path rc=1: nonzero exit means preserve |
| Scratch rule, eligible directory | `find` rc=0, printed nothing (captured in memory): moved to Trash only after that scan |
| Nested fixture cleanup (after the rule checks) | inner checkout audited first (clean, 0 refs, 0 stashes), moved to Trash; the enclosing directory rescanned rc=0, empty; only then moved |

## Limits

- #1706 is not this task's PR, so the "evidence committed at the PR head" precondition is asserted by the fixture design, not observed.
- The 40 most recent merged PRs on this repo are merge-commit merges (their heads are ancestors of `development`), so no real squash-merged retry ref was available.
  The delete-on-ancestry path is therefore shown by its proof commands and negative controls, not by a driver flip from preserved to retired for a MERGED-PR-only ancestor.
- The `--no-overwrite-ignore` refusal on an ignored-file collision was not reproduced; it rests on git's documented flag and Jog's own use of it (`utils/py/jog_run.py` `_jog_align_target`).
- A MERGED PR whose head branch is deleted, the checkpoint clone and the landing clone were not driven; they follow the unchanged start-task Step 9 independent verified-Trash bullet.
- Nothing here touched the primary working tree, peers, or any path outside the two named helpers and one scratch directory.

Verdict: both helpers retired to recoverable Trash through the real driver; unproven refs stayed preserved; no manual recursive remover, force flag or `git branch -D` was used.
