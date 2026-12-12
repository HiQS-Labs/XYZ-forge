# Parked-20 disposition labels (2026-11-19 morning queue): reconciled 2026-11-29

Scope: the 20 issues `build_queue.py` sent to "Needs the operator" on 2026-11-19
(`TESTS-RESULTS/2026-11-19+GH-1527/queue-live.md`). Window: 2026-11-19 to 2026-11-29.

## Sources (three independent, all read-only)

1. **Draft** (Claude Sonnet 5.5, relay round 1, disposable clone): local repo evidence only; it could not reach GitHub.
2. **Codex** (consult, `relay-system/2026-11-28/parked20-second-opinion-195449/answer-A.md`): live GitHub.
3. **Antigravity CLI, Gemini 4 Argon High** (consult, `…/answer-B.md`): live GitHub, including a 300-PR scan and live reads of `development`.

Operator review: **confirmed 2026-11-28 (Pacific) in session chat**: "Those labels are ok to move forward with." The operator accepted the reconstructed labels; they did not re-derive each row.

## Reconciliation

- **Labels follow the window**, because the vocabulary defines `untouched` as no activity since 2026-11-19. Codex labelled by lifetime state instead and so relabelled eight issues; the facts it cites are the same pre-window PRs the other two list.
- **Agreement:** the draft and the Antigravity answer match on 19 of 20. Codex matches both on every in-window fact.
- **One taxonomy question, #1518:** `decided` (draft, Codex) or `built` (Antigravity). Kept as `decided`: the issue asked a question, the operator answered it, and the answer shipped as docs PR #1526 (`d7805a1c3`).
- **No issue is `closed-other` or `absorbed`** (all three agree).
- **Spot-checked by the orchestrator on 2026-11-29 (live `gh`):** PRs #1378, #1431, #1415, #1350, #1526, #1651 are merged on the dates and SHAs cited; #1376, #1414 and #1427 are open; #1414 has 9 of 9 boxes checked, #1376 0 of 9, #1427 0 of 5.

## Labels

| Issue | Label | Basis | Needs the operator |
| --- | --- | --- | --- |
| #1409 | decided | Operator comment 7242974661 (2026-11-28): required check "NOT NEEDED". Closed COMPLETED 2026-11-28T17:23:06Z. Base pin had shipped as PR #1413 on 11-16. | No |
| #1423 | built | PR #1677, merge `3422a277d` (2026-11-28). Closed COMPLETED 2026-11-28T22:54:48Z. | No |
| #1508 | built | PR #1539, merge `70480a188` (2026-11-20). Operator decision comment 7027882069. Closed COMPLETED 2026-11-20T05:48:23Z. | No |
| #1518 | decided | Operator comment 7027739394 (2026-11-20). Shipped as docs PR #1526, merge `d7805a1c3`. Closed COMPLETED 2026-11-20T01:43:11Z. | No |
| #1359 | partly-built | PR #1635 (2026-11-28), start-task checkout retirement, "Related to #1359". | Finish the remaining producers, or stop? |
| #1366 | partly-built | PR #1679 through child #1649 (2026-11-28). PR #1368 had landed 11-08. | Close the audit, or continue? |
| #1400 | partly-built | Scoreboard 13 of 20; Run C (#1695) pending. | No |
| #1376 | untouched (shipped before the window) | PR #1378, merge `ec62aa229` (2026-11-09), added the Flywheel skill. Still open, 0 of 9 boxes checked. | Close it? |
| #1414 | untouched (shipped before the window) | PR #1415 (2026-11-11) and PR #1445. Still open, 9 of 9 boxes checked. | Close it? |
| #1427 | untouched (shipped before the window) | PR #1431, merge `f8ae7f899` (2026-11-12), "Implements #1427. Does not auto-close it." Still open, 0 of 5 boxes checked. | Close it, leaving subscription caps to #1435? |
| #1344 | untouched (partly shipped before the window) | PR #1350 (2026-11-06) shipped part of the ask. | Is the remainder still wanted? |
| #1356 | untouched (partly shipped before the window) | PR #1361 and PR #1369 (2026-11-08); recorded "partial, not qualified". | Retire it? |
| #1358 | untouched (partly shipped before the window) | PR #1370 (2026-11-08). | Retire it? |
| #1475 | untouched (partly shipped before the window) | PR #1478 and PR #1490 (2026-11-15), Phases 1 and 2A. PR #1651 (2026-11-27) repaired a 2A regression. #1480 waits on it. | Are Phases 2B and 3 still wanted? |
| #1418 | untouched | The proving days that ran (#1610, #1611) belong to the #1400 arc, not this issue. | Is the separate five-bug run still planned? |
| #1353 | untouched | No delivery, no decision. | Still wanted? |
| #1360 | untouched | No delivery, no decision, no comments. | Still wanted? |
| #1435 | untouched | No delivery, no decision, no comments. | Do Claude caps default to subscription billing? |
| #1458 | untouched | No delivery, no decision, no comments. PR #1471 and PR #1501 left ledger write timing to it. | Still wanted? |
| #1528 | untouched | No delivery; one unchecked task in #1592. | Queue it? |

Tally: built 2, decided 2, partly-built 3, untouched 13 (7 of those shipped in whole or in part before the window).

## What this says about the 11-19 morning

Of the 15 "unclassified" items, 3 were resolved by ordinary work (#1409, #1423, #1508), 2 advanced (#1359, #1366), 2 only needed closing (#1376, #1414), 4 were partly done with an open remainder (#1344, #1356, #1358, #1475), and 4 had never been touched (#1353, #1360, #1458, #1528).

## Retention

Evidence is not committed. Retain under `TESTS-RESULTS/<date>+GH-<n>/` with this file and `provenance.jsonl` once an issue owns the morning-router work.
