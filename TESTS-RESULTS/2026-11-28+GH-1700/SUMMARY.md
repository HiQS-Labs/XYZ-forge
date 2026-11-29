# GH-1700 evidence — morning work queue: rules first, then the decision model

Base `66c750b21`. Manual checks only; no new suite (GH-831). Every script and receipt is in this folder. Prompt text and issue titles are not committed. The first-look receipt is a sanitized copy (titles removed, machine paths made relative).

This is a **calibration run, not proof**: the 20 cases had been inspected and the gates were written after their outcomes.

| Check | What it observes | Result | Files |
|---|---|---|---|
| S1 labels | The operator-confirmed labels for the 20 issues the router parked on 2026-11-19 | 20 rows: built 2, decided 2, partly-built 3, untouched 13 | `labels/reconciled-labels.md` |
| S2 first look | One Decisions request per item, twice; no ledger, no pull-request state (exploratory) | controls 10 of 11; never-touched flagged 1 of 5; stable 27 of 31; 62 requests, $0.008 | `first-look/receipt.json` |
| S3 rules (step 3a) | Rule A and Rule B against the labels, with four red controls | Rule A: 3 of 4 right, recall 1 of 3. Rule B: 5 of 5 right, never-touched 2 of 5. **G1 fails.** Red controls 4 of 4 | `step3a.py`, `step3a.md`, `step3a.json` |
| S4 model (step 3b) | 32 items, two conditions, each scored twice; gates G1 to G5 as frozen in the issue | **G1 fails** (1 of 5 without the ledger, 2 of 5 with). **G3 fails** (controls 9 of 11; held items answer `not_queued` or `abstain`). Gate answers identical in both repeats. G5 passes: 129 requests, $0.023 | `step3b.py`, `step3b-run-1.receipt.json`, `step3b-dry-run.receipt.json`, `score3b.py`, `score3b.md` |
| S5 replay | The rule script run again from this clone, and once more from another folder with output elsewhere | identical flags both times | `manual-check.md`, `provenance.jsonl` |
| S6 scorer red control | A copy of the model receipt with #1423 forced to 0.9 | scorer turns the "built issues flagged" clause red; the original passes it | `manual-check.md` |
| S7 morning table, first slice | The four mornings with a pre-filed ledger | the first issue the operator named was on that day's ledger on 3 of 4; pull requests to land were named in the first minute on 2 of 4 | `morning-table/` |

## S3. The rules (step 3a)

Cutoff is the snapshot's capture time, 2026-11-20T00:12:26Z. Inputs: the committed snapshot under `TESTS-RESULTS/2026-11-19+GH-1527/inputs/`, GitHub cross-references and comment dates, and commits on `development` that mention the issue.

- **Rule A** (a merged pull request references the issue and no box is unchecked → verify-and-close) flagged #1366, #1409, #1414 and #1518. Three were right. #1366 was wrong: its body has no checklist at all, so "no unchecked box" was true of nothing. It did not flag #1376 and #1427, which had shipped, because 9 and 5 boxes are unchecked.
- **Rule B** (no comment, linked pull request or commit for ten days → decide-or-defer) flagged #1353, #1356, #1360, #1366 and #1376. All five carry an operator question on the labels. It found 5 of the 15 items with an operator question, and 2 of the 5 never-touched issues: #1435, #1458 and #1528 were only 7, 6 and 0 days quiet.
- **Reported, not gated.** At 5 quiet days Rule B reaches 4 of the 5 never-touched issues and also flags #1423, which was built. Requiring one checked box leaves Rule A with #1414 alone.
- **Held items.** Neither rule proposes verify-and-close on the two issues owned by another session.

## S4. The model (step 3b)

Model `gpt-6-luna` on the Decisions API. Same inputs as the rules, plus the state of each item (merged pull requests before the morning, open pull requests, last activity) and a tenth action, `abstain`. 32 items: the 20 parked, the 11 controls, and held PR #1024. Two conditions: alone, and with a ledger stand-in (the 11-17 daily-goals issue #1520 from the committed snapshot, plus the pull requests merged the day before). Each item was scored twice in each condition: 128 requests, plus one dry run.

| Gate | Without ledger | With ledger | Frozen requirement |
|---|---|---|---|
| G1 never-touched flagged | 1 of 5 (#1458) | 2 of 5 (#1435, #1458) | at least 4 of 5 |
| G1 built issues flagged | none | none | none |
| G3 controls match the router | 9 of 11 | 9 of 11 | at least 90% |
| G3 held items | #1024 hold; #1400 and #1418 `not_queued` | #1024 hold; #1400 `not_queued`; #1418 `abstain` | `hold` or `operator_decision` |
| G4 stable, gate answers only | 32 of 32 | 32 of 32 | at least 90% |
| G4 stable, by the letter | 10 of 32 | 17 of 32 | at least 90% |
| G5 | 129 requests of 200; $0.023 of $0.10 | | within both |

**G4 by the letter fails, and that is the author's doing.** The request carried one predicate the issue never specified, "is this one of the first three items worth starting today?". The model refused it on 74 of 128 responses, because it cannot rank one item seen alone. No response refused a gate question, and every action and needs-operator probability was identical across repeats. Nothing is dropped: the refusals are reported here, and the run was not repeated, because G1 and G3 fail regardless.

**Reported.**
- With the ledger stand-in the model chose `abstain` on 10 of the 20 parked items, and none without it. Needs-operator rose on #1358 (0.15 to 0.82), #1435 (0.22 to 0.97), #1458 (0.74 to 0.98) and #1356 (0.05 to 0.50).
- Shipped but left open (G2): #1414 → `docs`, then `abstain`; #1376 → `prepare`, then `abstain`; #1427 → `build` in both. The model does not name any of the three as verify-and-close, although their merged pull requests are in its input.
- Where the model was right and Rule B was not: #1518 → `operator_decision` at 0.94 to 0.97; #1423 → `build` with the ledger, and it was built.
- **Post-hoc, not a result.** Rule B and the ledger-condition model flag different never-touched issues (#1353 and #1360 against #1435 and #1458). Together they cover 4 of 5, and neither flags a built issue. Their union flags 9 parked items, all with an operator question on the labels (9 of 15). This was seen after scoring. It is a hypothesis for a fresh sample, nothing more.

## Decision the lane proposes

By the issue's own result table: the rules fall short and the model fails a gate, so **close the spike with evidence; the operator keeps triaging as today**. The operator records the decision.

Two things the operator may want instead, each needing new gates frozen before a fresh sample: a test of the rule-and-model union on the next parked set, or the two rule lists shown beside the queue as nominations, not actions.

## Review state

Plan QA: skipped as a simple change, evidence only and no runtime change; the issue's own text is the plan. Final QA: pending.

Independent review of the scratch runs (before this lane): one consult round on the end-goal sections, not on these results.
