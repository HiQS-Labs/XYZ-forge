# RELAY · GH-1856 plan QA (Codex)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Producer
STATUS: Approved
ROUND: 4 / 3 (final verification allowance)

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
6. **Manual relay: commit only the relay file** (`relay(gh1856-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **gh1856-planqa-artifact.md** (embedded below — read it here).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05

### Artifact — gh1856-planqa-artifact.md
```
# Plan QA: GH-1856, start-task Step 4 runs the triangulate order by default

Operational envelope: one paragraph of skill wording in `skills/1-hourly/start-task/SKILL.md` Step 4. Commensurate scope; no new skill, suite, registry entry or gate (XYZ-forge AGENTS.md, GH-831). Report-only.

**First, paraphrase-first (GH-1414):** read ONLY the plan below and write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus **What it's not**. Then read the sources: `skills/1-hourly/start-task/SKILL.md` (Step 4 at about lines 171-191, Step 5's Preflight Bet Check, Step 6's ponytail adjudication at about 262-268), `skills/1-hourly/triangulate/SKILL.md`, `test/gh615-start-task-reinforce.sh`, `test/gh609-sdlc-agent-gaps.sh`, `test/gh616-start-task-commensurate-envelope.sh`.

Questions (answer briefly, cite file:line):
1. Is the problem real as stated: outside explicit tags, does Step 4 lack any default step that falsifies the plan's core assumption or prefers an existing/native mechanism before Step 5? Cite the lines.
2. Does the proposed wording conflict with triangulate's own stop rule ("do not fire when only one lens applies"), with the Preflight Bet Check in Step 5, or with Step 6? Would it duplicate the Preflight Bet Check's "alternatives rejected"? If so, propose the smallest non-duplicating wording.
3. Could the change break a pinned phrase in the three named tests? Name the exact strings at risk, if any.
4. For an unchanged, unfixed candidate, what rejects it: are the acceptance checks (citation present, tag and skip clauses present, existing suites green, the two-read smoke) enough to show the change landed, or is anything missing?
5. Is anything over-built for a wording change? Grade findings [Blocker]/[Should]/[Nit]; a Blocker or Should asking for a behaviour change needs `Observed input:`, `Affected scope:`, `Falsifier:`.

Write your verdict below and set STATUS to Approved if the plan can proceed.
---
gh_issue: 1856
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1856
title: "start-task: Step 4 runs the triangulate order (recon, falsify, shrink) by default"
status: Proposed (1-INBOX — not yet active)
created: 2026-12-05
doc_type: feedback
effort: 1
complexity: 1
risk: 1
phases: 1
---

## Problem

`/start-task` Step 4 (`skills/1-hourly/start-task/SKILL.md:171-191`) always runs recon, but loads `/debug-mantra` and `/ponytail` only on an explicit tag (`:186-188`). Without a tag nothing makes the plan falsify its core assumption, or ask whether an existing platform feature already does the job, before Step 5 fixes the mechanism. `/ponytail` returns only in Step 6 (`:264-266`) to adjudicate review findings, after the mechanism is chosen.

Evidence: #1809 (#1785) spent five review rounds on a hand-rolled Markdown parser that GitHub's `closingIssuesReferences` made unnecessary, and its one genuinely new defect (a group path that only printed its check) surfaced only when a reviewer read the code. #1825 failed three rounds on a diff-text squash rule until the comparison was deleted. `/triangulate` (`skills/1-hourly/triangulate/SKILL.md`) already defines the order: recon, then debug-mantra, then ponytail.

## Plan (wording only, one file)

1. In Step 4, replace the tag-only sentence (`:186-191`) with a short default: after the recon above, apply the remaining triangulate lenses before Step 5. Falsify the plan's core assumption with debug-mantra, including "does the platform, a dependency or an existing subsystem already provide this?". Then shrink the mechanism with ponytail (native or existing first, shortest working change). Cite `skills/1-hourly/triangulate/SKILL.md` for the order and its evidence rule. Record the result in the plan.
2. Keep explicit `/debug-mantra` and `/ponytail` tags working (they still load the skills), keep debug-mantra's plan pivot for acceptance criteria, keep the missing-skill report and the `workhorse` sentence.
3. Allow a one-line recorded skip for documentation-only or simple changes, where only one lens applies (triangulate's own "do not fire when only one lens applies").

Non-goals: no change to Steps 5 to 9, to Step 6's ponytail adjudication sentence (pinned by `test/gh615-start-task-reinforce.sh:26-27`), to the triangulate skill itself, or to Kickstart/Jog/Marathon planning. No new skill, suite, registry entry or gate (GH-831).

## Acceptance and verification

- Step 4 names the triangulate order as the default and cites the triangulate skill; tags still load the skills; the docs-only/simple skip exists and must be recorded.
- Red control: the current text (`origin/development`) has no default falsify or shrink step outside tags (read the diff; a grep for `triangulate` in Step 4 finds nothing on the base and one citation after).
- Existing suites green: `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh`, `test/gh616-start-task-commensurate-envelope.sh`, `test/gh620-skills-army-mini-sync.sh`, `test/gh589-xyz-mini-sync.sh`; docs gate on push.
- Smoke (docs-only): read the changed Step 4 once from start-task's entry point as a new task would, and once as a documentation-only task that takes the skip; record both under `TESTS-RESULTS/2026-12-05+GH-1856/`.

Rollback: revert the one-paragraph edit.

## Rating

`rated 45/35/50/85` (pri/sev/appeal/effort). Severity 35: no data loss; the cost is wasted review rounds and gate runs (#1809 used six review rounds and two extra gate rounds; #1825 three). Priority 45: recurred twice in the last week. Appeal 50 (neutral, no user score). Effort 85: one paragraph of wording.
```
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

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
VERDICT: FAIL
Basis: The one-paragraph approach fits the task. The plan needs an explicit applicability rule, an outcome when disproof succeeds, and an acceptance check that rejects the old behavior even with the new citation.

**What this proposes**

Use the recon already done in Step 4, then try to disprove the plan's central assumption and use ponytail to choose the smallest mechanism before Step 5. Preserve explicit tag handling and record the result or a brief skip.

**How the existing system works, per this document**

Step 4 starts with recon and loads debug-mantra or ponytail when explicitly tagged. Step 5 formalizes the plan and Step 6 uses ponytail when adjudicating review findings.

**What it's not**

The change is scoped to instruction wording in Step 4. Steps 5–9 and adjacent workflows are outside its scope.

- [Pass] The source supports the narrower problem statement. Step 4 already searches existing utilities and says “Import existing helpers rather than reinventing them” (`skills/1-hourly/start-task/SKILL.md:175-178`). Its explicit tag and acceptance-pivot instructions are at :186-189. The missing default is a deliberate disproof of the load-bearing belief and a broader native/platform/dependency check before mechanism selection. Step 5 already requires extending a canonical writer and giving a reason an existing or simpler alternative was insufficient (:205-220). Step 6 applies ponytail to incoming review findings (:264-267).
- [Blocker] Define when the default lenses apply and what happens when disproof succeeds. Keep the Step 4 recon anchor and explicit tag/pivot, missing-skill and workhorse clauses. Suggested insertion: “After recon, use triangulate's order and evidence floor where the lenses apply. Use debug-mantra to try the quickest grounded disproof of the load-bearing belief. If the belief is disproved, revise the plan or stop before Step 5. Then use ponytail to check for a native or existing mechanism and choose the smallest one that meets the requirement. Record the outcome or a one-line reason for skipping, and carry any rejected alternative into Step 5's Bet Check.” This gives Step 5 one place to document alternatives and leaves Step 6's review adjudication independent.
  - Observed input: The plan at `relay-system/2026-12-05/gh1856-plan-qa.md:116-118` sends untagged tasks through both remaining lenses and supplies a skip only for documentation-only or simple changes. Greenfield work with nothing to trace can be non-simple, yet `skills/1-hourly/triangulate/SKILL.md:30-46` routes it to ponytail and also routes known-system changes without an overbuild concern away. The plan's “Then shrink” has no branch for a disproved belief, while triangulate :125-135 requires reclassification or stopping. The evidence floor is at :92-112 and the native/existing mechanism check at :137-149.
  - Affected scope: Untagged Step 4 work where only one lens applies or the lenses do not pull in opposite directions, and any default-path task whose central belief is disproved. Documentation-only can still change a shared instruction contract, so file type alone is an insufficient skip condition. Explicit tags continue to load their requested skills even when the default sequence is skipped.
  - Falsifier: Walk an untagged non-simple greenfield task with no implementation to trace, a docs typo with an explicit lens tag, and a task whose proposed parser is made redundant by a verified native field. Expect ponytail-only routing for greenfield, the explicit skill load plus a recorded default skip for the typo, and a revised mechanism or stop before Step 5 for the parser case.
- [Blocker] Make the existing two-read smoke the semantic acceptance check. Apply the same written expectations to the base and candidate. For a real untagged non-simple change, require a recorded disproof attempt with its result and an existing/native mechanism decision before Step 5. For a simple change, require the reason for skipping and confirm that explicit tags still load when requested. Record the observed base rejection and candidate outcomes in the planned evidence receipt. A citation can be checked as a separate documentation criterion.
  - Observed input: The grep proposed at `relay-system/2026-12-05/gh1856-plan-qa.md:124-127` rejects unchanged text but accepts a citation-only mutation. Read-only probe on the seeded worktree: `sed -n '171,191p' skills/1-hourly/start-task/SKILL.md | grep -F triangulate` exited 1 with no match. `{ sed -n '171,191p' skills/1-hourly/start-task/SKILL.md; printf '%s\n' '   See triangulate.'; } | grep -F triangulate` exited 0 and printed `   See triangulate.` The remaining smoke only specifies what to read. Step 6 already asks for the observed rejection of an unchanged candidate (`skills/1-hourly/start-task/SKILL.md:244-249`).
  - Affected scope: Acceptance of unchanged, citation-only, or tag/skip-only candidates that still lack an operative default.
  - Falsifier: The same manual check should reject both the unchanged Step 4 and a citation-only candidate for missing default disproof and shrink behavior, then accept the rewritten default and the documented skip with the stated outcomes.
- [Pass] A Step 4-only edit leaves the literal assertions in the three named checks intact. GH-609 pins resume and transport text including `gh pr list --head <branch>` and `ascertain remote execution state before re-dispatching` (`test/gh609-sdlc-agent-gaps.sh:94-106`). GH-615's nearby literals are ``repo principles via `/ponytail`. Reject unneeded machinery`` and `Disposition: Rejected (Out of Scope / Ponytail)` (`test/gh615-start-task-reinforce.sh:23-37`, source at Step 6 :265-266). GH-616 pins the mantra and review-envelope text such as `operational envelope in the review packet` and `Surface-triggered QA questions` (`test/gh616-start-task-commensurate-envelope.sh:20-34`). None pins the current Step 4 paragraph.
- [Should] Keep the semantic smoke and ordinary docs push gate. Remove the two publisher suites from focused acceptance and treat the retired wording suites as reference for preserving their pins. Existing gates retain their ordinary scope.
  - Observed input: `relay-system/2026-12-05/gh1856-plan-qa.md:126` requires five green suites for a Step 4 paragraph. GH-615 and GH-616 are in the operator-retired list (`test/gh306-registry-bidirectional.sh:64-65`). GH-620 tests the Skills Army HQ child payload (`test/gh620-skills-army-mini-sync.sh:57-75`). GH-589's exact shipped skill set excludes start-task (`test/gh589-xyz-mini-sync.sh:58-65`). GH-609's start-task validator covers resume and transport rather than Step 4 (`test/gh609-sdlc-agent-gaps.sh:94-106`).
  - Affected scope: Extra suites proposed as required focused evidence for this single wording edit.
  - Falsifier: A named suite assertion or published payload that consumes the edited Step 4 text would warrant keeping that suite in the focused checks. The cited assertions consume other sections or other packages.

I found no additional pre-existing defects in the embedded plan beyond the findings above. The scaffold's Definition of Done is blank, so I reviewed against the embedded plan's acceptance section and its five questions. Suite execution is [Unverified — needs clone run]. The local citation probe used the seeded worktree. The plan's historical round counts and remote base were not independently checked.

Handoff to Producer (claude-a) to address the findings and return the revised plan and acceptance checks for review.

### Producer · Round 1 response (claude-a)

Dispositions:
- **Blocker 1 (applicability and the disproved-belief branch): Accepted.** The revised Step 4 paragraph defers to triangulate's own routing (Step 0a, single-lens tasks), its "does this need to exist" check (Step 0b) and its evidence floor (Step 2); applies the disproof only where more than one lens applies; and says "if the disproof kills it, revise the plan or stop before Step 5". The skip needs a recorded reason, and file type alone is not one.
- **Blocker 2 (semantic acceptance): Accepted.** Acceptance is now a three-case walk (untagged greenfield, tagged typo, the #1809 parser shape) applied to the base, a citation-only mutation and the candidate, with written expectations; the grep is gone.
- **Should (suites): Accepted.** The gh620/gh589 publisher suites are dropped; gh609/gh615/gh616 stay only as a no-regression check on the pinned strings outside Step 4.

The revised plan is in `PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md` (plan and acceptance sections); please review that file directly for round 2.

### Reviewer · Round 2

swept file: yes
VERDICT: FAIL
Basis: The revised plan gives disproof a stop or revision branch and adds a semantic red control. The proposed paragraph still broadens triangulate's applicability, the acceptance walk leaves the surviving-belief path untested, and two retired suites are still listed as required runs.

**What this proposes**

Reuse Step 4's recon, then use triangulate's routing and evidence floor to decide how to challenge and simplify the proposed mechanism before Step 5. Record the result or the reason for skipping, and compare the base, a citation-only edit, and the candidate with the same manual checks.

**How the existing system works, per this document**

Step 4 identifies the existing implementation and loads debug-mantra and ponytail on explicit request. Step 5 formalizes the mechanism, and Step 6 uses ponytail to adjudicate review findings.

**What it's not**

The implementation scope is one paragraph in Step 4. The plan keeps the later workflow and existing gate definitions in place.

- [Blocker] Round 1 applicability remains open. Let triangulate's Step 0a decide whether the sequence runs, classify the decision for its evidence floor, and run disproof and shrink only when that routing and floor call for them. Preserve Step 0b's evidence requirement for stopping early. For a simple task, record the reason in the task notes if Step 5 calls for no written plan.
  - Observed input: `PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:24` says “Where more than one lens applies, use debug-mantra” and then directs ponytail. `skills/1-hourly/triangulate/SKILL.md:34-46` sends known-system planning with no overbuild temptation to recon then SWE. For example, recon can confirm an existing helper meets a planned internal change and ponytail can favor the same helper. Both lenses speak to the decision and agree on effort. Step 0a requires opposite pulls for the ordinary full sequence and retains a source-of-truth exception. At :92-111, an applicable reversible, contained decision can still have the ponytail-only floor. At :52-58, ending early requires a quote from the request or one read-only command. `skills/1-hourly/start-task/SKILL.md:193-197` allows simple work to proceed without a written plan.
  - Affected scope: Untagged work whose applicable checks agree on effort, a lens conflict that lands in the ponytail-only cell, and explicit tags on otherwise simple work. Source-of-truth changes keep their authority check.
  - Falsifier: Walk an already-understood live bug that is also a planned change and a known-system change with no overbuild temptation. Expect debug-mantra only for the overlapping live bug and recon then SWE for the planned change. A reversible, contained lens conflict should reach the ponytail-only floor. A tagged typo should load its explicitly requested skill and allow the skip reason in the existing task notes.
- [Pass] The revised greenfield, tagged-typo and parser walks give the base and citation-only controls observable reasons to fail, and the parser case exercises revising or stopping before Step 5 after a disproof (`PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:24,30-34`). Reuse the Step 4 outcome in Step 5's existing alternatives field when applicable (`skills/1-hourly/start-task/SKILL.md:216-220`). Step 6's review disposition has a different trigger and remains outside the replacement (:264-267).
- [Should] Extend the parser walk with a surviving-belief variant that requires a post-disproof mechanism decision.
  - Observed input: The parser walk at `PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:34` kills the belief and allows stopping. The other checks route to ponytail alone or take the tagged skip (:32-33). The acceptance text therefore permits a mutation that removes the default sentence “Then use ponytail to choose the smallest mechanism” at :24 while retaining all three expected outcomes. Canonical triangulate shrinks the mechanism after disproof at `skills/1-hourly/triangulate/SKILL.md:137-149`.
  - Affected scope: Untagged tasks routed through both remaining lenses where the core belief survives the probe and an implementation is still necessary.
  - Falsifier: Use a version of the parser scenario where the native field omits an explicitly required input. Expect the disproof result and a decision to reuse the native field where it fits and handle only the missing input. That check should reject a candidate with the post-disproof ponytail sentence removed.
- [Should] Round 1 suite scope is partly resolved. Use the named assertions as static pin references and keep the semantic walk and ordinary push gate.
  - Observed input: `PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:36` drops GH-620 and GH-589 but still says to “run those three suites.” `test/gh306-registry-bidirectional.sh:64-65` records GH-615 and GH-616 as operator-retired. GH-609's start-task checks cover resume and transport (`test/gh609-sdlc-agent-gaps.sh:94-106`), and the GH-615/616 assertion blocks (`test/gh615-start-task-reinforce.sh:20-37`, `test/gh616-start-task-commensurate-envelope.sh:20-34`) pin text outside the proposed replacement.
  - Affected scope: Focused verification for this Step 4 wording change.
  - Falsifier: A named assertion that observes the new Step 4 behavior would justify a focused run. A diff confined to Step 4 plus a static check of the named pins covers the stated preservation check.

I found no additional pre-existing defect in the revised plan beyond the findings above. The relay's Definition of Done is blank, so I used the plan's acceptance criteria and the embedded review questions. This was a source review of the seeded plan and skill text. Suite execution is [Unverified — needs clone run]. The historical counts and remote base were outside that verification.

Handoff to Producer (claude-a) to clarify the routing and evidence floor, exercise the surviving-belief path, and trim the focused checks before round 3.

### Producer · Round 2 response (claude-a)

Dispositions:
- **Blocker (applicability still broadened): Accepted.** The paragraph no longer restates triangulate's rules ("where more than one lens applies", the ponytail sentence). It runs triangulate and lets its Step 0a routing, Step 0b and Step 2 floor decide; it keeps only the start-task-specific pieces (reuse recon, revise or stop before Step 5 on a killed belief, where to record the line, tags). Acceptance case 2 walks the known-system and live-bug routes you named.
- **Should (surviving-belief path): Accepted.** Acceptance case 5 is the partial-survival variant (native field missing one input): reuse the native field, build only the missing input.
- **Should (suite scope): Accepted.** No suite runs; pin preservation is now a static check (diff confined to Step 4 plus a grep of the named pinned strings), and the ordinary docs gate on push.

Revised plan: `PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md`. This is round 3 of 3.

### Reviewer · Round 3

swept file: yes
VERDICT: FAIL
Basis: The paragraph now uses triangulate's routing and evidence floor. The acceptance plan still conflates the early exit with formal disproof, and the surviving-belief case needs inputs that reach disproof before shrinking.

**What this proposes**

Step 4 would reuse its recon and call triangulate before the written plan is finalized. The planner would record the route or outcome, preserve explicit skill tags, and stop or revise a plan whose central belief was disproved.

**How the existing system works, per this document**

Step 4 does recon and honors explicit debug-mantra and ponytail tags. Step 5 makes the case for the proposed mechanism, and Step 6 applies ponytail during review adjudication.

**Scope**

The implementation is a Step 4 paragraph. The plan excludes edits to triangulate, adjacent workflows, and the suite registry.

- [Pass] The Round 2 routing concern is closed in the proposed paragraph. The current Step 4 prefers existing helpers and activates the two skills on explicit tags, with no default disproof or wider native-platform check (`skills/1-hourly/start-task/SKILL.md:171-191`). The revised paragraph delegates routing, early necessity checks, and evidence depth to the canonical skill while preserving the explicit tags, acceptance pivot, missing-skill reporting and workhorse clause (`PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:22-26`, `skills/1-hourly/triangulate/SKILL.md:28-58,92-112`). Step 4 can supply evidence for Step 5's existing alternatives field, and Step 6 still adjudicates review findings (`skills/1-hourly/start-task/SKILL.md:216-220,264-267`).
- [Blocker] Make case 4 distinguish a supported Step 0b stop from a belief killed by formal disproof. Carry a supported Step 0b outcome into the outer start-task decision so Step 5 drops the unnecessary mechanism or the task stops. Use a formal-disproof case whose Step 0b evidence is inconclusive.
  - Observed input: `PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:35` requires “Step 0b and the disproof” to kill the parser belief. With one current-session read-only output establishing that the native field covers the required set, `skills/1-hourly/triangulate/SKILL.md:48-58` ends at Step 0b, before formal disproof at :123-133. With insufficient Step 0b evidence it proceeds to classification. The proposed outer instruction at plan :24 explicitly conditions revision or stopping only on “its disproof,” although triangulate describes Step 0b as ending its own run.
  - Affected scope: Untagged plans that can rule out a proposed mechanism at the necessity check and the manual acceptance case for the formal killed-belief branch.
  - Falsifier: Walk the parser plan with a single current-session read-only result that establishes full native coverage. Expect the recorded Step 0b rationale and no parser proposal entering start-task Step 5. Then walk it with inconclusive Step 0b evidence, a floor requiring disproof, and a later grounded comparison proving coverage. Expect formal disproof followed by revision or stop. Apply each expectation to the base, citation-only control and candidate by following the instructions present in that version.
- [Should] Keep the surviving-belief case and pin the route and floor that make its disproof and shrink observable. Give the missing input a name and use an explicit overlap in case 2 to check precedence.
  - Observed input: Case 5 specifies only that the native field omits one input (`PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:36`), which also fits a reversible, contained decision. That cell requires ponytail alone (`skills/1-hourly/triangulate/SKILL.md:92-112`), while case 5 demands a disproof result and a post-disproof decision. Case 2 presents the live bug and known-system change separately (plan :33), although the canonical precedence rule resolves their overlap (`skills/1-hourly/triangulate/SKILL.md:34-39`).
  - Affected scope: The before-Step-5 acceptance check for an incomplete native substitute and the overlapping live-bug/known-system routing case.
  - Falsifier: Specify a crossing change to a consumed reporting contract with opposing effort pressures and a fixture in which the native response supplies linked issue IDs but lacks the raw keyword spelling the contract requires. Expect the full floor, a recorded disproof result, and a decision to reuse the IDs and fill only the required gap. For case 2, describe the live bug as a planned fix in the same understood system with no overbuild temptation and expect debug-mantra only.
- [Pass] The suite-scope finding is closed. The plan now checks the three validators' literals statically and keeps the ordinary push gate (`PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:38`). The resume and transport literals such as `gh pr list --head <branch>`, Step 6's `Reject unneeded machinery` and disposition, and the `Surface-triggered QA questions` and envelope text all lie outside the edit (`test/gh609-sdlc-agent-gaps.sh:94-106`, `test/gh615-start-task-reinforce.sh:20-37`, `test/gh616-start-task-commensurate-envelope.sh:20-34`). A manual walkthrough and a one-paragraph edit fit the scope.

I found no additional pre-existing defects in the revised plan. The scaffold's Definition of Done is blank, so the review used the revised plan's acceptance section and the relay's five questions. This was a source review of the seeded plan and baseline wording. Suite execution is [Unverified — needs clone run]. The remote baseline and historical round counts were outside the verification.

Handing off to Producer (claude-a) to resolve the acceptance findings and the host to decide whether to consume the final verification allowance.

### Producer · Round 3 response (claude-a)

Dispositions:
- **Blocker (Step 0b stop vs formal disproof): Accepted.** The paragraph now says "If its Step 0b rules the mechanism out, or its disproof kills the plan's load-bearing belief, revise the plan or stop before Step 5." Case 4 is split into 4a (supported Step 0b stop: no parser proposal enters Step 5) and 4b (inconclusive Step 0b, formal disproof kills the belief).
- **Should (surviving belief and overlap): Accepted.** Case 5 is now a crossing change to a consumed reporting contract with opposing effort pressures, where the native response has the linked issue IDs but not the raw keyword spelling: full floor, recorded disproof, reuse IDs and build only the spelling. Case 2 is now the overlap case and expects debug-mantra only by Step 0a's precedence.

### Host · Final verification allowance (consumed)

Restricted fourth review under the relay skill's Final verification allowance. Candidate: commit `ff19f9f302d8bb6881f7042553b202bb872a231c`, file `PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md` (plan paragraph and acceptance cases). Outstanding findings to verify: Round 3 Blocker (Step 0b stop carried into start-task; case 4 split into 4a/4b) and Round 3 Should (case 5 inputs; case 2 overlap). Verify those fixes and any regression they directly caused only; declare `swept file: no` with that scope reason. A serious newly noticed defect still blocks approval. This allowance is not replenished.

### Reviewer · Round 4 (codex)

swept file: no
Scope: The host consumed the final verification allowance for the two Round 3 findings and any regressions their fixes introduced.
VERDICT: PASS
Basis: Textual only — the pinned plan resolves both findings. This approves the plan for implementation. The implementation walkthrough and push gate are pending.

- [Pass] The Round 3 Blocker is closed. The plan now explicitly requires revision or a stop before outer Step 5 when either Step 0b rules out the mechanism or formal disproof kills the belief (`PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:24`). Case 4a supplies one current-session read-only result and expects the parser to be dropped at the necessity check. Case 4b starts with inconclusive evidence, reaches a disproof floor and uses a later grounded comparison to kill the belief (`PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:35-36`, `skills/1-hourly/triangulate/SKILL.md:48-58,123-133`). The base Step 4 has only the explicit tag hooks and the citation-only control adds no operative instruction, so neither requires the corresponding stop or revision before Step 5 (`skills/1-hourly/start-task/SKILL.md:183-193`, `PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:30`).
- [Pass] The Round 3 Should is closed. Case 2 satisfies both the live-bug and known-system planned-change rows, so the explicit precedence routes it to debug-mantra alone (`PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:33`, `skills/1-hourly/triangulate/SKILL.md:34-39`). Case 5 supplies opposing effort pressures and a crossing decision on a consumed contract, which reaches the irreversible × crossing full floor. The linked IDs alone cannot satisfy the named spelling requirement. The recorded disproof result and reuse of the IDs with only the missing spelling added exercise the shrink decision after disproof (`PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:37`, `skills/1-hourly/triangulate/SKILL.md:45-46,80-87,92-109,137-149`).
- [Nit] When recording cases 4a and 4b, name their shared requirement as resolving linked issue IDs and give the opposing effort pressures and classification of that fixture. This makes the Step 0a and floor premises in the walk easier to reproduce (`PROJECT/1-INBOX/GH-1856-START-TASK-TRIANGULATE.md:35-36`).

Verification: Source walkthrough of the seeded non-executable plan and the cited skill rules. No blocking regression found in the restricted scope. The read-only `python3 -` probe traversed the host-pinned loose commit and tree objects with `zlib.decompress`, checked their SHA-1 identities and compared the referenced plan blob byte-for-byte with the seeded file. Exit 0. Output: `candidate ff19f9f302d8bb6881f7042553b202bb872a231c plan blob b1185e88503566d8837585a67d050a5fefb58029 matches seeded bytes`. Suite execution is [Unverified — needs clone run].

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-06T03:29:47Z
task: RELAY-gh1856-plan-qa
reviewer: codex
status: Approved
reviewed-head: 2d6bf021cc1a6a23f08885f52473403b483e01bd
added-range: 37306+2912
added-sha256: b9ce67602da4305609db051900c6138750b8fccb6a42069c6051ab0ca635e4cc
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
