---
gh_issue: 1828
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1828
title: "Decision authority by blast radius"
status: "In review (PR #1829, draft)"
created: 2026-12-04
updated: 2026-12-06
owner: operator (decision authority); orchestrator session (author)
doc_type: governance
effort: 1
complexity: 2
risk: 3
phases: 1
ratings_provisional: true
goal: "State in GUIDING-PRINCIPLES.md, AGENTS.md and README.md that the operator decides the R3-reserved boundaries and agents decide everything else within policy, without widening any agent authority."
rating:
rating_ovr:
is_manual_override: false
---

# GH-1828 · Decision authority by blast radius

## Status

| What was just completed | What's next |
|---|---|
| PR #1829 carries the policy text; a Codex review of head `0d743f0f0` found six issues and the takeover fixes narrow or clarify authority only. | Operator decides when #1829 lands. Refs #1328 R2/R3/R4/R8/R9/W1; the R4 text is the operator decision at issue #1328 comment 7433201344. |

## Scope

Docs only: `GUIDING-PRINCIPLES.md`, `AGENTS.md` (Semi-autonomous work), `README.md`, plus the Kickstart
handback Disclosures line so it agrees with R4. No gate, cap, check or containment control changes.
The ledger rating is proposed in the issue; ledger writes stay on the primary (R7/C3).

## Acceptance

- [x] Operator-reserved decisions are the R3 list; all other decisions are the agent's, recorded as its own.
- [x] No agent, supervisor or recorded decision raises R2's three rounds or a tool cap; a higher tool cap needs an explicit operator grant.
- [x] R4 mirror keeps "in-scope" and the supervisor-repaired tier; Kickstart disclosures name it.
- [x] The consult tie-break applies only among choices already within the run's authority.

## Evidence

Receipts under `relay-system/2026-12-04/` (cross-model consult, independent review) and
`TESTS-RESULTS/2026-12-06+GH-1828/provenance.jsonl` (runs cited by #1829, including the takeover review).
