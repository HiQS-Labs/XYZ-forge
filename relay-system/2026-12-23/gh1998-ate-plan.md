# RELAY · GH-1998 plan QA
NEXT: Producer
STATUS: Approved
ROUND: 1 / 3

## ▶ TAKE YOUR TURN
Codex reviewer, producer is host. Only update this file. First read only PROJECT/2-WORKING/GH-1998-ATE-CLI-EXAMPLE.md. Before any supplementary file, record 2–5 sentences each under What this proposes and How the existing system works, per this document, plus What it’s not. State that boundary. Then read requirements in relay-system/2026-12-23/gh1998-ate-plan-requirements.md and trace relevant source, labelling source-backed findings.
1. What proves this meets each requirement? 2. What rejects an unchanged example or a defect, including honest semantic checks? 3. Are reuse, rating, reversal and limitations justified? Scale to local offline scope. No new Forge suites. Source review only. Keep all paths relative, no personal data or references to other projects. Cite file and line for concrete findings with observed input, scope, falsifier and proposed fix. Keep brief. Append a Round N Reviewer section with a literal swept file: yes or no line and two mandatory separate plain lines: VERDICT: PASS (or FAIL or PARKED, exact single word only) followed by Basis: nonempty reason on that same line. Use PASS for approval, FAIL for changes requested. Flip NEXT to Producer, set STATUS: Approved only if approved. Follow driven tick instructions; harness commits.

## Log
### Round 1 · Producer
Bounded docs only. Verify the CLI flags against utils/py/{adaptive_ate,fuzz_engine}.py and the ATE skill. Main path clean matrix, adjacent path deliberate preview write and clean replay. Scope excludes library modifications and new test infrastructure.

### Round 1 · Reviewer · initial reading boundary
What this proposes: Add a runnable walkthrough linked from the ATE skill, using a synthetic settings CLI and byte-comparing wrapper. It combines pairwise preview/apply coverage with seeded argument variation and a replayable deliberately broken preview.

How the existing system works, per this document: The ATE skill currently lists separate CLIs, and existing grids or classifier status alone do not establish preview immutability. The plan describes adaptive_ate.py as generating/running pair coverage and fuzz_engine.py as supplying fixed-seed argument variations; these are document claims pending source review.

What it’s not: This is local offline documentation work, excluding library changes, new Forge suites and runner infrastructure. Boundary: only the proposed plan was read for this reconstruction; supplementary requirements and implementation sources follow after this record.

### Round 1 · Reviewer · assessment
swept file: yes
VERDICT: PASS
Basis: The bounded plan covers all three requirements, includes a semantic red control and clean counterpart, and reuses the existing CLIs without adding Forge suites. Approval is for the plan, not implementation or gate completion.

Requirement evidence: PROJECT/2-WORKING/GH-1998-ATE-CLI-EXAMPLE.md:35 requires the synthetic CLI, grid-driven preview/apply, both formats, optional setting, nonempty complete pair coverage and expected apply content. Line 36 requires fixed-seed argument variation, before/after comparison, preservation and exact replay of a successful-but-writing preview, then its clean counterpart. Line 37 requires execution from the reader entry point and retained manual evidence. These are acceptance obligations, not completed results.

Source-backed checks: skills/4-occasional/ate/SKILL.md:22–23 identifies the separate pairwise and fuzz CLIs. utils/py/adaptive_ate.py:234 reports cases, required/covered pairs and completeness; :258 renders flags; :379–399 substitutes the wrapper command and captures its exit/stderr; :503–519 supports generation and execution. utils/py/fuzz_engine.py:280–310 feeds seeded argv into the target and records corpus/telemetry; :438–447 replays corpus argv but only compares the recorded output vector. Thus the plan's explicit byte failure and clean replay are necessary semantic evidence, not redundant classifier checks.

Rejection criteria: an unchanged example cannot satisfy the required linked walkthrough and executed reader commands. Empty coverage, an apply no-op, or a preview defect that only reproduces an exit signature fails lines 35–37. Implementation review should inspect the actual grid, wrapper, reset state and saved failing argv against those obligations.

Reuse/rating/reversal: separate CLI reuse matches the existing skill and keeps the oracle in the target harness. The low effort/complexity/risk and documentation rollback are proportionate to the offline synthetic scope. The recurrence/rating history at line 31 remains attributed plan context, not independently verified here.

Limits: Source review only; no suites, fixtures or phase gate were executed, and no later gate is assumed. Graph discovery found no index for this checkout and coverage returned "project not found or not indexed"; the relevant source ranges were read directly instead. No blocking findings or external-runtime claims require a clone probe.

### Attestation · relay-drive — 2026-12-24T01:29:34Z
task: RELAY-gh1998-ate-plan
reviewer: codex
status: Approved
reviewed-head: 47c7df6fd9901fe4698ad6b982959917b8ebb8e6
added-range: 1631+3438
added-sha256: 3f8b5a40f1377fdafcac00671b6072f9348bb4867f5e3aa1c9843ec46a4628af
gate-run: undeclared
