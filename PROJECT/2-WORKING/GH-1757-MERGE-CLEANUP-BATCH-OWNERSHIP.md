---
gh_issue: 1757
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1757
title: "merge-cleanup batch selection: --resume --execute and the auto Small-tier sweep can adopt or record on another run's pending batch"
status: "Active (2-WORKING)"
created: 2026-12-02
updated: 2026-12-02
owner: start-task
doc_type: bugfix
effort: 1
complexity: 1
risk: 2
phases: 1
goal: "merge-cleanup writes only to the merge batch this run opened, queued or was explicitly given."
---

# GH-1757 · merge-cleanup batch ownership

## Status

| What was just completed | What's next |
|---|---|
| Ownership check in `select_batch` (refuse, exit 2, naming the batch) plus `--batch ID` for explicit adoption (refused in every mode that would ignore it); the end-of-run auto-sweep runs only on this run's batch; SKILL.md updated; regression cases in `test/gh436-merge-cleanup.py`; red controls recorded; gh436 249 OK; independent review (Codex) Approved in round 4. | Ready PR. The supervisor merges after Flywheel Run E hands back. |

## Rating (2026-12-02, existing `rated` vocabulary)

`pri 75 / sev 70 / appeal 50 / effort 85`. Consequence: a landing run can extend, re-pin and record a `clean` verdict on another run's batch, corrupting its landing record on the OL-16 path (#1750). Small, local fix.

## Observed problem

Found by Codex round 5 on PR #1755.

1. `select_batch` on `--resume` called `find_unfinished(..., <queue>)` and fell back to `find_unfinished(..., [], need_qa=True)`. An empty effective queue (every listed PR deferred) matches any unfinished batch, and the fallback matches any QA-pending batch whatever its PRs. The adopted batch was then extended, re-pinned and swept.
2. At the end of an executing run, a QA-pending batch the run did not select was looked up for surfacing (GH-1140) and then auto-swept (GH-1383), so a fresh single-PR landing could record `clean` on an unrelated batch.

## Fix

- `select_batch`: with `--resume`, adopt only a batch whose planned PRs overlap the effective queue, or the batch named by `--batch <record name>` (with or without the `batch-` prefix). Any other unfinished batch, including when the queue is empty, raises `BatchRefused`; `main()` logs it and returns 2 before Phase 5. `--batch` is a usage error without `--resume`, and with `--record-sweep`, `--reconcile-pr`, a group plan (given or restored), `--scan-only`, `--prs-only`, `--teardown-only` or `--retire-published-pr` (review rounds 1-3).
- End of run: `own_batch` is the batch `select_batch` returned. The auto-sweep runs only when the QA-pending batch is that one (same record path). A surfaced batch is reported with a warning and the existing exit 4; nothing is written to it.
- Unchanged: new-batch creation, `--reconcile-pr` (binds to the batch planning that PR), the group-landing path, manual `--record-sweep`.

Reversibility: Easy (revert the commit). Stricter behaviour: a `--resume` run that used to adopt an unrelated batch now stops and asks for `--batch`.

## Verification

- `TESTS-RESULTS/2026-12-02+GH-1757/`: red control (new cases fail against the unfixed script) and the registered `bash test/gh436-merge-cleanup.sh` run.
- The two GH-1383 auto-sweep tests pinned the defect (they swept an unrelated batch from a one-PR queue); they now adopt it explicitly with `--resume --batch`, and a new case pins that the unadopted batch is not swept.

## Merge evidence

- PR #1767 merged 2026-12-02 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
