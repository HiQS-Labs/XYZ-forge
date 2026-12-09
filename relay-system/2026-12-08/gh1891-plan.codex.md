---
Goal: Plan QA — GH-1891 planner bulk GitHub state lookup
Date: 2026-12-08
NEXT: Reviewer
STATUS: Open
---

# Context

Plan review for https://github.com/HiQS-Labs/XYZ-forge/issues/1891, before any production code is written.
Plan: `PROJECT/2-WORKING/GH-1891-RECONCILE-GH-FANOUT.md` (branch `fix/XYZ-forge-gh1891-reconcile-gh-fanout-2026-12-08`, base `development@010f39c80`).

**Operational envelope.** A local developer CLI. The planner runs inside a post-merge reconcile on one
machine. Machinery and tests must stay commensurate with a ~30-line change to one function. This repo
forbids new tests (`AGENTS.md`, GH-831): verification uses existing suites plus manual checks recorded
under `TESTS-RESULTS/`. Grade against the plan's stated requirements and non-goals. Do not ask for a cache,
parallelism, or ledger redesign; those are non-goals.

## Step A — paraphrase first (GH-1414)

Read ONLY the plan doc first. Before opening any source file, write in your block:
- **What this proposes** (2–5 sentences)
- **How the existing system works, per this document** (2–5 sentences)
- **What it's not** (excluded vs deferred vs unauthorized; label anything you infer)

## Step B — source-backed validation

Then read `utils/py/_marathon_plan.py` (`_resolve_gh` ~:564-590, `_gh_state` :591-605,
`_discover_unregistered` :1008-1067, the per-row loop :1150-1215, exit codes ~:1426-1436),
`utils/py/marathon_plan.py`, `utils/py/wave_reconcile.py` (`handle_marathon_plan_result` :1944-1983,
the planner invocation ~:2405-2480), and the suites named in Phase 2.

Questions:
1. Are the plan's claims grounded? Check validation rows 1–6, especially row 4: would putting the bulk result into `GH_STATE` really inject discovered records through `:1035-1045`?
2. Is a private `self._gh_bulk` map the smallest correct design? Is there any other reader of `GH_STATE` or `GH_MODE` that the plan misses?
3. Miss handling (plan step 2): is falling back to a single `gh issue view` for numbers absent from the bulk map correct and bounded? Is `--limit 10000` sound for `gh issue list` pagination?
4. Failure handling (plan step 3): flipping `GH_MODE` to `"off"` on a bulk failure is a behaviour change. Today a rate-limited run silently yields `None`; after the change, every remaining row is flagged `gh-unverified`, and `--require-gh` exits 6. Does `wave_reconcile.py` pass `--require-gh` or otherwise change its outcome on the flags? Is this change in scope and safe?
5. **What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the intended rejection?** Check each Phase 4 item's red control on base `010f39c80`. Do those checks observe the real behaviour (the call count, the decisions, the visible failure), or just successful execution?
6. Are the named covering suites the right existing ones? Is anything in the plan a new test or gate in disguise?

For any Blocker/Should that asks for a behaviour change, include `Observed input:`, `Affected scope:` and
`Falsifier:` lines (relay protocol). Cite `file:line`. Write your verdict in your block and set STATUS to
Approved if the plan passes; otherwise hand back with findings.

## Log

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->
