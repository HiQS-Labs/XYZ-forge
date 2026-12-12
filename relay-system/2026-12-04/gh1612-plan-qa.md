# RELAY · GH-1612 follow-up plan QA (Flywheel OL-19)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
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
6. **Manual relay: commit only the relay file** (`relay(gh1612-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the PLAN and Preflight Contract in the "Follow-up: two wording fixes in step 5a" section of `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md` (no edit exists yet). Target: `skills/2-daily/yesterday-today/SKILL.md` lines 66-75.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-04
- Operational envelope: a prompt-only skill document; commensurate complexity; no new tests, scripts or suites (GH-831). A SKILL.md edit needs independent Codex review and must not widen execution authority.
- Definition of Done: (1) line 68 says a deploy planned by yesterday's ledger or a linked checklist counts only while today's ledger has not cancelled or moved it to another day; (2) the recompute sentence (lines 69-70) says a redraft drops any prior sheet if no deploy is planned today; (3) nothing else changes; file stays at or under 140 lines; no approval or execution-authority wording is added.
- Questions:
  1. Does the proposed wording match the issue #1612 comment of 2026-12-03T02:04Z (line 68 moderate, lines 69-70 minor) and is the line mapping right at `1ae2f36d4` (cite the exact current lines)?
  2. Does either change widen execution authority or turn the sheet into an approval? Cite the existing "plan, never an approval" text.
  3. Does the Preflight Contract discriminate (probe polarity: grep_absent for the new phrases while unfixed) and would an untouched file read as unfixed? Is the gate `bash utils/pdda/pdda.sh run` adequate for a docs-only SKILL.md edit?
  4. Is the step 7 "redraft, check again, or stop" item correctly left out of scope, and is parking it the right disposition?
  5. Is the plan surgical and commensurate? Flag overbuilding.
  Output file:line citations; a literal `swept file: yes|no` line; VERDICT and Basis.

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

- [Pass] The seeded skill matches the full file fetched at `1ae2f36d45c2b1ff8c2ece6e8cec4feb9350109e` (blob `4770cda03a462b0a450f816a7e4b01c94820156d`). Exact baseline at `skills/2-daily/yesterday-today/SKILL.md:68-70`:
  ```text
  Applies when yesterday's ledger, today's ledger or a linked deploy checklist plans a deploy today;
  otherwise add nothing (no section, question or note). The sheet is the first section of today's body,
  built from step 7's baseline, recomputed on a redraft. Link the repo's deploy docs; restate none.
  ```
  The two edits in `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:146-147` match the [operator's #1612 comment](https://github.com/HiQS-Labs/XYZ-forge/issues/1612#issuecomment-7365048949). The first gives today's cancellation or reschedule precedence over older planning evidence. The second drops a prior sheet when a fresh baseline no longer calls for a deploy today.
- [Pass] Authority stays bounded. The skill calls the sheet “a plan, never an approval” and requires explicit per-action approval and backups for any later server write (`skills/2-daily/yesterday-today/SKILL.md:91-92`). The two edits change the draft's contents only. The no-server-action rule and ledger publication guard are at `skills/2-daily/yesterday-today/SKILL.md:18-23` and `:107-111`.
- [Pass] The two `grep_absent` probes at `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:165-168` have the intended polarity. The evaluator starts each probe as `unfixed` and marks it `landed` when the new text is found (`utils/py/swarm_preflight.py:257-282`). On the untouched skill, `rg -nF -- 'has not cancelled or moved it' skills/2-daily/yesterday-today/SKILL.md` and `rg -nF -- 'dropping any prior sheet' skills/2-daily/yesterday-today/SKILL.md` each exited 1 with no match. `wc -l skills/2-daily/yesterday-today/SKILL.md` exited 0 and returned 136. The phrases serve as stale-work probes. Final Codex review checks placement, meaning, and exact scope under F1–F4 (`PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:151-156`).
- [Pass] `bash utils/pdda/pdda.sh run` is adequate as the plan's docs-hygiene gate (`ROUTER.md:36`, `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:163`). The repository's push and landing checks apply at delivery (`ROUTER.md:124-129`). This review covers the plan. The candidate gate has yet to run.
- [Pass] Park the step 7 wording. The operator comment records it separately as pre-existing, the plan excludes it (`PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:149`), and stopping on a changed body avoids publication (`skills/2-daily/yesterday-today/SKILL.md:107-111`). The sweep found no additional pre-existing defect requiring a change in this follow-up.
- [Pass] Two sentence edits in one 136-line skill are proportionate. The plan caps the result at 140 lines, limits the change to those sentences, and uses existing docs checks and final review (`PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:153-170`). Keep both new probe phrases contiguous in the edit.

VERDICT: PASS
Basis: The plan matches both operator requests, preserves publication and deploy authority, and has a discriminating preflight baseline and scoped final review.


### Attestation · relay-drive — 2026-12-04T01:19:21Z
task: RELAY-gh1612-plan-qa
reviewer: codex
status: Approved
reviewed-head: f52377be027fbfdd25b14fd185c9ce7cc941c5ad
added-range: 10299+3276
added-sha256: a33397cbca5cc1e9a793363fd194394f9b5acadcb399af6ea683619407dc2c7b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
