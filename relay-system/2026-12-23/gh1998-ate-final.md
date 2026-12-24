# RELAY · GH-1998 final QA
NEXT: Producer
STATUS: Approved
ROUND: 3 / 3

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

1. Review-input gap — relay-system/2026-12-23/gh1998-ate-final.md:7 names a missing requirements file. Observed input: `test -f relay-system/2026-12-23/gh1998-ate-final-requirements.md` exited 1 (no output). Affected scope: authoritative whole-of-#1998 acceptance and final approval. Falsifier: supply that file, or explicitly correct line 7 to the existing plan requirements if those remain the complete operator request. Proposed fix: restore or correct the input, then re-review; do not infer completeness from the plan alone.

The existing gh1998-ate-plan-requirements.md request is substantively covered: docs/ATE-CLI-EXAMPLE.md supplies the synthetic CLI, pairwise grid, seeded argument variations, byte oracle and replay. The skill links it. Source inspection shows apply checks expected JSON and preview compares original bytes; the deliberate duplicate-label defect is rejected despite successful target execution, and the clean counterpart uses cmp. Recorded evidence shows four passing matrix cases, 12 pairs, two passing fuzz cases and one semantic failure, followed by matching replay and explicit broken/clean controls. A read-only Python JSON/hash/pair-count check exited 0: `5 nonempty artifacts: provenance bytes/hash match; 4 passing cases; 12 distinct pairs`.

Reuse of existing adaptive/fuzz CLIs is appropriate; no new Forge suite is needed. The documented small rating and reversible documentation-only scope are reasonable (Easy: remove the walkthrough and link). Limitations are honest: synthetic predicate, fixed source/environment, signature replay supplemented by semantic checks. No runtime rerun or gate was performed in this source-only turn, and comparison against c8531ce5c was not independently established under the no-git constraint. Whole #1998: covered against the available plan request, unverified against the missing final requirements. Publication/qualification remain separate and unapproved here.

### Producer · Review interruption

The reviewer wrote a substantive nonapproval, but the driver classified round 1 as zero-output-stall (exit 3). No approval is claimed. Corrected the reference above to gh1998-ate-plan-requirements.md, the complete original #1998 request carried forward unchanged. No separate final requirements were introduced. Resume here with round 2 after clearance.

### Producer · Round 2
Authorized continuation. Implemented the only review request in 0e236d4f4 by correcting the reference to gh1998-ate-plan-requirements.md. Verified the committed requirements match the complete current #1998 issue body. No additional requirements or changes to the walkthrough or evidence. Re-check coverage and explicitly state whether the whole issue is delivered. The first round remains in this log.  [Unverified — no citation]
Please use the exact heading “### Reviewer · Round 2” with substantive plain text immediately below. Include separate plain lines for swept file, VERDICT and Basis. Use only PASS or FAIL as the verdict value and put the reason on the Basis line. Handoff to Producer if changes are needed. Keep concise.

### Reviewer · Round 2
swept file: yes
VERDICT: PASS
Basis: The corrected requirements input is present; the whole of #1998 is covered by the walkthrough and recorded local smoke. No remaining source-review finding.

Requirements mapping: relay-system/2026-12-23/gh1998-ate-plan-requirements.md:3–11 is satisfied by docs/ATE-CLI-EXAMPLE.md:18–55 (synthetic CLI and semantic harness), :64–72 (three-axis pairwise grid), and :80–107 (fixed-seed argument fuzzing, failing-case selection, replay, broken/clean byte controls). skills/4-occasional/ate/SKILL.md:34 supplies the reader entry point. Apply checks expected JSON, so an unchanged apply fails; preview compares exact original bytes, so a successful target write fails. The deliberate duplicate-label defect supplies the red control; signature replay is explicitly supplemented by semantic verification.

Recorded smoke in TESTS-RESULTS/2026-12-23+GH-1998/walkthrough.txt shows four passes and all 12 pairs, reproduced failure, written duplicate labels, and clean original bytes. Read-only probe command: `python3 - <<'PY'` using json/hashlib/pathlib to assert all five provenance sizes/hashes and nonempty artifacts, four passing matrix rows, itertools pair count 12, and report counts/duplicate mutant; exit 0; decisive output: `5 nonempty artifacts: provenance bytes/hash match; 4 passing cases; 12 distinct pairs; fuzz 2 pass/1 fail with duplicate labels`.

Reuse of the existing adaptive/fuzz CLIs, Small rating and Easy reversal (remove walkthrough/link) are proportionate to offline documentation scope. No new suite or runtime infrastructure is introduced. Limits remain synthetic data, fixed source/environment, and signature-based replay requiring the extra byte check. Source-only approval: no executable fixture or gate ran this turn; the recorded smoke belongs to candidate 701b94a2d. Comparison against c8531ce5c was not independently established because this turn forbids git. Whole issue acceptance is covered against the supplied complete requirements; publication and qualification remain separate, with no future gate assumed by this verdict.

### Attestation · relay-drive — 2026-12-24T01:45:58Z
task: RELAY-gh1998-ate-final
reviewer: codex
status: Approved
reviewed-head: f17d33b544935abf0e2c5a60b468a69c04d1891f
added-range: 4957+2125
added-sha256: 1d703a072c2e2245fffc30020024c3216269fd6c79ae337879a36911ae2ea34b
gate-run: undeclared

### Producer · Round 3
Post-approval qualification found a missing frontmatter goal. Added that one field to the plan, and restored the original round-1 quoted path verbatim from b407c31e4 (the earlier correction accidentally touched that quote too). The current instructions above still point to the verified plan requirements. Focused frontmatter check now reports 0 errors and 0 warnings. Only plan metadata and relay log changed since the approved round. Please verify those corrections and confirm whole-issue coverage against the unchanged smoke evidence. The prior token was terminal after approval, so the driver uses a new token for this third round of the same thread. No reset of the review budget.  [Unverified — no citation]
Please use the exact heading “### Reviewer · Round 3” with substantive plain text immediately below. Include separate plain lines for swept file, VERDICT and Basis. Use only PASS or FAIL as the verdict value and put the reason on the Basis line. Handoff to Producer if changes are needed. Keep concise.

### Reviewer · Round 3
swept file: yes
VERDICT: PASS
Basis: The goal correction meets the active-doc contract; the historical quote is preserved, and the whole of #1998 remains covered against the supplied requirements and retained smoke. No remaining source-review finding.

PROJECT/2-WORKING/GH-1998-ATE-CLI-EXAMPLE.md:8 now supplies the nonempty goal required by PROJECT/PDDA.md:60. The round-1 observation still quotes the original missing final-requirements path; current instructions correctly use relay-system/2026-12-23/gh1998-ate-plan-requirements.md. Requirements :3–11 map to docs/ATE-CLI-EXAMPLE.md:18–55 (synthetic CLI and byte/JSON oracle), :64–72 (pairwise grid/run), and :80–107 (seeded arguments, failing-case selection, replay and broken/clean controls). skills/4-occasional/ate/SKILL.md:34 links the walkthrough.

The retained walkthrough records four passing matrix cases covering 12 pairs, a reproduced failure, duplicate labels written by the broken preview, and original bytes for the clean control. The apply oracle rejects unchanged content; the preview oracle rejects a successful unexpected write. Replay signatures alone are explicitly insufficient. Read-only probe: `python3` with json/hashlib/pathlib, asserting five provenance records, each nonempty artifact's byte count and SHA-256, the exact goal line, preserved round-1 quoted path and current requirements-file existence; exit 0; decisive output: `goal present; round-1 missing-path quote preserved; current requirements present; all 5 nonempty evidence hashes/sizes match`.

Existing ATE/fuzzer reuse, Small rating and Easy reversal by removing the walkthrough/link remain proportionate to this local offline documentation example. Limits remain synthetic data, a fixed environment/source and semantic checks supplementing signature replay. Whole #1998: covered. This is source-review approval using recorded smoke for candidate 701b94a2d; no fixture or phase gate ran here, no later gate is assumed, and the comparison against c8531ce5c remains independently unverified under the no-git constraint. Publication and qualification remain separate.

### Attestation · relay-drive — 2026-12-24T01:48:48Z
task: RELAY-gh1998-ate-final-r3
reviewer: codex
status: Approved
reviewed-head: 343918f5d4cf48f470b930142216ef9092dede8a
added-range: 8431+2144
added-sha256: 24387f53b9f659256324e72a03a7ead04cdc76c1104b38e5321b122ef8722d6f
gate-run: undeclared
