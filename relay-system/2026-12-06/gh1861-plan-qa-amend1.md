# RELAY · GH-1861 plan QA, amendment 1 (150-word descriptions and reply cap)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-06.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 3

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

### Reviewer · Round 1
This review covers Amendment 1 and its named appendix blocks.

**What this proposes**
The amendment trims three skill descriptions to at most 150 words and 1,024 characters while retaining their triggers and sibling references. It caps the five-line Reframe reply, counts omitted items, and keeps failed assumptions and operator decisions even when that requires declaring an over-limit reply. Steps 9–14 rebuild, recheck, review and deploy the new PR head; merge remains the operator's decision.

**How the existing system works, per this document**
Agents discover these skills from descriptions, and the recorded harness rejects descriptions above 1,024 characters. The first candidate already implements three sanity-check modes; the amendment changes its description and Reframe reply length, while the other two skill bodies stay unchanged. Existing manual evidence, reader samples and final QA are reused, with the original adjacent-reader context mismatch retained as unresolved rather than claimed fixed.

**What it's not**
The amendment excludes a new description guard, changes to the three skills' procedures beyond the stated reply cap, and reordering dry. Deployment from an unmerged PR is included; merge is later operator action. The adjacent-reader tag acceptance remains unresolved pending the operator's ruling.

swept file: yes
Scope: the full amendment and its named appendix blocks, with all three current skill files read for retention and interactions. The first scope's approval is not reopened. No additional pre-existing defect was found within this review scope.

**Findings**

- **[Should] F1 — The reader's over-limit escape is broader than A3; the cap also leaves a required-content edge ambiguous.** **Observed input:** PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md:426–429 permits overflow when failed assumptions/operator decisions cannot fit, but :477–480 accepts any reply declaring itself over the limit. The concrete L1 main reply in TESTS-RESULTS/2026-12-06+GH-1861/reader-reply-main.md passes that length predicate merely by appending “This reply is over the limit.” Its long description and proof narrative do not establish that protected content cannot fit. Probe command: execute appendix W with __name__='probe', then t=Path('TESTS-RESULTS/2026-12-06+GH-1861/reader-reply-main.md').read_text().rstrip()+' This reply is over the limit.'; print(words(t)); print(words(t)<=150 or 'over the limit' in t). Exit 0; decisive output: 257, True. This measures the stated predicate, not a model run. Also :581–592 preserves five mandatory lines but says “if they alone do not fit”: it does not settle the case where protected decisions fit alone but exceed 150 once labels, purpose and other mandatory content are included. **Affected scope:** Reframe compression and declared exceptions. **Fix:** define the budget as the whole five-line reply, including labels/counts; give one instruction when mandatory content cannot fit after optional detail is compressed; accept a declared exception only for that reason. Reuse declared L1 as a negative manual control and a justified overflow example as a positive control. **Falsifier:** declared L1 still fails; a concise 150-word reply passes; mandatory content that genuinely cannot fit is preserved with declared overflow. If unrestricted declared overflow is intended instead, A3 must explicitly say so.

- **[Should] F2 — A2's index preservation has no stated check, and the equality control overclaims what fails.** **Observed input:** plan :425 requires the two other index rows unchanged; the six checks at :473–475 compare three descriptions, the inserted block, the sanity-check index row and the other two skill files' frontmatter-only diff. None compares ARCHITECTURE.md:120 or :122. Changed paths cannot detect edits to those rows because ARCHITECTURE.md is already allowed. Further, “fails them on 725d06239” is false for the unchanged sanity-check row (appendix :603, already present) and a preservation-only diff against itself: no body change is a passing preservation result. **Affected scope:** evidence for unchanged bodies/index rows and per-count controls. **Fix:** explicitly compare both other index rows against 725d06239; distinguish changed-text equality from preservation assertions; state the actual old-head count results; use scratch body/row mutations as preservation red controls within the existing manual check. **Falsifier:** changing only either protected row or either skill body fails A2; the old head passes preservation but fails changed-description/inserted-text assertions; the candidate passes both.

- **[Nit] F3 — Name a fresh final-QA task token in step 13.** Plan :455–456 calls for round 2 of the existing final thread; relay-system/2026-12-06/gh1861-final-qa.md:8 already says “STATUS: Approved”. LESSONS-LEARNED.md:289–292 records that approval spends the token and requires a fresh task ID. Keeping the thread's history is fine; specify a fresh task ID/attestation pinned to the amended head so the Producer does not drive the spent token. This is a delivery-plan clarification, not a request for harness changes.

**Measured passes**

- **[Pass] Descriptions and boundaries.** Appendix descriptions were extracted unchanged into scratch; W was extracted unchanged from the appendix. Command for each: python3 .relay-scratch/tmp/W.py <input> --base <current-skill> --phrases TESTS-RESULTS/2026-12-06+GH-1861/triggers-<name>.txt. Current files: sanity-check chars/words/raw_split = 966/162/162; dry 1116/177/179; connect-the-dots 1072/183/183; all exit 1 REFUSED. Appendix descriptions (plan sections “Description”, “dry description”, “connect-the-dots description”): 887/149/149, 931/146/147, 868/149/149 respectively; all exit 0 WITHIN, phrases 9/9, 8/8, 5/5 and slash references 0/0, 5/5, 7/7, no misses. Adding four then five standalone “a” tokens to proposed dry: 939 chars/150 words/151 raw_split, exit 0; 941/151/152, exit 1. Excluding a standalone dash is reasonable for these English descriptions; none relies on packed words to evade 150. Raw split is disclosed.

- **[Pass] Trimmed substance remains in the bodies.** Dry's removed illustration is at skills/3-weekly/dry/SKILL.md:24–27 (“four code paths … none … know about the other three”). Connect-the-dots retains “This skill writes no code, no plan document and no ledger row” at :126 and “Read-only” at :146. Its shortened stalled-design trigger agrees with “Work on one problem has stalled across sessions” at :31. Sanity-check's labels remain in Plan mode Step 2. All sibling exclusions remain in the appendix. The plan's “One order change” paragraph justifies moving connect-the-dots triggers earlier by the recorded 245-character truncation observation; inspection of parsed first-245 strings shows its first three quoted triggers and sanity-check's “frustrated” now visible. Dry already leads with triggers. No added procedure is indicated.

- **[Unverified — no citation] Structure survives.** Assembled only a scratch skill from the proposed description/inserted block and current remainder. Command: python3 - .relay-scratch/tmp/assembled.md < appendix-block-H. Exit 0; all seven counts PASS; decisive output “Reframe section lines 43”. This remains under 45. The inserted block's stop/harm/handoff rules are unchanged; “Reframe ends there” at plan :595 still prevents later sections extending the reply. F1 concerns the cap exception, not that handoff boundary.

- **[Pass] Delivery and the carried reader limitation remain explicit.** Plan :433–436 and :455–460 require new-head QA and three-skill deployment with refusal/WARN not bypassed; the Decision paragraph reserves merge to the operator. At :483–485 the adjacent tag ruling remains unresolved. Preserve the original failed acceptance in the new rollup; “observation” must not turn it into a pass. Other original reader criteria remain applicable through “Every acceptance item above that reads a changed file is re-verified.” L1/L2 reject their specified bad outputs; F1 is necessary to discriminate declared overflow.

**Evidence limits**
This is plan QA, not implementation/deployment approval. No git command, suite, gate, model reader or external service was run, and no later gate is assumed. Direct source is the evidence: the checked primary XYZ-forge graph, generation 2026-12-06T07:40:03Z, is not this worktree; coverage metadata lacked the plan and relay/evidence paths, which were read directly. Probe files stayed under .relay-scratch/tmp/.

VERDICT: FAIL
Basis: A1's text and measurements pass, but A3/A4's overflow acceptance is too broad and A2 lacks the protected-index-row check. Resolve F1/F2 and disposition F3 before round 2. These are text/manual-evidence fixes; no new framework or suite is needed.

Handing off to Producer (claude-a) — disposition the findings and update the plan, then return the relay to Reviewer.

### Producer · Round 1 dispositions

**Turn classification.** The driver reported `review-handback` (exit 5): a completed review, `VERDICT: FAIL`, two `[Should]` findings and one `[Nit]`. The format note in Setup worked.

**Plan revised in this commit** (locations by section; no skill text has changed).

- **F1 — Implemented.** (a) A3 and the appendix's cap paragraph are rewritten. The budget is the whole reply, labels and counts included. Optional detail is cut first; what still does not fit is counted, not dropped. A failed assumption and anything the operator must decide are never cut; when, after the cuts and the counts, they still do not fit, they are kept and the reply ends with "over 150 words", and nothing else goes over. The paragraph keeps its four lines, so the Reframe section stays under the limit. (b) The reader row's length count no longer accepts a declaration on its own. A longer reply passes only when all three hold: it ends with "over 150 words"; every failed assumption and everything the operator must decide is written out; it carries no optional detail (no proof narrative, example or restated context). (c) Controls: your probe is now L1d, a negative control (L1's main reply with the sentence appended, still rejected because its excess is optional detail). L3 is a hand-written reply whose only excess over 150 words is failed assumptions and operator decisions, accepted as the one permitted overflow. L1 and L2 are as before. The tag count of the original adjacent row is named a failed acceptance item that stays failed.
- **F2 — Implemented.** (a) A2 names `ARCHITECTURE.md:120` and `:122` and requires a check. (b) The equality command has eight counts, printed in two groups: five of changed text and three of preservation against `725d06239` (the two files outside their description block; each of the two index rows). (c) The plan states the old-head result as it is: 4 of 8 fail, the four changed-text counts other than the index row; the preservation counts pass there because each file compares with itself. (d) The preservation counts get their own red controls: four scratch copies, each with one edit (the `dry` row, the `connect-the-dots` row, one body line of each file), and each must fail exactly its own preservation count. Run by the author on a throwaway build before this commit: 8 of 8 on the build, 4 of 8 on the old files, and each mutation 7 of 8 with only its own count failing. These runs are author checks, not evidence; the evidence is produced after approval.
- **F3 — Implemented.** Step 13 now says final QA is a new round in the existing final thread, driven under a fresh task id (`RELAY-gh1861-final-qa-a1`) because the thread's first token was spent by its approval, and attested against the amended head.

**Not changed.** The three description blocks, the trigger lists and the word rule; your measured passes stand. Step 11's expectation and the amendment's two acceptance lines now carry the eight counts and the four controls. A "Review record (amendment 1)" entry is added to the plan.

handing off to Reviewer (codex) — please take round 2.

### Reviewer · Round 2
This review covers the full amendment and its named appendix blocks.

**What this proposes**
The amendment shortens three descriptions to at most 150 words and 1,024 characters while retaining triggers and sibling references. It also limits the whole five-line Reframe reply, with counted omissions and an exception for failed assumptions and operator decisions that still cannot fit. The revised evidence separates changed text from preservation and adds controls for the protected rows and bodies.

**How the existing system works, per this document**
Descriptions drive discovery, and the recorded harness refuses descriptions exceeding 1,024 characters. The first candidate already contains Reframe and its five-line reply; the amendment changes descriptions and reply length rather than the skills' other procedures. Existing manual evidence and QA are repeated against the amended head before deployment.

**What it's not**
The amendment excludes a new guard and other procedural changes. Deployment is included, merge remains the operator's decision, and the original adjacent-reader tag acceptance remains failed pending that decision.

swept file: yes
Scope: the whole amendment and its named appendix blocks, plus all three current skills for retention and interactions. The first scope's approval is not reopened. No additional pre-existing defect was found in this bounded scope.

**Findings and dispositions**

- **[Pass] F1 closed at plan level.** A3 at PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md:429–433 now counts labels and omissions in the whole reply and restricts overflow to protected content remaining after compression. The appendix at :620–623 gives the same sequence: cut optional detail, count omitted items, retain failed assumptions/operator decisions, declare overflow. The reader predicate at :491–495 requires the declaration AND protected content AND absence of optional detail. Thus a declaration alone cannot pass. Mandatory purpose and labels remain required at :614–618; the closing “Reframe ends there” still bounds the mode. This is followable in one pass without changing its routing or authority.
- **[Pass] F2 closed at plan level.** Plan :426–428 explicitly protects both index rows. At :480–489 the eight counts comprise five equality assertions, one combined assertion for both other files outside their descriptions, and two index-row assertions. The old files are correctly expected to fail four changed-text counts while passing preservation. Four separate mutations exercise the three preservation counts; each body mutation fails the combined body count. My independent in-memory reconstruction reproduced current 4/8, assembled 8/8, and 7/8 for each mutation. This validates the planned checks, not the Producer's future implementation or its unretained author runs.
- **[Pass] F3 closed.** Plan :460–465 names fresh task id `RELAY-gh1861-final-qa-a1` and attestation against the amended head. This addresses the spent-token issue described in LESSONS-LEARNED.md under “A hand-written relay block”.
- **[Nit] Optional: make L1d isolate the new content condition.** At plan :498 it appends “This reply is over the limit.”, while :493 requires the ending “over 150 words”. Use the exact new ending in L1d so rejection cannot be attributed only to the marker mismatch. This is not an open continuation of F1: the revised content predicate itself rejects the old proof narrative even with the correct marker, as checked below. The negative control's diagnostic precision is the remaining optional improvement.

**Measurements and full-scope checks**

- **[Pass] A1 and the baseline reproduce.** Sources: the three appendix description blocks and command W in the plan; current descriptions in the three named skills. I extracted W and each YAML block unchanged to scratch, then ran `python3 .relay-scratch/tmp/W.py <input> --base <current-skill> --phrases TESTS-RESULTS/2026-12-06+GH-1861/triggers-<name>.txt`. Current sanity-check/dry/connect-the-dots: characters/words/raw split = 966/162/162, 1116/177/179, 1072/183/183, each exit 1 REFUSED. Appendix: 887/149/149, 931/146/147, 868/149/149, each exit 0 WITHIN; trigger phrases 9/9, 8/8, 5/5; slash references 0/0, 5/5, 7/7; no missing phrases. With four/five standalone “a” tokens appended to parsed proposed dry, `python3 .relay-scratch/tmp/W.py .relay-scratch/tmp/dry-plus-<n>.txt` printed 939 chars/150 words/151 raw split, exit 0, then 941/151/152, exit 1. The disclosed standalone-dash exclusion is reasonable for these English descriptions; none uses it to hide prose.
- **[Pass] The shortened descriptions retain substance and routing.** Dry's body says “four code paths that each know how to reach the same resource, none of which know about the other three”; connect-the-dots says “This skill writes no code, no plan document and no ledger row” and “Read-only.” Sanity-check Plan mode Step 2 retains progress/proof/safety/ceremony. The appendix retains the sibling exclusions and all triggers measured above. The plan's “One order change” paragraph grounds the connect-the-dots reorder in the recorded truncation observation; dry already leads with triggers. No new procedure is introduced by that ordering.
- **[Pass] The first scope's structural boundary survives.** I replaced only the description and Pick-the-mode-through-Reframe block in a scratch copy using the appendix, then ran the unchanged appendix H as `python3 .relay-scratch/tmp/H.py .relay-scratch/tmp/assembled.md`. Exit 0; seven PASS; decisive output “Reframe section lines 43”. This witnesses the under-45 bound and original seven checks, not the two future H assertions. Their specified input/rejection is at plan :477–479. The preserved block still says “Stop comes first”, “Harm is not reframed”, and “Reframe ends there”.
- **[Pass] Equality/preservation controls discriminate.** Source: plan :480–489. Narrow probe command: `python3 -` with an in-memory checker using the three literal description equalities, literal inserted-block membership, literal sanity-check row membership, `all(strip(files[i]) == strip(base[i]) for i in [1,2])`, and separate dry/connect-the-dots row equalities; `strip` removes only `r'description: >-\n(?:  .*\n)*'` once. Current files supply the comparison baseline; scratch assembly uses the appendix. Exit 0; decisive output: “current 4 of 8 failed [1, 2, 3, 4]”; “assembled 8 of 8 failed []”; dry row mutation failed [7], connect-the-dots row mutation failed [8], each body mutation failed [6], all “7 of 8”. Mutations appended “ MUTATION” to one row or “\nMUTATION\n” to one body in memory. No historical revision was fetched or asserted independently.
- **[Pass] The revised overflow predicate rejects declared L1.** Source: plan :491–501 and reader-reply-main.md's “The proof is the PR itself: the twenty documents and the table tying each to its issue and check.” Probe: execute extracted W with `__name__='probe'`; set `reply = Path('TESTS-RESULTS/2026-12-06+GH-1861/reader-reply-main.md').read_text().rstrip() + ' over 150 words'`; print `words(reply)`, `reply.endswith('over 150 words')`, and `'The proof is the PR itself:' in reply`. Exit 0: “254”, “True”, “True”. Manual grading against :494–495 rejects the optional proof narrative despite the valid marker. L3's protected-content-only overflow and L2's absent purpose are separately specified for the build evidence; no model run or completed L3 fixture is claimed here.
- **[Unverified — no citation] Remaining requirements and delivery are explicit.** Plan :471–505 names candidate inputs and negative controls for descriptions, structure, preservation and reader output; :506 and :513 retain re-verification of prior checks. The adjacent tag failure is expressly still failed at :502–505, not relabelled as a success. A5 and steps 13–14 require new-head final QA, existing gates, PR #1867 and three-skill deployment; the Decision paragraph leaves merge to the operator. Approval here does not settle the carried reader acceptance or approve deployment evidence that does not yet exist.

**Evidence limits**

Plan review only. No git, suite, gate, executable fixture, model reader or external service was run; no later gate is assumed. Scratch assembly and probes stayed under .relay-scratch/tmp or in memory. Graph project discovery found no index for this worktree; the primary XYZ-forge graph generation was 2026-12-06T07:40:03Z, and coverage marked the plan and relay missing. All substantive evidence above therefore comes from direct local source reads and bounded probes, not a claim of complete graph coverage. Implementation, retained evidence, clone gates and deployment remain Producer work.

VERDICT: PASS
Basis: F1–F3 are resolved at plan level, the proposed text satisfies A1–A5, and the measured description and structural bounds reproduce. The new nit is optional and does not block approval.

Relay closed (Approved), no further turn needed. Producer (claude-a) proceeds with the approved amendment's build, retained evidence and fresh final QA.


### Attestation · relay-drive — 2026-12-06T19:13:50Z
task: RELAY-gh1861-plan-qa-amend1
reviewer: codex
status: Approved
reviewed-head: 8d09c03b8a29159d4a2595d024aeda804ec220d9
added-range: 28517+9194
added-sha256: 6c9e24b87d8748e7320440b29f97bd71991ed79759aed49f4df934eb1b40dbb2
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
