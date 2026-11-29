# GH-1700 morning table, first rows

One row per morning, as Phase 1 of the issue asks. A prompt's issue number does not say which repository it belongs to, so no number here is attributed to one. "Lowest in-range number" is what `morning_slice.py` records: the smallest number between 1300 and 1800 in the operator's first prompt of the day that names one. It is a lead, not a finding about what was worked on. `first_named.py` is a different extraction with no range; where the two differ, both are given.

| Morning | Ledger | Queue cutoff | Parked set that morning | Lowest in-range number named | On that day's ledger | Pull-request numbers named in the first minute | First work dispatched | Seven-day outcomes |
|---|---|---|---|---|---|---|---|---|
| 2026-11-19 | none filed | 2026-11-20T00:12:26Z (the snapshot's capture time) | **Saved.** The 20 issues under "Needs the operator" in `TESTS-RESULTS/2026-11-19+GH-1527/queue-live.md`: #1344, #1353, #1356, #1358, #1359, #1360, #1366, #1376, #1400, #1409, #1414, #1418, #1423, #1427, #1435, #1458, #1475, #1508, #1518, #1528. And the held pull request #1024, which the labels do not cover: its outcome is not recorded here | not extracted for this row | not extracted | not extracted | missing | not measured. Seven days ended on 2026-11-26; the labels follow a ten-day window, to 2026-11-29, and are this morning's outcome record (`labels/reconciled-labels.md`) |
| 2026-11-24 | #1592 | none saved | missing: no queue was saved | #1580 (15 minutes after the first prompt) | yes | none | missing | not complete |
| 2026-11-26 | #1609 | none saved | missing: no queue was saved | #1627 (6.5 minutes). The unrestricted extraction lists #1232 at 4 minutes | no | none (three at 4 minutes: #1256, #1259, #1260) | missing | not complete |
| 2026-11-27 | #1610 | none saved | missing: no queue was saved | #1315 | yes | #1644, #1643 | missing | not complete |
| 2026-11-28 | #1611 | none saved | missing: no queue was saved | #1400 | yes | #1676, #1677, #1678 | missing | not complete |

Reading the four ledger mornings: the lowest in-range number is on that day's ledger on 3 of 4, and pull-request numbers appear in the first minute on 2 of 4.

What these rows do not hold:

- **Parked sets.** Only the 2026-11-19 morning has a saved queue. From now on each morning's queue and inputs are saved when they are printed.
- **Outcomes.** The four ledger mornings are not seven days old yet; their first outcome window closes on 2026-12-01. `output.txt` prints closure counts from the state at the time of the run, and they are provisional. For the saved morning, seven days ended on 2026-11-26 and no seven-day outcome was measured.
- **First work dispatched.** No row has it. A named issue is a lead until a record confirms it.
- **Intent.** A named pull request is not shown to be one the operator meant to land.

Sources: `morning_slice.py` and `first_named.py` in this folder, run read-only on 2026-11-28 against the operator's local session records and GitHub. Prompt text is not kept.
