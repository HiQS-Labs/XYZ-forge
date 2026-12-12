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
| Ref A at merged PR #1722's fetched head | exact-ancestry rule passed (ancestor of the fetched MERGED PR head, sole worktree, not checked out) → compare-and-delete; it was already in `origin/development` history (merge-commit repo), so the driver had not counted it |
| Ref B: whitespace-only variant of that head (a retry the rule must not delete) | not an ancestor of the merged PR head nor of `origin/development`; `git cherry` printed `+`; preview `PRESERVE_UNPUSHED` naming B, rc=1 |
| Rule applied to B | `PRESERVED ...: not an ancestor of the fetched MERGED PR head`; B untouched; preview still `PRESERVE_UNPUSHED` naming only B, rc=1 |
| FIXTURE CLEANUP (not the rule): B was this smoke's own recorded fixture; guarded `--no-overwrite-ignore` detach, then delete | preview `SAFE_REMOVE_CLONE`; `--execute` moved it to Trash, rc=0 |
| Scratch rule (1): traversal fails (missing path) | `find` rc=1 → `PRESERVED ... scan failed`, nothing moved |
| Scratch rule (2): nested checkout holding a local-only commit | enclosing scan found the inner `.git` → preserved; inner audit `refs=1`, `rev-parse` rc=0 (born) → `PRESERVED ... HEAD has commits (unique or unverified)`; both paths still in place afterwards |
| Scratch rule (3): nested clean checkout | enclosing preserved; inner audited (every query succeeded; symbolic HEAD `refs/heads/main`, `rev-parse --verify -q HEAD` rc=1 = unborn, no refs, 0 stashes, 1 worktree) and moved to Trash; enclosing rescanned rc=0 empty and only then moved |
| Scratch rule (4): eligible scratch | `find` rc=0, empty → moved to Trash |

## Limits

- #1706 is not this task's PR, so the "evidence committed at the PR head" precondition is asserted by the fixture design, not observed.
- The 40 most recent merged PRs on this repo are merge-commit merges (their heads are ancestors of `development`), so no real squash-merged retry ref was available.
  The delete-on-ancestry path is therefore shown by its proof commands and negative controls, not by a driver flip from preserved to retired for a MERGED-PR-only ancestor.
- Scratch allocation failure (`mktemp`), a failed fetch or a head mismatch stop the script before any fixture write or ref mutation; those branches were coded but not fault-injected. The H2 fixture shows the ancestry and attachment checks only; the reconciliation prerequisite was not observed.
- Query-failure branches (a failed `git` query, a partial worktree listing, a `symbolic-ref` error) are coded to preserve but were not fault-injected; only their success paths and the negative state controls ran.
- The publication-clone route (no PR; HEAD and refs ancestors of fetched `origin/development`) was not driven.
- The `--no-overwrite-ignore` refusal on an ignored-file collision was not reproduced; it rests on git's documented flag and Jog's own use of it (`utils/py/jog_run.py` `_jog_align_target`).
- A MERGED PR whose head branch is deleted, the checkpoint clone and the landing clone were not driven; they follow the unchanged start-task Step 9 independent verified-Trash bullet.
- Nothing here touched the primary working tree, peers, or any path outside the two named helpers and one scratch directory.

Verdict: both helpers retired to recoverable Trash through the real driver; unproven refs stayed preserved; no manual recursive remover, force flag or `git branch -D` was used.
