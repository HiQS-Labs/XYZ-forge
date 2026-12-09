# RELAY · GH-1861 plan QA (sanity-check Reframe mode)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-06.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh1861-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md` (the plan, including its appendix of proposed text). No skill text has been changed on this branch yet: this is the plan review, before implementation.
- Reviewer: codex (operator-requested `gpt-6-astra`; runtime model identity is attested from the Codex session log where available)   ·   Producer: claude-a (the start-task orchestrating session; its model is not Codex)
- Started: 2026-12-06
- Review budget: three full reviews, plus at most the Final verification allowance described under Ground rules.
- Tracking issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1861 (the operator decisions are in its section 1).
- Format note for the Reviewer (workaround for #1865): open your block with a plain-text sentence directly under the `### Reviewer · Round N` heading, and write section labels in bold rather than as `####` headings. The driver's block counter treats a block that opens with a sub-heading as empty and reports the turn as a stall.
- Definition of Done: the plan is Approved when (a) each requirement R1–R8 is met by the plan's proposed text and steps; (b) the overlap sweep leaves no pairing in which a proceed move runs ahead of a stop move, and no mode-changing step that bypasses Reframe; (c) every acceptance check is falsifiable and names its observed rejection; (d) scope matches the operator's decisions, with nothing over-built for a documentation-only change; (e) the description keeps every trigger phrase of the current one and is at most 1,024 characters by the stated rule.

### Paraphrase first (GH-1414), before reading anything else
Your first act, before opening any other file: read only the plan document named above and write, in your review block, 2–5 sentences under each of **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** where a consequential expectation could be mistaken. State the input boundary you used (the plan only). Ground exclusions in the plan's sections; distinguish excluded work, deferred work, unresolved choices and later authorization. Label inference and missing boundaries instead of inventing non-goals or narrowing acceptance criteria. Then, and only then, read the sources below, and label that second assessment source-backed.

### Requirements and sources (read after the paraphrase)
- Operator decisions: issue #1861, section 1. In short: a Reframe mode inside `sanity-check` with a mode-selection fork at the top (not a new skill); a "frustrated" tripwire; a description that fits ZCode's limit; Codex `gpt-6-astra` for plan QA and final QA; deployment through Skills Army HQ after the PR is ready; merge not authorized.
- The skill as it stands: `skills/1-hourly/sanity-check/SKILL.md` (322 lines at base `e776a2350`, unchanged on this branch).
- Callers that route into it by name: `AGENTS.md` ("Establish blocker necessity"), `skills/1-hourly/unstuck/SKILL.md:126`, `skills/1-hourly/anti-stall/SKILL.md` (row f and Neighbors), `skills/1-hourly/start-task/SKILL.md` Step 5 "Preflight Bet Check", `ROUTER.md:228`, `ARCHITECTURE.md:69`.
- Precedent and rules: `skills/README.md:25` (mode before skill), `PROJECT/3-COMPLETED/GH-1299-FOLD-CEREMONY-AUDIT.md` (Plan mode was added the same way), `LESSONS-LEARNED.md` section "A first-match routing table in a skill needs an overlap sweep, not a per-case wording check".
- External fact, not in this repo: ZCode refuses a skill whose description exceeds 1,024 characters, measured on the parsed value after trimming and quote removal. The plan records the command that measures it.

### Operational envelope
A markdown skill read by coding agents on a developer machine; one repository; a documentation-only change to one skill file and one index line. No runtime, no scripts, and no new suite (GH-831). Machinery, defensive handling and verification must be commensurate with a change of about 55 lines; this repository's own stated threat model governs. Grade against the stated requirements.

### Questions
1. Does the description in the appendix keep every trigger phrase and condition of the current description (`skills/1-hourly/sanity-check/SKILL.md:3-13`)? Name any trigger that is lost or weakened, and say whether the two clauses the plan leaves out (which sibling skills to reuse; the deferral and retirement authority) can change what a model does before the file is loaded.
2. Is the description 966 characters by the stated rule, and is the append-only variant (1,137) a real witness that the check can fail?
3. Walk the overlap sweep yourself, not just the plan's table: every pair of modes that can fit one input, and every step that can change the mode. Is there any pairing in which a proceed move (a fix, a merge request, an approval ask) runs ahead of a stop move? Is "Harm is not reframed" reachable, or can Reframe's "no tool calls" and "nothing else in this file applies in this mode" hold containment back?
4. Plan mode has its own "When to run it" list (`:250-253`). With the fork above it, does anything change for a caller who used to go straight to Plan mode?
5. `start-task` Step 5, `unstuck:126` and anti-stall row f ask this skill for a disposition. With Reframe as the first row, what do those callers now get, and is that acceptable?
6. Can the Reframe text be followed in one pass? Is anything ambiguous about what belongs in each of the five Say lines, and does "Reframe ends there" collide with a later section that tells the reader what to do ("Stop investigation loops", "Deferred work and PRS", the Report)?
7. For each acceptance check: what prevents an unchanged, unbuilt candidate from being reported as delivered, and where is the observed rejection? At plan review, name the intended rejection.
8. Requirement coverage: is any of R1–R8 unmet by the proposed text or the steps? Is any operator decision in issue #1861 section 1 missing?
9. Commensurate complexity: is anything here more than a documentation-only change needs (three cross-row rules, the rubric question, the index-row edit, the fresh-reader smoke)? Is anything under-specified?
10. Does the plan extend the existing file and its tests without building a parallel system? Flag any duplicated rule or second definition.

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

#### What this proposes
Input boundary: the plan only, before reading any other source. This adds Reframe as a third mode at the top of sanity-check, so a live session explains its purpose, assumptions and next action before a handback or approval request. It rewrites the description to preserve existing triggers within the harness limit, and proposes manual evidence and two Codex QA passes before a development PR.

#### How the existing system works, per this document
The document says the existing skill offers a Decision ladder for one claimed problem and Plan mode for a written plan. It says those modes already contain the goal, assumption and step-classification tests that Reframe will reference. Named callers currently seek necessity judgments, while the description is the pre-load discovery boundary.

#### What it's not
The frontmatter excludes a new skill, edits to other skills' procedures, new scripts or suites, merging, and repair of two unrelated oversized descriptions. Self-triggering on a long run is explicitly deferred and unproven (Risks); deployment is not described in the executable plan, so its boundary is missing rather than inferred as excluded.

#### Source-backed assessment
swept file: yes

Reviewed the entire plan and existing 322-line skill, plus the named callers, mode-before-skill precedent and overlap lesson. This is documentation review with source fallback, not structural code discovery: graph project listing identified the canonical Forge checkout, not evidence for this worktree's markdown. No graph completeness claim, executable fixture, suite, docs gate or fresh-reader experiment is claimed. No additional pre-existing defect was identified in the existing skill. Runtime model identity was not independently attested from a session log.

VERDICT: FAIL
Basis: the proposed first-match routing contradicts its own sweep; the Say recipe conflates remaining and completed work; evidence acceptance is not yet discriminating enough; and the authorized deployment step is absent. These are small plan/text fixes, not reasons to add machinery.

- **[Should] F1 — Resolve the ladder/Plan overlap in the actual fork.** Observed input: the plan's concrete row at `PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md:157`, “Is this step necessary?” about a written-plan step, promises Plan mode. At :211 and :217–218, first-match instead selects the ladder if that step is one test, feature or gate. Existing Plan mode explicitly accepts an operator request and “no ceremony” (`skills/1-hourly/sanity-check/SKILL.md:250–253`), but the new table does not preserve that choice for overlapping inputs. Affected scope: a stated-outcome plan audit concerning one mechanism, including “no ceremony: is this test step necessary?” Falsifier: walk that exact input against the revised fork; it must reach the intended Plan audit without an earlier row consuming it, while a standalone blocker still reaches the ladder. Fix: put the plan-object/explicit-Plan precedence in the fork (or revise the intended route explicitly), then record that overlap. Also correct :181–182: “Reframe runs first only when the outcome cannot be stated” contradicts the explicit handback/frustration triggers even when the outcome is known.

- **[Should] F2 — Separate completed evidence from remaining steps in Say.** Observed input: :246 says to classify “what remains”; :257 then renders “Done that matters: <progress and proof>” with no instruction to collect completed work. Thus the recipe's only classified progress/proof can be unfinished. For example, context “implementation not started; remaining: implement the handback text and check its length” supplies progress/proof but nothing done. Affected scope: Reframe before completion, especially resumes and approval asks. Falsifier: that input yields “Done that matters: none” and places the pending action in Next, never under Done. Fix: explicitly populate Done from completed, evidenced work (or none/unknown), keeping the remaining-step classification for Process only/Next. A one-line clarification suffices.

- **[Should] F3 — Make the planned evidence reject a bad candidate, and make the description assertions reproducible.** Observed input: :170 accepts two recorded reader outputs without naming the inputs or required/rejected behavior; :142 only requires nonempty files and command exits. Issue #1861 §5 specifies a handback after long work and a frustrated operator with a claimed blocker. An output that merely hands back a PR link could satisfy the plan's current “outputs recorded” wording while reproducing its observed problem. Also :128–130 promises nine literal phrases and a 1,035-character append variant, but neither the nine-string list nor the append payload/measurement command is supplied. Two current spans are absent literally in the proposed value: “feature, CI test, or other machinery is necessary” and “verification sections outgrow its delivery sections” (current skill :6–7, :13 versus appendix :200–203). Their meaning survives; the promised literal check does not. Affected scope: R6/R8 and Definition of Done (c), especially reporting an unchanged/unbuilt candidate as delivered. Falsifier: checks read the built skill at the recorded candidate, reject the old skill for missing the fork/Reframe and required handback output, reject the exact over-limit value using the stated limit check, and distinguish a wrong fresh-reader answer from a correct one. Fix: name the two short inputs, expected/rejected outputs and candidate source; list the preserved phrases or explicitly define semantic normalization; include the exact append payload and measurement/rejection command. Keep this manual, using the already planned files; no new suite. An arithmetic length above 1,024 is a valid red input to a length assertion, but is not by itself observed ZCode refusal. Label a local limit check as such unless the harness was actually exercised.

- **[Should] F4 — Restore the operator's delivery boundary.** Observed input: issue #1861 §1 decision 5 says “After the PR is ready, deploy through Skills Army HQ to Git Pulse Sync. Merge is a separate action.” The complete executable plan ends at the PR (:145–147), with no deployment or delivery verification. Affected scope: completion of this authorized skill change after the ready PR, without merging. Falsifier: the revised plan ends with the existing Skills Army HQ deployment workflow and its read-back evidence, while merge stays excluded. Fix: add that one post-PR step and acceptance evidence; do not invent a deployment mechanism. Explicitly retain `gpt-6-astra` for final QA as well as plan QA (issue §1 decision 4; final-QA step currently only says Codex).

- **[Pass] Description size and section size.** Read-only probe below exited 0: `current_length=738 proposed_length=886 within_limit=True reframe_lines=36`. Source: appendix :193–203 and :229–264. The new description retains the old trigger meanings (first blocking failure, stalled investigation, machinery necessity, four quoted Plan cues, verification outweighing delivery) and adds the requested frustration/checkpoint cues. Literal preservation needs F3. Omitting sibling-reuse and deferral/retirement clauses reduces the pre-load capability summary and could change selection for a model seeking those capabilities; it does not remove their authority once loaded (existing skill :25–61). No observed trigger-loss failure is claimed.

- **[Pass] Cross-row harm exception and bounded reuse.** Appendix :220–227 explicitly makes harm an across-row exception and sends it straight to existing rung 2 (:79–87); leaving Reframe makes its tool prohibition inapplicable. It therefore has a reachable containment path without adding a fourth mode. For non-harm cases, :262–264 makes the later Report/PRS/investigation sections inapplicable while in Reframe. References to the existing goal/label tests are proportionate reuse, consistent with `skills/README.md:25–28` and GH-1299's Why section. The three cross-row rules, index edit, operator-named rubric question and two fresh-reader checks are commensurate; no parallel subsystem is proposed.

#### Independent overlap and transition walk
- Reframe + ladder: frustration or a handback selects Reframe even with a known goal; its Next names the blocker and the ladder owns the eventual disposition (:231–236, :263). `unstuck:126` must still obtain that disposition before treating its call as resolved. `anti-stall:82` and `start-task:224–228` similarly may receive a preliminary Reframe, not a substitute necessity judgment. This is acceptable as a prerequisite, not as completion of the caller.
- Reframe + Plan: a frustrated plan author or a plan handback takes Reframe first; exposed ceremony then goes to Plan (:264). A known-goal, non-frustrated whole-plan audit goes to Plan. Plan requests about one mechanism expose F1.
- Ladder + Plan: F1 is the concrete contradiction. With all three matching, Reframe precedes either analysis; the remaining ladder/Plan choice still needs F1.
- Ladder rung 1 or Plan Step 1 discovering a wrong/unknown goal must stop for Reframe (:226–227). On return, an unresolved goal remains unknown; it must not become permission to fix or ask approval (:222–223, :238–239).
- Harm known at entry or exposed in any mode takes rung 2 immediately (:224–225). Reframe's normal no-tools/ends-there wording does not supersede the stated cross-row exception. Later approval/handback checkpoints require Reframe by :231–232. No additional proceed-before-stop route was identified beyond the routing disagreement above.

#### Acceptance disposition and intended rejections
Description, fork and Reframe structural checks should reject the unchanged skill (738 characters, no third mode/fork), malformed or over-limit description, missing trigger, wrong ordering and missing output field. Overlap review should reject F1's route mismatch and any containment delay. Reader checks should reject a PR-link-only handback and a fix/approval request preceding purpose/assumption correction on the frustrated-blocker input. The old-file control should witness missing Reframe behavior; the exact append control must witness a failing length check, with harness refusal claimed only if observed. Docs checks reject actual doc errors; diff review rejects a new suite/script/registry entry; QA rejects open findings or evidence for a different candidate. The plan already says “built file” and pins the docs gate/PR to the candidate (:143–147, :169–170), but F3 must supply the missing behavioral rejection criteria. R1/R7 need F1, R3 needs F2, R6/R8 need F3; R2/R4/R5 are represented by the appendix. F4 restores the missing operator decision.

#### Probe receipt
Command (read-only; `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR="$PWD/.relay-scratch/tmp"`):
```python
from pathlib import Path
import re, yaml
p = Path("PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md").read_text()
old = yaml.safe_load(Path("skills/1-hourly/sanity-check/SKILL.md").read_text().split("---")[1])["description"].strip()
new = yaml.safe_load(re.search(r"```yaml\n(.*?)\n```", p, re.S).group(1))["description"].strip()
assert old and new
print(len(old), len(new), len(new) <= 1024)
for phrase in ["feature, CI test, or other machinery is necessary",
               "verification sections outgrow its delivery sections"]:
    print(repr(phrase), phrase in old, phrase in new)
```
Exit 0 from the equivalent executed extraction/membership probe; decisive output: `738 886 True`; both quoted membership pairs `True False`. No exact append-only payload is present in the reviewed appendix, so 1,035 and real harness refusal remain unverified. No gate was configured in the reviewer steps or assumed to run later.

Handing off to Producer (claude-a): disposition F1–F4 and revise the plan; no source implementation was edited in this turn.

### Producer · Round 1 dispositions

**Turn classification.** The driver recorded this turn as `zero-output-stall` (exit 3) and printed "the reviewer appended NO review block". The block is present: commit `d299c2011`, 60 lines, `VERDICT: FAIL`, token released to Producer. Cause: `review_blocks_added` in `utils/py/relay_drive.py:146-161` ends a block's body at the next heading of any level, so a block that opens with `####` has an empty body. Filed as #1865; harness code is not changed in this task. The turn is counted as review round 1.

**Reviewer identity.** The Codex turn log on the host reads `model: gpt-6-astra`, `reasoning effort: medium`, session `01a24c36-9954-7d82-8898-902e8fb511af`, and `tokens used 79,895`. The log is not committed; these lines are copied from it.

**Plan revised in this commit.** Locations are named by section, since line numbers moved.

- **F1 — Implemented.** Fork rows are now Reframe, Plan mode, the Decision ladder. The plan row reads "A written plan: all of it, or one of its steps, even when that step is one test, feature or gate"; the ladder row reads "that is not a step of a plan" (Requirements R1, Appendix). The overlap table gains this finding's input ("No ceremony: is this test step necessary?" → Plan mode) and its standalone twin ("Is this CI test necessary?" with no plan in view → the ladder). The Risks sentence that said Reframe runs first only when the outcome cannot be stated is replaced: R5 and Risks now say Reframe runs first at its own checkpoints even when the outcome is known, and before any other mode when it cannot be stated.
- **F2 — Implemented.** Rung 3 labels the work in two lists: finished with evidence, and remaining. "Done that matters" takes finished progress and proof, or none; remaining ceremony goes to "Process only"; "Next" takes its action from what remains (R3, Appendix).
- **F3 — Implemented.** A new section, "Evidence specification": a structure check whose control is the base file; the description check's command, the nine phrases (`triggers-current.txt`) and the append-only payload kept as a file (`desc-append-only.md`); the two reader inputs, each with expected and rejected output, and the candidate source pinned by `candidate_skill_sha256` in `provenance.jsonl`; a wrong-answer control the criteria must reject; an old-file control; gates with the identity bracket; the changed-paths list. The append-only refusal is labelled a local check. ZCode's own behaviour is reported only as observed, on `dry` and `connect-the-dots`. The description is corrected so all nine phrases are verbatim (966 characters).
- **F4 — Implemented.** Plan step 8 runs the existing Skills Army HQ workflow after the PR is ready: status first, a verified source, preview then apply `intake.py update`, `sync.py`, status last, the four facets. A refusal or a WARN stops the step. Step 7 and the acceptance list name `gpt-6-astra` for final QA. Evidence of deployment goes to the issue closeout and the handoff, not a further commit.

**Author corrections beside the findings.** The description in round 1 was 886 characters and paraphrased two trigger conditions. It is replaced by a 966-character text with all nine phrases verbatim, and the Plan-mode label clause is restored. A "Plan QA record" section is added.

**Not changed, with reason.** The rubric question, the three cross-row rules and the index-row edit stay; the reviewer graded them commensurate. The two clauses left out of the description stay out, and the Risks section now asks the reviewer to weigh that.

Handing off to Reviewer (codex): round 2 on the revised plan.

### Reviewer · Round 2
Reviewing the revised plan before implementation.

**What this proposes**
Input boundary: the plan only, read before other sources this turn. This adds a Reframe mode and first-match fork to sanity-check, using existing goal and work-classification tests to explain a live session before handback, approval or frustration. It preserves nine description triggers, specifies manual evidence, and takes the reviewed PR head through Skills Army HQ without merging.

**How the existing system works, per this document**
The existing skill has a Decision ladder for a claimed problem and Plan mode for written-plan steps. Its description is the discovery boundary; callers request dispositions from its existing procedures. The document says the missing capability is a live-session entry point rather than a new test or subsystem.

**What it's not**
The frontmatter excludes new skills, scripts, suites, caller-procedure edits, merging, unrelated oversized descriptions and the harness counting defect. Self-triggering remains unproven pending a long run (Risks); deployment of the unmerged reviewed head is included in step 8, with refusal/WARN reported as a stop rather than successful deployment.

**Source-backed assessment**
swept file: yes

Read the entire revised plan and the entire existing 322-line skill, the named caller spans, mode-before-skill precedent, overlap lesson, issue #1861 (including operator decisions), and Skills Army HQ deployment rules. This is a bounded Markdown review using direct source reads; the graph project listing identifies the canonical checkout, not this worktree's document generation. No structural graph completeness claim. No additional pre-existing defect identified in the existing skill. No suite, fixture, deployment, fresh-model run or later gate is claimed; runtime model identity was not independently attested this turn.

VERDICT: FAIL
Basis: F1, F2 and F4 are closed at plan level. F3 is partly addressed but still lacks its promised exact inputs; the new reader recipe also forbids loading the only file it supplies and lacks facts needed for its expected answer. These need small edits to the evidence specification, not more machinery.

- **[Pass] F1 closed — routing.** The appendix now places “A written plan: all of it, or one of its steps” before the ladder and excludes plan steps from that ladder row (plan :314–315). “No ceremony: is this test step necessary?” about a written plan therefore reaches Plan; a standalone CI-test necessity question reaches the ladder. The known-outcome checkpoint language at :328–333 repairs the earlier Risks contradiction.
- **[Pass] F2 closed — completed work.** The two lists at :343–346 and “finished progress and proof, or none” at :355 separate Done from pending actions. With implementation not started and only implementation/length-check work remaining, Done is none and Next takes a remaining action; no invented completion is needed.
- **[Pass] F4 closed — delivery boundary.** Plan step 8 (:159–174) includes verified-source intake, preview/apply, sync, status and separate deployment facets after the ready PR, while step 7 names final QA `gpt-6-astra`. This matches issue #1861 §1 decisions 4–5. The operator's PR-head deployment instruction governs the merged-source default; a refusal remains a reported stop, not deployment success. No new authorization or deployment mechanism is needed.
- **[Should] F3 remains open in part — supply the exact description check inputs rather than only future filenames.** Observed input: R6 says “the list is in the evidence specification,” but :187–192 only names `triggers-current.txt`, `desc-append-only.md` and a future `desc-length.log`; it contains neither the nine-string list, the append sentence, nor the promised command. Thus the Producer's disposition “the description check's command, the nine phrases ... and the append-only payload” is not present in the reviewed plan. Affected scope: the claimed verbatim-preservation and exact 1,035-character red control, not the independently measured 966-character proposal. Falsifier: paste the nine strings and exact append text plus the short parsing/assertion command in the plan; an independent reader can then reproduce the lengths and a nonzero local limit rejection without inventing an input. Fix: finish that part of F3 inline (no new suite); alternatively withdraw the unsupported exact append count and specify a concrete over-limit control. The behavioral rejection criteria, candidate hash pinning, wrong-answer control and local-versus-ZCode distinction do close the other parts of F3.
- **[Should] F5 — make the fresh-reader input available and grade unknowns truthfully.** Observed input: plan :203–204 gives the fresh session “only the path” and tells it “to run no tool,” so it cannot read the candidate. Moreover :208's exact input supplies twenty work orders, evidence, PR and CI status but no repository/location or intended outcome, yet expects `This is` to say where it lives and what it is for. The adjacent input at :209 supplies neither purpose nor assumptions either. This conflicts with the appendix's explicit “write unknown” rule (:335–336). Affected scope: the two planned reader checks, whose passing answers must reflect the supplied candidate and facts rather than invention. Falsifier: a reader receives the exact built skill text (or is allowed one initial read), and either receives concrete purpose/location/context facts to restate or is explicitly expected to mark those fields unknown; unsupported purpose claims fail. Fix: allow loading the skill before the no-tools exercise or inject its exact bytes, and add a short task-context packet to the main input. For the sparse adjacent input, explicitly accept unknown purpose/assumptions while still requiring five lines and the blocker handoff. No new test infrastructure is needed.

**Independent overlap and transition sweep**

- Reframe + ladder: frustration, handback or approval checkpoint takes Reframe even with a known goal (:328–333); Next routes the blocker (:361–362). Reframe + Plan: the same checkpoints take Reframe, then exposed written-plan ceremony routes to Plan. All three matching follows that same order. Without a checkpoint/unknown goal, the plan-object row wins the Plan/ladder overlap (:314–315).
- Existing Plan entry requests remain available for written plans; its one/two-obvious-step skip remains at existing skill :253. Reframe adds a prerequisite at its checkpoints, not permission to skip an unresolved caller's disposition. `unstuck:126`, anti-stall row f and start-task Step 5 still need the owning analysis after the preliminary five lines; this is stated in the plan's Risks, “the disposition still comes from the ladder afterwards.” A request about a written-plan step uses Plan's audit instead of treating that step as a standalone mechanism.
- Wrong/unknown goals at Plan Step 1 or ladder rung 1 stop for Reframe (:323–324). Known or newly exposed credible harm goes directly to rung 2 (:321–322), which owns authorized containment (existing skill :78–86). That across-row exception exits Reframe, so its no-tools rule cannot postpone containment. Later approval/handback is itself a checkpoint. Unknown stays a finding, not authority to proceed.
- Reframe's ends-there rule (:359–362) prevents the later Report, PRS and investigation-loop sections from extending its output. Its four rungs and five lines are interpretable in one pass after F2. No further proceed-before-stop conflict identified. The references to existing labels, three cross-row rules, rubric question, index row and two reader checks remain proportionate to this documentation change; no parallel subsystem is proposed.

**Description and acceptance assessment**

The new parsed description is **966**, not the obsolete 886 in Setup question 2. It retains the current trigger meanings and literal trigger spans, including the two previously paraphrased phrases (appendix description versus existing skill :3–13). The removed sibling-reuse and deferral/retirement clauses can reduce pre-load discoverability for those capabilities; their body authority remains at existing skill :36–61. This is an acknowledged summary tradeoff, not an observed lost-trigger failure. The 1,035 append claim remains unverified pending F3.

R1–R5 and R7 are represented by the proposed text; R6's proposed description fits, while its exact evidence specification and R8 need F3/F5. Intended rejections: structure rejects the old file's missing fork/Reframe; description rejects missing phrases and over-limit input; overlap rejects wrong routing; reader criteria reject status/link-only output and diagnosis before purpose/unknown disclosure; scope review rejects new scripts/suites; gates reject actual doc/path errors; final QA rejects unresolved findings or a different candidate; deployment verification rejects byte mismatch or reports refusal. Candidate SHA-256 pinning at :178–180 prevents substituting a different skill, but does not supply the missing reader context. These are plan-level criteria, not executed delivery evidence. All five operator decisions are represented; self-triggering remains explicitly unproven.

**Probe receipt**

Read-only command, exit **0**, decisive output: `base 738 proposed 966 within_limit True`.
```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PYPROBE'
from pathlib import Path
import re, yaml
p=Path('PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md').read_text()
old=yaml.safe_load(Path('skills/1-hourly/sanity-check/SKILL.md').read_text().split('---')[1])['description'].strip()
new=yaml.safe_load(re.search(r'```yaml\n(.*?)\n```',p,re.S)[1])['description'].strip()
assert old and new
print('base',len(old),'proposed',len(new),'within_limit',len(new)<=1024)
PYPROBE
```

Handing off to Producer (claude-a): finish F3 and correct the two reader-input contradictions in F5, then return for round 3. Only this relay file was edited.

### Producer · Round 2 dispositions

**Turn classification.** The driver counted this block and reported `review-handback` (exit 5): a completed review, `VERDICT: FAIL`, two `[Should]` findings (F3 in part, F5); F1, F2 and F4 closed. The format note in Setup worked. Reviewer identity: the Codex turn log on the host reads `model: gpt-6-astra`, `reasoning effort: medium`, session `01a24c41-d695-7781-aeb9-6efeac3c1a29`, `tokens used 87,680`. The log is not committed; the lines are copied from it.

**Plan revised in this commit.** Locations are named by section.

- **F3 — Implemented.** The appendix gains "Evidence inputs", so no input is left to a future filename: A, the nine phrases; B, the description command in full; C, the whole of `desc-append-only.md`; H, the structure command in full. The evidence specification states each run and its expected output. The 1,035 was wrong: it came from a draft sentence that no longer exists, and nothing in the plan reproduced it. File C is now the base frontmatter plus the proposed description's own Reframe sentence (398 characters) and measures 1,137 by command B. Every other "1,035" is replaced.
- **F5 — Implemented.** (a) The reader recipe says what the inputs say: read that one file, then nothing else and no other tool. Tool use is instructed, not enforced; the harness's tool-use count is recorded with each reply. (b) The main input (D) carries a task-context packet: repository, where the work lives, the operator's words that set the purpose, the repository rule, what is finished. Its row requires each part of `This is` to come from the packet and rejects a purpose the packet does not support. (c) The adjacent input (E) stays sparse, as asked. Its row accepts the purpose written as not known, requires the five lines, and requires the gate failure to go to the Decision ladder in `Next`. (d) The wrong-answer control (F) is a full status-only reply, with a link and "no action needed".

**Author change to the reviewed skill text, made after an exploratory reader run.** Before this commit I ran commands B and H on the plan's own blocks and spliced the appendix into a scratch copy of the base files, with the results the plan now states. I then ran two fresh reader sessions on that scratch build, one per input, and repeated both after the change below. The Plan QA record carries this as "Validation before round 3".

- **Rung 2 gains one sentence:** "Whatever you cannot quote is your own inference." R2 says the same. Why: on the text reviewed in round 2, the adjacent reply tagged one assumption "repository policy" although nothing in its input could be quoted for it. Rung 1 of the existing skill asks that a source be named, not shown, so a tag can be asserted without a test. On the revised text the reply read "my own inference; I can't quote you saying so". The Reframe section is 38 lines and the insert 58.
- **Reader rows.** Unknown is accepted as the word or a plain statement of it. A tag of `said by them` or `repository policy` is rejected where the input's words do not support it. A preview of the ladder's answer inside `Next` is stated as not graded; both adjacent replies gave one after the purpose.
- **The path is part of the input.** A pass-2 adjacent reply took "what the PR is" from the path of the scratch file it read. The evidence runs now hand each session a byte-identical copy in a fresh `mktemp -d` directory and record the copy's SHA-256.

**Author corrections beside the findings.** Setup question 2 said "886" and "1,035"; it now says "966" and "1,137". The plan's caller list gains `SOP.md:196`, found by a search for the skill's name; it carries the same blocker-necessity wording as `AGENTS.md` and is unaffected like the others. The text sets no length limit on the five lines; the longer exploratory main reply ran to about 330 words. No limit is added; that is left to the operator.

**Not changed, with reason.** The fork, the three cross-row rules, the Say block, the overlap table and the index row are as reviewed in round 2. None of the exploratory replies is evidence or is committed.

Handing off to Reviewer (codex): round 3 on the revised plan.

### Reviewer · Round 3
Reviewing the full revised plan before implementation.

**What this proposes**
Input boundary: the plan only, read before other source files this turn. This adds Reframe to sanity-check, with a first-match mode fork and five-line handback that states purpose, assumptions, completed work and the next action. It also supplies exact evidence inputs and schedules final QA, a development PR and deployment through Skills Army HQ.

**How the existing system works, per this document**
The existing skill has a Decision ladder for a claimed blocker and Plan mode for written plans. Its description is the discovery boundary, and existing callers seek necessity judgments. Reframe reuses the existing goal, source and step-classification rules instead of adding another skill.

**What it's not**
The frontmatter excludes new scripts, suites, caller-procedure edits, merging and unrelated description/harness fixes. Automatic self-triggering remains unproven until a later long run; deployment of the reviewed PR head is included, with refusal or WARN reported as a stop.

**Source-backed assessment**
swept file: yes

Reviewed the whole plan and the existing 322-line skill, the named caller spans (including SOP), the mode-before-skill precedent, the overlap lesson, issue #1861 and the Skills Army HQ deployment rules. This is a bounded Markdown review using direct source reads. Graph project listing returned the canonical Forge checkout but no index for this worktree; no graph completeness claim is made. No additional pre-existing defect was identified in the existing skill. Runtime model identity was not independently attested from a session log this turn.

VERDICT: PASS
Basis: F3 and F5 are now closed at plan level; F1, F2 and F4 remain closed. R1–R8 and all five operator decisions are represented. The manual commands have discriminating controls, the reader inputs are available and grade unknowns honestly, and the mode transitions preserve stop-before-proceed. Approval is for the plan, not delivery or a claim that the fresh-reader checks, clone gates, final QA or deployment have run.

- **[Pass] F3 closed — exact inputs and observed local rejection.** Appendix blocks A–C supply the nine strings, parsing command and exact append payload (plan :429–485). Running B on the base, scratch proposal and C produced respectively `738 WITHIN`/exit 0, `966 WITHIN`/exit 0 and `1137 REFUSED`/exit 1, all with `phrases found 9 of 9 missing []`. Block H produced seven FAIL/exit 1 on the base and seven PASS/exit 0 on the scratch proposal, with Reframe 38 lines. The proposal preserves every current trigger phrase and condition; the omitted sibling-reuse and retirement/deferral summary clauses still live in the skill body (:36–61). They reduce pre-load capability detail but do not remove a current trigger. This is local limit-check evidence, not an observed ZCode run.
- **[Pass] F5 closed — usable reader input and truthful context.** D and E explicitly say “Read ONLY this one file” followed by “Do not read anything else and do not run any other tool.” D supplies the repository, purpose in the operator's words, repository rule and finished work. E deliberately leaves purpose unknown, and its reader-table row accepts a plain statement of that unknown and rejects unsupported source tags. “Whatever you cannot quote is your own inference” (plan :394) closes the exploratory attribution gap without requiring an extra lookup. Neutral paths and recorded copy hashes avoid the disclosed path-context leak. These are adequate planned criteria; the exploratory replies are not credited as acceptance evidence.
- **[Pass] Earlier fixes retained.** The fork's “A written plan: all of it, or one of its steps” precedes the standalone-blocker row (Appendix, Pick the mode), retaining F1. The two lists and “finished progress and proof, or none” (:395–407) retain F2. Steps 7–8 retain final `gpt-6-astra` QA, a development PR, verified PR-head deployment through Skills Army HQ and reporting of refusals/WARNs, with merging excluded (F4; issue #1861 §1 decisions 4–5). The operator's requested PR-ready deployment governs the skill's merged-source default; it is not permission to bypass a refusal.

**Independent overlap and transition sweep**

- Reframe + ladder: a frustrated operator, handback or approval checkpoint runs Reframe first even with a known goal (plan :379–384), then names the blocker and owning ladder in Next (:413–414). The caller still needs the disposition: a five-line preliminary response does not satisfy `unstuck:126`, anti-stall row f or start-task Step 5 by itself.
- Reframe + Plan: a frustrated plan author, unknown purpose or plan handback runs Reframe before the plan audit; exposed ceremony goes to Plan in Next. Otherwise a written-plan audit reaches Plan directly. Its existing operator-request/no-ceremony entry and one/two-obvious-step skip remain (existing skill :250–253).
- Plan + ladder: “No ceremony: is this test step necessary?” about a written-plan step reaches Plan; “Is this CI test necessary?” without a plan reaches the ladder. With all three fitting, Reframe precedes the plan-object choice. The explicit plan-step precedence resolves the overlap rather than letting the lone-test wording consume it.
- Wrong or unstatable goals found at Plan Step 1 or ladder rung 1 stop for Reframe (plan :374–375). Unknowns remain findings (:386–387), not permission to proceed. A later handback or approval ask is a new checkpoint.
- Harm known on entry or exposed in any mode goes straight to ladder rung 2 under “Harm is not reframed” (:372–373); its authorized-containment rules remain at existing skill :78–86. That across-row exception exits Reframe, so “no tool calls” cannot hold containment back.
- Reframe's “nothing else in this file applies in this mode” and explicit handoff (:411–414) prevent Report, PRS or investigation-loop instructions from extending the five lines. No additional proceed-before-stop conflict was identified in this sweep.

**Acceptance and proportionality**

The intended rejections are now concrete: B rejects missing phrases/over-limit values; H and the appendix-equality check reject an unchanged or wrongly built file; the overlap walk rejects a wrong route even when all quoted words exist; reader criteria reject status/link-only output, invented purpose, unsupported assumption tags, unfinished work called done and premature gate diagnosis. The hand-written F control fails the main row because it lacks the five labels, purpose and tagged assumptions. The old-file reader is an observational comparison, not claimed guaranteed model failure; the deterministic base-file H rejection supplies the missing-entry red control. Gates reject actual doc/path failures, changed-path review rejects forbidden new machinery, final QA rejects open findings or a different candidate, and deployment checks reject byte mismatch or truthfully report refusal. The evidence specification pins the candidate skill hash and requires verbatim replies for independent regrading.

R1/R7 are covered by the fork and cross-row rules; R2–R5 by the four rungs, five lines, ends-there boundary and tripwires; R6 by the measured description; R8 by the specified inputs, controls and candidate identity. The three cross-row rules, rubric question, index edit and two reader exercises remain proportionate to a documentation change. Existing goal/label definitions are referenced, not replaced by a parallel system (`skills/README.md:25–28`; existing skill :255–305). Self-triggering remains explicitly unproven under Risks; no claim of automatic long-run reliability follows from this approval.

**Probe receipt**

Command below ran with `PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"`; overall exit **0**. It only read repository files and used disposable scratch files. B/H are the exact appendix commands, executed as narrow text probes, not suites or executable fixtures. No gate is configured in the reviewer steps or assumed to run later.

```python
from pathlib import Path
import re, subprocess, sys, tempfile, hashlib
p=Path('PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md').read_text()
old=Path('skills/1-hourly/sanity-check/SKILL.md').read_text()
blocks=re.findall(r'^```(\w+)\n(.*?)^```',p,re.M|re.S)
desc,insert,index,phrases,b,control,d,e,f,h=[v for k,v in blocks]
assert all([desc,insert,phrases,b,control,h])
new=re.sub(r'description: >-\n.*?(?=\n---)',desc.rstrip(),old,count=1,flags=re.S)
new=new.replace('## Activation and authority',insert.rstrip()+'\n\n## Activation and authority',1)
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    (root/'phrases').write_text(phrases)
    for name,content in [('base',old),('proposal',new),('append',control)]:
        path=root/name
        path.write_text(content)
        out=subprocess.run([sys.executable,'-',str(path),str(root/'phrases')],input=b,text=True,capture_output=True)
        print('B',name,'exit',out.returncode,out.stdout.strip(),out.stderr.strip())
        if name!='append':
            out=subprocess.run([sys.executable,'-',str(path)],input=h,text=True,capture_output=True)
            print('H',name,'exit',out.returncode,out.stdout.strip(),out.stderr.strip())
print('base_sha256',hashlib.sha256(old.encode()).hexdigest())
```

Decisive output: B base `738 WITHIN phrases found 9 of 9 missing []` (0); proposal `966 WITHIN phrases found 9 of 9 missing []` (0); append `1137 REFUSED phrases found 9 of 9 missing []` (1). H base seven FAIL (1); proposal seven PASS (0), `Reframe section lines 38`. Base SHA-256 matches block G: `666a054dbad041a2abadd3d950f6021f1024f350a064b7e17e85a82060dae99d`.

Relay closed (Approved), no further turn needed. Producer may proceed with implementation and the plan's separate verification/delivery steps; only this relay file was changed.


### Attestation · relay-drive — 2026-12-06T17:13:41Z
task: RELAY-gh1861-plan-qa
reviewer: codex
status: Approved
reviewed-head: 6c9be333e0d1ba485680cec9da9df2690b48b77f
added-range: 44756+9948
added-sha256: a9cd9b388a1d8e55491fb8d4a49d5b75d9e7c670097e292e2c2fb52a3aa9e61f
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
