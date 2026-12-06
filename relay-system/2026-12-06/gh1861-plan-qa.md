# RELAY · GH-1861 plan QA (sanity-check Reframe mode)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-06.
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
6. **Manual relay: commit only the relay file** (`relay(gh1861-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md` (the plan, including its appendix of proposed text). No skill text has been changed on this branch yet: this is the plan review, before implementation.
- Reviewer: codex (operator-requested `gpt-6-astra`; runtime model identity is attested from the Codex session log where available)   ·   Producer: claude-a (the start-task orchestrating session; its model is not Codex)
- Started: 2026-12-06
- Review budget: three full reviews, plus at most the Final verification allowance described under Ground rules.
- Tracking issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1861 (the operator decisions are in its section 1).
- Definition of Done: the plan is Approved when (a) each requirement R1–R8 is met by the plan's proposed text and steps; (b) the overlap sweep leaves no pairing in which a proceed move runs ahead of a stop move, and no mode-changing step that bypasses Reframe; (c) every acceptance check is falsifiable and names its observed rejection; (d) scope matches the operator's decisions, with nothing over-built for a documentation-only change; (e) the description keeps every trigger phrase of the current one and is at most 1,024 characters by the stated rule.

### Paraphrase first (GH-1414), before reading anything else
Your first act, before opening any other file: read only the plan document named above and write, in your review block, 2–5 sentences under each of **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** where a consequential expectation could be mistaken. State the input boundary you used (the plan only). Ground exclusions in the plan's sections; distinguish excluded work, deferred work, unresolved choices and later authorization. Label inference and missing boundaries instead of inventing non-goals or narrowing acceptance criteria. Then, and only then, read the sources below, and label that second assessment source-backed.

### Requirements and sources (read after the paraphrase)
- Operator decisions: issue #1861, section 1. In short: a Reframe mode inside `sanity-check` with a mode-selection fork at the top (not a new skill); a "frustrated" tripwire; a description that fits ZCode's limit; Codex `gpt-6-astra` for plan QA and final QA; deployment through Skills Army HQ after the PR is ready; merge not authorized.
- The skill as it stands: `skills/1-hourly/sanity-check/SKILL.md` (322 lines at base `e776a2350`, unchanged on this branch).
- Callers that route into it by name: `AGENTS.md` ("Establish blocker necessity"), `skills/1-hourly/unstuck/SKILL.md:126`, `skills/1-hourly/anti-stall/SKILL.md` (row f and Neighbors), `skills/1-hourly/start-task/SKILL.md` Step 5 "Preflight Bet Check", `ROUTER.md:228`, `ARCHITECTURE.md:69`.
- Precedent and rules: `skills/README.md:25` (mode before skill), `PROJECT/3-COMPLETED/GH-1299-FOLD-CEREMONY-AUDIT.md` (Plan mode was added the same way), `LESSONS-LEARNED.md` section "A first-match routing table in a skill needs an overlap sweep, not a per-case wording check".
- External fact, not in this repo: ZCode refuses a skill whose description exceeds 1,024 characters, measured on the parsed value after trimming and quote removal. The plan records the command that measures it.

### Operational envelope
A markdown skill read by coding agents on a developer machine; one repository; a documentation-only change to one skill file and one index line. No runtime, no scripts, and no new suite (GH-831). Machinery, defensive handling and verification must be commensurate with a change of about 55 lines; this repository's own stated threat model governs. Grade against the stated requirements.

### Questions
1. Does the description in the appendix keep every trigger phrase and condition of the current description (`skills/1-hourly/sanity-check/SKILL.md:3-13`)? Name any trigger that is lost or weakened, and say whether the two clauses the plan leaves out (which sibling skills to reuse; the deferral and retirement authority) can change what a model does before the file is loaded.
2. Is the description 886 characters by the stated rule, and is the append-only variant (1,035) a real witness that the check can fail?
3. Walk the overlap sweep yourself, not just the plan's table: every pair of modes that can fit one input, and every step that can change the mode. Is there any pairing in which a proceed move (a fix, a merge request, an approval ask) runs ahead of a stop move? Is "Harm is not reframed" reachable, or can Reframe's "no tool calls" and "nothing else in this file applies in this mode" hold containment back?
4. Plan mode has its own "When to run it" list (`:250-253`). With the fork above it, does anything change for a caller who used to go straight to Plan mode?
5. `start-task` Step 5, `unstuck:126` and anti-stall row f ask this skill for a disposition. With Reframe as the first row, what do those callers now get, and is that acceptable?
6. Can the Reframe text be followed in one pass? Is anything ambiguous about what belongs in each of the five Say lines, and does "Reframe ends there" collide with a later section that tells the reader what to do ("Stop investigation loops", "Deferred work and PRS", the Report)?
7. For each acceptance check: what prevents an unchanged, unbuilt candidate from being reported as delivered, and where is the observed rejection? At plan review, name the intended rejection.
8. Requirement coverage: is any of R1–R8 unmet by the proposed text or the steps? Is any operator decision in issue #1861 section 1 missing?
9. Commensurate complexity: is anything here more than a documentation-only change needs (three cross-row rules, the rubric question, the index-row edit, the fresh-reader smoke)? Is anything under-specified?
10. Does the plan extend the existing file and its tests without building a parallel system? Flag any duplicated rule or second definition.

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
