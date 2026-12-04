# RELAY · GH-1803 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1803-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the committed change on this branch against base `608f3cb86`. The skill diff is in `relay-system/2026-12-03/gh1803-final-diff.patch` (read it first); the files are `skills/2-daily/flywheel/SKILL.md`, `skills/2-daily/jog/SKILL.md`, `skills/1-hourly/kickstart/SKILL.md`. Plan: `PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md` (Codex plan QA Approved at round 4: `relay-system/2026-12-03/gh1803-plan-qa.md`). Evidence: `TESTS-RESULTS/2026-12-03+GH-1803/` (SUMMARY.md, marker-search.txt, anchor-and-walk.txt, provenance.jsonl).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-03
- Operational envelope: docs/skill text for agent instructions in XYZ-forge. No code, no new tests (AGENTS.md "No new tests", GH-831), no new daemon or tool. Grade against the requirements below, commensurate complexity, and the repo's own rules. Reviewer writes only this relay file.
- Definition of Done: issue #1803's requirements are met by the text as written; nothing widens execution authority; the closeout rules are otherwise unchanged; the check can fail (red control shown); no duplicate subsystem or writer.

Requirements (operator decision, final; issue HiQS-Labs/XYZ-forge#1803):
1. Flywheel work directories live inside the repos folder, in the same parent as the primary checkout (e.g. `~/Documents/GH Repos/XYZ-forge-flywheel-<run>/`), where merge-cleanup already scans and origin-filters them (`merge-cleanup/SKILL.md:242`). Logs and `.out` files go inside the run's folder, not next to it.
2. Add the placement rule to `flywheel/SKILL.md`, and to Jog's and Kickstart's preparation handoff only where they name a path.
3. The run records every directory it creates (scratch, checkpoint, observer, lane, control, logs) so the GH-1729 closeout audit (flywheel SKILL.md "Run closeout checkout retirement (GH-1729)") can retire them. Closeout rules otherwise unchanged: recoverable Trash only, never `rm -rf`, never the operator's primary or a peer's clone.
4. Small: skill text plus the smallest check that pins the rule. Do not touch existing `~/flywheel-*` folders.
5. Write nothing that widens execution authority.
Supervisor narrowing after plan QA: promise nothing about path privacy beyond what the existing Kickstart `LANDING_CLONE:` pin already does; no edge-case claims (non-home parents etc.) that need new mechanism. Grade the diff for those omissions as correct, not as gaps.

Questions (answer each with file:line):
1. Is each requirement satisfied by the text? Walk requirement 3 end to end: a Kickstart run records clones, the run folder and the capture folder, then Transition 1 and Step 4b audit them. Is anything a run creates still unrecorded or unaudited, within the stated scope?
2. Does any added sentence widen execution authority (a new place Trash may be used, a new process, a new deletion without the existing Step 9 checks)? Is the run-folder bullet's predicate complete by citation of start-task Step 9?
3. Do the edits contradict existing text (e.g. Kickstart's "four clones plus nothing else", capture folder "under temp/", queue sibling rule, Transition 1 ordering, the R9 terminal rule)? Check every link and anchor.
4. What prevents the unchanged repo from being reported as delivered, and where is the observed rejection? Does the receipt substantiate that, and does it overclaim?
5. Any duplicate subsystem/writer, new test file, or registry entry in the diff? (A new test file is a finding.)
6. Is the diff surgical and DRY (defined once in Flywheel, cited elsewhere)?

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
