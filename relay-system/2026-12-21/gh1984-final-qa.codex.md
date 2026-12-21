# RELAY · GH-1984 Final QA — handsfree backup timer on explicit request
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-21.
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
6. **Manual relay: commit only the relay file** (`relay(gh1984-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/gh1984-skill.diff** — the read-only path that
  `relay-drive.sh --artifact-file <scratchpad-path-redacted>___________________________________________________________________________________________/gh1984-skill.diff` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-21
- Definition of Done: **Final QA of the committed implementation (GH-1984).** Read `.relay-artifacts/gh1984-skill.diff` (the skill diff against base `6f2e550ed`), then in this worktree read `skills/1-hourly/handsfree/SKILL.md` in full (sweep the whole file), the plan `PROJECT/2-WORKING/GH-1984-HANDSFREE-TIMER-BACKUP.md`, the approved plan QA `relay-system/2026-12-21/gh1984-plan-qa.codex.md`, the smoke receipt `TESTS-RESULTS/2026-12-21+GH-1984/SUMMARY.md` (+ `provenance.jsonl`), and issue #1984 (Outcome and Acceptance).
  **Operational envelope:** a documentation-only wording change to one agent-instruction file in a public repo. Grade against the stated requirements, commensurate complexity (a few sentences; no new section, mechanism, flag, test or tool; XYZ-forge forbids new tests, GH-831 — a new test file or registry entry in the diff would itself be a finding) and the repo's own threat model. Do not ask for machinery.
  **Requirements (issue #1984 Acceptance):** (A1) step 3 no longer says explicit timer requests create no exemption and states the backup-timer rule: default event-first unchanged; explicit operator request (including invoking a timer skill such as `/8-minutes`) arms a backup ALONGSIDE the event; each wake checks live state and whether the event path already handled the work and does nothing if so; stricter host/platform rules win and the agent says so and names the rule; no new authority to write, merge or deploy. (A2) event-first default, one-job/no-second-writer, finite cap, deadline, creation/readback/cancel checks unchanged. (A3) no other line of handsfree contradicts the new rule. (A4) advance and 8-minutes are unmodified; conflicts are listed as proposed follow-ups (`git diff 6f2e550ed HEAD --stat` shows what changed).
  **Questions:** Q1 Is each of A1-A4 satisfied? Cite file:line from the committed file. Q2 Does the diff change anything beyond the plan (read the diff; any accidental or out-of-scope edit)? Q3 Do the actual code paths match the plan, and did a duplicate mechanism, flag or second writer slip in? Q4 Is the wake-prompt clause consistent with the prompt's later steps (terminal, cancel, verify inactive) so an event-handled backup wake cancels instead of doing task work? Q5 Does the smoke receipt substantiate its claims (red control on base, acceptance reads, an adjacent path)? Is any claim in it unverified or overstated? Q6 Is the persisted rating 45/20/50/90 consistent with the evidence (low-severity wording gap, neutral appeal 50)? Q7 What prevents the unchanged base from being reported as delivered, and where is the observed rejection? Q8 Is the follow-up list for advance, 8-minutes, flywheel and anti-stall accurate? Findings carry file:line; write only this relay file. End with `swept file: yes|no`, `VERDICT: PASS|FAIL|PARKED`, a non-empty `Basis:` line and an explicit handoff.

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

- [Pass] Q1/A1 — `skills/1-hourly/handsfree/SKILL.md:54-62` preserves the event-first default, explicitly includes `/8-minutes`, requires a backup alongside the event, checks live state/prior event handling, names any blocking stricter rule, and grants no new write/merge/deploy authority. This matches issue #1984 Outcome/Acceptance, fetched through the GitHub connector this turn.
- [Pass] Q1/A2-A3 — Swept all 173 lines of handsfree. Existing caps/deadlines and coalescing remain at :25-49; creation/readback and failure cleanup at :50-53 and :62-109; cancellation, late-wake suppression and no second loop/job at :147-169. No additional contradictory instruction or pre-existing defect requiring remediation was found. “No-duplicate” at :48 is consistent with one timer plus a native completion event under the explicit exception at :56-59.
- [Pass] Q1/A4, Q2-Q3 — The entire seeded `.relay-artifacts/gh1984-skill.diff` has one changed path, handsfree, and exactly the step-3 replacement and default-prompt clause specified in `PROJECT/2-WORKING/GH-1984-HANDSFREE-TIMER-BACKUP.md:76-87`. No consumer edit, section, scheduler, flag, tool, test or second writer appears. This assessment covers the supplied skill diff; it does not independently attest the complete branch diff through Git (forbidden this turn).
- [Pass] Q4 — handsfree:118-122 explicitly limits an event-handled backup wake to completion steps: mark terminal, cancel this job, verify inactive and report. Its terminal-first instruction at :116-117 and late-wake suppression at :158-161 reinforce that no duplicate task work occurs. Read the parenthetical as the explicit branch override even when the event advanced work without completing the overall goal.
- [Pass] Q5/Q7 — `TESTS-RESULTS/2026-12-21+GH-1984/SUMMARY.md:5-14` records the base red control (old prohibition count 1, backup rule count 0); :16-27 records candidate counts 0/1 and the one-skill diff. The earlier approved plan QA also records an observed exit-1 rejection of the unchanged seeded skill under its Q5 finding. Those checks discriminate unchanged wording from delivery. Main/adjacent paths at SUMMARY:29-42 substantiate a manual textual acceptance reading, including no-request and stricter-owner branches; they are not a live scheduler experiment. “Verdict: backup armed” at :34 is understood in that explicitly manual read-through context, not as a creation receipt. No runtime arming/cancellation result or final qualification gate is certified here.
- [Pass] Independent narrow probe: command `PYTHONDONTWRITEBYTECODE=1 python3` reading handsfree, the seeded diff, SUMMARY.md and provenance.jsonl with pathlib/json/hashlib, normalizing whitespace and checking receipt bytes/SHA-256 → exit **0**; decisive output `candidate old prohibition: False`, `candidate backup rule: True`, `receipt nonempty/bytes/hash: True True True`, `artifact changed paths: ['diff --git a/skills/1-hourly/handsfree/SKILL.md b/skills/1-hourly/handsfree/SKILL.md']`, `frontmatter description chars: 377`. Receipt identity is recorded at `TESTS-RESULTS/2026-12-21+GH-1984/provenance.jsonl:1`; its null exit code accurately avoids asserting an automated gate pass. No forbidden suites or executable fixtures ran.
- [Pass] Q6 — `releases.sql:1200` persists 45/20/50/90, consistent with the low-severity refusal/safe fallback and small wording scope explained at plan:39-43. Appeal 50 is neutral; no recurrence trend or higher-severity incident was invented.
- [Pass] Q8 — Follow-ups at plan:114-126 accurately quote advance:228-231 and :292-294, 8-minutes:16, flywheel:163-165 and anti-stall:90-91. The 8-minutes qualification at plan:111-112 correctly limits that conflict to factory observation. These stricter owner rules remain effective until separately aligned; the present change does not promise to override them.

swept file: yes
VERDICT: PASS
Basis: The supplied implementation matches the approved surgical plan and A1-A4 under the documentation-only envelope. Evidence supports textual acceptance, a discriminatory base rejection and adjacent-path readings; live scheduler behavior and final qualification/PR readiness are not asserted. No later gate is assumed.
Handoff: relay closed (Approved), no further turn needed. Producer owns the separately required qualification and PR follow-ups.


### Attestation · relay-drive — 2026-12-21T23:00:28Z
task: RELAY-gh1984-final-qa
reviewer: codex
status: Approved
reviewed-head: 0cc1967f7405930239d290397a2018ac4a3250ac
added-range: 12605+4374
added-sha256: 27676d312cfe61edb8f0c106250b1f53c29ff9c6f35f35b3556218164cfc682f
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
