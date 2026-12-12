# Parked 2026-12-05: findings from the GH-1851 prepare-only sweep

Incidental to the sweep itself. Each is sourced, outside that run's scope, and has a next check or
decision. None blocks the preparation PR. Observed by the orchestrator session; items 1 and 2 were
raised by the independent review of that change.

1. **Preflight hands inferred covering tests and helpers to the builder lane as writable paths.**
   - Evidence: `expand_effective_artifacts` in `utils/py/swarm_preflight.py`; 131 inferred paths
     added to 81 declared across 20 contracts, listed per capture in
     `TESTS-RESULTS/2026-12-05+GH-1851/effective-scope.tsv` (GH-1631: 54, GH-1834: 20, GH-1723: 18).
   - Why outside scope: existing harness behavior (GH-55, GH-137), and changing it is a code change
     with its own blast radius.
   - Decision: trim each lane to its reviewed artifact list, or accept the inference. Needed before
     any lane fires from the GH-1851 contracts.
2. **A `grep_absent` fix probe pins the fix's wording by construction.** It reads fixed only when
   chosen words appear, so a correct fix worded differently reads as "not done". Twelve first-draft
   contracts used one.
   - Evidence: round-1 review finding 2, `relay-system/2026-12-05/gh1851-10days-prepare/`.
   - Next check: whether `/10days`, Conveyor and the capture writers should steer authors to bug
     markers, behavioral probes and required receipts, and whether a contract lint is worth its cost.
3. **The Claude consult lane stops at its dollar cap on a review of this size.** 0.61 USD at 18 turns
   against the `CLAUDE_MAX_BUDGET` default of 0.50 (`utils/py/consult.py`), after an earlier attempt
   died at the idle threshold.
   - Evidence: `relay-system/2026-12-05/gh1851-10days-prepare/gh1851-prepare-review.claude.md`.
   - Decision: the cap is the operator's spend setting. Leave it, or raise it for large reviews.
4. **The `/10days` skill names a command that does not exist.** Step 2 says
   `releases_app.py roadmap show <N>`; the CLI has no `show` subcommand (exit 2 on all 84 lookups).
   - Next check: correct the skill text to `roadmap list --json` joined locally.
5. **Two documents disagree on where a prepared capture lives.** `/10days` Step 4 writes to
   `2-WORKING`; PDDA reserves that folder for work that has started and keeps a prepared capture in
   `1-INBOX`. The sweep followed PDDA.
6. **The ledger files carry home-directory strings, in a public repository.** Six in `releases.sql`
   (and the matching rows in `releases.db`), in old queue failure reasons on `development` since
   2026-11-04. Not introduced by the sweep.
   - Next check: scrub them at the next ledger regeneration, and keep failure reasons free of
     absolute paths.
7. **Delivered issues stay open and the ledger does not notice.** #1664, #1812 and #1821 each have a
   merged PR and a ledger row that still reads "In progress".
8. **A ledger row can point at the wrong folder for its doc.** The row for #977 names
   `PROJECT/1-INBOX/...` while the doc sits in `2-WORKING`.
9. **Preflight reads a contract's probes at the local `target.ref`, not in the checkout.**
   `utils/py/swarm_preflight.py` adds a temporary worktree at that ref's commit and evaluates there.
   When the local branch is behind the remote, the dry-run describes an older tree and says so only in
   `freshness.evaluated_ref_commit`. In this run the clone's `development` was 28 commits behind while
   the dry-runs for the first three revisions were taken, so they describe the preparation base. They
   were run again at the tip before publication (RC16, `TESTS-RESULTS/2026-12-05+GH-1851/red-controls.txt`).
   - Next check: have the dry-run refuse, or print a loud warning, when the local ref is behind its
     upstream.
10. **The marathon planner's own dry-run is not bound to the sweep clone.** Step 5 of `/10days`
    now passes `QUEUE_PLAN_ROOT`, which binds the planner's roadmap and output folder. The
    planner's delegated dry-run still calls `swarm-preflight.sh --project-doc <relative capture>
    --dry-run` with no `--target-root` (`utils/py/_marathon_plan.py`, the `subprocess.run` near
    line 1301), so it resolves the capture and the probe tree against the clone the planner
    lives in. The skill routes around it: run the swept clone's own copy of the planner.
   - Evidence: round 3 of the review of the skill fix,
     `relay-system/2026-12-05/gh1851-10days-skill-fix/gh1851-skill-fix-review-r3.codex.md`.
   - Next check: pass an absolute capture and `--target-root` in that call. A harness change,
     with its own gate and review.
