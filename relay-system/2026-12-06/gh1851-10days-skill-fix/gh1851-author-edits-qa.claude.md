VERDICT: APPROVE
CRITICAL: none
SHOULD: none
NIT: none

1. Step 2 gotcha: right. `grep_present` is "landed" when the pattern is gone and "blocked" when the file is missing (`swarm_preflight.py:271-277`). `grep_absent` is "landed" only when the pattern matches (`:278-282`).
2. Before Step 4: right. `target_root = args.target_root or root` (`:1442`), and the live run writes `rc_obj["freshness"]` to `freshness.json` (`:2071`). `evaluated_ref_commit` is set at `:395`. I didn't open the code that builds the temporary worktree, so "as that ref resolves in the tree being checked" rests on the `target_root` lines alone. A failed `--ff-only` does mean the local branch has commits the remote lacks.
3. Acceptance note: right. Section mode ("acceptance-section") applies only when an Acceptance heading exists, and the default is "whole-document" (`:838-845`).
4. New capture status: right. It matches `PDDA.md:280`, `Proposed (1-INBOX — not yet active)`.
5. Gate with `env` first: right. `g0` is `env` with no path separator, so it takes the `shutil.which` branch (`:1877`) and the script is never checked.
6. Step 5: right. The planner's dry-run is `bash $SWARM_PREFLIGHT --project-doc <docRel> --dry-run` with no `--target-root` (`_marathon_plan.py:1301`). It surfaces only an exit code (`:1311-1333`), not the commit.

RECOMMENDATION: Approve. I found nothing in the six passages that is false, incomplete or unsafe to follow.
