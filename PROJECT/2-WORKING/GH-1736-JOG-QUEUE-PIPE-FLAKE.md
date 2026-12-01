---
gh_issue: 1736
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1736
title: jog-queue has() Broken pipe flake under gate load
status: In progress
created: 2026-11-30
updated: 2026-11-30
owner: Claude
goal: Remove the pipe-into-quiet-grep shape from the has() helper in two suites.
doc_type: project
effort: 1
complexity: 1
risk: 1
phases: 1
---
# jog-queue has() Broken pipe flake under gate load

## Status
| What was just completed | What's next |
|---|---|
| Plan QA Approved (Codex, round 2); helpers and baseline edited; suites, red control and smoke green (`TESTS-RESULTS/2026-11-30+GH-1736/`). | Final Codex QA, full gate, ready PR. |

## Problem (observed)
One gate run during Flywheel Run D Attempt 2 (#1719) failed `test/jog-queue.sh` with
`test/jog-queue.sh: line 33: printf: write error: Broken pipe` followed by
`FAIL: jog list --json outputs structured JSON`; the suite passed when re-run alone.

`test/jog-queue.sh:33` and `test/gh57-releases-fuzz.sh:26` both define
`has() { printf '%s' "$1" | grep -Fq -- "$2"; }` under `set -uo pipefail`. When `grep -q` exits at
its first match while `printf` is still writing, `printf` gets EPIPE, and `pipefail` turns a
successful match into a nonzero status. This is the GH-139 / GH-460 shape; both files are
grandfathered in `test/baselines/GH-139-pipe-grep-baseline.txt` (lines 19 and 22, count 1 each,
and each count is exactly this helper line).

Evidence status: **supported, not confirmed.** A standalone demo of the old form with a ~404 KB
payload failed 200/200 with the same error and the here-string form failed 0/200; the real suite
did not reproduce (30/30 passes under 3 CPU hogs; old helper 0/5000 on the real 1085-byte payload).

## Plan
1. `test/jog-queue.sh:33` and `test/gh57-releases-fuzz.sh:26` become
   `has() { grep -Fq -- "$2" <<<"$1"; }`. The here-string is written before grep starts, so there is
   no concurrent writer to receive EPIPE. Semantics are otherwise identical: `printf '%s'` writes the
   argument unchanged and the here-string appends one newline, which cannot change a fixed-string
   match of a needle that itself has no newline; all call sites pass nonempty single-line needles
   (plan QA round 1 verified each call site).
2. Delete lines 19 (`1 test/gh57-releases-fuzz.sh`) and 22 (`1 test/jog-queue.sh`) from the baseline.
   The guard (`test/gh139-pipe-grep-guard.sh:64-72`) reports a shrink as owed until they go.
3. Verify with existing suites only (AGENTS.md *No new tests*, GH-831): `test/jog-queue.sh`,
   `test/gh57-releases-fuzz.sh`, `test/gh139-pipe-grep-guard.sh`. Record a manual smoke under
   `TESTS-RESULTS/2026-11-30+GH-1736/`.

## Acceptance
- Red control: with the helper edits but the baseline unchanged, `gh139-pipe-grep-guard.sh` reports
  `INFO: ... shrank 1 -> 0` and does not pass "baseline is tight" (proves the shape is gone from
  both files, not just renamed). With the baseline edited it reports 3/3 PASS.
- `jog-queue.sh` and `gh57-releases-fuzz.sh` pass unchanged in assertion count.
- Mechanism witness (manual, not a suite): the old helper vs new helper on a large multi-line
  payload under `set -o pipefail`, old fails with `Broken pipe`, new passes.
- The issue's "30 consecutive runs under CPU load" is run as a manual loop on `jog-queue.sh` and
  recorded; it cannot prove the fix because the old form also passed 30/30. The PR says the
  cause is supported, not confirmed.

## Non-goals
- No conversion of other baseline files or other helper shapes.
- No change to #1734 (gate environment leak), which is a separate cause.
- No new suite, registry entry or harness.

## Preflight bet check
- Outcome: the gate stops going red on this suite for a reason unrelated to the code under test.
- Smallest bet: two one-line helper edits plus two baseline lines.
- Alternative rejected: retry the suite on failure in the gate. Hides real failures; larger.
- Rollback: `git revert` of one commit.

## Rating (PRS, 2026-11-30)
`rated 40/45/50/95`. Severity 45: a false red gate blocks a push, recovered by re-run, no data
loss. Priority 40: one known incident (#1719) in the last 14 days, none known in the preceding
14 (trend unknown, gate logs are deleted on exit). Appeal 50 neutral. Effort 95: four lines.

Checkout manifest GH-1736 is held in private handoff state. No merge or deployment requested.

## Plan QA dispositions
Round 1 (Codex): approved; harness reverted it for a missing `VERDICT:`/`Basis:` line only. Its one note (the `printf '%s'` wording) is applied in Plan step 1. Round 2 (Codex): Approved, attested in `relay-system/2026-11-30/gh1736-plan-qa.md`.
