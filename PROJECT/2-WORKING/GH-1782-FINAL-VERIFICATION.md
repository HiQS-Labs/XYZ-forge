---
title: "GH-1782: Explicit final verification allowance"
status: planning
created: 2026-12-02
updated: 2026-12-02
owner: Codex
goal: Reduce cap interventions with one restricted closure review after three full reviews.
gh_issue: 1782
effort: 2
complexity: 2
risk: 2
phases: 1
---

## Status

| What was just completed | What's next |
|---|---|
| Plan and final Codex QA Approved; focused checks pass | Exact-head gate and PR publication |

## Quad Concepts

- Three-round interruption → one bounded closure review.
- Scope creep → frozen findings and fix-induced regressions only.
- Overlapping extensions → host uses existing single-review dispatch.

## Request and bet

https://github.com/HiQS-Labs/XYZ-forge/issues/1782

Outcome: fewer operator nudges when the third review's fixes merely need confirmation.
Smallest viable bet: extend the canonical relay protocol; use existing review-once dispatch,
not a new controller, flag or runtime decision gate. Easy to reverse by reverting these instructions.
A blanket fourth full review or raising driver turn caps would permit fresh scope and is rejected.
Risk: a full-sweep instruction can silently defeat the closure scope; every active template consumer
must point at the exception. This is a protocol instruction, not mechanical semantic enforcement.

## Instruction-path recon

Base: 8ddb448cc5290fa182db0d0243cd14c5bea53673 (origin/development).

- `skills/1-hourly/start-task/SKILL.md` Steps 6/8 cap review cycles at three; host
  adjudicates and repairs between individual reviewer calls.
- `skills/1-hourly/relay/SKILL.md` Mode 2 owns header/round escalation and its appendix
  supplies full-file review instructions. It owns the new allowance contract.
- `relay-automation/new-relay.sh` emits the driven thread, including unconditional whole-file
  sweep instructions. Qualify that instruction with the canonical allowance exception.
- `skills/1-hourly/relay-xyz/SKILL.md` owns dispatch recipes. `--review-once` dispatches exactly
  one reviewer and returns 5 on completed non-approval (a review result, not approval).
- `utils/py/relay_drive.py` sets review_once cap to 1 and returns on review handback before
  convergence extension logic (around lines 1575 and 1620). Existing pinning/attestation binds
  reviewer approval to source; no new runtime path is needed.
- `relay-automation/relay-turn-lib.sh::rtl_turn_prompt` restricts reviewer writes to the
  thread and requires reading embedded instructions; it does not independently demand a sweep.
- Factory `--consult-at-cap`/four-round policy (#1637) is distinct and remains unchanged.

Scope: relay protocol, its scaffold, relay-xyz and start-task instructions, short README pointer.
No kernel, containment, attempts, factory caps, consult, gate, schema, test-suite or installed-copy changes.
No deployment or merge. Skill sources live here; Deployed Skills is generated and remains untouched.
Unknown: real-world intervention reduction requires later dogfooding; no efficiency claim is established.

## Allowance contract

After three completed full reviewer turns, the producer may address the third turn's outstanding
findings without operator intervention. The host records in the SAME thread: allowance consumed,
original review budget, third-review reference, outstanding finding IDs/text and dispositions with
fix/evidence refs, and the exact final candidate revision (or immutable artifact digest).
The fourth review checks those findings and directly fix-induced regressions only. Full-file sweep
instructions are overridden for this turn; declare swept file: no and explain the restricted scope.
Retain approval/verdict/Basis/earlier-finding continuity requirements. A serious newly noticed defect
still prevents approval. No finding or accepted disposition is silently dropped; uncertain/unverified
closure remains unresolved. Missing source/evidence, stall, quota, timeout, containment failure or
explicit human/safety escalation cannot qualify as a completed third review or authorize this allowance.
One completion only: Approved or unresolved/parked. No fifth review, new repair/review loop, consult
fallback, cap extension, new token/thread or invocation to reset the consumed allowance. Existing
factory policies remain separate; do not stack allowances. Later work requires operator authorization.

## Ordered implementation and acceptance

1. Define canonical allowance in relay, including a same-thread host packet and precedence over
   sweep and cap escalation; qualify its template. → read through manual and driven consumers.
2. Update new-relay scaffold, relay-xyz dispatch recipe, start-task Steps 6/8 and README pointer.
   → ordinary rounds still sweep; fourth uses review-once and no consult/turn-cap extension.
3. Retain manual acceptance matrix with provenance under `TESTS-RESULTS/2026-12-02+GH-1782/`:
   addressed findings → eligible fourth check; unresolved finding/fix regression → cannot approve;
   new serious defect → blocks; unrelated improvement → outside scope; consumed allowance/failure
   → no fifth review. Record a red control against base's unconditional cap/sweep instructions.
   Smoke scaffold output and walk a three-round repair→fourth closure flow plus unresolved fourth.
   No new suites/registry entries. Existing coverage only; no synthetic runners or fuzz framework.
4. Codex final relay QA; qualify exact approved commit with classified full gate in disposable full
   clone, publish ready PR to development and issue closeout. No merge or installation.

## Ratings and evidence limits

Proposed rated 60/45/50/75 (priority/severity/neutral appeal/cheapness), 2026-12-02.
User reports about half of three-round relays need intervention; no independent incident count.
Recurrence windows: 2026-11-19–12-02 versus 11-05–11-18. Search found #1637 (distinct factory policy)
and #1465 (approval/continuity) as adjacent examples; no measured trend, unknown coverage.
GraphQL quota exhausted; REST searches and issue reads used. Prior-art broad matches were unrelated;
source inspection confirms this allowance is absent. Preserve operator choice and existing factory policy.

## Checkout manifest

Task GH-1782; absolute live paths retained in private handoff outside checkouts.
Task clone: XYZ-forge-gh1782-final-verification-2026-12-02, canonical origin, feat/ branch.
No helper created yet. Primary remains untouched.

## Lessons Learned (For Future Agents)

Pending observed verification; no effectiveness claim from a single workflow walkthrough.

## Plan QA and execution

Codex plan relay Approved (driver exit 0), `relay-system/2026-12-02/gh1782-plan.codex.md`.
No findings; independent paraphrase and source-backed assessment retained.
Task admitted via owned roadmap row before implementation; manual attempt booked in maintained primary.
No runtime policy change: existing review-once handles one dispatch; scope remains a host instruction.

Verification: `TESTS-RESULTS/2026-12-02+GH-1782/MANUAL.md` retains scaffold red/green,
main/adjacent host walkthroughs and existing suite results (17 + 3 passing). No live fourth-review
behavior or intervention reduction claimed. Final full gate remains outstanding.

Final QA: round 1 requested F1 (completed nonapproval vs dispatch failure); implemented and
round 2 Approved, `relay-system/2026-12-02/gh1782-final.codex.md`. Source approval at 9818e70a10df;
following commits retain review/evidence only. No new source changes after approval.

Lessons writer decision: NO_ENTRY. Protocol/template delivery: no observed effect on intervention
rate; exit-classification repair: helped the documented third-review walkthrough. This is insufficient
real workflow evidence for a reusable effectiveness lesson. Exact-head qualification pending.
