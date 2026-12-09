---
Goal: Final QA — GH-727 retire committed LEADERBOARD.md
Date: 2026-12-09
NEXT: Reviewer
STATUS: Open
---

# Context

Final review for https://github.com/HiQS-Labs/XYZ-forge/issues/727. The plan was approved in
`relay-system/2026-12-09/gh727-plan.codex.md` (round 3).
Plan: `PROJECT/2-WORKING/GH-727-RETIRE-LEADERBOARD-MD.md`. Implementation commit `3a1292368` on branch
`chore/XYZ-forge-gh727-retire-leaderboard-md-2026-12-09` (base `development@76d07bbd1`). Evidence:
`TESTS-RESULTS/2026-12-09+GH-727/README.md` and `provenance.jsonl` (includes the smoke runs: a ledger
write on the main path, plus a real reconcile and an in-flight merge on adjacent paths).

Review the diff with `git diff 76d07bbd1 -- . ':!releases.db' ':!releases.sql' ':!LEADERBOARD.md'`
(`releases.*` carries only the GH-727 row registration; `LEADERBOARD.md` is the deletion).

**Operational envelope.** A local developer CLI and its post-merge reconcile on one machine. The change is
one file deletion, ~25 lines in a shell renderer, and doc/diagram edits. Machinery must stay commensurate.
This repo forbids new tests (`AGENTS.md`, GH-831); a new test file or registry entry in the diff is a
finding. Grade against the plan's requirements and its Deferred / Rejected sections.

## Step A — paraphrase first (GH-1414)

Read ONLY the plan doc and the diff first. Before opening other source files, write:
- **What this delivers** (2–5 sentences)
- **How the existing system works, per these documents** (2–5 sentences)
- **What it's not** (excluded vs deferred; label inference)

## Step B — source-backed validation

Questions:
1. Does `utils/leaderboard.sh` implement plan step 2 exactly: explicit `LEADERBOARD_OUTPUT` wins (created
   if absent; `--check` on a missing explicit target still exit 1), adopted root file is rewritten, else
   stdout with no status text; `--check` with no target exits 2? Any path where status text reaches stdout
   in stdout mode, or `set -u` trips?
2. Do the doc edits (`AGENTS.md`, `SOP.md`, `ARCHITECTURE.md`, `ARCHITECTURE/ledger-diagram.json`, the
   rebuilt `.html`) match plan step 3 and the code? Is the HTML a faithful rebuild (only the spec node
   changed)?
3. **What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the
   observed rejection?** Check each acceptance item's recorded base control in the README. Do the receipts
   observe the real behaviour?
4. Did anything outside the plan slip in (a new writer, allowlist edits, a `.gitignore` entry, a changelog
   edit, a new test)? Is the persisted rating `60/35/50/85` consistent with the evidence?
5. Does `releases.db`/`releases.sql` differ from base only by the GH-727 row?

For any Blocker/Should that asks for a behaviour change, include `Observed input:`, `Affected scope:` and
`Falsifier:` lines (relay protocol). Cite `file:line`. **Your block MUST contain `VERDICT: PASS` or
`VERDICT: FAIL` immediately followed by a non-empty `Basis:` line.** Set STATUS to Approved if it passes;
otherwise hand back with findings.

## Log

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->
