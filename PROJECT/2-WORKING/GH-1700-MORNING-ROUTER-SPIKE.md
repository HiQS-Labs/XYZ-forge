---
gh_issue: 1700
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1700
title: "Spike: score a decision model against confirmed labels on the morning work queue, rules first, before changing any routing"
status: Active (2-WORKING)
created: 2026-11-28
updated: 2026-11-28
owner: ZCode (operator-named session), start-task lane
doc_type: research
ratings_provisional: true
non_goals:
  - Any change to the ordering or the fail-closed rules of build_queue.py
  - A new queue, daemon, named skill, test suite or Bash script (GH-831, GH-551)
  - Step 4, the fresh labelled sample and the shadow, which waits for Run C's handback (#1695)
  - The per-morning table's parked column for any morning without a saved queue
goal: >
  Score the two deterministic rules, then the decision model, against the operator-confirmed
  labels for the twenty issues the router parked on 2026-11-19, commit the evidence, and put a
  decision on the issue: rules, advisory, or closed.
---

# GH-1700 · Morning work queue: rules first, then the decision model

## Status

| What was just completed | What's next |
|---|---|
| Steps 1 to 3 run and committed on 2026-11-28. Neither the rules nor the model pass the first gate on the 2026-11-19 set. The lane proposes closing the spike with evidence. | Final QA closed at its cap without approval; its last three findings were fixed after the cap and not re-reviewed. The operator records the decision on the issue. Step 4 waits for Run C's handback. |

## Acceptance

Copied from the issue, section 4.

- [x] Labels, provenance and first-look receipt committed under `TESTS-RESULTS/`
- [x] Step 3a run; precision and recall of both rules
- [x] Step 3b run, the rules having fallen short, with the gates frozen beforehand
- [ ] Step 4 scheduled after Run C, or explicitly waived
- [ ] Decision recorded: rules, advisory, or closed

## Recon note

- The router, `skills/1-hourly/kickstart/scripts/build_queue.py`, replays byte-identically only from saved inputs. `--as-of` moves the issue window and nothing else, so the parked set of a past morning cannot be rebuilt from GitHub history. Only the 2026-11-19 morning is saved.
- The labels are the answer key and never an input. They were confirmed by the operator on 2026-11-28 and follow the window 2026-11-19 to 2026-11-29.
- No daily ledger was filed for 2026-11-19. The ledger stand-in is the 11-17 daily-goals issue (#1520) from the committed snapshot, plus the pull requests merged the day before.
- The model saw a smaller input than the rules: title, labels, headings, the first 1,500 characters of the body, pull-request state and a last-activity date. It did not see comment dates, commit mentions or the rest of a long body. Its result applies to those inputs.
- Everything sent to the model was public text of this repository. The operator confirmed on 2026-11-28 that private repository data may be used with the OpenAI models for this project; this run did not need it.

## What was run

All of it is under `TESTS-RESULTS/2026-11-28+GH-1700/`, with `SUMMARY.md` as the entry point.

| Step | What | Result |
|---|---|---|
| 3a, rules | Rule A (merged pull request, no unchecked box) and Rule B (quiet for ten days), scored against the labels, five red controls | Rule A 3 of 4 right, recall 1 of 3. Rule B: all 5 flagged items carry an operator question; 2 of the 5 never-touched. First gate fails. |
| 3b, model | 32 items, with and without the ledger stand-in, each scored twice. 129 requests, $0.023 | First gate fails (1 of 5, then 2 of 5). Third gate fails (9 of 11 controls; the held issues answer `not_queued` or `abstain`). Every action and needs-operator answer is identical across repeats, but the stability gate fails by the letter (10 and 17 of 32 stable): 74 responses refused a predicate the issue never asked for. |

## Decision the lane proposes

By the issue's own result table, the spike closes with evidence and the operator keeps triaging as today. The operator records the decision.

Reported beside it, and not a result: Rule B and the ledger-condition model flag different never-touched issues. Together they cover 4 of 5 and neither flags a built issue. Their union flags 9 parked items; 8 carry an operator question on the labels. That is a hypothesis for a fresh sample, to be tested only with gates frozen beforehand.

## Attempt and retry history

One build attempt booked on 2026-11-28 as `GH-1700-start-task`, the first of its allowance. Nothing was reset.

## Rating rationale

`rated 60/20/50/85`, 2026-11-28, an assessment pending the operator's eye.

- `pri` 60: the operator put this first on 2026-11-28, and the result decides whether an advisory is built.
- `sev` 20: no defect and no data at risk. Left unaddressed, the cost is hand triage of the parked set.
- `appeal` 50: neutral; the operator gave no preference.
- `effort` 85: the scripts were written and both runs finished inside a day, for $0.023.

Recurrence does not apply; this is not a defect.

## Lessons Learned

Two entries were added to `LESSONS-LEARNED.md` on 2026-11-28: a scored request must carry only the questions its gate froze, and a privacy scan needs the scratch prefixes and must not print its own patterns.
