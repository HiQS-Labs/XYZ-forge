---
Goal: Final QA for GH-1736 (has() here-string fix in two suites + GH-139 baseline)
Date: 2026-11-30
NEXT: Reviewer
STATUS: Approved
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

### Codex · Final QA

VERDICT: PASS
Basis: The candidate makes the four planned edits. The GH-139 guard's recorded shrink control distinguishes the candidate from the unchanged helpers, and the recorded candidate runs cover both suites and the tightened baseline. The original gate incident remains unconfirmed.

1. **Scope.** Compared committed trees from `977cbdf55084b02d721b355844cb94fec95155d0` to seeded head `ea5a711b884aa6ecd626cdfd67ff33861c388b43` by reading local object data. `python3 "$TMPDIR/review-tree.py"` exited 0. The changed test paths were `test/jog-queue.sh:33`, `test/gh57-releases-fuzz.sh:26`, and the baseline, with exactly the two helper replacements and removal of old baseline lines 19 and 22. The other paths were the working doc, both relay threads, ten receipt files, and the ledger's `releases.db` and `releases.sql`. Comparing the recorded test revision `b85d23ed9a5530bd18f751207b72454067d64477` to seeded head showed only the working-doc update, the receipts, and the final QA thread. Both helpers have nonempty single-line needles at their call sites (`test/jog-queue.sh:100-239`, `test/gh57-releases-fuzz.sh:135-251`), so the appended newline preserves the expected fixed-string matches.

2. **Rejection.** `TESTS-RESULTS/2026-11-30+GH-1736/red-control-guard-before-baseline.log:1-5` records both named `shrank 1 -> 0` messages, omits the tight-baseline PASS, and ends with `gh139: 2 passed, 0 failed`. This is an output assertion because the shrink branch suppresses the PASS and the exit check only counts failures (`test/gh139-pipe-grep-guard.sh:61-72,81-82`). With the original helpers and allowances, neither shrink would appear. With either original helper and the final baseline, the guard compares the detected count of 1 against a default allowance of 0 and records a failure (lines 38–59). The final guard log records `gh139: 3 passed, 0 failed`.

3. **Receipts and confidence.** The retained logs record Jog 36/36 (`jog-queue.log:39`), fuzz 42/42 (`gh57-releases-fuzz.log:52`), and 30/30 consecutive passes for each with three CPU hogs (`load-loop.log:1-3`). The witness records an old/new split of 200/200 versus 0/200 failures on 708,910 bytes (`mechanism-witness.log:1-3`). That receipt counts nonzero results and does not identify the signal or preserve the stderr diagnostic (`mechanism-witness.sh:8-14`). The earlier [GH-1736 reproduction report](https://github.com/HiQS-Labs/XYZ-forge/issues/1736#issuecomment-7301115731) reports the literal Broken pipe diagnostic on a distinct ~404 KB input. It also reports that the old suite passed 30/30 under load and the old helper passed 5,000/5,000 with the real payload. Those observations support the mechanism and the qualification in `SUMMARY.md:15-20`. Treat the sentence attributing the new witness's result specifically to SIGPIPE as an inference from the helper and input. The focused results are retained Producer evidence. Independent reruns and the full gate are [Unverified — needs clone run].

4. **Rating.** The immutable SQLite query for GH-1736 exited 0 and returned one row, `(1736, 'In progress', 'in-progress', 40, 45, 50, 95, 'PROJECT/2-WORKING/GH-1736-JOG-QUEUE-PIPE-FLAKE.md')`, matching `releases.sql:1101`. One known recoverable false red, neutral appeal, and four lines of implementation support the recorded scores.

5. **GH-831.** `load-loop.sh` and `mechanism-witness.sh` are mode 100644 manual reproduction records beside their output and provenance. The committed-tree comparison shows no change to the guard, runner, or suite registry. Keeping the commands in the receipt scripts is consistent with the repository's manual-check allowance and makes them directly reproducible. For replay, `SUMMARY.md:13` supplies the clone and output arguments that the shorthand command in `provenance.jsonl:3` omits.

### Attestation · relay-drive — 2026-12-01T05:15:14Z
task: RELAY-gh1736-final-qa
reviewer: codex
status: Approved
reviewed-head: ea5a711b884aa6ecd626cdfd67ff33861c388b43
added-range: 2518+3837
added-sha256: 734ac2ba8cf3f805d9e28143d247ed697701bc7064aae93a7f59fa8946114c7e
gate-run: undeclared
