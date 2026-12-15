---
title: Offer merge-cleanup after merge-prepare
status: Implementation and final QA Approved — publication tracked in issue closeout
created: 2026-12-15
updated: 2026-12-15
owner: Noel Saw
gh_issue: 1932
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1932
doc_type: feature
branch: docs/XYZ-forge-gh1932-cleanup-offer-2026-12-15
goal: Offer an explicit, scoped handoff from a published merge plan to the existing merge-cleanup skill.
non_goals:
  - Driver or deterministic gate changes
  - Automatic merges or execution merely from preparing a plan
  - Skill deployment, unrelated fixes, or plan-issue closure
---

# GH-1932 — merge-prepare cleanup offer

## Status

| What was just completed | What's next |
|---|---|
| Plan and final Codex QA attested Approved (2/3 each, failures preserved); issue admitted, skill implemented and manual controls passed. | Record final qualification/publication and checkout audit in the #1932 start-task closeout; merge and deployment are separate. |

## Requirements and preflight bet

The operator asked merge-prepare to offer the actual merge-cleanup skill for the surviving GitHub plan issue, including after choosing one of several plans. The prior implementation exists only on a local branch; no PR exists. Outcome: after planning, the operator receives an actionable opt-in handoff tied to the plan's issue identity and reviewed PR pins.

Smallest viable bet: extend the existing skill's closing instructions and description. A manual suggestion outside the skill fails to make future invocations offer the handoff. A new CLI flag, writer or automatic launch is unnecessary. Reversibility is **Easy**: remove the added handoff paragraph/step; no stored format changes. Failure modes are implied merge authorization, unsafe widened pins, mistaken issue-as-PR selection, or an offer that manufactures eligibility for an empty queue. Existing cleanup guards remain authoritative.

## Grounded recon and routing

Baseline `development@566e4ee90e849c4d6b8faf7093d1b1ed0a043846`.
- `skills/2-daily/merge-prepare/SKILL.md` steps 3–10: publishes one plan issue, resolves duplicate survivors, rules on readiness, narrows pins transitively and preserves full-SHA caller-cleared rows, then writes caller sections. It currently ends without an explicit execution offer.
- `skills/2-daily/merge-cleanup/SKILL.md`: the existing landing skill owns primary readiness, allowlisted pinned PRs, explicit closure consent, bounded repair, reconciliation, sweeps/review and safe teardown. A plan issue number is context, never a PR selector.
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`: `--plan --publish` updates issue text; `--plan-issue N` chooses the survivor. No script change is required or proposed.
- The relevant consumer is an agent reading merge-prepare. This is an instruction-only change; no runtime/source-of-truth migration, new state writer, dynamic call path or test framework is introduced.
- Prior-art scan found open #1932 and no matching PR. Completed #1452 is landing-forecast advice, not this missing offer; current skill confirms the offer is absent.
- Triangulate Step0a: known non-code process change → focused instruction recon and SWE rubric; recon fan-out skipped because instruction/consumer edges above were read in this session. No competing source of truth introduced.
- SWE: existing skill-to-skill handoff is the owner; scope is one published instruction file plus governance/evidence. No dependency, performance or concurrency change. Keep the implementation minimal and consent boundaries explicit.

## Rating

Retain the existing recorded `rated 55/40/50/95`: moderate workflow interruption, no observed data loss; neutral appeal50; cheap instruction-only delivery. No operator override was recorded. Recurrence windows: Dec1–15 versus Nov17–30,2026. Current issue/request is one observed handoff gap; issue search finds related planning work but no reliable distinct-incident series, so trend is unknown. The displayed rating must be read back from PRS after pickup.

## Acceptance and bounded verification

- A successful publication identifies the surviving repository/issue/URL and offers the actual merge-cleanup workflow, including after duplicate-survivor rerun.
- Accepting is required; decline, silence and unattended planning do not execute cleanup.
- Handoff preserves exact narrowed pins, order, current-head reviews, holds, caller-cleared explicit selection, integration/mode context and freshness. It resolves the actual landing primary.
- Empty/blocked selection explains why nothing can land and emits no empty PR-selector command. A separately scoped audit/cleanup may be offered.
- Closure confirmation stays explicit and separate; neither a plan issue link nor acceptance supplies `--closes` consent. Preparing the plan does not close its surviving issue.
- No deployed payload, driver, gate, registry or test-suite change. GH-831: no new tests; retained manual instruction walkthroughs/red controls and applicable existing gates only.
- Main smoke: published ready selection and accepted offer. Adjacent smoke: duplicate survivor followed by empty/blocked selection or decline. These are instruction walkthroughs, not live merge claims.
- Controlled red: replay the same acceptance checks against the baseline skill and against in-memory removal of the new handoff clauses; both must reject the missing offer. Verify nonempty input before asserting.

## Ordered implementation and verification

1. Commit this plan and PRS pickup/rating, then run independent Codex plan QA with paraphrase-first comprehension → expect an attested Approved review before implementation.
2. Admit the owned issue row with accepted-start and reserve the existing manual implementation accounting lane → expect positive admission/context, no new budget identity.
3. Reuse/adapt the prior skill-only change from commit `6e7ffe1ee` after approval; retain the original failed QA transcript/provenance → expect only the intended skill behavior and truthful history.
4. Run baseline/red and main/adjacent instruction walkthroughs; run focused doc checks → expect the added handoff meets each acceptance item and baseline rejects it.
5. Run final independent Codex QA within the cumulative budget; freeze the reviewed revision → expect valid approval, not the prior invalid PASS wording.
6. Qualify the exact approved revision through the existing classifier and push from a separate disposable full clone with verified identity and hook → expect required checks passing and a PR to development.
7. Verify PR scope/head/base and hosted results, post issue closeout and audit every task/helper checkout → expect truthful PR-ready or blocked handoff; no merge/deployment.

## Resume evidence and budgets

The earlier source branch at `a44150eb1d66a154d98e159238a0c31ed700ecca` is preserved. Its final QA reviewer wrote PASS, but a host-edited provenance file was seeded outside the reviewer allowlist: shim exit6 invalidated approval. A replay refused the done token and dispatched no second review. No approval is claimed. No code repair or harness change is needed: freeze committed inputs and keep the host quiescent during review.

The operator explicitly resumed through start-task on Dec15. Preserve cumulative history across the new full-clone coordinator: plan QA now has2/3 review attempts used; final QA has1/3 used (the failed prior review), so at most2 remain. The prior failure does not qualify for the restricted fourth-review allowance. A new token/coordinator may not reset these counts or mask the original failure; no old token is reaped or reseeded. Provider/containment/gate failure stops and is recorded. Routine diagnosis/repair follows the existing three-round cap; no repair round has been consumed in this continuation. Gate attempts use the maintained primary's existing task accounting.

## Checkout manifest and handoff

Private manifest task ID: `GH-1932-start-task`. It records the prior source worktree, current full task clone, every later gate/helper/scratch path, and exact reasons for preservation or retirement. Public records use task-relative labels only. Primary and prior local-only source history stay protected.

## Lessons Learned (For Future Agents)

Candidate lesson: do not modify host evidence while a contained reviewer runs. Evidence from the prior failed attempt is preserved; no general reliability claim or new lesson is established by a single confounded run. Final lesson disposition: NO_ENTRY unless later evidence warrants one.

## Continuation result

The operator authorized one corrected same-token plan-QA retry; it returned exit0 with attested Approved on reviewed head `64bb22952c6eabb2340cfdce2959808dab69ddb3`. Both failed Round1 and passing Round2 remain in the same relay. Plan2/3 used; prior final1/3 used. The native open-issue admission succeeded after approval. Implementation reuses only the original skill payload; old ledger/plan blobs were not replayed. Main/adjacent manual instruction checks and eight witnessed baseline/removal controls passed; these are not claims of live merges.

## Final review and delivery evidence

Final Codex continuation review returned exit0, attested Approved on implementation candidate `e7cbcfbf6d7b08f66d86c57954e3ae3b8dcf3ae0`; the reviewer explicitly states the implementation can satisfy the whole of #1932. Final budget2/3 used, including the prior invalid attempt. No production skill change follows that approval. This paragraph and the provenance append are factual delivery metadata; the exact pushed commit still receives the classified gate. Classifier on the complete changed-path set returned docs/tier1, with PDDA required and no full gate required. PRS check is clean with12 existing advisory warnings. NO_ENTRY: no generalized lesson is established beyond the retained confounded process failure.

## Merge evidence

- PR #1933 merged 2026-12-15 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
