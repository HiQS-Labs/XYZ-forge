---
Goal: Final QA — GH-1891 planner bulk GitHub state lookup (implementation + evidence)
Date: 2026-12-08
NEXT: Reviewer
STATUS: Open
---

# Context

Final review of https://github.com/HiQS-Labs/XYZ-forge/issues/1891 before qualification and PR.
Branch `fix/XYZ-forge-gh1891-reconcile-gh-fanout-2026-12-08`, base `development@010f39c80`.
Review the diff with `git diff 010f39c80..HEAD`.

**Files to read:**
- the plan: `PROJECT/2-WORKING/GH-1891-RECONCILE-GH-FANOUT.md`, Approved in `relay-system/2026-12-08/gh1891-plan.codex.md`;
- the code change: `utils/py/_marathon_plan.py` (`_resolve_gh`, `_gh_state`);
- the evidence: `TESTS-RESULTS/2026-12-08+GH-1891/README.md`, `provenance.jsonl`, and the manual-check script `check_gh1891.py`.

**Operational envelope.** A local developer CLI. The code change is about 19 lines in one function. This repo forbids new tests (`AGENTS.md`, GH-831): verification is the existing suites plus manual checks under `TESTS-RESULTS/`. Grade against the approved plan and its non-goals. Do not ask for a cache, parallelism or ledger redesign; the ledger redesign is #1892.

## Step A — paraphrase first (GH-1414)

Read ONLY the plan and the diff summary first, then write:
- **What this proposes**
- **How the existing system works, per this document**
- **What it's not**

## Step B — source-backed validation

1. Does the code match plan steps 1–3 exactly? Check each:
   - a private map that never touches `GH_STATE`;
   - a lazy single bulk read;
   - a fallback to single view for misses;
   - a flip to `off` on bulk failure, catching non-zero exit, OSError and bad JSON.

   Any path where a stub/off/explicit mode now makes a GitHub call it didn't before?
2. Is `getattr(self, "_gh_bulk", None)` needed? Engines built via `Engine.__new__` skip `_resolve_gh`. Is the `GH_MODE` flip mid-loop safe for the record that triggered it (`:1195` flags it) and for later records?
3. **What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the observed rejection?** Check the base column of each manual check in the README. Does the evidence observe call counts, decisions and the failure signal, rather than just successful execution? Re-run `check_gh1891.py` read-only against this worktree if useful: it patches `subprocess.run` in memory and makes no network calls.
4. Did a duplicate subsystem, writer, new test file or `validate.sh` entry slip in? (`check_gh1891.py` lives under `TESTS-RESULTS/` as a recorded manual check, as the approved plan specified.)
5. Do the persisted rating (`rated 72/70/50/85`, in the plan's Rating section and `releases.db`) and the ledger state (In progress, accepted start) match the evidence?
6. Anything in the PR scope that shouldn't be there? The `releases.db`/`releases.sql` diff should be only the GH-1891 row (rating, doc_path, start).

For any Blocker/Should requesting a change, include `Observed input:`, `Affected scope:` and `Falsifier:`. Cite `file:line`. Set STATUS to Approved if it passes.

## Log

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->
