# RELAY · GH-1838 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1838-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md` (the plan; read it first, alone)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05
- Operational envelope: a docs-only change, one added paragraph in one agent skill file in XYZ-forge. No code, no new tests (AGENTS.md "No new tests", GH-831). Grade against the requirements below, commensurate complexity, and the repo's own rules. Reviewer writes only this relay file.
- Definition of Done: the plan, as written, will deliver the requirements below without widening execution authority or changing any other behavior of `/unstuck`, extends the existing skill text in place instead of adding a second mechanism, and its acceptance check can fail.

### Step 1 — paraphrase first (GH-1414)
Before reading anything else in the repo or the requirements below, read ONLY the plan document and write, in your first block:
- **What this proposes** (2-5 sentences)
- **How the existing system works, per this document** (2-5 sentences)
- **What it's not** (short; ground each exclusion in a plan section; label inference)

### Step 2 — source-backed validation
Then read the requirements and the sources, and label this part "source-backed".

Requirements (operator task, 2026-12-05; issue HiQS-Labs/XYZ-forge#1838):
1. Insert ONE concise paragraph in Rung 2 of `skills/1-hourly/unstuck/SKILL.md`, immediately before the existing "State the nearest observable milestone" instruction. It reuses Rung 1 and current evidence to briefly restate the latest authorized outcome; identifies the workflow that owns the next action, its existing record, and its supported recovery path where applicable; and chooses the milestone within that owner's scope, gates and remaining budget before continuing directly to Rung 3.
2. Suggested wording from an earlier advisory review (a bounded recommendation, not a substitute for live source review): "From Rung 1 and current evidence, briefly restate the latest authorized outcome to yourself and identify the workflow that owns the next action, its existing record, and its supported recovery path, where applicable. Choose the milestone within that owner's scope, gates, and remaining budget, then continue directly to the blocker test."
3. Not allowed: a mandatory 2-3 sentence paraphrase, a separate non-goals list, a new runtime artifact, a new UNSTUCK receipt field, a routine external consult, duplicate checklist state, a new permission, or a delay to the single goal-moving action.
4. Preserve correctness/safety, native-wait, parent-reentry, no-bandages and budget semantics.
5. Keep the diff limited to this Rung 2 refinement plus repo-required intake and evidence. No broad Rung 5 redesign (the shared wait/duplicate-writer guard is evaluated separately). No install or deploy of the skill. No new test suite or registry entry.

Sources: `skills/1-hourly/unstuck/SKILL.md` (Rungs 1-5, the recital at line 38, the routing section), `skills/2-daily/workhorse/SKILL.md:346-366`, `skills/2-daily/flywheel/SKILL.md:157-175,265-276`, `skills/1-hourly/kickstart/SKILL.md:492-517` (the owner contracts the paragraph defers to), `AGENTS.md` "No new tests".

Questions (answer each with file:line):
1. Does the plan's diff target (one added paragraph, no other hunk) meet requirements 1, 3 and 5? Is the "adds no step before Rung 3" ending a faithful, safer reading of "continue directly to Rung 3", given the paragraph sits above Rung 2's own milestone sentence and prerequisite list? Or does it drop a requirement?
2. Does the proposed wording preserve the correctness/safety, native-wait, parent-reentry, no-bandages and budget semantics of Rungs 3-5, and defer to the owning workflow's scope, record and recovery path without telling the agent to start a second writer or redispatch after a terminal handback? Cite the owner contracts.
3. Is the wording consistent with Rung 1's four recorded lines and the recital at line 38, or does it create a conflict or a duplicate of Rung 1 (is "briefly restate the latest authorized outcome" redundant with Rung 1's first line)? Is dropping "to yourself" right?
4. What prevents an unchanged, unfixed repo from being reported as delivered, and where is the observed rejection? Is a marker search with a base-commit red control, an added-lines-only diff check and a one-scenario read-through adequate for a docs-only skill edit, given GH-831 forbids a new suite?
5. Is anything missing (another file that restates Rung 2, such as `PAGES/skills.html:125` or the XYZ-mini child) or over-built? Challenge unneeded machinery. Is the plan's handling of the published-downstream copy (not in this PR) correct?
6. Is the rating (45/25/50/90) grounded and the appeal axis neutral, per the plan's own rationale?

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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
