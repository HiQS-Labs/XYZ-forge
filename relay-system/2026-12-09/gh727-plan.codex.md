---
Goal: Plan QA — GH-727 retire committed LEADERBOARD.md
Date: 2026-12-09
NEXT: Reviewer
STATUS: Open
---

# Context

Plan review for https://github.com/HiQS-Labs/XYZ-forge/issues/727, before any production change.
Plan: `PROJECT/2-WORKING/GH-727-RETIRE-LEADERBOARD-MD.md` (branch
`chore/XYZ-forge-gh727-retire-leaderboard-md-2026-12-09`, base `development@76d07bbd1`).

**Operational envelope.** A local developer CLI and its post-merge reconcile on one machine. The change
is one file deletion, a few lines in an 130-line shell renderer, and three doc edits. Machinery must stay
commensurate. This repo forbids new tests (`AGENTS.md`, GH-831): verification uses existing suites plus
manual checks under `TESTS-RESULTS/`. Grade against the plan's requirements and non-goals. Do not ask for
allowlist cleanup, new guards or a ledger redesign; those are deferred or non-goals.

## Step A — paraphrase first (GH-1414)

Read ONLY the plan doc first. Before opening any source file, write in your block:
- **What this proposes** (2–5 sentences)
- **How the existing system works, per this document** (2–5 sentences)
- **What it's not** (excluded vs deferred vs unauthorized; label anything you infer)

## Step B — source-backed validation

Then read `utils/leaderboard.sh`, `utils/releases-merge-resolve.sh` (:150-240), `utils/py/wave_reconcile.py`
(:2320-2340, :2400-2480), `utils/py/releases_app.py` (:1360-1390), `utils/py/hosted_lane_publish.py`,
`utils/py/express.py` (:70-90, :1255-1275), `utils/py/jog_run.py` (:2740-2760),
`skills/2-daily/merge-cleanup/scripts/ledger_merge.py` (:30-45), `AGENTS.md:102`, `SOP.md:271`,
`ARCHITECTURE.md:466-546`, and the suites in Acceptance item 7.

Questions:
1. Is every automated writer of `LEADERBOARD.md` really presence-gated? Is there any writer, workflow
   (`.github/workflows/*`), or test that would re-create or require the root file after deletion?
2. Is the renderer change (default to the root file only when it already exists, else stdout; `--check`
   exits 2 with nothing to compare) the smallest correct way to stop a bare manual run from re-adopting the
   view? Does any caller rely on the bare default writing a file?
3. Is rejecting `.gitignore` sound? Check the claim that the resolver's step 6 `git add` would fail on an
   ignored-but-present file.
4. Is deferring item 4 (allowlists, resolver `VIEWS`, merge-cleanup B1) correct? Would an in-flight branch
   that modified `LEADERBOARD.md` (e.g. PR #1893) merge cleanly through the GH-474 deletion path
   (`releases-merge-resolve.sh:165-182`) — and through `ledger_merge.py` / merge-cleanup B1?
5. **What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the
   intended rejection?** Check each Acceptance item's red control on base `76d07bbd1`. Do the checks observe
   real behaviour (file absent, no diff on writes, deletion honoured), not just successful execution?
6. Is anything in the plan a new test or gate in disguise? Is anything missing from the doc edits?

For any Blocker/Should that asks for a behaviour change, include `Observed input:`, `Affected scope:` and
`Falsifier:` lines (relay protocol). Cite `file:line`. Write your verdict in your block and set STATUS to
Approved if the plan passes; otherwise hand back with findings.

## Log

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->
