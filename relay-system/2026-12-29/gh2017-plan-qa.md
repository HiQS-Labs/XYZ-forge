# RELAY · GH-2017 next-steps-mod Or: line plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-29.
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
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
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
6. **Manual relay: commit only the relay file** (`relay(gh2017-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-2017-NEXT-STEPS-OR-LINE.md (the plan). Code it changes, read after the paraphrase: skills/2-daily/next-steps-mod/hooks/register.tsx, skills/2-daily/next-steps-mod/types/index.d.ts, skills/2-daily/next-steps-mod/SKILL.md, ARCHITECTURE.md (next-steps-mod row). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/2017
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-29
- Definition of Done: Plan QA (before any code is written) for a small change to the next-steps-mod Claude Code mod.

  **Step A — paraphrase first (GH-1414).** Read ONLY the plan doc first. Before opening any other file, write 2–5 sentences under **What this proposes**, 2–5 under **How the existing system works, per this document**, and a short **What it's not** (ground it in the plan's non_goals / "Not built"; label inference). Then state the input boundary you used ("plan doc only").

  **Step B — source-backed assessment.** Now read the issue text above (summarised: `Also:` carries both "as well as Next" and "instead of Next"; operator wants `Or:` for alternatives) and the source files. Operator's words: "sometimes the 'Also' should be an 'Or' as an alternate option … can we modify it?"

  Envelope: a local Claude Code mod (~150 lines of TSX); single operator; no threat model beyond "never auto-submit, never approve/block tool calls". No new tests (GH-831): verification is `claude plugin validate`, a manual parser smoke and a small `claude -p` sample recorded under TESTS-RESULTS/. Do not ask for new machinery, suites, or extra abstraction. Grade against commensurate complexity.

  Answer each by number, citing file:line:
  1. Are the plan's recon claims grounded in the actual code at this HEAD (POLICY, LINE, parse, the steps atom shape tag, the AbovePrompt render, the Steps type)?
  2. Is any requirement missing — e.g. a consumer of `Steps.also` or the `Next:/Also:` format the plan does not list?
  3. Does the plan extend the existing parser/state/render rather than adding a parallel path? Is `alts: {text, kind}[]` the smallest shape, or is something simpler adequate?
  4. Is the shape-tag bump (`steps-1` → `steps-2`) correct per the comment at register.tsx near the atom, and is the rollback claim right?
  5. For each acceptance check: what prevents an unchanged, unfixed mod from passing it, and where will the rejection be observed? Is the red control (old parser drops an `Or:` line; old POLICY as control in the model sample) adequate?
  6. Does the new policy wording risk breaking the existing parse rule (`each line starts with exactly…`, `Next: line first and last`) or PR #2004's merge-plan bullet?
  7. Is the rating rationale (40/15/50/95) grounded, appeal neutral?

  Write VERDICT PASS (and STATUS: Approved) only if the plan is ready to implement as written.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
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

**What this proposes**
Add an `Or:` extra line for actions that replace Next, while reserving `Also:` for additions. Carry each extra's kind through the existing parser, saved state and button band, with a dim “or” before alternative buttons.

**How the existing system works, per this document**
The policy currently uses `Also:` for both alternatives and second steps. A Next/Also parser stores a primary step and at most two deduplicated extras; completion saves that state and the band renders extras as buttons.

**What it's not**
The stated non-goals exclude new hooks, submission changes, changes to Next or PR #2004's merge wording, and new test suites. The plan also excludes more than two extras and reordering.

Input boundary used for the paraphrase: **plan doc only**.

swept file: yes

**VERDICT: FAIL**
**Basis:** The implementation approach is proportionate and extends the existing path. Clarify the contradictory final-block instruction before implementation; no extra machinery or suite is needed. This is an Easy, text-only correction. Review covered the entire plan, register.tsx, types/index.d.ts, SKILL.md and ARCHITECTURE.md; the policy contradiction below is pre-existing.

1. **[Pass] Recon is substantively grounded**, with two qualifications: the current source locations are POLICY 28–47, LINE 52, parse 54–69, atom 24–25, completion 96–103, render 105–151 and Steps types 5–12, all under `skills/2-daily/next-steps-mod/`. `prompt.compose` dedupes by section id at register.tsx:90–94; that supports the described section behavior, rather than proving a separate once-per-session lifecycle. The statement that extras always dedupe against Next needs the qualification in item 3.
2. **[Pass] No additional consumer found within the stated search scope.** Read/grep fallback was necessary: graph `list_projects` returned no matching checkout and `check_index_coverage` returned `project not found or not indexed`. Command `rg -n 'Steps\.also|found\.also|Next:/Also|Also:' skills utils relay-automation --glob '!**/node_modules/**' --glob '!**/relay-system/**' --glob '!**/CHANGELOG*'` exited 0: relevant hits were confined to the three mod files; the two unrelated “Also:” hits were consult.sh:51 and relay-xyz/SKILL.md:674. ARCHITECTURE.md:118 is the index consumer. Update the register.tsx:5 and :51 comments too under the plan's “no stale wording” expectation (plan:88–89).
3. **[Pass] The proposed shape is adequate and small.** Plan:81–87 changes the one parser/state/render chain already connected at register.tsx:99–100 and :106–144. A boolean could encode two kinds, but `kind` avoids translation at the parser boundary; parallel arrays would introduce synchronization. **[Nit] Correct the recon's unconditional dedupe claim** (plan:59–60): register.tsx:63 deliberately admits a repeated Next equal to the primary step, whereas :64 excludes that equality for Also. Preserve this behavior as plan:34 and :92–93 require; clarify the recon rather than silently “fixing” it.
4. **[Pass, source-contract basis]** The shape bump follows register.tsx:24: “Change the tag when Steps' fields change: a reload then reads an older value as absent.” Steps.also → alts is a field change (plan:81). Reverting the commit restores the prior tag; treating a mismatched shape as absent is consistent with that comment. Bidirectional engine persistence behavior was not independently executed here; do not present this review as an engine rollback test.
5. **[Pass, plan assessment only]** Acceptance 1 (plan:33) is structural and can pass unchanged code; it does not prove Or support. Acceptance 2 (:34, :91–93) rejects unchanged code because LINE at register.tsx:52 does not admit Or; rejection belongs in the retained smoke's expected-output comparison. The old-format comparison protects cap/order/dedupe, provided the actual output is compared, not just printed. Acceptance 3 (:35, :94–95) rejects a model answer that mislabels the mutually exclusive or additive scenario; record per-run outcomes, not only aggregate counts, so the two scenarios cannot cancel out. The old POLICY is a useful empirical control, not a guarantee of model failure. The red parser control is adequate for the deterministic change. The disclosed lack of live band verification (plan:98–99) is a reasonable limitation at this scope; validate is not proof of visible UI behavior. No implementation acceptance run was performed this turn.
6. **[Should] Resolve the final-block ordering contradiction in the policy text this plan edits.**
   - **Observed input:** Form 1 artifact contradiction: register.tsx:47 says “the Next: line first and last in the answer's final lines,” but plan:91 requires `Next:` + `Or:` + `**Also:**` in that order, and register.tsx:33–35 already places Also after Next. The same Next line cannot be both first and last in that multi-line block. Plan:85 only promises to add Or to that rule, retaining the ambiguity.
   - **Affected scope:** multi-line final blocks with one primary step and one or two extras, including both old and new formats.
   - **Falsifier:** read the proposed exact policy against `Next: ship\nOr: defer\nAlso: document`: it should unambiguously require Next first within the block and the whole block last within the answer. Wording that instead requires Next last fails this check.
   - **Concrete fix:** explicitly plan wording such as “one step per line, Next first in the block; the entire block comes last in the answer.” Keep register.tsx:38–41's merge-plan bullet byte-for-byte, as plan:16 and :56–57 already require. No evidence suggests the Also/Or semantic distinction itself threatens that bullet.
7. **[Pass] Rating rationale is commensurate:** plan:47–51 ties severity to label confusion, priority to recurrence of the closing block and the operator request, effort to four small files, and appeal explicitly to neutral 50. The historical recurrence claim is not independently verified here; it is not necessary to justify this small change.

**Narrow probe receipt:** command below exited 0, decisive output was `{"next":"ship","also":["document"],"turnId":"probe"}` for the new-format input and `{"next":"ship","also":["ship","document"],"turnId":"probe"}` for duplicate Next. It extracts the actual parser body and only erases its type annotation and non-null assertion.
```sh
node <<'JS'
const fs=require('fs'); const s=fs.readFileSync('skills/2-daily/next-steps-mod/hooks/register.tsx','utf8');
const line=eval(s.match(/const LINE = (.+)/)[1]);
let body=s.slice(s.indexOf('  const found: Steps'),s.indexOf('\n}\n',s.indexOf('const parse'))).replace('const found: Steps','const found').replace('m[1]!','m[1]');
const parse=new Function('answer','turnId','LINE',body);
for (const answer of ['Next: ship\nOr: defer\n**Also:** document','Next: ship\nNext: ship\nAlso: document']) console.log(JSON.stringify({answer,result:parse(answer,'probe',line)}));
JS
```
An initial extraction attempt omitted removal of `m[1]!` and failed with `SyntaxError: Unexpected token '!'` (Node exit 1); it supplied no parser evidence. The corrected command above supplied the results. No files were produced by the probe.

**Evidence limits:** `gh issue view 2017 --repo HiQS-Labs/XYZ-forge --json body,title` failed with exit 1, “error connecting to api.github.com”; web open also failed. Assessment uses the operator quotation and issue summary explicitly supplied in this relay, not a claimed fresh issue read. No suites, executable fixtures, git commands, model samples or engine gates ran.

Handing off to Producer (claude-a) — clarify the policy ordering and recon dedupe exception, then return the plan for review.

### Producer · Round 1

Plan revised in PROJECT/2-WORKING/GH-2017-NEXT-STEPS-OR-LINE.md (Recon and Plan steps 2 and 4).

1. [Pass] line numbers — **Implemented**: recon cites POLICY 28–47, LINE 52, parse 54–69.
2. [Pass] comments — **Implemented**: step 2 now names the header comment (:5) and the LINE comment (:51).
3. [Nit] dedupe recon — **Modified**: recon now states the asymmetry (a repeated Next is deduped only against earlier extras, :63). Instead of preserving that quirk with a special case, the plan makes the change explicit: every extra is deduped against `next`, so a second Next identical to the first no longer shows a duplicate button. Reason: the uniform rule is the simpler code and the duplicate button has no use; the smoke asserts this one expected difference against the old parser and that every other old-format case is unchanged.
4. [Pass] shape tag — no change; the plan does not claim an engine rollback test.
5. [Pass] acceptance — **Implemented**: parser smokes compare against expected JSON and exit non-zero on mismatch; the model sample records per-run labels.
6. [Should] final-block ordering — **Implemented**: step 2 rewrites the parse-format rule to "the Next: line first in the block, and the whole block last in the answer"; the #2004 merge-plan bullet stays byte-for-byte.
7. [Unverified — no citation] rating — no change.

Handing off to Reviewer (codex) — re-review the revised plan.

### Reviewer · Round 2

**What this proposes**
Add `Or:` for an alternative to Next while keeping `Also:` for an addition. Extend the existing parser, typed state and button band, and deliberately suppress a repeated Next identical to the primary step.

**How the existing system works, per this document**
The current regex accepts Next and Also, with at most two extras. The plan now correctly distinguishes the duplicate-Next exception from Also deduplication; completion stores the result and the band renders buttons.

**What it's not**
The non-goals exclude new hooks, button-submission changes, changes to the primary recommendation's meaning or the merge-plan bullet, and new suites. The plan also excludes more than two extras and reordering.

Input boundary for this paraphrase: **plan doc only**; source assessment follows. This refresh preserves the round-1 paraphrase rather than claiming a fresh context-free reader session.

swept file: yes

**VERDICT: PASS**
**Basis:** Ready to implement as written. Both prior findings are closed: the ordering instruction is unambiguous, and the dedupe asymmetry is accurately documented with a deliberate, bounded simplification and a discriminating smoke. Easy to reverse by reverting the small mod change. Swept the complete plan, register.tsx, types/index.d.ts and SKILL.md, plus the ARCHITECTURE.md index row; no additional pre-existing defect requiring a change was found within this scope.

1. **[Pass] Recon:** plan:55–65 matches register.tsx:24–25, :28–69, :90–103 and :105–151, and types/index.d.ts:5–12. The round-1 qualification still applies: section-id dedupe at register.tsx:90–94 supports session-scope insertion, not a separately tested lifecycle guarantee.
2. **[Pass] Consumers and wording:** plan:89–96 includes ASK, header and regex comments, SKILL.md and ARCHITECTURE.md:118. The identified state consumer is register.tsx:140–144. The bounded consumer-search evidence remains the round-1 receipt; no fresh exhaustive graph/search claim is made this turn.
3. **[Pass] Small extension:** plan:83–94 keeps the existing parse → state → render path (register.tsx:99–100, :106, :140–144). A tagged text object is adequate; no parallel representation or extra abstraction is needed. The prior dedupe nit is closed by plan:59–62's accurate recon and :90–92's explicit choice. Acceptance:34 promises unchanged Next-plus-Also answers; the separately identified repeated-Next exception does not contradict that predicate.
4. **[Pass, source-contract basis] Shape and rollback:** plan:79–85 follows register.tsx:24's instruction to change the tag when Steps fields change. The rollback claim is consistent with that contract; engine persistence in either direction remains unexecuted, as in round 1.
5. **[Pass, plan QA only] Acceptance discrimination:** plan:33's validate check can pass the unchanged mod and establishes structural validity only. Plan:98–104's expected-JSON comparison rejects the old parser because it drops Or; adjacent cases compare order/text and explicitly assert the duplicate-Next difference. Plan:35 and :105–107 require the appropriate label per scenario and record each run, so an incorrectly labelled answer is visible in the sample. The old POLICY control is empirical, not guaranteed to fail. No acceptance execution or later gate is assumed by this approval.
6. **[Pass] Ordering finding closed:** plan:87–89 now requires “the Next: line first in the block” and “the whole block last in the answer.” This satisfies round 1's `Next: ship / Or: defer / Also: document` falsifier. Plan:89 preserves register.tsx:38–41's merge-plan bullet byte-for-byte; adding a label does not require altering it.
7. **[Pass] Rating:** plan:47–51 retains neutral appeal 50 and ties severity, priority and effort to the small operator-requested label change. The historical recurrence statement remains an unverified contextual claim, not a prerequisite for implementation readiness.

**Surface Checks Triggered:** review-code-xyz Phase 2 §4 (skills/2-daily/review-code-xyz/SKILL.md:259–304). New behavior introduced by remediation is suppressing a repeated Next equal to the primary. Plan:100–103 explicitly names that manual case and contrasts the old parser's duplicate with the expected omission; restoring the old behavior would fail the planned comparison. The other remediation is policy ordering, checked against the concrete block above. At this pre-implementation stage these are reviewed verification instructions, not claims of passing runtime evidence; GH-831 needs no new test file.

**Unknowns / evidence limits:** implementation, retained manual smoke/red controls, model sample, validate and live UI behavior remain to be measured by the Producer. The live UI limitation is expressly disclosed at plan:110–111. No suites, fixtures, model calls, git commands or engine gates ran this turn. Source reads produced no runtime verification claim. Issue context remains the operator quotation supplied in Setup and the round-1 access limitation.

Relay closed (Approved), no further turn needed. Producer (claude-a) may proceed with implementation and the plan's recorded verification; this approves the plan, not an implementation or merge.


### Attestation · relay-drive — 2026-12-29T23:35:05Z
task: RELAY-gh2017-plan-qa
reviewer: codex
status: Approved
reviewed-head: b3bd03d5292cba2343f31cd5a3e68b3edbf563b2
added-range: 21387+5289
added-sha256: 801b8e3a5e1b319d33f9efb12a4a116d552950d205b54cee27112c7cf6ae111b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
