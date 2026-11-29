# RELAY · GH-1694 plan QA (Kickstart start/resume recipe + #1688 verification)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-28.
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
6. **Manual relay: commit only the relay file** (`relay(gh1694-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1694-KICKSTART-START-RESUME-RECIPE.md` (the plan, including its
  "Recipe content map"), plus the evidence it cites under `TESTS-RESULTS/2026-11-28+GH-1688/`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-28
- Definition of Done: the plan's Acceptance Criteria, graded against the approved scope of
  https://github.com/HiQS-Labs/XYZ-forge/issues/1694 and commensurate complexity.

### Paraphrase first (GH-1414), before reading anything else
Read ONLY the plan above. Before opening the issue, source files or the evidence folder, write 2-5 sentences each
under **What this proposes** and **How the existing system works, per this document**, plus a short
**What it's not** where a consequential expectation could be mistaken. Ground exclusions in the plan's sections and
label inference. Then read the requirements and sources below and give a separate, source-backed assessment.

### Requirements and sources (read after the paraphrase)
- Approved scope: issue #1694 (`gh issue view 1694 --repo HiQS-Labs/XYZ-forge`). Item 1 is #1688: verify first, build only
  a demonstrated gap. Item 2 is the OL-17 recipe in `skills/1-hourly/kickstart/SKILL.md`: clones and pins; CLOSED and
  unclassified targets; hold rows last; publish admission then wake with `--checkpoint-root`; record-checkpoint reservation;
  `LANDING_CLONE` Jog pin; landing authority through the hosted sweep and `--record-sweep`; start from a daily-goals
  issue; subscription routes, observer ownership, delegation and bounded waits; resume under the original deadline.
  Acceptance: `utils/pdda/pdda.sh run` green and an independent reader walk-through finds no missing step.
- Group 1 sources: `utils/py/jog_run.py` (`JogCheckpoint` from line 2501), `skills/2-daily/jog/SKILL.md:301-350`,
  `TESTS-RESULTS/2026-11-13+GH-1453/` (the earlier manual checks), the rehearsal script, log and SUMMARY in
  `TESTS-RESULTS/2026-11-28+GH-1688/`.
- Group 2 sources: every file named in the plan's "Recipe content map" table, at the cited lines; the current
  `skills/1-hourly/kickstart/SKILL.md`.

### Operational envelope
A single-maintainer repo whose agents act under one account. Docs-only change plus one manual-check record. The repo
forbids new suites and registry entries (`AGENTS.md` "No new tests", GH-831). Grade against #1694's stated scope and
commensurate complexity; do not ask for enterprise controls, a new script, a new skill or a new test. A wording-only
finding is `[Nit]`.

### Questions
1. **Group 1 decision.** Does the source support "no code change"? In particular: does `begin()` (`:2604`, `:2609`)
   really put every between-wake edit on `origin/development` before the anchor, so `_replay` (`:2761-2813`) never needs
   them? Is there an input that passes `begin()` yet loses a between-wake `retry`/`bump`/`add` at a moved-base replay?
   If you find one, give `Observed input:` and a `Clone probe:`.
2. **Rehearsal honesty.** Does R1-R3 observe the actual outcome (a fresh clone's rows equal the primary's, row by row),
   and would an unfixed or unpublished admission be rejected (R3 is the red control)? Are the stated limits
   (stubbed pre-push hook on a local bare origin; wake driven through `JogCheckpoint`) honest, and is the premise
   correction ("no existing suite exercises `--checkpoint-root`") correct?
3. **Citations.** Spot-check at least 12 rows of the Recipe content map against the source at the cited lines. Report any
   cite that does not say what the row claims.
4. **Completeness.** Does the content map cover every bullet of #1694 item 2, and could a fresh reader follow it
   without a missing step? Name any missing step with the source line that makes it necessary.
5. **Surface questions.** Concurrency/locking: any TOCTOU across the supervisor lock or the publication push in the
   recipe's ordering? Multi-invocation resume: is "re-invoke with the same absolute `--supervise-until`" stable?
   Reservation: is the `attempt-start`/push/`attempt-finish` sequence correct as written?
6. **Scope.** Flag over-engineering or anything missing from #1694. Is one branch and one PR (closing #1688) a sound
   grouping?

Add exactly one block headed `### Reviewer · Round 1`. Include a literal `swept file: yes` or `swept file: no` line.
End it with exactly:

    VERDICT: PASS
    Basis: <one line naming what the verdict rests on>

(or `VERDICT: FAIL` with findings).

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
