---
title: "GH-1869 · Thin triage route to conveyor"
status: Complete
created: 2026-12-07
updated: 2026-12-07
owner: Codex
gh_issue: 1869
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1869
goal: Make triage discoverable without duplicating preparation.
---

# GH-1869 · Thin triage route to conveyor

## Status

| What was just completed | What's next |
|---|---|
| Plan/final QA attested Approved; manual walks and docs gate pass | Publish PR to development; awaiting merge |

## Requirements and decisions

Operator decisions: `/triage` routes to conveyor; stops after published preparation,
then hands off to start-task/Jog. No automatic implementation or merge.
The issue requests a discoverable entry point for an existing issue's capture and
contract. Root cause is a missing named entry point, not a missing preparation owner.

## Recon and solution fit

Base: b008e623ab8032b3f917f7e4c8efef62d3e3ed1f (origin/development).
`skills/1-hourly/conveyor/SKILL.md` already owns RAW intake, recon, capture,
contract schema, PRS writes, validation, preparation publication and handoff.
`skills/1-hourly/idea/SKILL.md` only creates new issues; not a retrofit owner.
`skills/2-daily/start-marathon/SKILL.md` owns legacy marathon-triage and prepares
marathons rather than one issue. `start-task` executes work, beyond this stop.
`skills/README.md` prefers modes over new workflows. A small named discovery adapter
is necessary because the operator explicitly retains `/triage`; conveyor remains
the only workflow implementation. No new executables, queues, writers or tests.
Prior art: #1401 and merged PR #1514 establish conveyor's existing coverage.
Triangulate routing: non-code instruction change; reuse traced consumer path;
no runtime recon or new mechanism. Smallest viable bet: one instruction adapter
and index row. Merely renaming references would not make `/triage` discoverable.
Easy reversal: remove adapter/index row; conveyor and all stored state stay intact.
Blast radius: skill discovery and instruction routing only.

## Ordered plan

1. Add `skills/1-hourly/triage/SKILL.md` as a thin named adapter to the canonical conveyor URL. Forward original issue IDs/URLs and constraints; no ID uses conveyor clarification. Preserve bounds and authority. -> reading it must reach conveyor, with no copied preparation workflow.
2. Add Skills Index row and document adapter exception to mode-before-skill in skills README. Clarify conveyor owns triage preparation. -> no competing capture/contract owner.
3. Walk `/triage 1869` and no-ID input through adapter and conveyor; record manual checks and provenance under TESTS-RESULTS/2026-12-07+GH-1869. Baseline missing adapter is the red control. No new gate or test suites. -> published preparation then start-task/Jog handoff, missing IDs prompt clarification.
4. Final independent QA, classified docs qualification in disposable clone, publish PR to development. -> exact-head gates and receipts; no merge.

## Acceptance

- [x] Fresh skill tree defines triage and Skills Index lists it.
- [x] Adapter loads conveyor and forwards inputs without duplicating preparation logic.
- [x] Stops at published preparation; execution remains start-task/Jog responsibility.
- [x] Main and adjacent no-ID instruction walks recorded; docs gate and final QA pass.

## Rating rationale

2026-12-07 PRS read-back rated 55/35/50/95: missing discovery interrupts new-user
preparation but existing conveyor is a workaround; neutral appeal; small docs-only
adapter. Recurrence coverage: issue #1869 is one report today; #1401 / PR #1514
are prior implementation, not new incidents. Last 14 days vs preceding 14 days
trend unknown; no claim of growing incident rate. No operator score override.

## Non-goals and verification limits

No deployment/installation to app skill directories; source-tree discovery only.
No invented root-cause certainty in future captures; conveyor controls research.
No new contract schema, rating writer, implementation or marathon workflow.
No new tests, runners, fuzzers or gates (GH-831). Manual instruction walks verify
routing, not actual preparation publication for an unrelated issue.

## Checkout manifest

Task ID GH-1869. Live absolute paths kept in private handoff outside checkouts.
Task clone: XYZ-forge-gh1869-triage-route-2026-12-07. No helpers yet.

## Lessons Learned

NO_ENTRY: no observed outcome yet.

## Implementation evidence

Plan QA: relay-system/2026-12-07/gh1869-plan.codex.md (attested second review).
Manual walks: TESTS-RESULTS/2026-12-07+GH-1869/walks.md with provenance.
Lesson edit verdicts: adapter no observed runtime effect (textual walk only);
index no observed app effect. NO_ENTRY; no general lesson established.

Final QA: relay-system/2026-12-07/gh1869-final.codex.md.
Docs qualification: docs-gate.log (exit 0; 106 repository warnings).
Checkout manifest also contains task sibling suffixed -gate for qualification/push.

## PR review dispositions

- 4829608003: fixed stale frontmatter to active; PR awaits merge.
- 4829608014: declined medium-large metadata: small instruction adapter, no
  multi-phase runtime project. PDDA's requirement is scoped to medium-large work;
  existing PRS scores remain authoritative for pickup.
- 4829608025 and 4829608071: conveyor now explicitly owns URL-to-integer identity
  resolution and target verification before writes. Another repository cannot use
  this repository's pickup; HQ is used only within requested target scope.
- 4829608034: retained final-head 323fd4d3 push-gate output and provenance.
  Later evidence commits necessarily have a new hash; their own exact-head push
  gate is reported in the PR, rather than claiming a commit contains its own hash.
- 4829608050 (two findings): canonical roadmap update refreshes status and restores
  the active-doc pointer in rendered raw_text.

URL instruction walks: TESTS-RESULTS/2026-12-07+GH-1869/url-walks.md.
The adapter remains unchanged. Conveyor clarification is the single-owner fix;
no parser, guard or suite added. Author verified small review fixes; original
independent QA receipts cover the initial adapter, not this later clarification.
