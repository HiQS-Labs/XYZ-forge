# RELAY · GH-1838 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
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
6. **Manual relay: commit only the relay file** (`relay(gh1838-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/1-hourly/unstuck/SKILL.md` (the committed implementation: one added paragraph at line 88; diff it against base f10379fcf). Also read: the plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md`, the plan QA thread `relay-system/2026-12-05/gh1838-plan-qa.md` (Approved by codex at reviewed head 836eeab35), and the evidence folder `TESTS-RESULTS/2026-12-05+GH-1838/SUMMARY.md`, `TESTS-RESULTS/2026-12-05+GH-1838/marker-search.txt`, `TESTS-RESULTS/2026-12-05+GH-1838/diff-check.txt`, `TESTS-RESULTS/2026-12-05+GH-1838/provenance.jsonl`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05
- Operational envelope: a docs-only change, one added paragraph in one agent skill file in XYZ-forge. No code, no new tests (AGENTS.md "No new tests", GH-831). Grade against the requirements below, commensurate complexity, and the repo's own rules. Reviewer writes only this relay file. Use a literal `Basis:` line after `VERDICT:` (the harness structural check requires it).
- Definition of Done: the implementation matches the approved plan and issue #1838, changes nothing else in `/unstuck`, does not widen execution authority, adds no test or registry entry, and the recorded evidence can fail and shows the observed rejection.

Requirements (issue HiQS-Labs/XYZ-forge#1838):
1. ONE concise paragraph in Rung 2, immediately before "State the nearest observable milestone": reuse Rung 1 and current evidence to briefly restate the latest authorized outcome; identify the workflow that owns the next action, its existing record, and its supported recovery path where applicable; choose the milestone within that owner's scope, gates and remaining budget before continuing directly to Rung 3.
2. Not allowed: a mandatory 2-3 sentence paraphrase, a separate non-goals list, a new runtime artifact, a new UNSTUCK receipt field, a routine external consult, duplicate checklist state, a new permission, or a delay to the single goal-moving action.
3. Preserve correctness/safety, native-wait, parent-reentry, no-bandages and budget semantics. No Rung 5 redesign. No install or deploy of the skill.
4. Diff limited to this refinement plus repo-required intake and evidence.

Questions (answer each with file:line):
1. Is issue #1838 satisfied: is the paragraph present once, directly above the milestone sentence, and does the whole skill diff contain only that insertion? Does the ending "this check adds no step before Rung 3" faithfully carry "continue directly to Rung 3" without dropping it?
2. Does the paragraph widen execution authority, add an artifact, field or step, or conflict with Rung 1's four lines, the recital (line 38), Rung 3's reviewed-plan check, Rung 4's authorization boundary or Rung 5's re-drive and parent re-entry?
3. Do the actual code paths match the plan (existing skill text extended in place, no second mechanism)? Is the persisted rating (45/25/50/90, appeal neutral) still consistent with the latest evidence?
4. What prevents an unchanged, unfixed branch from being reported as delivered, and where is the observed rejection? Does `marker-search.txt` show it (base exit 1, head exit 0)? Does `SUMMARY.md` claim more than the recorded checks establish (the read-through is the author's walk)?
5. Is a new test file, suite or registry entry in the diff (that would be a finding)? Is anything in the changed-path list outside the allowed set (`git diff f10379fcf..HEAD --name-only`)?
6. Anything missing or over-built? Challenge unneeded machinery.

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

swept file: yes

Reviewed all 221 lines of `skills/1-hourly/unstuck/SKILL.md`, the approved plan, both plan QA rounds and the retained evidence. The nearest graph index is the main Forge checkout (generation 2026-12-05T16:37:17Z). Candidate-specific evidence comes from the seeded worktree and pinned commit objects.

1. [Pass] **Placement and sequence.** The approved wording occurs once at `skills/1-hourly/unstuck/SKILL.md:88`, directly before the existing milestone sentence at line 90. “This check adds no step before Rung 3” preserves the milestone and prerequisite instructions at lines 90–96 and then reaches the blocker test at lines 98–102, as the approved plan explains at `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:39–46`. Keep the one-paragraph insertion.

2. [Pass] **Authority and workflow boundaries.** The new check uses the outcome in the four-line Rung 1 record (lines 74–84), fits the recital (lines 34–43) and introduces no separate output, runtime artifact, receipt field, consult or permission. It preserves the reviewed-plan and safety checks (lines 104–141), the single action, no-bandages and authorization rules (lines 151–182), and the receipt and parent re-entry (lines 190–211). Flywheel still owns native waits and accounting (`skills/2-daily/flywheel/SKILL.md:157–175,265–276`), and Workhorse still selects re-entry from the parent's actual state (`skills/2-daily/workhorse/SKILL.md:346–366`). Independently tracing the two documented inputs, a matching Kickstart handback yields a read-only terminal report, while a genuinely stopped in-flight run reconciles saved results before resume within its existing budget (`skills/1-hourly/kickstart/SKILL.md:494–519,877–884,916–928`). The full sweep found the pre-existing tension already flagged in plan QA between mandatory Rung 5 batch relaunch at line 188 and stopping on an exact external dependency at lines 203–205. Neither the insertion nor the Rung 2 walk establishes a Rung 5 fix. The approved plan explicitly excludes that redesign (lines 47, 63–66). I found no other material pre-existing defect in the sweep.

3. [Pass] **Reuse and rating.** The pinned comparison shows that the existing skill text is the sole implementation path, consistent with plan lines 39–46. `releases.sql:1122` and the read-only `releases.db` result agree on 45/25/50/90. The plan's rationale at line 27 remains consistent with bounded recovery friction, no evidenced loss or incident trend and a cheap one-paragraph edit. Appeal 50 follows `PROJECT/PDDA.md:291–299`; keep the stored rating.

4. [Pass] **Observed rejection.** `TESTS-RESULTS/2026-12-05+GH-1838/marker-search.txt:2–10` records exit 1 for the marker at base and exit 0 at implementation head, with the old milestone search exiting 0 at base as a non-empty control. An unchanged skill also fails the insertion check. The producer's two owner examples are explicitly an author read-through in `SUMMARY.md:10–16`, covering selection and routing through Rung 3. This is textual evidence, with separate delivery qualification needed to claim a passing gate.

5. [Pass] **Complete changed-path audit.** The read-only probe command `python3 "$TMPDIR/qa1838-objects.py"` (scratch script comparing pinned commit objects, reconstructing the base skill by dropping the two added lines, checking the three recorded SHA-256s and querying the ledger with immutable SQLite) exited 0. Decisive output was `Skill exact reconstruction: insertion at lines 88–89 only; marker counts base=0, seeded=1`, `All three evidence SHA-256s match` and `Ledger rating: [(45, 25, 50, 90)]`. The ten paths from base `f10379fcf8582914ab028cd3e5a764d7b00c73f4` to seeded head `64b43130169fdc6c534e417f903b1d5eb9fb3333` were the skill, the working plan, both GH-1838 relay threads, `releases.db`, `releases.sql`, and the four specified evidence files. All fit the plan's allowlist (line 46). There is no new suite, registry entry, installed copy or parallel mechanism. Keep this scope.

6. [Nit] **Label the evidence snapshot and pending qualification.** `diff-check.txt:8–13` records an earlier path list that predates the evidence files and final relay. `SUMMARY.md:8,16,20` would be more precise if it labeled that snapshot, cited the re-drive instruction at line 188, and described the gate and any suite results as pending until receipts exist. A read-only GitHub PR search for `repo:HiQS-Labs/XYZ-forge is:pr head:docs/XYZ-forge-gh1838-unstuck-egm-lite-2026-12-05` succeeded and returned `issues: []`. The seeded review includes no qualification receipt. [Unverified — needs clone run] applies to final routed qualification, which the existing delivery workflow places after review approval (`skills/1-hourly/start-task/SKILL.md:315–327,399–409`). The relay declares no reviewer phase gate. This review supplies no gate credit and does not rely on any future gate result.

VERDICT: PASS
Basis: The single insertion matches the approved plan and the issue requirements in the relay, preserves the existing recovery contracts and scope, and has a witnessed red control. The final delivery gate has no verified result in this turn.  [Unverified — no citation]

Relay closed (Approved), no further reviewer turn needed.


### Attestation · relay-drive — 2026-12-05T16:48:54Z
task: RELAY-gh1838-final-qa
reviewer: codex
status: Approved
reviewed-head: 64b43130169fdc6c534e417f903b1d5eb9fb3333
added-range: 11992+5301
added-sha256: 459727e9909eceb7ac4d7ef4d4f391300397512d27123480cdf09e153ff45197
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
