# RELAY · GH-1998 plan QA
NEXT: Reviewer
STATUS: Open
ROUND: 1 / 3

## ▶ TAKE YOUR TURN
Codex reviewer, producer is host. Only update this file. First read only PROJECT/2-WORKING/GH-1998-ATE-CLI-EXAMPLE.md. Before any supplementary file, record 2–5 sentences each under What this proposes and How the existing system works, per this document, plus What it’s not. State that boundary. Then read requirements in relay-system/2026-12-23/gh1998-ate-plan-requirements.md and trace relevant source, labelling source-backed findings.
1. What proves this meets each requirement? 2. What rejects an unchanged example or a defect, including honest semantic checks? 3. Are reuse, rating, reversal and limitations justified? Scale to local offline scope. No new Forge suites. Source review only. Keep all paths relative, no personal data or references to other projects. Cite file and line for concrete findings with observed input, scope, falsifier and proposed fix. Keep brief. Append a Round N Reviewer section with a literal swept file: yes or no line and two mandatory separate plain lines: VERDICT: PASS (or FAIL or PARKED, exact single word only) followed by Basis: nonempty reason on that same line. Use PASS for approval, FAIL for changes requested. Flip NEXT to Producer, set STATUS: Approved only if approved. Follow driven tick instructions; harness commits.

## Log
### Round 1 · Producer
Bounded docs only. Verify the CLI flags against utils/py/{adaptive_ate,fuzz_engine}.py and the ATE skill. Main path clean matrix, adjacent path deliberate preview write and clean replay. Scope excludes library modifications and new test infrastructure.
