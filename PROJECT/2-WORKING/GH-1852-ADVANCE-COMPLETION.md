---
title: "GH-1852: Advance completion and check-in handoff"
status: in-progress
created: 2026-12-05
updated: 2026-12-05
owner: Codex
goal: "Continue an authorized campaign to traceable completion with bounded native continuation."
gh_issue: 1852
---

## Status

| What was just completed | What's next |
|---|---|
| Attested plan and final QA approved; source/manual checks pass | Publish verified replacement head; close #1850 after live checks |

## Recon and bet

Base: PR #1850 at 6fb8edff162024a62e469cb37c865c3a4cfaa868, branch feat/gh1848-advance.
This is the verified Forge-owned source of the deployed Advance skill; do not edit that PR.
Follow-up issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1852.
Review: https://github.com/HiQS-Labs/XYZ-forge/issues/1848#issuecomment-7449579982.
Advance owns the instruction loop. Handsfree owns bounded same-conversation native scheduling,
with existing caller overrides. Flywheel permits fallback timers only without native event coverage.
Handsfree currently fixes the cadence at ten minutes and its wake returns after one action.
The completion-mode proposal therefore needs an explicit cadence/wake-prompt override, not a second loop.

Easy to revert: instruction-only source changes. Ripples: Advance users and Handsfree callers
(including todo-list); retain the latter's standalone defaults and strict host/owner wait rules.
Bet: explicit instruction contracts reduce repeated operator nudges without broadening authority.
Baseline: repeated Next handbacks in #1848; metric is operator nudges per verified campaign outcome.
No before/after numeric or unattended reliability claim without measured real invocations.

## Ordered implementation and verification

1. Update Advance grammar, frontmatter and UI metadata: default/count stay unchanged; explicit
   completion mode removes only step cap. One short goal/criteria/mode anchor, with armed deadline
   and wake budget. Criteria trace to operator text/approval; ordinary clear requests suffice,
   agent/reviewer records do not create authority. Missing/conflicting criteria ask only for the gap.
   Every completion-mode action advances a named criterion; latest steering wins.
2. Extend existing Handsfree caller overrides for requested positive cadence (at least host minimum),
   finite wake cap and caller wake prompt. Preserve standalone 10m/3h defaults, one recurring job,
   capability/readback/cancel checks, and stricter execution-owner rules. No heartbeat carve-out:
   an event-covered wait has no timer; requested periodic reporting limitation is disclosed.
3. Advance supplies the wake prompt that re-enters its loop with remaining state. Budget counts
   handled wakes, coalescing busy ticks; deadline is wall time. Terminal note precedes cancellation
   on every terminal handback; runtime suspension keeps only an existing permitted continuation.
   A late terminal wake does no campaign work. Active work can continue after wake cap, but no
   automatic resumption is promised once continuation is exhausted. Default reports remain material-only;
   explicit every-wake reports are a caller prompt override.
4. Update the Skills Index. Retain manual base/candidate scenario checks with provenance,
   independent final QA and required qualification on the final source commit in a disposable full clone.
   Static/manual instruction review is not a live scheduler or unattended qualification.
5. Open a separate stacked PR targeting feat/gh1848-advance while #1850 remains open; if it merges
   first, use development after verifying ancestry. Never push the predecessor branch or merge.

## Acceptance and boundaries

Default 3, positive counts, zero/negative/ambiguous input, natural-language completion request;
criteria missing/stale/conflicting/operator-only; branch waiting, budget exhausted, native event
coverage, cadence override, caller wake re-entry, late/overlapping/busy ticks, and cancellation.
Red control: parent instructions cannot satisfy the new completion syntax/cadence/terminal-state
checks; record observed omissions before edits, then inspect candidate paths for those contracts.
Use existing skill validation and required repo gates; no new suite/gate/runtime machinery.
Deploy after landing as a separate action. No live PR merge, skill install or scheduler qualification
is authorized here. Source-only review does not establish runtime behavior.

## Review dispositions

Accept GLM 1-9: source correction, separate tracking/stack, explicit cadence and prompt overrides,
material-only reporting default, no duplicate per-wait timer, full terminal/cancel and consumption
contract, traceable criteria, grammar/metadata and honest measurements. Choose fallback-only timers
rather than a cross-workflow heartbeat carve-out. A no-criteria explicit completion request asks
for the missing decision, never silently falls back to three steps.

Rating: 60/45/65/80 (priority/severity/appeal/effort): operator-requested workflow improvement,
moderate instruction ambiguity, useful daily, small document-only implementation.

## Verification status

Plan QA: attested Approved on invocation 3. Invocations 1 and 2 were invalidated
(host evidence write during relay, then review insertion above historical system text).
Their PASS text is not used as approval. Same-thread history retains both failures and
consumed budget; no production edits preceded successful plan QA.
Existing quick_validate.py passed for both skills. Four base-red/candidate-present source
controls and the manual scenario matrix are retained under TESTS-RESULTS/2026-12-05+GH-1852/.
Live model invocation and wake-resumed behavior remain unmeasured.

Final QA: attested Approved on round 3, reviewed source 704f0b5d4a2d52035f2960eb654f78b27b420c8a;
receipt relay-system/2026-12-05/gh1852-final.codex.md. The one concrete source contradiction
was repaired in place: scheduling exhaustion versus terminal campaign handback, including
the final three-hour sentence. Manual cap-1, deadline, standalone and queued-wake walks
record the before/after distinction. No runtime behavior is inferred from that source review.

Documentation qualification on reviewed source 704f0b5d4: PDDA passed with no errors and
110 warnings in existing issue-state coverage, governance and marathon checks. Retained log
and provenance are in TESTS-RESULTS/2026-12-05+GH-1852/. The classifier selects docs/tier 1.
Runtime suites are not required for this document-only route; no runtime suite result is claimed.
Normal pre-push qualification will also run on the exact published head, without bypass.

## Replacement integration (operator directive)

The operator authorized items 1-4: retarget PR #1854 to development, reconcile the
combined delivery, refresh evidence/description/references, then close #1850 as
superseded while retaining its branch. This supersedes the earlier stacked landing
order; no merge or deployment is authorized. Integration base 85b517e96500 is
merged into this branch. Only ledger dump/database conflicted; the existing semantic
resolver kept development and replayed both issue rows through the writer. Ledger
check is clean at generation 3375. Advance, metadata, Handsfree and index bytes
remain identical to e76190f9e; fresh combined-diff QA will assess the new base.
The resolver's routine leaderboard projection is excluded from the task diff as
required by the task-branch view policy.

Combined replacement QA is attested Approved, reviewed cfca5dacc9878345a27a3b113296ad67a12b7ae9:
relay-system/2026-12-05/gh1852-replacement.codex.md. The reviewer explicitly confirms
original GH-1848 and source-only GH-1852 acceptance. The full combined diff and
ancestry inventory are retained, and the doc status was corrected. Documentation
qualification passed on that candidate with no errors and 110 warnings; provenance
and log are retained under TESTS-RESULTS/2026-12-05+GH-1852/. Normal pre-push
qualification will run on the published revision; live PR/check readback precedes
closing #1850. Its branch is retained. No merge/deployment or live scheduler claim.

## Merge evidence

- PR #1854 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
- PR #1923 merged 2026-12-15 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
