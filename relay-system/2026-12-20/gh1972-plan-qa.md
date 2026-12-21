# RELAY · GH-1972 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-20.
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
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1972-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-1972-RADAR-E5.md
- Reviewer: codex   ·   Producer: producer
- Started: 2026-12-20
- Definition of Done: Read the plan alone first. Before other sources record 2–5 sentences each under What this proposes and How the existing system works, per this document, plus What it’s not, noting input boundary. Then give a source-backed assessment against Radar and #1972 as mapped in the plan. Check coverage, unchanged-base rejection, ratings, DRY scope, dependencies, rollback, overlap and cutoff stability, score and policy exceptions, operator-only action and falsifiable acceptance. Public review, generic examples and repo-relative citations only. Limit writes to this thread. No suites or external actions.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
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

**What this proposes**
The plan proposes a localized Radar skill prose change: require evidence of recurrence and scope product-only E5 advice to a bounded investigation. It also fixes time cutoffs and aligns the recommendation's wording across coaching and sinks, with synthetic manual evidence and independent review.

**How the existing system works, per this document**
The document says Step 2c currently has a threshold but no explicit repair unit, allowing product-only recurrence to trigger a general pause and a CI declaration. Step 0 can pin a future observation end; a separate signal 8 route scores forty, while adopted SOP precedence, recovery exits and declaration rules must remain intact.

**What it’s not**
This is not deployment, a report run, a scoring or persistence change, a new suite, or an edit to other skills or installed copies. Input boundary: these statements were recorded after reading only the relay instructions and the complete plan; no Radar source, issue, ledger or other repository source had yet been read.

swept file: yes

**VERDICT: PASS**

**Basis:** The complete 62-line plan is proportionate and implementable against the current Radar text and the fetched public #1972 acceptance. Approval is for the plan, not implementation, historical incident claims or future gate results. No pre-existing defects found in the plan outside its proposed changes.

- [Pass] **Coverage and baseline rejection.** Plan lines 46–56 require distinct dated incidents, burst collapse, overlap identity comparison, disconfirmation, negative/missing-evidence cases and a base red control exposing both blanket advice and forced declaration. This addresses the concrete current E5 row (`skills/3-weekly/radar/SKILL.md:486`), broad no-SOP wording (`skills/3-weekly/radar/SKILL.md:505`) and mandatory Sink B item (`skills/3-weekly/radar/SKILL.md:762`). A threshold-only edit cannot satisfy that acceptance.
- [Pass] **Cutoff and overlap stability.** `PROJECT/2-WORKING/GH-1972-RADAR-E5.md:43` requires last-complete-day or explicit partial cutoffs, equal comparisons, historical pins and separately timed live facts, including an exact-cutoff example; line 47 requires identities compared across overlaps. These preserve the historical/live distinction in `skills/3-weekly/radar/SKILL.md:109` while correcting the future-midnight exposure at line 97. Final review should follow the exact-cutoff example through the tally recipe at line 134 as part of this existing acceptance, rather than checking Step 0 alone.
- [Pass] **Thresholds, scores and policy exceptions.** Plan lines 49–55 preserve five repeats/fourteen days, the independent forty-point route, unavailable inputs, declaration rule, adopted-policy precedence and open recovery exits. They explicitly contrast seven evidenced days with a snapshot and exercise a verified override. This maps to Radar's adopted-policy exception, trigger table and recovery branch (`skills/3-weekly/radar/SKILL.md:470`, `:478`, `:496`, `:499`); score calculation and umbrella membership remain owned by signal 8 (`:287`).
- [Pass] **DRY scope, dependencies and rollback.** “Amend the existing Radar skill only” and “Align exact wording, coaching, both sinks and fallback” (`PROJECT/2-WORKING/GH-1972-RADAR-E5.md:43`, `:52`) address projections of one decision without adding a runner or separate system. Existing scoring/persistence/CI and installed copies are excluded at lines 60–62; no new runtime dependency is proposed. Skill consumers are the named blast radius (line 33), with withdrawal by reverting the skill edit (line 62): Easy to reverse for this localized prose change, with consumer advice as the principal failure mode.
- [Pass] **Ratings and operator authority.** The plan's effort/complexity/risk/phases are 1/2/2/1 (lines 10–14), reasonable for localized prose with multi-surface verification. Its PRS 72/55/50/85 claim (line 35) matches the committed `releases.sql:1193` row; this is dump consistency, not a live RELEASES check. The explicit operator boundary (line 33), bounded review/exit/escalation and intact gates (lines 53–54) retain Radar's proposal-only authority (`skills/3-weekly/radar/SKILL.md:68`).
- [Pass] **Issue mapping.** Public #1972 was fetched read-only through the GitHub connector: its acceptance says “Deduplicate repair bursts and distinguish new from carried incidents” and “Bound future windows”; the remaining acceptance requires preserved thresholds/unknowns/policy/authority and targeted product-only stabilization. Plan lines 43–56 cover these requirements. No private evidence was used to justify recurrence, and the plan explicitly says trend unknown (lines 36–39).

**Verification limits:** Read-only source inspection and issue fetch only; no suites, executable fixtures, report runs, external mutations or git commands. The initial `gh issue view 1972 --repo HiQS-Labs/XYZ-forge --json title,body,comments` exited 1 with `error connecting to api.github.com`; the read-only GitHub connector subsequently returned the open issue and its three acceptance bullets successfully. RELEASES, PDDA, classified push gate and final relay remain future acceptance gates under plan line 60; no later automatic gate is assumed.

Relay closed (Approved), no further turn needed. Producer may proceed with implementation under the approved plan and obtain the required final review.


### Attestation · relay-drive — 2026-12-20T15:48:06Z
task: RELAY-gh1972-plan-qa
reviewer: codex
status: Approved
reviewed-head: 290ba590950087fd99778d44c3e4c2ece283e0f8
added-range: 10047+5439
added-sha256: 6f2df6d0d4936621edbc856c2d42fa866a05cc4f6c41a6782a5ba3c152f1663f
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
