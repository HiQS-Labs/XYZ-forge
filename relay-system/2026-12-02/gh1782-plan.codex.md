# RELAY · GH-1782 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: done
STATUS: Approved
ROUND: 1 / 4

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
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
6. **Manual relay: commit only the relay file** (`relay(gh-1782-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Review packet

First read ONLY PROJECT/2-WORKING/GH-1782-FINAL-VERIFICATION.md. Before reading source,
append 2–5 sentences under What this proposes and How the existing system works, per this document,
and a short What it’s not. Record that input boundary, then perform source-backed assessment.
No author conversation history is provided.

Goal: QA the protocol-only GH-1782 plan. Local developer relay; commensurate complexity;
repo threat model and no-new-tests policy apply. Artifact under review:
PROJECT/2-WORKING/GH-1782-FINAL-VERIFICATION.md.

Questions:
1. Does the plan satisfy the one restricted fourth review, same-thread consumption, exact candidate,
   continuity, serious defect exception and no fifth review? Identify any gap.
2. Read the named source consumers. Does review-once already bypass convergence extension after
   nonapproval? Can protocol-only instructions meet this ask without new machinery?
3. Are full-sweep/cap conflicts covered, and is factory #1637 preserved without stacking allowances?
4. Are acceptance checks falsifiable, including base red control, unresolved fourth, and smoke paths?
5. Are scope, rating rationale, rollback and non-goals proportionate? Report specific file:line findings.

Do not edit plan/source. Only this relay file may change. Retain the scaffold VERDICT/Basis protocol.

## Setup
- Artifact under review: _<fill in the repo-relative path(s) the turn reviews>_
- Reviewer: codex   ·   Producer: host
- Started: 2026-12-02
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

#### What this proposes
The plan permits one restricted fourth review after three completed full reviews. The host must consume the allowance in the original thread and identify the exact candidate, outstanding findings and their dispositions.

#### How the existing system works, per this document
Start-task currently caps review cycles at three, while relay templates require a full sweep. The document says existing review-once dispatch returns before convergence extension and can provide the fourth call without runtime changes.

#### What it’s not
This is not a fourth full review, a factory-cap change, or mechanical enforcement of reviewer semantics.

Input boundary: Read only PROJECT/2-WORKING/GH-1782-FINAL-VERIFICATION.md before recording the above; source-backed assessment follows below.

swept file: yes

**Assessment: approve the plan.** Read the entire 110-line plan, including its existing ratings, manifest and evidence limits; no pre-existing defect requiring a plan change was found. This approves implementation scope, not delivered runtime behavior.

- [Pass] Restricted fourth and continuity: `PROJECT/2-WORKING/GH-1782-FINAL-VERIFICATION.md:64-76` requires three completed full turns, same-thread consumption, the original budget, third-turn findings/dispositions, exact revision/digest, restricted regression scope, serious-defect blocking and no fifth review/reset. Failure or explicit human/safety escalation is excluded. The contract preserves earlier findings and accepted dispositions.
- [Pass] Existing dispatch is sufficient for the stated protocol-only scope: `utils/py/relay_drive.py:231-232` forces review-once to one turn; `:1565-1593` exits on approval, completed nonapproval (5), or stall (3), before extension at `:1620` and consult at `:1626`. `skills/1-hourly/relay-xyz/SKILL.md:485-497` documents the distinction between review-handback and shim failure. Approval records bind reviewed head and artifact digest at `utils/py/relay_drive.py:952-965`. These are source observations, not an executed driver probe.
- [Pass] Consumer conflicts are identified and assigned edits: plan `:80-83` calls for precedence over cap escalation and sweep in both manual and generated protocols, plus start-task and dispatch instructions. Concrete existing conflict sites include `skills/1-hourly/relay/SKILL.md:68`, `:190`, `relay-automation/new-relay.sh:81-87`, `:125-127`, and `skills/1-hourly/start-task/SKILL.md:267-272`, `:379-384`. Factory separation is explicit at plan `:55`, `:75-76`; no new runtime allowance is proposed.
- [Pass] Falsifiable acceptance is proportionate: plan `:84-89` names base cap/sweep red control, eligible repaired fourth, unresolved fourth, fix regression, serious defect, unrelated improvement, consumed/failure stop, and generated scaffold smoke. The unchanged base must fail the allowance check; an unresolved fourth must remain nonapproved and end review. Evidence with provenance is required, with no new suite or runner. These are planned checks, not passing results.
- [Pass] Scope and rollback are bounded at plan `:32-36`, `:57-60`, `:90-100`: revert instructions, preserve runtime/factory/deployed copies, qualify in a disposable clone, publish to development without merging. Ratings are explicitly proposed and recurrence evidence is limited rather than claimed measured; neutral appeal remains 50. No effectiveness claim is inferred.

VERDICT: PASS
Basis: textual only — whole-plan review plus source-backed inspection of the named dispatch/protocol consumers. No tests, phase gate, executable fixtures, or runtime review were run; no later gate is assumed. Implementation acceptance and final QA remain outstanding under the plan.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-03T02:30:25Z
task: RELAY-GH1782-PLAN
reviewer: codex
status: Approved
reviewed-head: e3f57541ac3d66331933a55c0307a8eeb6f288b6
added-range: 9181+3786
added-sha256: 15008d651dda66aa55a3a0dfcb564812b34815aeb51257a7ea3abefb3b6aea6e
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
