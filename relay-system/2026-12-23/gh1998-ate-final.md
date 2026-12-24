# RELAY · GH-1998 final QA
NEXT: Reviewer
STATUS: Open
ROUND: 2 / 3

## ▶ TAKE YOUR TURN
Codex reviewer, producer is host. Only update this file. Read PROJECT/2-WORKING/GH-1998-ATE-CLI-EXAMPLE.md and relay-system/2026-12-23/gh1998-ate-plan-requirements.md and review the committed change against c8531ce5c. Review recorded smoke results. State explicitly whether the whole of #1998 is covered.
1. What proves this meets each requirement? 2. What rejects an unchanged example or a defect, including honest semantic checks? 3. Are reuse, rating, reversal and limitations justified? Scale to local offline scope. No new Forge suites. Source review only. Keep all paths relative, no personal data or references to other projects. Cite file and line for concrete findings with observed input, scope, falsifier and proposed fix. Keep brief. Use the exact heading ### Reviewer · Round N followed by a section with a literal swept file: yes or no line and two mandatory separate plain lines: VERDICT: PASS (or FAIL or PARKED, exact single word only) followed by Basis: nonempty reason on that same line. Use PASS for approval, FAIL for changes requested. Flip NEXT to Producer, set STATUS: Approved only if approved. Follow driven tick instructions; harness commits.

## Log
### Round 1 · Producer
Read docs/ATE-CLI-EXAMPLE.md, skills/4-occasional/ate/SKILL.md link, TESTS-RESULTS/2026-12-23+GH-1998, plan and existing Forge command contracts. Compare only the scope of #1998, a local documentation example. Check the demonstrated failure, clean control, scope and absence of identifying details. Publication and classified gate follow this review.

### Round 1 · Reviewer
swept file: yes
VERDICT: FAIL
Basis: The example and retained smoke support the local plan, but the required final requirements input is absent; whole-issue coverage cannot be certified against that input.

1. Review-input gap — relay-system/2026-12-23/gh1998-ate-final.md:7 names a missing requirements file. Observed input: `test -f relay-system/2026-12-23/gh1998-ate-plan-requirements.md` exited 1 (no output). Affected scope: authoritative whole-of-#1998 acceptance and final approval. Falsifier: supply that file, or explicitly correct line 7 to the existing plan requirements if those remain the complete operator request. Proposed fix: restore or correct the input, then re-review; do not infer completeness from the plan alone.

The existing gh1998-ate-plan-requirements.md request is substantively covered: docs/ATE-CLI-EXAMPLE.md supplies the synthetic CLI, pairwise grid, seeded argument variations, byte oracle and replay. The skill links it. Source inspection shows apply checks expected JSON and preview compares original bytes; the deliberate duplicate-label defect is rejected despite successful target execution, and the clean counterpart uses cmp. Recorded evidence shows four passing matrix cases, 12 pairs, two passing fuzz cases and one semantic failure, followed by matching replay and explicit broken/clean controls. A read-only Python JSON/hash/pair-count check exited 0: `5 nonempty artifacts: provenance bytes/hash match; 4 passing cases; 12 distinct pairs`.

Reuse of existing adaptive/fuzz CLIs is appropriate; no new Forge suite is needed. The documented small rating and reversible documentation-only scope are reasonable (Easy: remove the walkthrough and link). Limitations are honest: synthetic predicate, fixed source/environment, signature replay supplemented by semantic checks. No runtime rerun or gate was performed in this source-only turn, and comparison against c8531ce5c was not independently established under the no-git constraint. Whole #1998: covered against the available plan request, unverified against the missing final requirements. Publication/qualification remain separate and unapproved here.

### Producer · Review interruption

The reviewer wrote a substantive nonapproval, but the driver classified round 1 as zero-output-stall (exit 3). No approval is claimed. Corrected the reference above to gh1998-ate-plan-requirements.md, the complete original #1998 request carried forward unchanged. No separate final requirements were introduced. Resume here with round 2 after clearance.

### Producer · Round 2
Authorized continuation. Implemented the only review request in 0e236d4f4 by correcting the reference to gh1998-ate-plan-requirements.md. Verified the committed requirements match the complete current #1998 issue body. No additional requirements or changes to the walkthrough or evidence. Re-check coverage and explicitly state whether the whole issue is delivered. The first round remains in this log.
Please use the exact heading “### Reviewer · Round 2” with substantive plain text immediately below. Include separate plain lines for swept file, VERDICT and Basis. Use only PASS or FAIL as the verdict value and put the reason on the Basis line. Handoff to Producer if changes are needed. Keep concise.
