---
gh_issue: 1828
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1828
title: "Decision authority by blast radius"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-04
doc_type: feedback
effort: 1
complexity: 2
risk: 3
phases: 1
---

# GH-1828 · Decision authority by blast radius

In-repo capture and back-reference for [#1828](https://github.com/HiQS-Labs/XYZ-forge/issues/1828).
The live issue is the discussion surface; the policy text is carried by draft PR #1829.

## Ask

State that the operator decides the boundaries R3 lists in
[#1328](https://github.com/HiQS-Labs/XYZ-forge/issues/1328), data integrity and system reliability
among them, and that agents decide other matters only within policy: the guiding principles, the SOP,
`AGENTS.md`, the run's authorized scope and operator-issued overrides. Each consequential agent
decision is recorded as the agent's own. The change narrows or clarifies authority and widens none.

Canonical rule: `AGENTS.md` → Semi-autonomous work (R2 three-round ceiling, W1 tool caps raised only
by an explicit operator grant, R4 supervisor-repaired tier). The R4 wording is the operator decision at
[#1328 comment 7433201344](https://github.com/HiQS-Labs/XYZ-forge/issues/1328#issuecomment-7433201344).

## Notes

Ledger writes stay on the primary; the rating proposal lives in the issue body (see `PROJECT/PDDA.md`).
Receipts: `relay-system/2026-12-04/` and `relay-system/2026-12-06/`;
`TESTS-RESULTS/2026-12-06+GH-1828/provenance.jsonl`.

## Merge evidence

- PR #1829 merged 2026-12-07 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
