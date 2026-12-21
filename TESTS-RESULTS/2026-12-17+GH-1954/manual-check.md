# GH-1954 manual check: smoke and red control (documentation read, no suite, GH-831)

Inputs: `step9-before.txt` (start-task Step 9 at base `50ddc0d49`, lines 425–433) and `step9-after.txt`
(the edited Step 9, lines 425–438). Rubric, applied to both texts:
(a) names the source to read the rating from; (b) says to state it in the PR body; (c) names the
policy's route when the rating is missing or provisional; (d) skips the step when the repo has no such policy.

| Input | Before (base) | After (edited) |
|---|---|---|
| Missing risk (consumer issue with no plan doc: the #1602 case) | FAIL (a)(b)(c): the text lists only generic PR-body contents | PASS: read frontmatter, state "missing", name the Human-Mandatory Floor |
| Provisional (`risk: 2`, `ratings_provisional: true`) | FAIL (a)(b)(c) | PASS: state the value, flag it provisional, name the route the policy assigns |
| Rated, not provisional (`risk: 2`) | FAIL (a)(b) | PASS: state `risk: 2`; no floor named, because the "missing or provisional" clause does not fire |
| No policy (XYZ-forge itself: PDDA frontmatter exists, but no Slow Path routing policy) | n/a (nothing to disclose) | PASS (d): "with no such policy, skip it"; no new step fires |

**Main path (smoke).** Walking Step 9 for the #1602 shape: the author reaches the PR-body sentence,
reads the consumer policy (its floor gates on missing/provisional `risk`), finds no plan doc for the
issue, and writes "risk: missing → Human-Mandatory Floor (non-author human approval required)" in the
PR body before any review is requested. Verdict: PASS.

**Adjacent path (smoke).** Forge's own PR for this change: Forge declares no Slow Path routing
policy, so the sentence does not fire. The PR body for #1954 carries no routing disclosure. Verdict: PASS.

**Authority check.** The inserted text says "This writes no rating and changes no routing". No
ledger, label or rating write is introduced; `review-pr-xyz --super` §2 re-derivation is unchanged.

Verdict: before FAILS the rubric for every policy input; after PASSES all four. This is a documentation
read (manual judgment), not an executed workflow.
