# RELAY · GH-1940 Antigravity schedule IsDaemon plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-16.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh-1940-antigravity-schedule-isdaemon-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1940-ANTIGRAVITY-SCHEDULE-DAEMON.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1940-ANTIGRAVITY-SCHEDULE-DAEMON.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: agy-host
- Started: 2026-12-16
- Definition of Done:
Grade this bounded skill-text fix plan against the operator's explicit requirement and XYZ Forge policy.
**Paraphrase-first comprehension (GH-1414):** First read ONLY `PROJECT/2-WORKING/GH-1940-ANTIGRAVITY-SCHEDULE-DAEMON.md` (before reading supplementary source files). Write 2–5 sentences each under `#### What this proposes`, `#### How the existing system works, per this document`, and `#### What it's not` (grounding exclusions in the plan and labeling any missing boundaries or inferences). Record this input boundary explicitly in your review block.
Then, in that SAME review block, perform a **Source-backed validation** (labeled explicitly as `#### Source-backed validation`) after reading the full `skills/1-hourly/handsfree/SKILL.md`, full `skills/1-hourly/8-minutes/SKILL.md`, and the relevant delegation sections of sibling callers (`skills/2-daily/todo-list/SKILL.md`, `skills/2-daily/advance/SKILL.md`, `skills/2-daily/flywheel/SKILL.md`) plus `utils/ci-route.sh` and `AGENTS.md` (GH-831 *No new tests*).
Do NOT edit any artifact other than this relay file and do NOT run test suites.
**Operational envelope:** Instruction-only skill fix in `HiQS-Labs/XYZ-forge`. Grade against stated requirements, commensurate complexity (Ponytail), and repo policy (GH-831: no new tests/suites/gates/frameworks; manual walkthroughs + red controls retained under `TESTS-RESULTS/`).
**Questions to answer:**
1. Requirement coverage: Does the plan require `IsDaemon: true` paired with finite `MaxIterations`, active-job readback (`manage_task(Action="list")` confirming `isDaemon: true`), and explicit cancellation (`manage_task(Action="kill", TaskId=...)` + inactivity readback) on terminal state, wake cap, or hard deadline on Antigravity's `schedule` host — while forbidding both `IsDaemon: false` (turn-scoped) and unbounded `IsDaemon: true`?
2. Subsystem & seam grounding: Are all cited `file:line` claims in `handsfree`, `8-minutes`, and sibling callers (`todo-list`, `advance`, `flywheel`, `relay`, `relay-xyz`, `task-sync`) accurate? Is leaving sibling callers untouched safe, or does any sibling contradict the new Antigravity contract?
3. Safety boundaries: Does the plan preserve all existing authority limits, wake caps (18 / 20 / caller), hard deadlines (3h / 168m), busy-tick coalescing, unarmed fallback, and cancellation contracts without widening execution authority?
4. Falsifiable verification: What prevents an unchanged, unfixed candidate from being reported delivered? Are the planned baseline/clause-removal red controls and main/adjacent instruction walkthroughs honest, nonempty-asserted, and compliant with GH-831?
5. Governance & rating: Are the PRS rating (`70/65/50/90`), recurrence windows, reversibility (`Easy`), non-goals, and docs/tier1 qualification route truthful and grounded?
Return concrete supported findings with citations and falsifiers, or `STATUS: Approved` with `VERDICT: PASS` and nonempty `Basis:`. Declare `swept file: yes` or `swept file: no`.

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

swept file: yes
VERDICT: PASS
Basis: The bounded two-skill plan covers the requested daemon contract, preserves existing lifecycle and authority boundaries, and requires discriminating retained instruction evidence before delivery. Approval is for the plan, not a claim that a patched skill or live scheduler has passed verification. No blocking defects or additional pre-existing defects found in the whole artifact sweep.

#### What this proposes

Require Antigravity native scheduling to pair daemon mode with a finite host iteration cap, verify the active daemon through list readback, and record the job identity and explicit kill method. Extend handsfree's canonical host bullet and add a concise matching requirement at 8-minutes' launch seam; require cancellation and inactivity readback at terminal state, cap or deadline.

#### How the existing system works, per this document

Handsfree owns same-conversation scheduling capability checks, lifecycle, bounded caller overrides and teardown, while 8-minutes composes it with its own cadence and supervision limits. The document reports a turn-scoped job silently cancelled by user steering, followed by a bounded daemon surviving steering; those are reported incident observations, not observations independently reproduced in this review.

#### What it's not

This is instruction text work, with runtime, drivers, new test machinery, unrelated scheduling work, deployment and merging explicitly excluded. It grants no additional task execution authority and preserves factory owner cancellation; identical tool capabilities across future host versions are explicitly unknown, with live qualification and unarmed fallback rather than assumed compatibility.

Input boundary: Read the relay instructions and ROUTER first, then read the entire seeded plan at .relay-artifacts/GH-1940-ANTIGRAVITY-SCHEDULE-DAEMON.md as the sole task artifact before supplementary sources. The three paraphrases above reflect that first artifact read; the canonical PROJECT path is represented here by the harness's read-only seed. Standing session instructions, file names and relay Definition of Done were already in context; this was not a context-free reader experiment.

#### Source-backed validation

- [Unverified — no citation] Requirement coverage: plan lines 92-98 require true + finite MaxIterations, reject false and unbounded true, require active isDaemon readback, TaskId and kill/list teardown, with unarmed fallback. These are explicit acceptance requirements rather than relying on a later gate. Fix: none.
- [Unverified — no citation] Canonical seam and inheritance: handsfree lines 50-76 currently qualify native schedulers but omit daemon parameters; lines 33-49 preserve caller overrides. 8-minutes lines 8 and 26 explicitly compose handsfree. Todo-list lines 28 and 89-95 select by live capability and delegate scheduling with a 10-wake override; its Tier B examples do not override that capability rule. Advance lines 184-186 and flywheel lines 163-168, 270-271 delegate bounded scheduling. Leaving these callers unchanged is supported. Fix: none.
- [Pass] Adjacent scope: relay lines 186-207 concern Claude loops and session-local cron deletion; relay-xyz lines 569-616 include Claude loop recipes and a generic adaptive runner, but prescribe no Antigravity schedule parameters. Task-sync lines 409-425 explicitly use a distinct ZCode/native automation heartbeat and drop prior in-session scheduling. No conflicting Antigravity daemon instruction found in these cited sections. Fix: none.
- [Pass] Safety: handsfree lines 25-49, 78-88 and 125-147 retain deadline/cap limits, failed-creation cleanup, uncertain-state disclosure, no replacement while unresolved, scheduling-only exhaustion for continuing callers, coalescing and no renewal. 8-minutes lines 16, 26, 31, 35-41 and 45-51 supply factory owner control, 168-minute deadline, unarmed handling, terminal cancellation and retirement boundaries. Plan lines 99-106 explicitly preserve these, including the reused-owner-job exception. Fix: none.
- [Pass] Falsifiability and proportionate scope: plan lines 104-109 and 117 require no new suites/runner, nonempty baseline and clause-removal controls, main/adjacent instruction walkthroughs, and committed provenance. An unchanged candidate fails the daemon-specific baseline checks; these checks establish instruction coverage, not empirical follow-up survival or host scheduling semantics. AGENTS.md lines 181-187 permits this manual evidence route. Final QA must inspect actual retained outputs and keep walkthroughs labeled as such. Fix: none.
- [Pass] Governance: releases.sql:1180 contains the stated row and persisted 70/65/50/90 rating. Plan lines 44, 77, 82-86 support Easy reversibility, bounded implementation effort and an explicitly unknown recurrence trend; incident counts remain author-reported history, not an independent exhaustive incident census. utils/ci-route.sh lines 63-71 and its final docs-only tier resolution support docs/tier1 for the named changes; this does not qualify a promotion or substitute for actual push-gate evidence. Fix: none.
- [Pass] Narrow source check: command `rg -n '8-minutes|handsfree' test utils validate.sh` exited 1 with no matches, corroborating plan line 64's absence of direct textual coverage. No suites, executable fixtures, live scheduler calls, Git commands or phase gates were run. No live-runtime verification is claimed.

Relay closed (Approved), no further turn needed. Producer may proceed with the approved implementation and evidence plan.


### Attestation · relay-drive — 2026-12-16T18:13:30Z
task: RELAY-gh1940-plan
reviewer: codex
status: Approved
reviewed-head: 94336dcded6b2d0ee2160b0bf710f6e1040ec91e
added-range: 12706+5598
added-sha256: 9cde1a0b5ad4ffc4a2b925a6f9cad30c103ad5b5ed1d08eec6fe5dadf75038ce
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
