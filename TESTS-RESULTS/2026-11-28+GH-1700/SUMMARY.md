# GH-1700 evidence — morning work queue: rules first, then the decision model

Base `66c750b21`. Manual checks only; no new suite (GH-831). Every script and receipt is in this folder. Prompt text and issue titles are not committed. The first-look receipt is a sanitized copy (titles removed, machine paths made relative).

This is a **calibration run, not proof**: the 20 cases had been inspected and the gates were written after their outcomes.

| Check | What it observes | Result | Files |
|---|---|---|---|
| S1 labels | The operator-confirmed labels for the 20 issues the router parked on 2026-11-19 | 20 rows: built 2, decided 2, partly-built 3, untouched 13 | `labels/reconciled-labels.md` |
| S2 first look | One Decisions request per item, twice; no ledger, no pull-request state (exploratory) | controls 10 of 11; never-touched flagged 1 of 5; stable 27 of 31; 62 requests, $0.008 | `first-look/receipt.json` |
| S3 rules (step 3a) | Rule A and Rule B against the labels, with five red controls | Rule A: 3 of 4 right, recall 1 of 3. Rule B: all 5 flagged items carry an operator question; never-touched 2 of 5. **G1 fails.** Red controls 5 of 5 | `step3a.py`, `step3a.md`, `step3a.json` |
| S4 model (step 3b) | 32 items, two conditions, each scored twice; gates G1 to G5 as frozen in the issue | **G1 fails** (1 of 5 without the ledger, 2 of 5 with). **G3 fails** (controls 9 of 11; held items answer `not_queued` or `abstain`). **G4 fails by the letter** (10 and 17 of 32 stable); on the gate answers alone, a diagnostic and not the frozen gate, 32 of 32. G5 passes: 129 requests and $0.023 for the gated run, 191 and $0.031 counting the first look | `step3b.py`, `step3b-run-1.receipt.json`, `step3b-dry-run.receipt.json`, `score3b.py`, `score3b.md` |
| S5 replay | The rule script run again from this clone, and once more from another folder with output elsewhere | identical flags both times | `manual-check.md`, `provenance.jsonl` |
| S6 red controls | A copy of the model receipt with #1423 forced to 0.9; copies over one cap at a time; the rule script's own five controls | the scorer turns the "built issues flagged" clause red and fails each cap on its own; forcing a rule onto a built issue turns the rule script's built clause red | `manual-check.md`, `step3a.md` |
| S7 morning table, first rows | One morning with a saved queue and the four with a pre-filed ledger | for the four, the lowest in-range number in the operator's first prompt that names one is on that day's ledger on 3 of 4; pull-request numbers appear in the first minute on 2 of 4. A number is not attributed to a repository, and the parked set is missing for those four mornings. None of the four has a complete outcome window, and for the saved morning no seven-day outcome was measured: the labels follow a ten-day window. Not measured: the first work dispatched, or any intention to land | `morning-table/mornings.md` |

## S3. The rules (step 3a)

Cutoff is the snapshot's capture time, 2026-11-20T00:12:26Z. Inputs: the committed snapshot under `TESTS-RESULTS/2026-11-19+GH-1527/inputs/`, GitHub comment dates and cross-references, and commits on `development` that mention the issue.

- **Rule A** (a merged pull request references the issue and no box is unchecked → verify-and-close) flagged #1366, #1409, #1414 and #1518. Three were right. #1366 was wrong: its body has no checklist at all, so "no unchecked box" was true of nothing. It did not flag #1376 and #1427, which had shipped, because 9 and 5 boxes are unchecked.
- **Rule B** (no comment, linked pull request or commit for ten days → decide-or-defer) flagged #1353, #1356, #1360, #1366 and #1376. All five carry an operator question on the labels. It found 5 of the 15 items with an operator question, and 2 of the 5 never-touched issues: #1435, #1458 and #1528 were only 7, 6 and 0 days quiet.
- **Link dates.** A linked pull request counts from the day it was linked (its cross-reference event) and again from its merge date. The first pass dated it by its creation. Re-run with link dates, no flag and no quiet-day count changed (`step3a.json` keeps `last_link`; `manual-check.md`, M9).
- **Reported, not gated.** At 5 quiet days Rule B reaches 4 of the 5 never-touched issues and also flags #1423, which was built. Requiring one checked box leaves Rule A with #1414 alone.
- **Built issues.** Neither rule flags #1423 or #1508, the two issues later built. Rule B does flag #1376, which had shipped before the window and whose label carries the operator question "Close it?".
- **Held items.** Neither rule proposes verify-and-close on the two issues owned by another session.

## S4. The model (step 3b)

Model `gpt-6-luna` on the Decisions API. 32 items: the 20 parked, the 11 controls, and held PR #1024. Two conditions: alone, and with a ledger stand-in (the 11-17 daily-goals issue #1520 from the committed snapshot, plus the pull requests merged the day before). Each item was scored twice in each condition: 128 requests, plus one dry run.

**What the model saw, and did not.** A smaller input than the rules: title, labels, section headings, the first 1,500 characters of the body, merged and open pull requests with titles, and a last-activity date built from issue creation and pull-request dates. It did not see comment dates or commit mentions, and for a long issue it did not see the rest of the body. The result applies to these recorded inputs, not to the issue's full text. The action list carried a tenth action, `abstain`.

| Gate | Without ledger | With ledger | Frozen requirement |
|---|---|---|---|
| G1 never-touched flagged | 1 of 5 (#1458) | 2 of 5 (#1435, #1458) | at least 4 of 5 |
| G1 built issues flagged | none | none | none |
| G1, every other parked item flagged | #1518 | #1356, #1358, #1518 | reported |
| G1, control items flagged | #1473 | #1374, #1473 | reported |
| G3 controls match the router | 9 of 11 | 9 of 11 | at least 90% |
| G3 held items | #1024 `hold`; #1400 and #1418 `not_queued` | #1024 `hold`; #1400 `not_queued`; #1418 `abstain` | `hold` or `operator_decision` |
| G4 stable, gate answers only (diagnostic, not the frozen gate) | 32 of 32 | 32 of 32 | not a gate |
| G4 stable, by the letter | 10 of 32 | 17 of 32 | at least 90% |
| G5 | 129 requests of 200 and $0.023 of $0.10; with the first look, 191 and $0.031 | | within both |

"Flagged" here means needs-operator at or above 0.5 in both repeats. An either-repeat rule gives the same counts on this receipt. The held pull request is not flagged in either condition.

**G4 fails by the letter, and that is the author's doing.** The request carried one predicate the issue never specified, "is this one of the first three items worth starting today?". The model cannot rank one item seen alone. 74 of the 128 responses carry a refusal: all 74 refused that predicate, and 6 of them also refused `actionable_without_person`. No response refused a gate question, and every action and needs-operator probability was identical across repeats. Nothing is dropped: the refusals are reported here, and the run was not repeated, because G1 and G3 fail regardless and a full re-run would pass the request cap.

**Reported.**
- With the ledger stand-in the model chose `abstain` on 10 of the 20 parked items, and none without it. Needs-operator rose on #1358 (0.15 to 0.82), #1435 (0.22 to 0.97), #1458 (0.74 to 0.98) and #1356 (0.05 to 0.50).
- Shipped but left open (G2): #1414 → `docs`, then `abstain`; #1376 → `prepare`, then `abstain`; #1427 → `build` in both. No shipped-open item received `verify_and_close`. The response format, one action and four yes/no probabilities, cannot name a merged pull request for an item, so G2's pull-request nominations are unmeasured, and so is a close recommendation's citation of acceptance evidence. It cannot rank items either, so the planned do-first shortlist was not produced and has no comparison.
- #1518 → `operator_decision` at 0.94 to 0.97: the model saw a decision-shaped item at the cutoff. The label records that the operator answered it as a matter of course, so this is not a match with an operator-question label. #1423 → `build` with the ledger, and it was built.
- **Post-hoc, not a result.** Rule B and the ledger-condition model flag different never-touched issues (#1353 and #1360 against #1435 and #1458). Together they cover 4 of 5, and neither flags a built issue. Their union flags 9 parked items; 8 of the 9 carry an operator question on the labels (8 of 15), and the ninth is #1518. This was seen after scoring. It is a hypothesis for a fresh sample, nothing more.

## Decision the lane proposes

By the issue's own result table: the rules fall short and the model fails a gate, so **close the spike with evidence; the operator keeps triaging as today**. The operator records the decision.

Two things the operator may want instead, each needing new gates frozen before a fresh sample: a test of the rule-and-model union on the next parked set, or the two rule lists shown beside the queue as nominations, not actions.

## Gate

Route: full, by the classifier's "kernel/gate surface" rule, because this folder holds Python scripts; the branch changes no ledger (`route.log`). Until 2026-11-29 the branch also carried a roadmap row for #1700 and a working doc under `PROJECT/2-WORKING/`. Both were removed at the operator's request, so that the pull request changes no ledger while Run C (#1695) is live; the document gate requires a ledger row for an active working doc. The rating is recorded at the top of the issue. The first full-gate run below was on the earlier head, which did carry the ledger row. In the disposable verification clone, on `9ccc86e57`: `ci-local.sh --fast` passed all seven steps, and the PDDA run had no errors (54 warnings, all in other docs). The focused Codex shim check, run there before the review, passed 43 of 43. The full suite runs once at push, by the pre-push hook (`suites-and-gate.log`).

## Review state

Plan QA: skipped as a simple change, evidence only and no runtime change; the issue's own text is the plan. Final QA: Codex round 1 asked for changes (two blockers, four shoulds, one nit) and round 2 asked for three more; all were corrected in this folder. A second opinion by GLM-5.3-Flash added the request total with the first look, the diagnostic label, and a red control for the rules' built-issue clause. Round 3, the last within the cap, ended `Changes requested` with two shoulds and one nit. All three were fixed after that round and have not been re-reviewed. **The relay is not approved; it closed at its cap.** The thread is `relay-system/2026-11-28/gh1700-final-qa.md`.
