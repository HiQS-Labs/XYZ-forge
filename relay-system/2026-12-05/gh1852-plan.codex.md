# RELAY · GH1852 Advance plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 4

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh1852-advance-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **GH-1852-ADVANCE-COMPLETION.md** (embedded below — read it here).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05

### Artifact — GH-1852-ADVANCE-COMPLETION.md
```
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
| Reconciled GLM review and isolated a new stack above PR #1850 | Plan QA, instruction edits, manual checks and final QA |

## Recon and bet

Base: PR #1850 at 6fb8edff162024a62e469cb37c865c3a4cfaa868, branch feat/gh1848-advance.
This is the verified Forge-owned source of the deployed Advance skill; do not edit that PR.  [Unverified — no citation]
Follow-up issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1852.
Review: https://github.com/HiQS-Labs/XYZ-forge/issues/1848#issuecomment-7449579982.
Advance owns the instruction loop. Handsfree owns bounded same-conversation native scheduling,
with existing caller overrides. Flywheel permits fallback timers only without native event coverage.
Handsfree currently fixes the cadence at ten minutes and its wake returns after one action.
The completion-mode proposal therefore needs an explicit cadence/wake-prompt override, not a second loop.

Easy to revert: instruction-only source changes. Ripples: Advance users and Handsfree callers
(including todo-list); retain the latter's standalone defaults and strict host/owner wait rules.
Bet: explicit instruction contracts reduce repeated operator nudges without broadening authority.
Baseline: repeated Next handbacks in #1848; metric is operator nudges per verified campaign outcome.  [Unverified — no citation]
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
```
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

VERDICT: PASS
Basis: Approve the embedded implementation plan, not implemented behavior or scheduler reliability. The grading baseline is its ordered implementation steps and Acceptance and boundaries section (lines 114–146); Setup's Definition of Done placeholder adds no acceptance contract.
swept file: yes

- [Pass] Scope and reuse: lines 103–106 assign the instruction loop to Advance and scheduling to Handsfree; lines 121–124 extend caller overrides while preserving standalone defaults and event-first waiting. This matches the existing Handsfree “Caller subroutine overrides” contract and `skills/2-daily/flywheel/SKILL.md`'s “only when no suitable event continuation exists” rule. No parallel scheduler is proposed.
- [Pass] Authority and termination: lines 116–130 tie criteria to operator authority, preserve default/count behavior, bound wakes and wall time, coalesce busy ticks, and prohibit campaign work on late terminal wakes. Lines 153–154 explicitly require clarification rather than silently converting an undefined completion request to three steps. Existing Advance authority and repair-budget rules are retained by the stated “removes only step cap” constraint (line 117).
- [Pass] Caller compatibility: lines 108–109 and 121–123 preserve standalone defaults and existing caller constraints; `skills/2-daily/todo-list/SKILL.md` section 2 already supplies its own 100-minute/10-wake cap, shared note and wake prompt. The proposed override extension fits that existing interface.
- [Unverified — no citation] Verification and delivery boundaries: lines 131–146 require retained base/candidate manual checks with provenance, independent final QA and final-source qualification in a disposable full clone, while explicitly excluding scheduler qualification, installation and merge authority. Lines 134–135 keep the predecessor branch untouched and define the stacked-PR destination and ancestry check.

No pre-existing defect requiring correction was found in the embedded plan during the whole-file sweep. No executable gates, fixtures or runtime scheduler probes were run; this is source-level plan QA. Implementation evidence remains outstanding as the plan states. No approval relies on a later relay gate.

Relay closed (Approved), no further turn needed.

### Reviewer · Round 1 · Recovery invocation 2

VERDICT: PASS
Basis: Approve the embedded plan against its ordered implementation steps and Acceptance and boundaries, not implemented behavior. Re-read the whole embedded artifact and current source seams; the earlier invalidated turn supplies no successful-turn evidence. Setup's unfilled Definition of Done is not an additional acceptance criterion.
swept file: yes

Comprehension: add an explicit completion mode to Advance while retaining ordinary counted execution, operator-owned criteria and existing authority/repair limits. Reuse Handsfree for bounded fallback continuation, preserving event-first waits and standalone/caller compatibility. Deliver source changes and a stacked PR, with deployment and runtime qualification separate.

- [Pass] Reuse and compatibility: embedded plan “explicit cadence/wake-prompt override, not a second loop” and step 2 preserve one job and standalone defaults. `skills/1-hourly/handsfree/SKILL.md`, “Caller subroutine overrides”, already supports tighter deadlines/caps, shared notes and caller payloads; its scheduled prompt ends “then return”. The proposed cadence and re-entry extensions address those concrete seams. `skills/2-daily/todo-list/SKILL.md`, section 2, retains its explicit 100-minute/10-wake caller contract under the plan's preservation requirement.
- [Pass] Authority and wait ownership: embedded steps 1–3 trace criteria to operator text, retain stricter execution-owner rules and reject timers for event-covered waits. These preserve `skills/2-daily/advance/SKILL.md`, “Authority and scope” (recommendations are candidate evidence; owner budgets persist), and `skills/2-daily/flywheel/SKILL.md`, “Wait on the result that can unlock work” (“only when no suitable event continuation exists”). No new authority or parallel waiting mechanism is required.
- [Unverified — no citation] Intended rejection and evidence limits: embedded Acceptance and boundaries explicitly requires observing parent omissions before candidate checks, covers late/busy ticks and cancellation, and states “Source-only review does not establish runtime behavior.” Steps 3–4 require terminal state before cancellation, finite continuation, provenance, final independent QA and final-source qualification. Those are implementation obligations, not results claimed by this approval.
- [Unverified — no citation] Delivery scope: embedded step 5 targets the predecessor branch while open and development only after verifying ancestry; Acceptance excludes deployment, installation and live merge. The plan's “Easy to revert: instruction-only source changes” is proportionate to this source-only scope.

No pre-existing defect requiring correction was found in the embedded plan during the whole-file sweep. Read-only source inspection only; no executable gate, fixture, scheduler or runtime probe ran, and no approval relies on a later gate. No source or artifact was edited in this turn; only this relay record changed.

Relay closed (Approved), no further turn needed.



### System · relay-drive — 2026-12-06T02:05:30Z
terminal STATUS Approved written by FAILED reviewer turn (codex; shim returned non-zero) — reverted

### Producer recovery note
The first plan review output was PASS but its shim exited 6 because the host created the manual
evidence directory during the turn. The harness preserved those files and invalidated approval.
No production edit has begun. Evidence is recovered and committed before this retry; no host writes
will overlap. The old token is terminal (done), so this same-thread retry uses a recovery token,
without resetting the three-review budget: invocation 1 invalid, invocation 2 now requested, at most
one further ordinary review remains. Re-evaluate the same embedded plan and validate source seams;
start with paraphrase-first comprehension. Set STATUS Approved only for an attested successful turn.

### Producer recovery invocation 3 (last ordinary plan review)
Invocation 2 was refused for moving its new review ahead of the existing System/recovery text.
Its PASS is not accepted as attested approval. The host has moved only the placement marker to EOF
so the next reviewer can append below all prior substantive text. Preserve ALL historical blocks
verbatim and in order. Append your new block immediately above the last marker; change only the
NEXT/STATUS header as the verdict requires. This is invocation 3 of 3, not a fresh budget.
The plan and acceptance are unchanged. Start with EGM paraphrase, then source-backed assessment.
### Reviewer · Round 1 · Recovery invocation 3

VERDICT: PASS
Basis: Approve the embedded implementation plan against its ordered steps and Acceptance and boundaries. This is plan QA only; implementation and runtime qualification remain outstanding. The Setup Definition of Done placeholder supplies no additional criteria. This third invocation consumes the last ordinary review; neither earlier invalidated PASS is relied on.
swept file: yes

EGM paraphrase: Extend Advance with an explicit completion mode that removes the step cap while retaining operator-owned criteria, scope and execution-owner budgets. Reuse Handsfree for finite native fallback continuation, with caller cadence and wake-prompt overrides. Preserve event-first waiting and existing callers; deliver a separate source PR with retained verification, leaving deployment and scheduler reliability outside this approval.

- [Pass] Existing seams support the proposed division of responsibility. Advance currently defaults to three and honors positive counts (`skills/2-daily/advance/SKILL.md:23–27`), preserves owner budgets across wakes (`:70–76`), and prefers native completion (`:80–95`). Embedded step 1 says completion mode “removes only step cap”; step 2 preserves “stricter execution-owner rules”. Those constraints retain the relevant authority and wait boundaries.
- [Pass] Caller compatibility is explicit and grounded. Handsfree accepts tighter deadlines/caps, a caller note and payload (`skills/1-hourly/handsfree/SKILL.md:33–41`), but currently fixes a recurring ten-minute job (`:42–45`) and its prompt says “then return” (`:87–89`). Embedded steps 2–3 explicitly extend those cadence and prompt seams, preserve standalone defaults and one job, and require re-entry with remaining state. Todo-list's existing 100-minute/10-wake cap (`skills/2-daily/todo-list/SKILL.md:79–80`, `:103`) remains protected by step 2's preservation requirement.
- [Unverified — no citation] The plan bounds continuation without inventing scheduler proof: step 3 states “Budget counts handled wakes, coalescing busy ticks; deadline is wall time”, requires terminal notes before cancellation, and prohibits work on late terminal wakes. Acceptance explicitly covers late/overlapping/busy ticks and cancellation and states “Source-only review does not establish runtime behavior.” Its red control requires recording parent omissions before candidate inspection. These are implementation obligations, not passing runtime results.
- [Unverified — no citation] Delivery and evidence scope are concrete: step 4 requires “manual base/candidate scenario checks with provenance, independent final QA and required qualification on the final source commit in a disposable full clone”. Step 5 targets the predecessor branch while open, with development conditional on ancestry; Acceptance states “No live PR merge, skill install or scheduler qualification is authorized here.” No approval depends on an assumed later relay gate.

No pre-existing defect requiring correction was found in the whole embedded plan. Its two explicit “[Unverified — no citation]” baseline statements remain unverified context; this review neither upgrades them nor claims measured improvement. Only read-only source inspection ran; no executable gate, fixture, scheduler or runtime probe was run. No artifact or source file was changed.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-06T02:09:08Z
task: RELAY-gh1852-plan-recovery3
reviewer: codex
status: Approved
reviewed-head: afc5410ce5658fd7565fcd348bca3091e90131a8
added-range: 20866+3470
added-sha256: 8df89f5e387e6bdb675087fe831e1691645122d61446cc26cf47e8569ea780a6
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
