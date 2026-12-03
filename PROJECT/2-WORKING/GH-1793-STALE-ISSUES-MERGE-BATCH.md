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
goal: "stale-issues buckets every merge-cleanup batch tracker issue as UMBRELLA, never as a close candidate."
---

# GH-1793 · stale-issues recognises merge batch trackers

## Status

| What was just completed | What's next |
|---|---|
| Plan written; regex change and red-control receipt pending. | Build, run the red control and the existing gh1738 checks, then plan and final review. |

## Rating (2026-12-03, existing `rated` vocabulary)

`pri 35 / sev 30 / appeal 50 / effort 95`. Consequence: a batch tracker (open by design, many merged PRs) is bucketed `T2`; the only barrier to a close is the Tier 2 model re-check in `skills/3-weekly/stale-issues/SKILL.md`. No data is lost by a mis-bucket (a closed issue reopens). Recurrence: every `/merge-cleanup` batch gets this title, so the class recurs by construction; three open batches (#1740, #1774, #1749) were mis-bucketed in one run. Appeal is neutral (no operator preference given).

## Observed problem

`skills/3-weekly/stale-issues/scripts/stale_issues.py:13` defines `SHAPE`, applied at line 107 to `title` plus the label names joined by a space. It matches `merge[- ]sequence` but not `Merge batch <date> — ...`, the title `skills/2-daily/merge-cleanup/scripts/batch_record.py:445` gives every batch issue, which also carries the label `merge-batch` (`batch_record.py:27`). Issue evidence: `--only 1740,1774,1749` bucketed all three `T2 / NONE / NONE`; with the alternation changed they became `UMBRELLA`.

## Plan

1. `stale_issues.py:13`: `merge[- ]sequence` becomes `merge[- ](?:sequence|batch)`. Because `SHAPE` is searched over title and labels together, this one pattern covers both the title and the `merge-batch` label (the issue offered either; the one class covers both signals, no second code path).
2. `SKILL.md` lines naming the tracker shapes: add "merge batch" beside "merge sequence" so the doc matches the code.
3. Witness (no new test or suite, GH-831): `TESTS-RESULTS/2026-12-03+GH-1793/` holds a manual check driving the existing `TESTS-RESULTS/2026-11-30+GH-1738/fake-gh` stand-in through `stale_issues.py` for a "Merge batch" title and a `merge-batch` label. Red control: the unfixed script (origin/development) buckets it `T2`; the fixed script buckets it `UMBRELLA`. Adjacent path: the existing "Merge Sequence" title still `UMBRELLA`, and an ordinary issue still `T1`/`T2`.

## Non-goals

No change to bucket logic, the Tier 2 re-check, `batch_record.py` titles or labels, or any new test file.

## Alternatives rejected

Matching the `merge-batch` label alone: `SHAPE` already searches labels, so the shared regex handles label and title in one place; a separate label branch would add a second path for the same decision.

## Reversibility

Easy: revert the commit. Worst case is one more issue shape kept out of the close-candidate buckets.
