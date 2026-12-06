# RELAY · GH1852 final instruction QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1852-final-instruction-qa): <role> r<N>`); no push.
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
| Attested plan QA approved; skill edits and manual controls pass | Final QA and publication qualification |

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

## Verification status

Plan QA: attested Approved on invocation 3. Invocations 1 and 2 were invalidated
(host evidence write during relay, then review insertion above historical system text).
Their PASS text is not used as approval. Same-thread history retains both failures and
consumed budget; no production edits preceded successful plan QA.
Existing quick_validate.py passed for both skills. Four base-red/candidate-present source
controls and the manual scenario matrix are retained under TESTS-RESULTS/2026-12-05+GH-1852/.
Live model invocation and wake-resumed behavior remain unmeasured.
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

### Final review packet

This is independent final QA of source commit 690aaf2d4 against base PR #1850
6fb8edff162024a62e469cb37c865c3a4cfaa868, not another plan review.
Read first the plan and paraphrase what it proposes, how existing system works, and exclusions.
Then inspect the whole final diff and these source paths:
- skills/2-daily/advance/SKILL.md and agents/openai.yaml
- skills/1-hourly/handsfree/SKILL.md
- skills/2-daily/flywheel/SKILL.md wait contract; todo-list caller overrides
- ARCHITECTURE.md and TESTS-RESULTS/2026-12-05+GH-1852/
Operational envelope: instruction-only source refinement, no scheduler runtime, installation,
merge or claim of model compliance. No new tests allowed. Only source read/probes; no test suites.
Questions: Does each GLM gap have an internally consistent contract? Does the wake prompt preserve
owner state and re-enter Advance without one-action premature handback? Do native-event precedence,
caps, late wakes and terminal cancellation agree? Does until-complete have operator-traceable
criteria and per-criterion evidence with preserved permission/repair limits? Any contradictions
in defaults, counts, cadence, metadata or unchanged callers? Is manual evidence truthful about
its limitations and baseline red control, rather than claiming scheduler execution?
Review the change against actual requirements and proportionate complexity. Flag concrete source
contradictions with file:line, observed input, affected scope and falsifier; no speculative machinery.
Append only one new review block above the final marker. Never move or modify earlier blocks.
The host will not write anything in this clone while you review. Whole-file sweep required.

### Reviewer · Round 1

swept file: yes

The plan adds an operator-traceable completion mode to Advance while preserving counted execution, permissions and repair limits. Existing Handsfree remains the sole bounded scheduling owner; caller cadence/prompt overrides re-enter Advance rather than creating a second scheduler. Native events take precedence. Installation, live scheduler qualification, merges and unattended reliability claims remain excluded.

- [Should] F1 — Separate exhausted scheduling from terminal campaign state consistently. **Observed input:** Form 1 source contradiction: `skills/2-daily/advance/SKILL.md:135-138` says a wake cap/deadline ends scheduled continuation, not eligible work already active; `skills/1-hourly/handsfree/SKILL.md:125-131` instead says to stop at the handled-wake cap/deadline and mark the resume note terminal. The caller override at Handsfree lines 48-49 expressly preserves these cancellation checks, and Advance lines 113 and 63 preserve owner stop conditions. Concrete boundary: Advance until-complete, cap 1, first handled wake consumes the cap with two eligible criterion-linked actions remaining. Advance says continue its loop; Handsfree says stop and terminalize that same shared note. `TESTS-RESULTS/2026-12-05+GH-1852/manual-scenarios.md` nevertheless describes “Final check-in, active work remains” as stopping only the schedule. **Affected scope:** Advance caller runs whose active loop reaches the last handled wake or wall-clock scheduling deadline before campaign completion. **Falsifier:** walk that exact cap-1 input and a deadline-crossing active loop through both skills: there must be one unambiguous disposition allowing authorized active work, cancelling future scheduling, and marking the campaign terminal only at its actual handback boundary. A separate unchanged standalone Handsfree walk must retain its stop-at-cap behavior. **Fix:** explicitly scope Handsfree's terminal/stop rule for caller loops that continue active work after scheduling exhaustion, distinguishing job exhaustion from campaign termination; align the caller wake instructions and manual scenario evidence. No runtime machinery or new test suite is needed.
- [Pass] Count grammar and authority are explicit: Advance lines 20-40 retain default three, positive counts, targeted invalid/conflicting-input clarification and operator-derived criteria; lines 88-94 carry repair allowances across wakes.
- [Pass] Event precedence and one-owner bounds agree at Advance lines 98-113, 126-133 and Handsfree lines 43-58; Flywheel's “Wait on the result that can unlock work” also permits only fallback timers without suitable event continuation.
- [Pass] Evidence limits are honest: `TESTS-RESULTS/2026-12-05+GH-1852/manual-scenarios.md` explicitly says “source inspection” and “No scheduler was armed”; its Measurement boundary leaves actual model and wake-resumed behavior unmeasured. Presence controls establish text presence only, not behavioral execution.

No additional pre-existing defect was identified in the swept Advance/Handsfree files. Source and evidence were read directly; no test suite, scheduler, fixture or git command was run. The historical base-to-candidate diff and final-commit gate qualification were not independently reproduced in this restricted turn; no later gate is assumed. F1 is a source-contract contradiction, not a claim of observed scheduler failure.

Handing off to Producer (claude-a) to reconcile F1 and record its disposition.

VERDICT: FAIL
Basis: The scheduling owner and Advance prescribe conflicting terminal behavior at the final wake/deadline, contradicting the stated active-work acceptance scenario.

### Producer · F1 disposition
Accepted. The source contradiction was real: shared note terminalization stopped the active caller.
Handsfree now explicitly distinguishes standalone terminal stops from a caller's scheduling-only
exhaustion. Advance's wake prompt cancels at final wake consumption, retains active campaign state,
and rejects queued wakes on scheduling-exhausted state. Deadline crossing has the same disposition.
The exact cap-1/deadline/standalone walk is retained in the manual scenario evidence. No runtime
or new test was added. Review round 2 requested on the committed candidate; budget is 2 of 3.

### Reviewer · Round 2

swept file: yes

The proposal preserves counted Advance and operator authority, adds criterion-linked completion, and delegates bounded fallback scheduling to Handsfree. Installation, runtime qualification and merges remain excluded. I reread the full Advance skill, metadata and Handsfree skill, caller overrides, Flywheel wait contract, index entries and retained evidence. No git, test suite, scheduler or fixture was run; the historical diff and final-source-commit qualification remain independently unverified here.

- [Should] F1 remains open at the three-hour boundary. **Observed input:** Form 1 source contradiction: `skills/1-hourly/handsfree/SKILL.md:128-132` now permits the already-active caller loop after cap/deadline exhaustion, but lines 139-141 still unconditionally command: “At the 3-hour limit, hand back the current evidence and remaining next step”. `skills/2-daily/advance/SKILL.md:137-140` instead keeps eligible active work running and campaign state nonterminal. Concrete input: Advance until-complete with default three-hour scheduling window, an active loop crossing start+3h, and two authorized criterion-linked actions remaining. One instruction returns control to the active loop; the later instruction hands back to the operator. **Affected scope:** already-active caller loops explicitly permitted to continue beyond the three-hour scheduling deadline; standalone Handsfree should retain its current stop. **Falsifier:** walk that exact three-hour input through both skills and obtain one explicit disposition continuing eligible active work while cancelling scheduling; independently walk standalone Handsfree at three hours and obtain terminal handback. **Fix:** qualify the final three-hour handback sentence as standalone/non-overridden behavior, or refer it explicitly to the caller distinction above. Extend the retained manual walk to name the three-hour case. This is the existing F1 consistency fix, not a request for new runtime machinery.
- [Pass] The cap-1 part of F1 is addressed: Advance's supplied wake instruction says “If that consumes the last allowed wake, record scheduling exhausted and cancel/verify the job now, without marking the active campaign terminal”; Handsfree lines 128-137 now preserve the caller loop and reject queued exhausted wakes.
- [Pass] Evidence still disclaims runtime measurement: `TESTS-RESULTS/2026-12-05+GH-1852/manual-scenarios.md`, “Final review F1”, calls the cap/deadline check “a manual instruction walk, not an executed scheduler result.” This does not qualify scheduler execution.

No additional pre-existing defect was identified in the swept Advance/Handsfree source. The remaining conflict is observed in source, not an asserted runtime failure. No later gate is assumed.

VERDICT: FAIL
Basis: F1 is substantially repaired, but its unconditional three-hour handback sentence still contradicts the active-caller exception at that exact deadline.

Handing off to Producer (claude-a) to scope the remaining three-hour sentence and update the manual walk.

### Producer · Round-2 F1 disposition
Accepted: the final three-hour sentence retained an unconditional handback. It now
explicitly retains standalone handback and directs active caller loops to the
scheduling-only exhaustion disposition. The exact three-hour input is recorded in
manual-scenarios.md. Round 3 of 3 requested; no fresh review budget.

### Reviewer · Round 3

swept file: yes

Ship for the instruction-only review envelope. The plan extends Advance with operator-traceable completion and criterion-linked outcomes, preserving counted mode and owner budgets. Handsfree remains the bounded scheduling owner; native events take precedence. Installation, merges, live scheduling and unattended reliability qualification remain excluded. I reread the whole Advance skill and metadata, Handsfree skill, the Flywheel wait contract, todo-list caller overrides, Skills Index entries and retained GH-1852 evidence. No additional pre-existing defect was identified in the swept Advance/Handsfree files.

- [Pass] F1 closed, including the exact three-hour boundary: `skills/1-hourly/handsfree/SKILL.md:125-142` distinguishes standalone terminal handback from scheduling-only exhaustion for an explicitly continuing active caller. Its final sentence now says “An explicitly continuing active caller follows the scheduling-only exhaustion disposition above instead.” This agrees with `skills/2-daily/advance/SKILL.md:137-143`: cancel/verify scheduling, preserve the active campaign, and report continuation exhausted if it must suspend without supported continuation. No automatic renewal is promised.
- [Pass] The final-wake and queued-wake contracts remain consistent: Advance `skills/2-daily/advance/SKILL.md:118-130` consumes the handled wake, cancels at the last allowance, re-enters Execute and prevents a second writer; Handsfree `skills/1-hourly/handsfree/SKILL.md:133-147` rejects queued exhausted wakes. Standalone stops remain intact at Handsfree lines 125-128 and 139-140.
- [Pass] Scope, authority and defaults remain explicit at `skills/2-daily/advance/SKILL.md:20-40`, `:54-94` and its `agents/openai.yaml` default prompt. Handsfree caller overrides at `skills/1-hourly/handsfree/SKILL.md:33-58` preserve bounded capability/readback/cancellation checks. The existing todo-list 100-minute/10-wake override is still supported (`skills/2-daily/todo-list/SKILL.md:87-112`); its stricter caller stop is not overridden.
- [Pass] The retained `TESTS-RESULTS/2026-12-05+GH-1852/manual-scenarios.md`, “Round-2 F1 follow-up”, now walks the active caller and standalone cases at start + 3 hours separately. Its opening and Measurement boundary explicitly limit all results to source inspection, with no scheduler armed and live invocation/wake-resumption unmeasured. The base/candidate JSON records text-presence controls, not runtime success.

Verification was direct source inspection only. No git command, suite, scheduler or executable fixture ran. Historical base-to-candidate diff reproduction, commit identity and final-source-commit gate qualification were not independently verified in this restricted turn; this approval does not certify them or assume a later gate. The embedded acceptance/boundaries and final review packet supplied the review criteria despite the unused Definition of Done placeholder.  [Unverified — no citation]

VERDICT: PASS
Basis: The previously open F1 source contradiction is resolved across the active-caller, standalone and queued-wake paths; no further concrete source-contract defect was found within the instruction-only envelope.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-06T02:14:58Z
task: RELAY-gh1852-final
reviewer: codex
status: Approved
reviewed-head: 704f0b5d4a2d52035f2960eb654f78b27b420c8a
added-range: 23976+3289
added-sha256: 103733816249b58bafa204ab06501974516faa0d136809e16c8c8cc55a374ba0
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
