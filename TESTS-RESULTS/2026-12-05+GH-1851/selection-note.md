# Selection note: 10days prepare-only sweep, 2026-12-05 (HiQS-Labs/XYZ-forge)

Written by the parent (the orchestrator session) after Step 3. Selection is preparation intent, not execution admission.

- Mode: `remediate`, prepare-only. Step 4 preparation, then stop before execution.
- Baseline: `development` at `85b517e965002bab422dd7e95579fedb06564024`. Unchanged between 01:32Z and 01:48Z.
- Window: 84 open issues updated in the last 10 days.
- Evaluator verdicts: `INCLUDE` 32, `EXCLUDE` 36, `HELD` 9, `HAS-PR` 7. Every issue has one verdict with evidence in `step3-verdicts.jsonl`.

## Committed selected set: 23 items, by effective PRS score

Ratings for items 2 to 23 are proposals by the evaluators under the rating policy (appeal 50 unless the operator stated a preference). Item 1 and item 8 carry stored ledger ratings.

| Order | Issue | pri/sev/appeal/effort | calc | Route |
|---|---|---|---|---|
| 1 | #1665 | 68/62/50/94 | 274 | Reuse. Existing capture with a contract. Preflight dry-run exit 0: ready, 3 of 3 criteria copied verbatim. |
| 2 | #1776 | 65/60/50/80 | 255 | Research |
| 3 | #1820 | 50/60/50/90 | 250 | Research |
| 4 | #1799 | 50/55/50/90 | 245 | Research |
| 5 | #1623 | 50/55/50/85 | 240 | Research |
| 6 | #1754 | 50/45/50/90 | 235 | Research |
| 7 | #1818 | 45/45/50/95 | 235 | Research |
| 8 | #1803 | 60/40/50/85 | 235 | Reuse the `2-WORKING` doc. Research for a contract. Partial delivery only. |
| 9 | #1723 | 55/60/50/65 | 230 | Research |
| 10 | #1763 | 50/40/50/90 | 230 | Research |
| 11 | #1760 | 55/55/50/70 | 230 | Research |
| 12 | #1834 | 55/35/50/85 | 225 | Research |
| 13 | #1631 | 45/50/50/75 | 220 | Research |
| 14 | #1806 | 45/40/50/85 | 220 | Research |
| 15 | #1630 | 45/35/50/80 | 210 | Research |
| 16 | #1687 | 40/40/50/80 | 210 | Research |
| 17 | #1789 | 45/40/50/75 | 210 | Research |
| 18 | #1794 | 30/30/50/95 | 205 | Research |
| 19 | #1686 | 40/45/50/70 | 205 | Research |
| 20 | #1697 | 30/40/50/80 | 200 | Research |
| 21 | #1846 | 40/15/50/95 | 200 | Research |
| 22 | #1771 | 40/40/50/70 | 200 | Research |
| 23 | #1732 | 30/30/50/60 | 170 | Research |

## Parent adjudications

An evaluator's `INCLUDE` is provisional eligibility. The parent decides what is one buildable deliverable.

| Issue | Evaluator | Parent | Reason |
|---|---|---|---|
| #1823 | EXCLUDE, delivered | HELD | Part 1 is delivered by PR #1836. Part 2, the real-ledger day, is owed under the one-run plan and armed as a weekday automation. Not a builder item. |
| #293 | INCLUDE | Not selected | A radar board. Its targets are separate items. |
| #1252 | INCLUDE | Not selected | An umbrella for candidate evaluations. |
| #1400 | INCLUDE | Not selected | The arc scoreboard. Its two open items are earned only by Part 2. |
| #1476 | INCLUDE | HELD | A multi-slice plan with its own active doc. The remaining slices need a lane split. Next owner: the operator. |
| #1157 | INCLUDE | HELD | Three rungs remain. A lane split is needed first. Next owner: the operator. |
| #1701 | INCLUDE | HELD | An umbrella of four defects. The in-repo fix needs its own issue or an operator pick. |
| #1766 | INCLUDE | HELD | What remains is verification of a scheduled job on the operator's machine. |
| #1770 | INCLUDE | HELD | The controlled landing test on a disposable repository was performed by #1823 Part 1, Run A and step R. The operator decides whether that satisfies this issue. |
| #1842 | INCLUDE | HELD | An evaluation item. The enforcement change needs the operator's authorization after PR #1849 lands. |
| #1340 | EXCLUDE, duplicate of #1344 | Tracker, not a duplicate | #1340 tracks two child issues and was reopened on 2026-12-03 after an accidental closure (#1785). Leave it open. |

## Budget

- Research: one read-only medium child per item, about 15 minutes each, in waves of six by score order.
- Preparation cut-off: 05:15Z. Run deadline: 06:00Z. A selected item not prepared by the cut-off is reported as unprocessed, with the next owner.
- Ledger writes only through `roadmap pickup`, dry run first. Every new row keeps `ratings_provisional: true`.
- No builder lane, no capture in `2-WORKING`, no push to `development`, no issue closed.

## Tooling decision

The run uses the swept clone's own `utils/` for preflight and the ledger writer, at the same commit as the harness clone. Reason: with a separate harness clone, a relative `--project-doc` path resolves against the tool's own clone, not the swept repository.
