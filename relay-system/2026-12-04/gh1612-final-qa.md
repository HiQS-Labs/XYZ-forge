# RELAY · GH-1612 final QA (Flywheel OL-19)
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
6. **Manual relay: commit only the relay file** (`relay(gh1612-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/yesterday-today/SKILL.md`, its diff against base commit e4b653130 (run `git diff e4b653130 HEAD -- skills/2-daily/yesterday-today/SKILL.md`), plus the capture `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md` section "Follow-up: two wording fixes in step 5a".
- Reviewer: codex   ·   Producer: claude-a (the change was built by a codex builder and reviewed by agy inside Marathon)
- Started: 2026-12-04
- Operational envelope: prompt-only skill text; commensurate complexity; no tests/scripts (GH-831). Must not widen execution authority.
- Definition of Done: F1 line 68 says a deploy cancelled or moved by today's ledger yields no sheet; F2 the recompute sentence drops any prior sheet when no deploy is planned today; F3 only those two sentences change, file <= 140 lines, no approval or execution wording added; F4 this independent review approves the exact final head.
- Questions:
  1. Does the diff implement F1 and F2 exactly, with no unrelated change? Cite lines.
  2. Does anything widen execution authority or weaken "a plan, never an approval" (lines ~91-92)? 
  3. Is the rewritten sentence unambiguous: does "Otherwise add nothing" still govern the cancelled/moved case, and is the recompute clause attached to the right subject?
  4. Any pre-existing defect on the touched lines (step 5a) in scope? State `swept file: yes|no`.
  Output file:line citations, VERDICT and Basis.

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

### Round 1 · Reviewer · codex

swept file: yes
VERDICT: PASS

- [Pass] F1. `skills/2-daily/yesterday-today/SKILL.md:68-70` makes the trigger a conjunction. If yesterday's ledger or a linked checklist says to deploy today and today's ledger cancels that deploy or moves it to another day, the second condition fails and “Otherwise add nothing” suppresses the section, question, and note. The same clause suppresses the sheet when no source plans a deploy today. A separate deploy still planned today can satisfy both conditions.
- [Pass] F2. At `skills/2-daily/yesterday-today/SKILL.md:70-72` the subject is “The sheet,” which is built from step 7's baseline and “recomputed on a redraft, dropping any prior sheet if no deploy is planned today.” When the live-body reread introduces a cancellation, the new baseline in `skills/2-daily/yesterday-today/SKILL.md:103-111` feeds that recomputation and the stale sheet is dropped.
- [Pass] F3. The base comparison produced one hunk, `@@ -67,5 +67,7 @@`, at `skills/2-daily/yesterday-today/SKILL.md:68-72`. Only the trigger and recompute wording changed. The deploy-doc link instruction kept its wording on a separate line. `wc -l skills/2-daily/yesterday-today/SKILL.md` exited 0 and printed `138` against the cap of 140 in `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:155`. The added paths in the compared trees are relay records. The only other modified path is the linked capture. The one-write limit and server-write prohibition at `skills/2-daily/yesterday-today/SKILL.md:18-23` and “The sheet is a plan, never an approval” at `skills/2-daily/yesterday-today/SKILL.md:93-94` retain their exact wording.
- [Pass] F4. Independent review of seeded HEAD `6ac7007997ae9a731a3abe74297a6ed2c6f91785` satisfies the final-head requirement at `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md:156`. I read `skills/2-daily/yesterday-today/SKILL.md:1-138` and found no pre-existing defect in the touched step 5a wording.

Basis: The read-only `python3 -` probe used libgit2 `git_revparse_single` for `e4b653130:skills/2-daily/yesterday-today/SKILL.md` and `HEAD:skills/2-daily/yesterday-today/SKILL.md`, compared the latter blob byte-for-byte with the seeded file, and ran `difflib.unified_diff` over the two blobs. It exited 0 with `worktree matches HEAD blob; 138 lines` and the single hunk cited above. The comparison and the walkthrough cover this prompt-only change. No runtime gate was used.


### Attestation · relay-drive — 2026-12-04T02:53:55Z
task: RELAY-gh1612-final-qa
reviewer: codex
status: Approved
reviewed-head: 6ac7007997ae9a731a3abe74297a6ed2c6f91785
added-range: 9939+2472
added-sha256: d99022be7c114266c71975fbdc58e6b30c27032fb2c5bb1941e56ad189309255
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
