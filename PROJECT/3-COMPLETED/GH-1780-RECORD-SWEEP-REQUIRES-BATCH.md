---
gh_issue: 1780
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1780
title: "merge-cleanup --record-sweep without --batch can record on another run's newest QA-pending batch"
status: Complete
created: 2026-12-02
updated: 2026-12-05
owner: start-task
doc_type: bugfix
effort: 1
complexity: 1
risk: 2
phases: 1
goal: "merge-cleanup --record-sweep writes a verdict only to the batch the operator names with --batch."
---

# GH-1780 · `--record-sweep` requires `--batch <id>`

## Status

| What was just completed | What's next |
|---|---|
| `--record-sweep <file>` now needs `--batch <id>` (the #1767 record-name id); without it, with an unknown id, or with a batch that is not QA pending it records nothing and exits 2, saying which and listing the QA-pending ids; SKILL.md and the rendered "QA pending" line show the new form; regression cases added to `test/gh436-merge-cleanup.py`. | Nothing. Delivered in PR #1791 (merged 2026-12-05); the operator closed #1780 as completed on 2026-12-04. |

## Rating (2026-12-02, existing `rated` vocabulary)

`pri 55 / sev 55 / appeal 50 / effort 70` (the issue's proposed scores, kept; appeal neutral). Consequence: the verdict, and the QA-pending state it ends, lands on a batch the operator may not mean; that batch then stops surfacing as owed QA. Recoverable by hand-editing the batch record, so not high band. Recurrence: same class as #1757 (one prior incident, fixed for resume and auto-sweep only); no growth trend established.

## Observed problem

`record_sweep` in `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` called `batch_record.find_unfinished(..., [], need_qa=True)`, which returns the newest QA-pending batch for the repo and integration branch whatever run owns it. #1767 gave `--resume` and the auto-sweep an ownership rule and a `--batch` id (the batch record's filename stem, with or without the `batch-` prefix) but left this path, and the parser refused `--batch` with `--record-sweep`.

## Fix (extends the #1767 selector; no second one)

- `batch_record.py`: split the record loader out of `unfinished_batches` as `all_batches` (finished included, so "not QA pending" is told apart from "no such batch"); add `is_batch(rec, id)`, the one id match, now used by `select_batch` and `record_sweep`; the rendered "QA pending" line names `--batch <this record's id>`.
- `merge_cleanup.py`: `--batch` is accepted with `--record-sweep` (still refused with `--resume` together and with every other mode); `record_sweep(..., batch_id)` records only on the named QA-pending batch. No `--batch`: nothing recorded, candidates printed, exit 2. Unknown id: exit 2 "no merge batch". Finished batch: exit 2 "not QA pending". The exit-4 `STATUS:` line prints the id to pass for this run's batch; for a surfaced batch the run did not adopt it says so (separate QA debt, verdict must cover that batch's own landings). After an automatic sweep stored `findings`, the batch is not QA pending and `--record-sweep` refuses it (replacing that verdict is #1776); SKILL.md says so in step 6, the Done rule and the exit-4 row.
- `SKILL.md` (intro item 6, drive-loop step 6, Done rule, exit-code table, `--resume`/`--batch` bullet, "Recording the verdict" bullet) shows `--record-sweep <file> --batch <id>`.
- Non-goals: #1776 (the 900 s sweep timeout and replacing an auto-sweep verdict); `qa_pending` and `run_auto_sweep` are unchanged. Kickstart's `--record-sweep` passages are edited, only those (see below).

## Callers updated in this PR

The kickstart skill's two bare `--record-sweep` recipes and its "takes no batch id / newest QA-pending" rule (`skills/1-hourly/kickstart/SKILL.md`) are updated in this PR (operator decision 2026-12-02: nobody else owns them; landing without them would leave a command that exits 2). The sweep `rg -n 'record-sweep'` over `*.md`/`*.py`/`*.sh` found no other bare caller: `skills/2-daily/merge-cleanup/STANDALONE.md:40` is updated too; the remaining hits are historical plan prose (`GH-1383`, `GH-1475`, `GH-1757` docs) or this change's own text.

Alternative rejected: "print the candidate and refuse unless confirmed" needs an interactive prompt; a required id is the same rule #1767 used and works unattended.

Reversibility: Easy (revert the commit). Stricter behaviour: a wrapper that called `--record-sweep` bare now gets exit 2 and the id list.

## Verification

- `test/gh436-merge-cleanup.py` (existing suite, no new file, GH-831): bare `--record-sweep` records nothing and lists candidates (finished batch excluded); a named older batch is recorded while the newest stays pending; unknown id and not-QA-pending id each exit 2 with their own message and leave every record untouched.
- `TESTS-RESULTS/2026-12-02+GH-1780/`: red control (new cases fail on the unfixed script), the registered `bash test/gh436-merge-cleanup.sh` run, and a smoke of the main and an adjacent path.

## Merge evidence

- PR #1791 merged 2026-12-05 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1792 merged 2026-12-05 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
- Issue #1780 closed as completed by the operator on 2026-12-04, so the doc moved to `PROJECT/3-COMPLETED` in the closeout reconcile; the "linked issue still OPEN" notes above describe the state at their dates.
