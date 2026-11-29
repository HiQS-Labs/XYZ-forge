---
title: "GH-1694: Day 5 engineering batch: #1688 publish-path verification + Kickstart start/resume recipe (OL-16/OL-17)"
status: In progress
created: 2026-11-28
updated: 2026-11-28
owner: operator (via /start-task)
gh_issue: 1694
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1694
doc_type: feature
complexity: 3
risk: 2
effort: 3
ratings_provisional: false
goal: >
  Remove the two blockers for Run C: verify that the existing JogCheckpoint publishes a run's Jog rows
  with no hand copy (#1688), and write the OL-17 start/resume recipe into the existing Kickstart doc.
---

# GH-1694 — #1688 publish-path verification + Kickstart start/resume recipe

## Status

| What was just completed | What's next |
|---|---|
| Recon and #1688 rehearsal done: no code gap (see Group 1). Plan written; branch `docs/XYZ-forge-gh1694-kickstart-recipe-2026-11-28`. | Plan QA (Codex relay, 3-round cap), then write the recipe into `skills/1-hourly/kickstart/SKILL.md` |

Scope is the approved scope of #1694 (operator, 2026-11-28). It is not widened here. One branch and one PR carry both
items, because Group 1 produced no code: its record is a manual check and its procedure is written into Group 2. The PR
closes #1688.

## Per-issue map

| Issue | Requirement | Where it is met | Acceptance check (what it observes) |
|---|---|---|---|
| #1688 | A fresh landing clone sees the run's exact scoped rows, states and attempts, holds included, with no hand copy | Existing `JogCheckpoint` (`utils/py/jog_run.py:2501`), used by `jog run --checkpoint-root` (`:3130`). No code change | `TESTS-RESULTS/2026-11-28+GH-1688/` R1 compares a fresh clone's `jog_queue` to the primary's, row by row (position, status, attempts, reason). R3 is the red control: the Run A/B shape is refused by name and the fresh clone sees no rows |
| #1694 item 2 (OL-17) | A fresh reader can start and resume a run with no missing step | New section 6 of `skills/1-hourly/kickstart/SKILL.md` | `utils/pdda/pdda.sh run` green; every command cited `file:line` and re-read at its cited line; independent reader walk-through in plan QA and final QA |

## Group 1 recon (#1688): verify first

Observed (base `50c426ce2`):

- `JogCheckpoint.begin()` refuses a dirty ledger (`:2604`, "pre-existing ledger changes without an active journal") and
  unpublished local commits (`:2609`). So everything before a wake, `jog add` rows, `retry`, `bump`, must already be
  on `origin/development` when the wake starts. The wake's own journal then records `anchor` (last op receipt) and `queue`.
- A moved `development` is reconciled at publication (`_reconcile` `:2710`, `_replay` `:2761-2813`). `_replay` replays only the
  wake's own receipts after the anchor (`:2781`), and stops on a same-row overlap (`:2799`). Between-wake edits are before the anchor and, by `begin()`, already
  in the remote ledger. So the "between-wake `retry`/`bump` excluded from replay" suspicion in #1694 is not a gap: those
  edits are published first, by the run owner.
- #1694 says the existing `test/gh280-jog-marathon-adapter.sh` checkpoint cases may cover this. They do not: neither
  gh280 nor `jog-queue.sh` mentions `--checkpoint-root` (GH-1453 `SUMMARY.md`: "Neither suite exercises `--checkpoint-root`").
  Coverage is manual: GH-1453 `fixture-checks.py.txt` (A1-A16). Those checks never admit rows through `jog add`
  or put hold rows in the queue.

Decision: no code change. Rehearse the procedure with the GH-1453 fixture method as a manual check
(`rehearsal-gh1688.py.txt`), record it under `TESTS-RESULTS/2026-11-28+GH-1688/`, and write the procedure into Group 2.
A suite is not added (GH-831). A defect found by the rehearsal would be fixed inside `JogCheckpoint` only; no second
ledger writer, `run_record.py` is out (it forbids `development`, `skills/1-hourly/kickstart/scripts/run_record.py:49`).

## Group 2 plan (OL-17): docs only

Existing subsystem and writer extended: `skills/1-hourly/kickstart/SKILL.md` (no new skill, no new script).
New `## 6. Start and Resume Recipe (OL-17)` after section 5. Ordered content, each command cited `file:line`:

1. Clones and pins: run clone (= Jog primary = `LANDING_CLONE`), exec clone (`--target-root`), publication clone
   (`--checkpoint-root`), run-record checkpoint clone; clone-local primary pin; `githooks/install.sh` in each pushing clone.
2. Queue build, CLOSED and unclassified targets: what `build_queue.py` omits or mislabels, and the existing remedies
   (`--needs-operator`, `--other-session`, `Operator decision:` comment).
3. Admission, hold rows last; commit and push the admission through the gated path, before any wake.
4. Wake with `--checkpoint-root`; between-wake edits are committed and pushed first (cites the rehearsal).
5. Record-checkpoint reservation (`gate_receipt.py attempt-start`/`attempt-finish`) before `run_record.py checkpoint --push`.
6. `LANDING_CLONE` as the Jog primary; the exit 2 if it is not.
7. Landing authority: merge-cleanup, exit 4 by design for a hosted `sweep_command`, hosted `wave-reconcile` dispatched by
   the owner, verdict file, `--record-sweep`.
8. Starting from a daily-goals issue.
9. Subscription routes, observer ownership, delegation, bounded native waits.
10. Resuming under the original deadline, replacement observer verifies stopped writers.

Also: replace the stale `merge_cleanup.py:2502-2515` cite in section 1 with the current line.

## Non-goals

No code change unless the rehearsal demonstrates a gap; no new suite, script, skill, queue, daemon or scheduler; no
change to #1673, #1685, #1684, #1692 (they stay open); no live run; no merge or deployment.

## Preflight bet check

- Outcome sought: Run C can earn OL-16 and OL-17 unassisted.
- Smallest viable bet: one docs section plus one manual check. Not built: any code, suite or skill.
- Alternative rejected: a new publish step or `run_record.py` writer (rejected in #1694: second ledger writer, and it
  forbids `development`). A new skill (rejected by OL-17 itself).
- Rollback: revert the docs commit; the manual check is evidence only.

## Risks

- A cited line moves when its file changes. Mitigation: cites are re-read against the final tree at Step 7.
- The rehearsal's pre-push stub (local bare origin only) does not exercise the real gate. Stated in its record.

## Acceptance Criteria

- [ ] `utils/pdda/pdda.sh run` is green on the final tree.
- [ ] Every item in #1694 item 2 is covered by section 6, each command cited `file:line` and matching the source at that line.
- [ ] `TESTS-RESULTS/2026-11-28+GH-1688/` has the rehearsal script, log, SUMMARY and provenance; R1-R3 pass; R3 shows the red shape.
- [ ] Independent reviewer walk-through finds no missing step.
- [ ] No new test file or registry entry (GH-831).

## PRS proposal

Recurrence: two distinct runs hit the same gap (Day 3 #1611, Run A #1658), none in the preceding window known. Windows
limited to issue history; older trend unknown.

- pri 75: blocks OL-16/OL-17 for Run C; operator-approved arc batch
- sev 40: documentation and verification gap; no data loss; work was assisted, not lost
- appeal 50: neutral (no user score)
- effort 65: one docs section and one manual check

## Lessons Learned (For Future Agents)

- NO_ENTRY at plan time.
