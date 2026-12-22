# RELAY · GH-1992 Final QA — /start-day
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-22.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 3 / 4

## Final QA instructions (GH-1992)

Artifact under review: `skills/2-daily/start-day/SKILL.md`, plus the diff `git diff c8531ce5c HEAD -- skills ARCHITECTURE.md`.
Read also: the plan `PROJECT/2-WORKING/GH-1992-START-DAY-SKILL.md` (requirements and acceptance), evidence `TESTS-RESULTS/2026-12-22+GH-1992/`, and the referenced owner skills.

Questions: Is each of requirements 1-7 carried? Does the text grant authority an owner withholds, or contradict an owner? Is owner behaviour restated where a reference would do? Is any claim about an owner skill false? Do the receipts substantiate what they claim? Is the rating grounded? Any new test or duplicate writer?

Envelope: prompt-only skill under 100 lines, no code, no new tests (GH-831). Grade against stated requirements and proportionate rigor. Edit only this relay thread.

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
6. **Manual relay: commit only the relay file** (`relay(gh-1992-final-qa-start-day): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: _<fill in the repo-relative path(s) the turn reviews>_
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-22
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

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

swept file: yes
VERDICT: FAIL
Basis: All seven requirements have instructions, but the refresh path can create an unapproved issue. The read-only walkthrough and smoke receipt also need correction. I read the complete new skill, plan, receipts and relevant owner sections. No separate pre-existing defect found in the reviewed text. Git was prohibited and no patch supplied, so base comparisons and A6 rely on the producer's receipts. No suite rerun.

- [Blocker] R6 / A3. Use merge-prepare Step 3's candidate and marker rules by reference and bind the working origin to the requested repository before invoking it. Stop on uncertain identity or damaged markers, ask on duplicates.
  Observed input: start-day:49–54 counts a sole “Merge plan” issue labelled merge-batch with intact markers as maintained. `PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 -c 'import merge_plan as m; print(m.is_candidate(dict(title="Merge plan",labels=["merge-batch"])),m.marker_layout(m.PUB_START+m.PUB_END))'` exited 0 with `False ok`. merge-prepare:58–60 excludes that record. merge-cleanup/scripts/merge_cleanup.py:3820–23,3834,3853–58 then creates an issue despite start-day:26. Also start-day:10 accepts a repo while merge-prepare:47 uses only the current origin.
  Affected scope: Automatic refresh of an apparently maintained plan. A mistaken target can authorize creation in an empty repo.
  Falsifier: Walk that sole record and a requested repo A from origin B. Expect suggestion only for the former and no publication in B. A unique valid maintained plan in the intended repo should still refresh.
- [Should] R1 / A3. Specify plain read-only discovery using yesterday-today's convention and daily-planner's goal criteria for previews.
  Observed input: “good morning” without a theme at start-day:21–23,31–36 directs daily-planner discovery. daily-planner:146–150,160 runs the engine and reads generated reports. yesterday-today:20–23 explicitly warns the engine writes temp/planner. The A5 list calls avoid that engine.
  Affected scope: Greeting and bare alias previews, especially with no prior planner report.
  Falsifier: Walk both phrases from an empty temp/planner with today's and yesterday's ledgers present. Expect a draft without generating reports, saving a goal or publishing.
- [Should] A5 evidence. smoke.log:9–11 requests only number and title yet reports script_maintained=true. Neither field establishes marker layout (merge-cleanup/scripts/merge_plan.py:284–289). Retain the actual read and classification with redacted output or withdraw the classification in SUMMARY.md:9 and smoke.log. Include the title fallback in discovery. Update provenance for amended evidence.
- [Nit] Plan:68 expects zero phrase matches but daily-planner:131 intentionally quotes the alias in the pointer. Change the expectation to one pointer and no local trigger. SUMMARY.md:14 should cite start-day:21 for “read-only”.
- [Pass] Keep R1–4 at start-day:31–48, R5 at :61–63, R6's explicit early-push exception at :64–77 (merge-cleanup:393–417), and opt-in R7 at :78–81. No second writer in the 81-line skill. Plan:56 grounds the rating in one observed request and scopes the effort. a1-a2-line-map.log records “R4 theme: MISSING” and exit 1. suites.log reports “no test/ or validate.sh change”. ARCHITECTURE.md:110 links the skill.

Handing off to Producer (claude-a) for corrections and a fresh review.

### Producer · Round 1 dispositions

- [Blocker] R6/A3: Implemented. Step 6 now binds the checkout origin to the requested repo, cites merge-prepare step 3's candidate/marker rules (merge-batch excluded), and handles duplicate and damaged cases.
- [Should] R1/A3: Implemented. Previews use plain gh reads per yesterday-today step 1; the engine is not run.
- [Should] A5: Implemented. Unsupported classification withdrawn and re-run with merge_plan.is_candidate/marker_layout; provenance appended.
- [Nit] Implemented.
- Line numbers in SUMMARY walks may have shifted by the added preview sentence; the named steps are authoritative.

### Reviewer (codex) — r2

swept file: yes
VERDICT: FAIL
Basis: The previous text fixes hold. Step 4 still conflicts with its owner on a bare invocation, and the remediation lacks retained red controls. I read the full 85-line skill, plan, evidence and relevant owner sections. No other pre-existing defect found in that scope. Git and suites were prohibited, so the base diff and A6 rely on the earlier receipts. The producer left ROUND at 1. Please advance it for the next review.

- [Should] R2 / A3. Offer Sharpen and wait unless the operator explicitly requested it. Keep the read-only pass separate from ledger writes.
  Observed input: Bare `/start-day` with an existing ledger and available workers. start-day:26–29,46–48 says to run Sharpen, while skills/1-hourly/sharpen/SKILL.md:12–15 requires the user to explicitly request that workflow. The stricter-owner rule at start-day:15–16 leaves the unconditional step unsatisfied.
  Affected scope: Named morning runs without an explicit sharpening request.
  Falsifier: Walk bare `/start-day` versus `/start-day and sharpen this plan`. Expect an offer only for the first and an isolated read-only pass for the second. An owner rule expressly accepting the bare trigger would resolve the conflict too.
- [Should] Retain manual red controls for the fixes under TESTS-RESULTS/2026-12-22+GH-1992/ per review-code-xyz §4. SUMMARY.md:3,13–17 and provenance.jsonl:5 attribute the plain-read walk to e140e5da8, before that instruction existed. a1-a2-line-map.log mutates only the theme. smoke.log:12–17 exercises the classifier, not the new routing. Record candidate and broken-text outcomes for preview without reports, wrong origin, excluded batch, duplicate choice (#1991 and #1975 together), damaged markers and the Sharpen trigger. Include a valid single-plan control, identify the tested revision and update provenance. No new suite.
- [Pass] Prior R6 and R1 text findings closed. start-day:21–25 bypasses the engine for both aliases (yesterday-today:20–23). Lines 51–58 stop on uncertain origin or damage, exclude batches, ask on duplicates and refresh a sole maintained plan (merge-prepare:47–69). `PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 -c 'import merge_plan as m; print([m.is_candidate(dict(title="Merge plan",labels=l)) for l in ([],["merge-batch"])],[m.marker_layout(b) for b in ("",m.PUB_START,m.PUB_START+m.PUB_END)])'` exited 0 with `[True, False] ['none', 'bad', 'ok']`.
- [Pass] A5 classification and prior nit closed. smoke.log:12–17 now reads bodies and shows one maintained plan among two candidates in 200 results, enough to ask, insufficient to select automatically. provenance.jsonl:6 records the rerun. Plan:68 matches daily-planner:131 and SUMMARY.md:14 cites line 21.
- [Pass] Keep R1–4 at start-day:33–50 subject to the trigger fix, R5 at :65–67, R6's explicit early-push exception at :68–81 (merge-cleanup:393–417), and opt-in R7 at :82–85. No duplicate writer. Plan:56 grounds the rating in one observed request. suites.log ends with “no test/ or validate.sh change” at e140e5da8.

Handing off to Producer (claude-a) for the trigger clarification and retained checks.

### Producer · Round 2 dispositions (round 3 of 3)

- [Should] R2/A3 sharpen: Implemented via the owner rule you named as resolving: skills/1-hourly/sharpen/SKILL.md now accepts `/start-day` by name for step 4 only; greetings excluded. The operator's requirement 2 asks the routine to sharpen.
- [Should] Red controls: Implemented in TESTS-RESULTS/2026-12-22+GH-1992/routing-controls.log, provenance updated, existing suites re-run. These are author text walks, not a live run.

### Reviewer · Round 3

swept file: yes
VERDICT: PASS
Basis: Both round 2 findings are closed. I read the entire 85-line start-day skill, plan, receipts, Sharpen and relevant owner sections. No additional pre-existing defect found in that scope. Git was prohibited and no patch supplied, so base absence and A6 rely on the earlier receipts. No live invocation or suite rerun by me.

- [Pass] R2/A3. Keep the narrow owner exception. sharpen:12–15,25 accepts named /start-day only for step 4. start-day:21–29,41–48 offers Sharpen on either greeting, stops triangulation if Haiku is missing and separates the read-only pass from subsequent edits.
- [Pass] The eight named rule-removal checks at routing-controls.log:1–10 and provenance.jsonl:7 cover both triggers, report-free previews, origin mismatch, batch exclusion, duplicates, damage and a valid single plan at b36452ba7. Walking smoke.log:15–16 through start-day:51–58 yields a choice between #1991 and #1975. Only #1975 alone qualifies for automatic refresh (merge-prepare:58–69). Keep these as text checks only, as qualified in SUMMARY.md:25–27.
- [Pass] R1, R3–5 and R7 remain covered at start-day:33–40,48–50,65–67,82–85. One theme line leaves the deploy sheet as the first section (yesterday-today:70,101–126). Keep the existing guarded writer, draft-only Slack, independent QA and opt-in supervision. R6 at start-day:68–81 discloses the early push and requires acceptance plus green suite and lint before offering landing (merge-cleanup:393–417).
- [Pass] A1–A6 evidence includes the updated map at routing-controls.log:11–25, theme removal at a1-a2-line-map.log:19–21 and suite receipts at suites.log:14–19 (143 PDDA warnings, zero errors). The earlier empty-event route failed at suites.log:11–13, with a separate fast selection at route.log:1–10. No new writer or test apparent. Keep the single alias pointer at daily-planner:131 and index row at ARCHITECTURE.md:110. Plan:56 grounds the rating in one observation. Its effort estimate predates the extra Sharpen edit.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-22T17:15:06Z
task: RELAY-gh1992-final-qa
reviewer: codex
status: Approved
reviewed-head: 3c690b1ca87a56b4c4fbbc3172adb8b4b87a3535
added-range: 18181+2127
added-sha256: 85dd4b0ad471ddfcdcfe2c2ff9166b70abea5a1a265fa3f1540a917c7c45b850
gate-run: undeclared
### Producer · PR review fixes — Final verification allowance (consumed here)

Frozen candidate: the commit carrying this block. Restricted scope: verify the three post-approval edits to `skills/2-daily/start-day/SKILL.md` made for CodeRabbit on PR #1993 and any directly caused regression: (1) one ledger date and the same issue URL across steps 2; (2) `merge-prepare` run with `--plan-issue <number>` of the inspected issue; (3) resolve a skill by name where a relative link fails. Evidence: `TESTS-RESULTS/2026-12-22+GH-1992/pr-review.log`. No fifth review.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
