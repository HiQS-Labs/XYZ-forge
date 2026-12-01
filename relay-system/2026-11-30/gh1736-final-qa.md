---
Goal: Final QA for GH-1736 (has() here-string fix in two suites + GH-139 baseline)
Date: 2026-11-30
NEXT: Reviewer
STATUS: Open
---

# Context

Final review of the completed change for https://github.com/HiQS-Labs/XYZ-forge/issues/1736.
Diff to review: `git diff 977cbdf55084b02d721b355844cb94fec95155d0..HEAD`.

Operational envelope: a two-line edit to Bash test helpers plus two baseline lines. This repo forbids
new tests (AGENTS.md "No new tests", GH-831): a new `test/` suite or `validate.sh` TESTS entry in the
diff is a finding; do not ask for one. Grade against the plan and the issue, not speculative layers.

Read:
- Plan: `PROJECT/2-WORKING/GH-1736-JOG-QUEUE-PIPE-FLAKE.md` (approved in `relay-system/2026-11-30/gh1736-plan-qa.md`)
- Code: `test/jog-queue.sh:33`, `test/gh57-releases-fuzz.sh:26`, `test/baselines/GH-139-pipe-grep-baseline.txt`, `test/gh139-pipe-grep-guard.sh`
- Evidence: `TESTS-RESULTS/2026-11-30+GH-1736/SUMMARY.md` and its logs, `provenance.jsonl`
- Ledger: `releases.sql` diff (row for GH-1736, rated 40/45/50/95, In progress)

Questions:
1. Does the diff match the approved plan exactly (two helper lines, two baseline lines, doc, ledger,
   receipts, relay threads) with nothing extra? Any accidental file?
2. What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the
   observed rejection? (Receipt: red-control log and mechanism-witness log.) Is that evidence real?
3. Do the receipts substantiate the claims, and does SUMMARY.md state the cause honestly as
   "supported, not confirmed" without claiming the flake is proven fixed?
4. Is the persisted rating consistent with the evidence (one known incident, recoverable red gate)?
5. Are the two receipt scripts under `TESTS-RESULTS/` (manual-check records, not registered suites)
   acceptable under GH-831, or should they be inlined into SUMMARY.md?

Cite file:line for disagreements. Findings that ask for a behaviour change need `Observed input:`,
`Affected scope:` and `Falsifier:` lines. Do not run `validate.sh` or `test/*.sh` in the relay
worktree; mark such claims `[Unverified — needs clone run]`.

Required block format (enforced by `bin/validate-relay-block`): your final review block must contain
a line `VERDICT: PASS` (or `FAIL` / `PARKED`, exactly) and a non-empty `Basis:` line. Set STATUS to
Approved only with VERDICT: PASS.

## Log

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->
