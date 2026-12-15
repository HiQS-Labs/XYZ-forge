---
gh_issue: 1922
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1922
title: "GH-1922: Advance from recon to a reviewed PR"
status: in-progress
created: 2026-12-14
updated: 2026-12-14
owner: Codex
goal: "Start well-grounded fixes and new features without another permission prompt."
doc_type: feedback
effort: 2
complexity: 2
risk: 2
phases: 1
---

## Status

| What was just completed | What's next |
|---|---|
| PR #1923 passed initial CI. Added triage fields and corrected the roadmap export after review | Verify the updated PR head before merge |

## Recon and scope

[Issue #1922](https://github.com/HiQS-Labs/XYZ-forge/issues/1922) · Checkout Manifest GH-1922.
Base 07b0fd52154bbf2814bdd44bed55504bd674eae6. Triangulate → crossing, recon and falsification.
At skills/2-daily/advance/SKILL.md lines 29–40 and 81–86 the campaign must trace to
the operator, with no explicit transition from research to delivery. At
skills/1-hourly/start-task/SKILL.md lines 25–34 an execution invocation already
covers ordinary writes through PR. Change only Advance. Its UI prompt keeps the step cap.
A ready PR is the ceiling, subject to the remaining count and operator limits.

2026-12-14 ledger readback 61/40/50/87. Requested now to avoid repeated handoffs,
moderate delay and risk of unnecessary public work, neutral appeal, localized text.
Issue title search for Advance found related work #1848 and #1852 Dec 1–14
and none Nov 17–30. Neither documents the same incident. Comment and reopening
coverage is incomplete, so recurrence is unknown.

## Objective

Extend `/advance` so sufficient recon can flow directly into `/start-task`, without redundant confirmation, when the operator has authorized advancement and the work is either a concrete problem or concrete new feature with a credible solution path, verifiable acceptance, and strong operator signals they will likely implement it. Completion remains a reviewed, ready PR when scope and remaining steps permit.

## Design

Make `/advance` own the eligibility decision and handoff. Reuse `/start-task`’s existing execution grant. Reuse existing intake, recon, isolation, QA, budget, checkpoint, and handback machinery. Record the operator-authority pointer and anchor `Goal / Done when / Mode` before execution.

The workflow remains stoppable at every acceptance check, explicit limit, blocker, pause, or exhausted budget. Rollback is Easy: revert the skill-document edits. Recon, implementation, and QA effort may become sunk expenditure if later evidence invalidates the task; stop further work rather than spending more to justify prior effort.

## Alternative, risks, and non-goals

- **Always reconfirm:** safer but defeats standing authority and repeats answered questions.
- **Auto-start any recommendation:** rejected; agent-authored ideas do not establish operator authority.
- Risk: over-eager execution or silently expanding scope. Mitigate with explicit eligibility, refusal cases, latest-steering precedence, and preserved consequential-decision asks.
- Non-goals: autonomous merge/deploy, irreversible effects, new execution machinery, new tests, relaxed QA, or extra retries, timers, runtime, and spending authority.

## Implementation and verification

1. **Witness the red baseline:** trace an eligible `/advance` request through the current `/start-task` handoff using existing coverage or a recorded manual scenario -> expect no explicit authority for automatic execution from those signals alone.
2. **Document the direct handoff and eligibility rule** -> expect the same scenario to invoke `/start-task` immediately and proceed through its ordinary fresh-clone, plan-QA, implementation, final-QA, and ready-PR stages.
3. **Exercise adjacent cases:** counted `/advance`, `until-complete`, pause/resume, repair limits, explicit “plan only,” “hold after QA,” reviewer overrides, and existing-fix candidates -> expect all caps, safeguards, confirmations, and per-agent QA-round accounting to remain unchanged.
4. **Exercise refusal cases:** vague ideas, absent credible path or acceptance, weak implementation signals, unresolved consequential decisions, missing permissions, and blockers -> expect a targeted question or classified handback before external writes.
5. **Verify final boundaries and documentation consistency** -> expect no implicit merge, deployment, destructive cleanup, scheduling, or budget expansion; parent-run existing gates and QA pass with no new tests.

## Round 1 clarifications

An operator selecting the export format and specifying the expected result in the
current campaign can demonstrate implementation intent. Research volume, agent
suggestions or a request to compare formats alone cannot. Compare base Advance
against Start-task lines 25–28. Discussion alone grants no writes, and the base
lacks the rule making this qualified handoff an execution invocation.

Count each coherent verified outcome across the handoff, never dispatch or
the entire pipeline as one. With one step left, a verified plan approval can
exhaust it. Stop before building, record the verified result, checkout and next
stage, report the count, and resume from that stage only on further authorization.
Keep owner stops and budgets. Pending Opus approval the ledger remains queued
by design. Use accepted-start after approval. Kimi K3.1 Pro high builds, Opus
5.5 reviews the build, then Codex reviews and records its verdict. Include every
agent and QA round with dispositions in the PR.
