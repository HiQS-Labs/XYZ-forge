---
gh_issue: 1793
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1793
title: "stale-issues: \"Merge batch\" issues are not recognised as trackers and can be bucketed as close candidates"
status: "Active (2-WORKING)"
created: 2026-12-03
updated: 2026-12-03
owner: start-task
doc_type: bugfix
effort: 1
complexity: 1
risk: 1
phases: 1
goal: "No merge-cleanup batch tracker issue is bucketed as a close candidate; absent an open-PR hold or a prior sweep marker it is UMBRELLA."
---

# GH-1793 · stale-issues recognises merge batch trackers

## Status

| What was just completed | What's next |
|---|---|
| Plan QA Approved (Codex, round 2). Regex, SKILL.md wording and the extended GH-1738 replay landed; red control fails on the unfixed script, passes on the fixed one; real-repo smoke on #1740/#1774/#1749 recorded in `TESTS-RESULTS/2026-12-03+GH-1793/`. | Final Codex QA, gate, ready PR. Merge by the supervisor. |

## Rating (2026-12-03, existing `rated` vocabulary)

`pri 35 / sev 30 / appeal 50 / effort 95`. Consequence: a batch tracker (open by design, many merged PRs) is bucketed `T2`; the only barrier to a close is the Tier 2 model re-check in `skills/3-weekly/stale-issues/SKILL.md`. No data is lost by a mis-bucket (a closed issue reopens). Recurrence: every `/merge-cleanup` batch gets this title, so the class recurs by construction; three open batches (#1740, #1774, #1749) were mis-bucketed in one run. Appeal is neutral (no operator preference given).

## Observed problem

`skills/3-weekly/stale-issues/scripts/stale_issues.py:13` defines `SHAPE`, applied at line 107 to `title` plus the label names joined by a space. It matches `merge[- ]sequence` but not `Merge batch <date> — ...`, the title `skills/2-daily/merge-cleanup/scripts/batch_record.py:445` gives every batch issue, which also carries the label `merge-batch` (`batch_record.py:27`). Issue evidence: `--only 1740,1774,1749` bucketed all three `T2 / NONE / NONE`; with the alternation changed they became `UMBRELLA`.

## Plan

1. `stale_issues.py:13`: `merge[- ]sequence` becomes `merge[- ](?:sequence|batch)`. Because `SHAPE` is searched over title and labels together, this one pattern covers both the title and the `merge-batch` label (the issue offered either; the one class covers both signals, no second code path).
2. `SKILL.md` lines naming the tracker shapes: add "merge batch" beside "merge sequence" so the doc matches the code.
3. Witness (no new test file, suite or registry entry, GH-831): extend the existing `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh`, as #1793 asks. `mk` gains an optional `ILABELS` env var (default `[]`, so every existing case is unchanged) and a small `expect NAME BUCKET` helper that runs the real script via the existing fake-gh stand-in (`--only 1299`) and prints `ok` or `FAIL` with the observed bucket; the script exits nonzero if any `expect` failed. New cases, identical input on each revision: batch title only, `merge-batch` label only, existing "Merge Sequence" title, ordinary title (merged PR `Closes #1299`, expect `T1`), and a batch title with an open PR referencing it (expect `HOLD`, precedence unchanged). The sample checkout `LT` is the local LTVera-Pandas clone, used read-only.
   - Red control: run the extended replay on the unfixed script; the two batch cases must print `FAIL` (bucket `T1`) and the run must exit nonzero. Then run it on the fixed script: all new cases `ok`, exit 0. Receipts (command, exit status, output) go to `TESTS-RESULTS/2026-12-03+GH-1793/` with `provenance.jsonl` and `SUMMARY.md`; the unfixed output is retained as the red control.
   - Adjacent path: the sequence and ordinary cases, plus the unchanged earlier V-cases still run in the same script.

## Non-goals

No change to bucket logic or precedence (an open-PR hold and a prior sweep marker still win over the tracker shape), the Tier 2 re-check, `batch_record.py` titles or labels, or any new test file.

## Alternatives rejected

Matching the `merge-batch` label alone: `SHAPE` already searches labels, so the shared regex handles label and title in one place; a separate label branch would add a second path for the same decision.

## Reversibility

Easy: revert the commit. Worst case is one more issue shape kept out of the close-candidate buckets.
