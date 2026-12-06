# RELAY · GH-1861 plan QA, amendment 1 (150-word descriptions and reply cap)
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
6. **Manual relay: commit only the relay file** (`relay(gh1861-plan-qa-amend1): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md` (the plan). This round reviews its section "Amendment 1 (2026-12-06)" and the appendix blocks that section names; the first scope is not re-reviewed (see "Why a new thread"). No skill text has been changed on this branch for the amendment yet: this is the plan review, before implementation.
- Reviewer: codex (operator-requested `gpt-6-astra`; runtime model identity is attested from the Codex session log where available)   ·   Producer: claude-a (the start-task orchestrating session; its model is not Codex)
- Started: 2026-12-06
- Review budget: three full reviews, plus at most the Final verification allowance described under Ground rules.
- Why a new thread: the first scope's thread closed Approved in its round 3 and is not reopened. Amendment 1 is new scope the operator directed after that approval (start-task Step 7: revisit plan QA when scope materially changes), and the operator chose the same process for it. The operator's words and choices are quoted in the plan's "Decision" paragraph. If you find that the amendment changes something the first scope's approval rests on, that is a finding.
- Tracking issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1861 (the first scope's operator decisions are in its section 1; the amendment's are in the plan). The pull request is #1867, head `725d06239` before this amendment.
- Format note for the Reviewer (workaround for #1865): open your block with a plain-text sentence directly under the `### Reviewer · Round N` heading, and write section labels in bold rather than as `####` headings. The driver's block counter treats a block that opens with a sub-heading as empty and reports the turn as a stall.
- Definition of Done: the amendment is Approved when (a) requirements A1–A5 are met by the plan's appendix text and steps; (b) each of the three descriptions in the appendix is within 150 words and 1,024 characters under the plan's stated rules and keeps every phrase and reference the plan says it keeps; (c) each planned evidence check names its input, its expected output, the output it must reject and its control, so an unchanged or wrongly built file fails; (d) the reply-cap text can be followed in one pass and says what to do when a required item does not fit; (e) nothing in the amendment changes what the three skills do, beyond their descriptions and the length of the Reframe reply; (f) delivery is stated: folded into PR #1867, final QA on the new head, deployed from the new head, merge left to the operator.

### Paraphrase first (GH-1414), before reading anything else
Your first act, before opening any other file: read only the plan document named above, its amendment section and the appendix blocks it names, and write, in your review block, 2–5 sentences under each of **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** where a consequential expectation could be mistaken. Ground exclusions in the plan's sections; distinguish excluded work, deferred work, unresolved choices and later authorization. Label inference and missing boundaries instead of inventing non-goals or narrowing acceptance criteria.

### Requirements and sources (read after the paraphrase)
- Operator decision, 2026-12-06, working session (quoted in the plan's "Decision" paragraph): "Yes, fix descriptions for all 3 to be 150 words"; then, asked how: the five Reframe lines are capped too; the change is folded into PR #1867; the three skills are deployed through Skills Army HQ when the PR is ready; the process is the same.
- The three files the amendment changes, as they stand on this branch: `skills/1-hourly/sanity-check/SKILL.md` (the first candidate; its description is lines 3–17), `skills/3-weekly/dry/SKILL.md` and `skills/3-weekly/connect-the-dots/SKILL.md` (unchanged from `development`). Only their frontmatter descriptions change; for `sanity-check` also the Reframe lead-in and one new paragraph.
- Trigger phrase lists: `TESTS-RESULTS/2026-12-06+GH-1861/triggers-current.txt`, `TESTS-RESULTS/2026-12-06+GH-1861/triggers-dry.txt`, `TESTS-RESULTS/2026-12-06+GH-1861/triggers-connect-the-dots.txt`.
- The measuring command is block W at the end of the plan's appendix (run as `python3 - <file> [--base <file>] [--phrases <file>]` with the block on standard input). The Producer's runs are in the plan's baseline table; re-run them.
- Precedent: issue #942 and PR #1102 (the October fold of thirteen descriptions; the plan quotes its method), and commit `bd4524c2b` (GH-1484), which the plan names as the regression.
- For context only: the first scope's thread `relay-system/2026-12-06/gh1861-plan-qa.md`, and the first candidate's evidence in `TESTS-RESULTS/2026-12-06+GH-1861/` (`SUMMARY.md` first).
- Skills Index rows for the two other skills: `ARCHITECTURE.md:120` and `ARCHITECTURE.md:122`. They do not quote the descriptions.
- External facts, not in this repo, both recorded in the plan as observations: the harness refuses a skill whose description exceeds 1,024 characters; its skill list shows about the first 245 characters of a description.

### Operational envelope
Markdown skills read by coding agents on a developer machine; one repository; a documentation-only change to the frontmatter of three skill files and to one paragraph of one of them. No runtime, no scripts in the repository, and no new suite (GH-831). Machinery, defensive handling and verification must be commensurate with that. Grade against the amendment's stated requirements and the repository's own stated threat model; speculative layers of complexity are out of scope.

### Questions
1. Run block W on the three files as they stand and on the three appendix blocks. Do the baseline table's figures reproduce? Is each appendix description within both limits with every listed phrase and slash reference found?
2. Read each trim against its file. Is any trigger, condition or sibling routing lost or weakened? Is the plan right that everything cut is wording, or a picture the body already holds? Quote the body line you rely on.
3. The word rule counts a token as a word when it holds a letter or digit. Does that rule, or the 150 limit, admit a description the operator would call longer than 150 words, or refuse one they would call shorter?
4. `connect-the-dots` moves its `Trigger on` sentence forward. Is that justified by what the plan records, and does the move lose anything? `dry` is not reordered: is that consistent?
5. The reply cap. Can the Reframe text be followed in one pass? Is "150 words in all" clear about what is counted? When a failed assumption or a decision the operator must make does not fit, does the text give one unambiguous instruction, and does it collide with "Reframe ends there" or with any later section?
6. For each planned evidence check in the amendment: what prevents an unchanged, unbuilt or over-limit candidate from being reported as delivered, and where is the intended rejection? Name any check whose control cannot fail.
7. The reader rows: are the pass and reject conditions gradeable from a verbatim reply? Is deferring the original adjacent tag count to "an observation" honest, or does it hide a failing acceptance item?
8. Requirement coverage: is any of A1–A5 unmet by the appendix text or the steps? Is any part of the operator's decision missing from the plan?
9. Does the amendment stay inside what the operator asked, or does it add anything (a reorder, a new rule, a new file) that should be put to them?
10. Commensurate complexity and the first scope: does the amendment break anything the first scope's approval rests on (the equality check, the structure check, the "under 45 lines" limit, the description acceptance figures)?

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
