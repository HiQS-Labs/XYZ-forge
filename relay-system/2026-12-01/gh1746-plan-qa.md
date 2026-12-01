# RELAY · GH-1746 plan QA (start-task Closes keyword)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-01.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1746-plan-qa-start-task-closes-keyword): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1746-CLOSES-KEYWORD.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1746-CLOSES-KEYWORD.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-01
- Definition of Done: the plan is grounded, complete against issue #1746 as answered by the operator (Q1 fold into #1340;
  Q2 use #1340 task 7's proof conditions), surgical, and its acceptance check can fail. Graded against commensurate complexity.

### Paraphrase first (GH-1414), before reading anything else
Read ONLY the plan above. Before opening the requirements file, source files or the diff, write 2-5 sentences each under
**What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** where a
consequential expectation could be mistaken. Ground exclusions in the plan's sections and label inference. Then read the
requirements and sources below and give a separate, source-backed assessment.

### Requirements and sources (read after the paraphrase)
- Approved scope: the requirements copy in this folder, file name gh1746-requirements.md under relay-system/2026-12-01
  (issue #1746 body, the operator's answer, the #1340 fold-in comment, and #1340 task 7 verbatim). The operator's decisions
  are settled: fold into #1340 as a task delivered here; use task 7's proof conditions as the "fully delivers" test.
- The file being changed: skills/1-hourly/start-task/SKILL.md, Step 9 (the sentence containing "Include the problem/result,
  issue mapping"), plus the "Close the loop on each tracked issue" paragraph and the sentence "Do not close issues or run
  post-merge reconciliation prematurely", and Step 8's question "whether each issue is satisfied".
- Related owners (read the cited parts only): skills/2-daily/todo-list/SKILL.md section 4 (closeout comment),
  utils/py/marathon_drive.py lines 130-150 (Jog's Closes/Refs choice, already fixed by GH-1234), PROJECT/PDDA.md
  "Closing an issue at merge", AGENTS.md "No new tests" (GH-831).

### Operational envelope
A single-maintainer repo whose agents act under one account. The deliverable is one added passage (two sentences) in one
markdown skill: no code, script, hook, test, suite or registry entry. Grade against #1746's stated scope and commensurate
complexity; do not ask for a PR-body linter, validator or test. A wording-only finding is `[Nit]`. No skill edit exists yet:
review the plan, including the exact wording it intends to add if you can derive it from requirements R1-R6.

### Questions
1. **Grounding.** Are the plan's claims about Step 9, Step 8, the closeout bullet, Jog's Closes/Refs logic (marathon_drive.py)
   and #1340 task 7 true at the cited paths? Cite `file:line` where a claim is wrong.
2. **Completeness.** Is any of R1-R6 or any #1746 "Done when"/proposed-edit element missing from the plan?
3. **Proof condition fit.** Task 7's condition one is a "reviewed whole-issue coverage assertion" and condition two a nonempty
   all-checked `## Acceptance` checklist. Does the plan's start-task reading (Step 8 Approved verdict asserting the PR covers
   the whole issue) fit condition one without inventing a new gate? Does it handle an issue like #1746 itself, which has no
   `## Acceptance` section? Does it handle a multi-issue shared PR (each issue judged separately)?
4. **No contradiction.** Does the new keyword rule contradict "Do not close issues ... prematurely" or the closeout's
   "Never close or relabel here"? What stops a reader from closing an issue early?
5. **Acceptance honesty.** The plan's check is a four-case read-through plus a red control (base text lacks the rule). What
   artifact does it observe, would it reject an unchanged candidate, and is the red control real? Say plainly if a
   read-through of one instruction can only be a weak check and what stronger existing, non-test evidence is available.
6. **Scope and rating.** Flag over-engineering, a second site that also needs the edit (other docs that restate Step 9's PR
   body list), or anything missing. Is the rating (`rated 45/30/50/90`) grounded, recurrence supported, appeal neutral?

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
