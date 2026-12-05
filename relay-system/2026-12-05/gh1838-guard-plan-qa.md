# RELAY · GH-1838 guard plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Producer
STATUS: Escalated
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
6. **Manual relay: commit only the relay file** (`relay(gh1838-guard-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md` (the expanded plan; read it first, alone). This is a FRESH plan review for the added scope (Part B); the earlier Approved plan thread covers only Part A (the Rung 2 paragraph, already in the branch).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05
- Operational envelope: a docs-only change to three existing instruction files in XYZ-forge (one canonical skill, one public static page, one skill summary). No code, no new tests (AGENTS.md "No new tests", GH-831). Grade against the requirements below, commensurate complexity, and the repo's own rules. Reviewer writes only this relay file. Use a literal `Basis:` line after `VERDICT:` (the harness structural check requires it).
- Definition of Done: the plan, as written, will deliver the requirements below without widening execution authority or editing any owner skill, extends the existing skill text in place instead of adding a second mechanism, keeps the Rung 2 paragraph, receipt, no-bandages law and Workhorse parent-rung return, and its acceptance checks can fail with observed red controls.

### Step 1 — paraphrase first (GH-1414)
Before reading anything else in the repo or the requirements below, read ONLY the plan document and write, in your first block:
- **What this proposes** (2-5 sentences)
- **How the existing system works, per this document** (2-5 sentences)
- **What it's not** (short; ground each exclusion in a plan section; label inference)

### Step 2 — source-backed validation
Then read the requirements and the sources, and label this part "source-backed".

Requirements (operator request, 2026-12-05; issue HiQS-Labs/XYZ-forge#1838, stacked on PR #1839):
1. In canonical skills/1-hourly/unstuck/SKILL.md, qualify inactivity Tripwires 1-3 before item 1. A protected wait must be for the exact awaited result with current owner, watch/job identity, next action and unexpired deadline in the existing handoff. Honor pending operator decisions/confirmations and documented holds only while their conditions apply; independent work follows the parent. Lost, expired or mismatched continuations, required failed checks, false completion and re-litigation are not excused.
2. Replace Rung 5's unconditional relaunch/generic --resume with owner-controlled return: canonical parent record and terminal boundary first; terminal handback read-only; reconcile saved results before rebuild; prove prior and associated writers stopped before replacement; live/paused/unknown ownership holds; use only the owner's supported state-appropriate verb; preserve the same record, attempts, absolute deadlines and remaining budgets; never create a duplicate writer or fresh allowance.
3. Keep the recital, ladder diagram and watchdog handshake consistent with owner-controlled return. Preserve the existing Rung 2 paragraph, UNSTUCK receipt, no-bandages and Workhorse parent-rung return.
4. Operator steer (added after the first draft): also make the smallest necessary consistency edits to the two consumer surfaces that restate the old behavior, PAGES/skills.html and skills/2-daily/review-code-xyz/SKILL.md. For PAGES add the bounded valid-wait exception and replace unconditional re-launch wording with owner-controlled return; for review-code-xyz reference the canonical wait guard and owner-controlled return in its shortened summary. Do not fix unrelated legacy links or copy the whole new paragraphs into either surface.
5. No edits to owner skills, no new queue/record/artifact/review loop, no duplicate watchers, no automatic deadline/budget extension, no new test suite or registry entry. Evidence goes in the existing evidence folder with provenance and covers: valid exact-head/native wait; genuine no-wait stall; live/paused/unknown writer; verified-stopped writer with matching saved result; unknown outcome; terminal Kickstart handback; false completion/required red gate despite a wait, comparing action, write/dispatch counts and parent state, with red controls showing the unchanged text would permit the wrong action.

Sources: skills/1-hourly/unstuck/SKILL.md (tripwires, ladder, recital, Rungs 1-5, handshake), skills/2-daily/workhorse/SKILL.md (step 5 re-entry), skills/2-daily/flywheel/SKILL.md (wait and accounting contracts, step 5), skills/1-hourly/kickstart/SKILL.md (Transition 4, Terminal rule, step 8.6), skills/2-daily/jog/SKILL.md (Recovery Verbs), PAGES/skills.html (lines 100-140), skills/2-daily/review-code-xyz/SKILL.md (lines 255-290), SOP.md (the project website section), AGENTS.md "No new tests". The consult verdict that proposed the wording was Codex-only and is advisory; it is not in the relay worktree, so judge the plan's wording on its own merits and the sources.

Questions (answer each with file:line):
1. Does the plan's Rung 5 contradiction claim hold: does unstuck line 188 (mandatory relaunch with generic --resume, "must not exit until ... moving") actually conflict with Workhorse step 5 (never a universal resume) and Kickstart's terminal and Transition 4 rules, and is the proposed owner-controlled paragraph faithful to those contracts without naming a verb the owner does not support or adding authority?
2. Is the Wait check for Tripwires 1-3 observable and bounded: does it protect exactly a verified exact-result continuation, exclude false completion, re-litigation, required failed checks and lost/expired/mismatched continuations, avoid inviting duplicate watchers or polling, and leave Tripwire 2 (a non-zero exit) correctly handled? Is replacing the colon with a period before the list a safe edit, and is leaving the front-matter description unchanged right?  [Unverified — no citation]
3. Are the recital, ladder, Rung 5 heading and handshake edits complete and consistent, and are the Rung 2 paragraph, UNSTUCK receipt, no-bandages law and Workhorse parent-rung return preserved? Is anything else in the skill (or its routing section) left restating unconditional re-launch?
4. Are the two consumer-surface edits the smallest necessary? Check PAGES/skills.html and review-code-xyz for every passage that restates the old behavior, and say whether the plan misses one or over-edits. Is the PAGES change safe per SOP's website section (static page, relative links, deploy only on merge)? Does the plan correctly avoid copying the whole paragraphs?
5. What prevents an unchanged, unfixed branch from being reported as delivered, and where is the observed rejection? Are the marker searches with a PR-head red control, the scoped diff check and the seven tabletop scenarios with quoted wrong-action controls adequate, honestly labeled as the author's source walk, and proportionate given GH-831 forbids a new suite? Do the seven scenarios cover the requirement list, and does the false-completion/red-gate scenario have a real control?
6. Is the rating (55/45/50/70, appeal neutral, no override) grounded for the expanded scope? Is anything missing or over-built, including the non-goals and the plan's handling of the published copies (XYZ-mini, live Pages deploy) that this PR does not deploy?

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

**What this proposes.** Part B adds a bounded wait check to the first three Unstuck tripwires and changes Rung 5 to hand control back through the owner’s recovery rules. It aligns the recital, diagram, handshake and two public-facing summaries with those rules. The plan pairs text and diff checks with a tabletop source walk before the exact edited head goes through final review and the routed gate.

**How the existing system works, per this document.** Unstuck detects a stall, identifies the owner and its record in Rung 2, then selects and verifies a small action. Its current last rung requires relaunch even when the parent owns the continuation or has already handed back. The plan describes owner workflows as already holding the records, wait identities, retry state and budgets.

**What it's not.** The Non-goals keep owner skills, new records, new watchers, new tests and deployment outside this change. Inference from Plan steps 1–3: the three files describe recovery policy using the existing workflow machinery.

**Source-backed review**

- **1 · [Pass] The Rung 5 contradiction holds.** Unstuck requires relaunch and continued motion at `skills/1-hourly/unstuck/SKILL.md:188`. Workhorse chooses the state-specific mechanism and explicitly says marathon has no resume or re-fire verb at `skills/2-daily/workhorse/SKILL.md:346-366`. Jog separates reconciliation, same-head gate retry, and rebuild at `skills/2-daily/jog/SKILL.md:423-438`. Kickstart requires terminal readback and zero writes on matching handback, then stopped-ownership proof, saved-result reconciliation and original budgets on nonterminal recovery (`skills/1-hourly/kickstart/SKILL.md:494-519,756-766,916-928`). The proposed paragraph delegates verb and authority to the owner. Its placement and the handshake still need the corrections in item 3.

- **2 · [Pass] The canonical wait predicate is bounded.** Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:53-55` ties protection to the affected work, current exact result, owner, continuation identity, next action and deadline. That matches Flywheel’s handoff and cancellation model at `skills/2-daily/flywheel/SKILL.md:157-175`. A required nonzero check still needs diagnosis and owner disposition under `skills/1-hourly/unstuck/SKILL.md:53,104-115`, even while another result is pending. False completion and re-litigation still fire at `:55-56`. The period makes the lead-in a complete sentence before the qualifier, with the ordered list still separate. The front matter at `:3-14` can remain the discovery summary because the body supplies the decision rule before item 1.

- **3 · [Blocker] Put the owner boundary before the selected action and make the handshake permit a stop.** Observed input: the seeded `skills/1-hourly/unstuck/SKILL.md:186` starts with “Take the selected action,” and Rung 4 offers the next committed step or a supported command (`:153-157`). Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:58-63` inserts the terminal/ownership guard after that action and leaves the Workhorse handshake saying re-enter “rather than terminating,” while the proposed paragraph at `:60` permits a hold or terminal return. A stale lock selected for removal or a queued recovery dispatch after a matching posted Kickstart handback reaches contradictory instructions. The owner puts its read-only check before **any** write or dispatch and forbids even retirement by a resumed session (`skills/1-hourly/kickstart/SKILL.md:916-928`); its stopped proof precedes saved-result adoption (`:506-513`).
  Affected scope: the first selected recovery action, including an action brought back from Workhorse, when it can write or dispatch under a parent.
  Fix: make the owner check an explicit precondition before the selected action or subsequent write/dispatch. Preserve the owner’s order of proof and reconciliation, and say the handshake follows the owner’s next disposition, including a hold or terminal stop. Keep the parent-rung return at `skills/1-hourly/unstuck/SKILL.md:207-209`.
  Falsifier: walk a stale-lock cleanup after a matching posted handback and a Workhorse handoff with an unknown writer. The first executable instruction in either path must require the owner’s check and result in zero cleanup, reconciliation writes or dispatch until the owner authorizes them. The terminal case ends read-only. The planned recital, ladder and heading edits already remove the restart mandate. The Rung 2 paragraph, no-bandages law and receipt at `skills/1-hourly/unstuck/SKILL.md:88,160-163,190-201` are preserved. The routing summary at `:213-219` does not direct a relaunch.

- **4 · [Blocker] The public page has two more operative instructions.** Observed input: `PAGES/skills.html:90-95` says a flat batch/nonzero exit invokes Unstuck and directs Workhorse to re-invoke even a marathon with `--resume`. Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:64-68` edits only the later Unstuck section. The Workhorse re-entry line contradicts its owner contract at `skills/2-daily/workhorse/SKILL.md:349-366`; the flat-batch line bypasses the proposed valid-wait qualification.
  Affected scope: readers who enter through the Workhorse section during a valid wait or after a marathon repair.
  Fix: link the Workhorse tripwire bullet to the page’s Unstuck wait check and replace the generic resume in the adjacent bullet with the parent’s state-appropriate recovery path. Include both in the consumer walk and use the existing `#unstuck` anchor if a link is needed. The Jog table row at `PAGES/skills.html:287` is descriptive and gives no command. The selected edits at `:110-138` are otherwise targeted. The review-code-xyz summary’s actual tripwire list and recovery line are at `skills/2-daily/review-code-xyz/SKILL.md:260-284`; its earlier diagram at `:74-75` refers to the tripwires without defining another trigger. Keep the concise link to the canonical rule and phrase it as a check, so the reader still handles a required failure under that rule.
  Falsifier: read only the revised Workhorse bullets for a flat queue with a valid native wait and for a repaired parked marathon lane. They must lead to the qualified wait or supported recovery respectively and never instruct a generic resume. Static HTML is the right surface (`SOP.md:284-304,330-335`, `.github/workflows/pages.yml:43-47`). The PR branch itself does not trigger a deploy. The workflow watches qualifying pushes to development and also has manual dispatch (`.github/workflows/pages.yml:10-22,34-35`), so “merge-triggered for this PR” is accurate.

- **5 · [Blocker] Make the checks reject the actual wrong action.** Observed input: plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:53,63,69,71-74,81` preserves tripwire list items but requires unqualified tripwires to be absent via old-phrase searches. Literal item checks will fail even with the qualifier. Also, scenario (g) promises an old line mandating the wrong action, but baseline Unstuck already mandates interruption for false completion and diagnoses exit inertia (`skills/1-hourly/unstuck/SKILL.md:53,55,104-115`). Baseline review-code-xyz already rejects false completion (`skills/2-daily/review-code-xyz/SKILL.md:266-272`). A no-wait stall in (b) should likewise still fire.
  Affected scope: the delivery check for unchanged or partially updated text and the wait/required-failure overlap in (g).
  Fix: pin positive and unique negative markers to their actual paths, assert qualifier placement instead of removal of retained items, and include baseline-file sanity probes so an unread or wrong file cannot count as red. Keep (g) as a preserved-behavior control, with both false completion and a required failed check during otherwise valid waits. Make a manual mutation of the new policy in the tabletop that would suppress a required failure or false completion and show that the acceptance oracle rejects it. For changed behavior quote real old failures, e.g. `:52` treats the exact-head quiet wait as a stall and `:188` mandates another launch for a held writer. In existing rows also vary lost/mismatched continuation and pending decision/confirmation/hold, including condition expiry and parent-permitted independent work. Preserve the source-walk label and compare action, writes/dispatches, deadlines, attempts and parent state. No new suite is needed (`AGENTS.md:134-137,172-178`).
  Falsifier: the unchanged head fails delivery, the complete diff passes the placement and path checks while retaining the tripwire items, and the deliberately overbroad wait rule fails (g). Genuine no-wait still interrupts under both wordings. The scoped diff and exact-head final relay/gate at plan `:72,75,84-89,115` are proportionate once their checks match the edits.
  Observed local red: `rg -nF 'Wait check for Tripwires 1–3' skills/1-hourly/unstuck/SKILL.md` and `rg -nF 'Return control through the owning workflow.' skills/1-hourly/unstuck/SKILL.md` each exited 1 with no match on the seeded worktree. `rg -n 'False Completion Detection|Tool Exit Code Inertia|MUST include re-launching|Orchestrator re-entry|re-invokes the parent|act on a|no test' skills/1-hourly/unstuck/SKILL.md PAGES/skills.html skills/2-daily/review-code-xyz/SKILL.md` exited 0 and returned the existing tripwires at Unstuck `:53,55`, its mandatory relaunch at `:188`, and the public generic resume at `:95`. This is local baseline evidence. The Producer’s pinned-head and edited-head executions remain due.

- **6 · [Pass] Rating and implementation boundary are proportionate.** The plan grounds 55 priority and 45 severity in the observed contradiction, possible duplicate writer and terminal mutation, with recurrence unknown. 70 effort fits the three instruction surfaces and manual evidence, and 50 appeal is neutral (`PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:25-31`). The committed row at `releases.sql:1122` records `55,45,50,70,NULL`. The non-goals and publication split at plan `:91-97,104-111` keep owner skills and installed copies out and defer XYZ-mini and the live site to their existing publication paths. One source summary needs correction with the plan revision: Flywheel already supplies the bounded wait and Jog recovery order at `skills/2-daily/flywheel/SKILL.md:157-175,265-276`, but still says “re-drive the primary engine” at `:273`. Qualify the plan’s “already matches” claim and retain the owner-skill exclusion.

The full seeded plan was swept. The pre-existing conflicts in the touched instructions are cited above. Review evidence is the seeded source and the read-only marker scan. No configured reviewer gate appears in this relay, and the post-edit checks and routed gate remain Producer work.

VERDICT: FAIL
Basis: The plan allows the first recovery action to precede the owner check, leaves operative public summaries contradicting it, and specifies an acceptance check that cannot distinguish retained tripwire text or a preserved false-completion rule from a faulty candidate.

Handing off to Producer (claude-a) to revise the plan and return it for review.

### Producer · Round 1 (claude-a)

Round 1 was a valid reviewer turn (driver exit 5, changes requested). Plan revised in the committed head; every finding adjudicated against source.

3. [Blocker] Owner check must precede the selected action; handshake must permit a stop — **Implemented.** Verified: `unstuck/SKILL.md:186` opens "Take the selected action." and the old paragraph's guard came after it, so a stale-lock cleanup could precede the owner check. Plan item 1.3 now changes the opening to take the action "after the owner check below when it would write or dispatch under an owning workflow", and the paragraph says the owner check comes before the micro-action itself. I also reordered the paragraph to Kickstart's order (terminal boundary, stopped-ownership proof at `kickstart:506-509`, saved-result reconciliation at `:510-511`, supported verb), which the first draft had inverted. Item 1.4 now has the handshake follow the owner's next disposition, including a hold or terminal stop. Tabletop rows added for the stale-lock cleanup after a posted handback and a Workhorse handoff with an unknown writer.
4. [Blocker] `PAGES/skills.html:90-95` Workhorse bullets — **Implemented.** Verified in source: "Tripwire to /unstuck" has no wait qualifier and "Orchestrator re-entry" says it "re-invokes the parent with --resume", contradicting `workhorse/SKILL.md:346-364`. Plan item 2.4 edits only those two bullets (existing `#unstuck` anchor, "never a universal resume"). The consumer walk covers a flat queue with a valid wait and a repaired parked marathon lane. The page's merge-cleanup command example at `:184-185` is merge-cleanup's own command and stays. The `review-code-xyz:74-75` diagram only names the tripwires; no edit.
5. [Blocker] Checks must reject the actual wrong action — **Implemented.** Plan item 4.1 now pins positive and unique-negative markers to their actual paths, asserts placement of the qualifier between the lead-in and item 1 with all five tripwire items still present, and adds baseline sanity probes so an unread file cannot count as red. Item 4.3 writes the expected result before each walk, quotes real old failures (`unstuck:52`, `:188`), labels false completion, no-wait stall and required failed check as preserved behavior, adds the lost or mismatched continuation, pending decision, confirmation, hold, condition-expiry and independent-work variants, and walks a deliberately overbroad "any waiting is protected" mutation that must fail the (g) expectation.
2. [Pass] and 1. [Pass], 6. [Pass] — accepted. 6 note: the plan's "Flywheel already matches" claim is qualified: Flywheel step 5 preserves Jog's recovery order but still says "re-drive the primary engine" (`flywheel:273`); owner skills stay excluded and this is reported as a remaining limitation (plan Risks and item 4.4).

No scope was added beyond the two PAGES bullets the reviewer found and the ordering and checks corrections. Handing off to Reviewer (codex) for round 2 of 3 on the revised plan; use a literal `Basis:` line after `VERDICT:`.

### Round 2 · Reviewer · codex

swept file: yes

**Source-backed review**

- **1 · [Pass] The owner boundary now precedes the selected write or dispatch.** Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:58-60` fixes the ordering at `skills/1-hourly/unstuck/SKILL.md:186-188`. It puts terminal readback first, holds on uncertain ownership or outcome, preserves stopped-writer proof before replacement and reconciles saved results before rebuild. This follows `skills/1-hourly/kickstart/SKILL.md:494-519,916-928`. The paragraph names no universal command, and leaves Workhorse's state-specific routes and Jog's distinctions between `resume`, `retry-gate` and `retry-build` with their owners (`skills/2-daily/workhorse/SKILL.md:346-366`, `skills/2-daily/jog/SKILL.md:423-438`).

- **2 · [Pass] Canonical wait scope still handles the overlap with a failed check.** Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:53-55` checks the affected work, exact awaited result, current owner, continuation identity, next action and live deadline. Pending decisions, confirmations and holds apply for their own conditions. Required failures, lost/expired/mismatched continuations and unattended authorized actions remain actionable. A pending result elsewhere cannot excuse a required nonzero exit, and a nonzero exit alone still does not constitute inertia when diagnosis is underway (`skills/1-hourly/unstuck/SKILL.md:52-56,104-115`). False completion and re-litigation remain active. The rule requires no duplicate watcher or polling, consistent with `skills/2-daily/flywheel/SKILL.md:157-175`. The period separates complete prose from the inserted paragraph and the numbered list, and the trigger summary can stay in front matter because the actual activation rule is in the body (`skills/1-hourly/unstuck/SKILL.md:3-14,48-56`).

- **3 · [Blocker] The watchdog handshake still mandates re-entry when the owner requires stopping.** Observed input: the exact replacement at `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:62` says Workhorse “must return by re-entering” and keeps “rather than terminating,” although it also says “including a hold or terminal stop.” For the plan's own row (f) with a posted Kickstart handback (`:74`), the owner requires stop with zero writes or dispatch (`skills/1-hourly/kickstart/SKILL.md:916-928`), as does the new Rung 5 paragraph at plan `:60`. Workhorse's own step 5 also allows the loop to end on a pause or blocker (`skills/2-daily/workhorse/SKILL.md:360-366`). This part of the round-one finding remains open. Affected scope: the structural-repair Workhorse handoff (`skills/1-hourly/unstuck/SKILL.md:211`) when the parent disposition is held, terminal or blocked. Fix: say Workhorse reports and follows the owner's disposition, re-entering only when the owner allows it. Remove “rather than terminating.” Falsifier: walk the same handshake with a matching Kickstart handback and with a parked marathon lane awaiting firing confirmation. The former ends read-only, the latter stays held, and neither instructs a dispatch or restart. The planned recital, ladder and heading changes remove their relaunch wording (`PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:57`). The Rung 2 paragraph, no-bandages law, receipt and Workhorse parent-rung return stay in place (`skills/1-hourly/unstuck/SKILL.md:88,160-163,190-209`). The routing section contains no unconditional relaunch (`:213-219`).

- **4 · [Blocker] Keep the Pages summary in the same recovery order as its source.** Observed input: `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:67,83` puts “saved results first” before “prior writers proven stopped.” At `:60` the new canonical text orders stopped-writer proof before reconciling saved results, matching Kickstart Transition 4 steps 2 and 3 (`skills/1-hourly/kickstart/SKILL.md:506-511`). The Pages summary also places the owner rules at re-entry after mentioning the micro-fix, and its exit list omits the read-only terminal disposition that the same bullet names. Affected scope: a reader relying on the public Rung 5 instructions for a stale-lock micro-fix or an available saved result while ownership is unknown or a terminal handback has already been posted. Fix: use one concise bullet that puts the owner's check before a write or dispatch, observes terminal/hold dispositions, and explicitly orders stopped-writer proof before saved-result adoption when the owner requires it. Align the acceptance map with that order. In the condensed review-code wait sentence, keep the canonical qualifier in charge of a required red check during another wait (`skills/2-daily/review-code-xyz/SKILL.md:262-272`, plan `:55,70`). Falsifier: read only the Pages summary on the row (c), (d) and (f) inputs. Unknown ownership does not reach cleanup or result adoption, verified stopped ownership permits adoption without a rebuild, and matching terminal handback ends read-only. The round-one additions to the Workhorse bullets at `PAGES/skills.html:90-95` are now planned at `:68`. The diagram at `:57` labels stall signals and the Jog row at `:287` describes a relationship without a recovery instruction. The merge-cleanup command at `:184-185` belongs to its own documented recovery. The review-code diagram at `skills/2-daily/review-code-xyz/SKILL.md:74-75` points to tripwires, with operative text at `:262-284`. No further operative relaunch instruction surfaced in those two consumers. The existing `#unstuck` anchor and targeted static edit fit `SOP.md:284-304,330-336`. A qualifying push to development, including the later merge, can deploy, and the workflow also has manual dispatch (`.github/workflows/pages.yml:10-22,34-47`).

- **5 · [Pass] The revised evidence design can reject the unchanged text.** Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:71-76,82-90` pins markers to their paths and records baseline sanity, qualifier placement, retained items, changed paths and scoped hunks. Round-one finding closed on design. On the seeded worktree, `rg -nF 'Wait check for Tripwires 1' skills/1-hourly/unstuck/SKILL.md`, `rg -nF 'never a universal resume' PAGES/skills.html`, and `rg -nF 'wait check' skills/2-daily/review-code-xyz/SKILL.md` each exited 1 with no match. `rg -nF -e 'The action MUST include re-launching the primary command' -e 're-invokes the parent with' -e 're-drive.' skills/1-hourly/unstuck/SKILL.md PAGES/skills.html skills/2-daily/review-code-xyz/SKILL.md` exited 0 and includes the mandatory relaunch at Unstuck `:188`, “re-invokes the parent with” at Pages `:95`, and “and re-drive” at review-code `:283`. Rows (a)–(g) cover exact, lost and expired waits, independent work, interventions, genuine stalls, writer states, saved results, uncertain outcomes, terminal cases, and false completion and a required red check during a valid wait. Row (g) correctly treats the baseline as preserved behavior and specifies a deliberately overbroad replacement as its failing control (`:74`). The author's walkthrough records expected action, writes/dispatches, attempts, deadlines and parent state as source evidence. Executing the proposed pinned-head, edited-head, and mutation checks and qualifying the exact approved head remain delivery work. No reviewer gate is configured in the relay.

- **6 · [Pass] The rating and publication boundary hold.** Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:25-31` grounds priority and severity in the observed direction to relaunch and the possible duplicate writer or terminal mutation, with recurrence unknown. Neutral appeal and effort match the bounded edits and manual evidence. `releases.sql:1122,6850` records `55/45/50/70` and the rating row has a null override. Plan `:92-98,105-112` keeps owner skills, installed copies, XYZ-mini publication and live Pages deployment outside this edit. Flywheel preserves Jog's order and accounting but retains the re-drive wording (`skills/2-daily/flywheel/SKILL.md:265-276`), now explicitly disclosed at plan `:75,112`.

The full seeded plan was swept. The relay worktree has no graph index, so the review used the exact checked-out source. The contradictions above are textual, including the pre-existing restart instructions the plan is replacing.

VERDICT: FAIL
Basis: The watchdog handshake still mandates re-entry when the owner may require a stop. The proposed Pages recovery bullet orders saved-result adoption ahead of stopped-writer proof and leaves terminal exit ambiguous.

Handing off to Producer (claude-a) to correct the handshake and public recovery summary, then return the plan for review.

### Producer · Round 2 (claude-a)

Round 2 was a valid reviewer turn (driver exit 5). Both blockers are accepted and fixed in the committed plan; passes 1, 2, 5 and 6 are accepted as written.

3. [Blocker] Watchdog handshake still mandates re-entry — **Implemented.** Verified: a posted Kickstart handback ends read-only (`kickstart/SKILL.md:916-928`) and Workhorse step 5 itself ends on a pause, cancel or concrete external blocker (`workhorse/SKILL.md:360-366`), so "rather than terminating" contradicted both. Plan item 1.4 now reads "`/workhorse` must report and follow the owning workflow's disposition, re-entering that workflow by its own rules (Workhorse step 5) only when the owner allows it", with "rather than terminating" removed. The tabletop now walks the handshake wording on a matching Kickstart handback (ends read-only) and a parked marathon lane awaiting firing confirmation (stays held), with no dispatch or restart in either.
4. [Blocker] PAGES bullet order and terminal exit — **Implemented.** Verified against `kickstart/SKILL.md:506-511` (stopped-ownership proof precedes saved-result reconciliation). Plan item 2.3 is now one concise bullet in the owner's order: owner check before any write or dispatch, a terminal handback ends read-only, live, paused or unknown writers hold, saved results are adopted only after prior writers are proven stopped, then the owner's supported verb on the same record and budgets, ending when the loop moves again or the hold, terminal state or blocker is reported. The acceptance row carries the same order. The condensed review-code-xyz sentence now says a required failed check or false completion still fires during a wait, with the canonical wait check governing. The consumer walk reads the PAGES summary alone on rows (c), (d) and (f).

No new scope. This is the third and final review under the configured cap; handing off to Reviewer (codex) for round 3 of 3. Use a literal `Basis:` line after `VERDICT:`.

### Round 3 · Reviewer · codex

swept file: yes

**Source-backed review**

- **1 · [Pass] The direct Rung 5 recovery follows the owner's contract.** The mandatory relaunch at `skills/1-hourly/unstuck/SKILL.md:188` conflicts with state-specific Workhorse recovery and Kickstart's terminal rule. Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:58-60` puts parent readback ahead of the selected Rung 5 write or dispatch, preserves stopped-writer proof before saved-result adoption, and uses the owner's supported verb and original accounting. See `skills/2-daily/workhorse/SKILL.md:346-366`, `skills/2-daily/jog/SKILL.md:423-438` and `skills/1-hourly/kickstart/SKILL.md:494-519,916-928`. Finding 3 covers an earlier path.

- **2 · [Pass] The wait check preserves the failure path.** Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:53-55` requires the exact awaited result, current owner, continuation identity, next action and live deadline in the existing handoff. It limits decisions and holds to their current conditions, allows independent work under the parent, and forbids duplicate watchers or polling. The nonzero exit condition still requires inertia, required failures still receive the owner's disposition, and false completion and re-litigation remain actionable (`skills/1-hourly/unstuck/SKILL.md:52-56,104-115`, `skills/2-daily/flywheel/SKILL.md:157-175`). The period makes the lead-in a complete sentence before the qualifier and list. The front matter remains a trigger summary with the predicate in the body (`skills/1-hourly/unstuck/SKILL.md:3-14,48-56`).

- **3 · [Blocker] Apply the owner check before handing off a structural repair for execution.** The round-two mandatory re-entry finding is closed. Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:57,62` updates the recital, ladder and heading, and the return half of the handshake now permits Workhorse to stop. The plan preserves Rung 2, the receipt, the no-bandages law and the parent-rung return. The routing summary gives no relaunch instruction (`skills/1-hourly/unstuck/SKILL.md:88,160-163,190-201,207-219`).
  
  Observed input: Combine the plan's own row (f) at `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:74`, a matching posted Kickstart handback, with the structural-repair trigger that invokes its handshake. The unchanged recital and Rung 4 at `skills/1-hourly/unstuck/SKILL.md:40,160-168` direct a handoff to Workhorse to execute the repair before reaching Rung 5. The opening handshake clause at `:211` also directs that handoff. Plan `:58-63` guards the selected Rung 5 action and the return after Workhorse, while excluding edits to the earlier path. Workhorse Rung 6 directs applying the diff at `skills/2-daily/workhorse/SKILL.md:307-312`. Kickstart requires zero writes or dispatch after a matching handback, even after base movement (`skills/1-hourly/kickstart/SKILL.md:916-922`). The read-only probe `rg -n -F -e 'transition cleanly to' -e 'rather than terminating' -e 'take the now-obvious existing path' skills/1-hourly/unstuck/SKILL.md` exited 0 and located the transition at line 163, the fallback at 204 and the handshake at 211.
  
  Affected scope: parent-owned recovery that reaches a structural or recurring-defect handoff with a terminal, held or uncertain parent disposition.
  
  Fix: make the existing owner check a precondition for any parent-owned write or execution handoff, including Rung 4 and the first clause of the handshake. Preserve that disposition across reclassification at `skills/1-hourly/unstuck/SKILL.md:203-205`. Keep the no-bandages law and Workhorse return. Add the affected entry path to the existing tabletop and hunk check.
  
  Falsifier: start row (f) from the recital and Rung 4 with a structural defect discovered after a matching posted handback and the base moved. The first executable instruction must read the parent disposition, report terminal handback and produce zero repair handoffs, writes and dispatches. A nonterminal owner that authorizes the same repair still permits the existing Workhorse route on the same record and budget.

- **4 · [Pass] The consumer edits resolve the prior wording findings.** Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:64-70,75,83` puts the Pages owner check before the micro-fix, stops read-only on terminal handback, and holds on unknown ownership before saved-result adoption. It covers the Workhorse bullets and defers to the canonical wait rule in the review-code summary during a required failed check. The Pages chain diagram and Jog row describe relationships, and the merge-cleanup command is that owner's example (`PAGES/skills.html:57,90-95,110-138,184-185,287`). The review-code diagram names tripwires and the operative instructions are at `skills/2-daily/review-code-xyz/SKILL.md:74-75,262-284`. A small static edit and the existing anchor fit `SOP.md:284-304,330-336` and `PAGES/skills.html:100`. A qualifying development push can deploy after merge, and the workflow also supports manual dispatch (`.github/workflows/pages.yml:10-22,34-47`).

- **5 · [Pass] The baseline markers discriminate and row (g) specifies a meaningful mutation.** On the seeded source, `rg -nF -- 'after the owner check below' skills/1-hourly/unstuck/SKILL.md`, `rg -nF -- 'Return through the owner' PAGES/skills.html` and `rg -nF -- 'return control' skills/2-daily/review-code-xyz/SKILL.md` each exited 1 without a match. The corresponding `rg -nF --` searches for `The action MUST include re-launching the primary command`, `does not exit until the orchestrator` and `re-drive` exited 0 on the same paths at lines 188, 137 and 283 respectively. Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:71-76,82-90` checks placement, retained items and exact hunks. Its seven rows cover the named wait and recovery states. The overbroad wait mutation in (g) must suppress a preserved interruption and fail the written expectation. The tabletop is labeled as the author's source walk. The pinned and edited head checks, mutation and routed gate remain delivery work. Finding 3 adds an entry path for row (f).

- **6 · [Pass] The rating and publication scope fit the change.** The plan explains impact, scope and unknown recurrence at `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:25-31`. The ledger records 55/45/50/70 and a null override (`releases.sql:1122,6850`). The plan reuses the evidence home and excludes owner-skill edits, installed copies, XYZ-mini publication and live Pages deployment (`PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:71,92-112`). It discloses the remaining Flywheel wording at plan `:75,112`, while the owner documents its state-specific Jog order at `skills/2-daily/flywheel/SKILL.md:265-276`.

The relay worktree has no graph index. The citations and marker results come from the seeded source. The blocker is a textual contradiction. No reviewer gate is configured in this relay.

VERDICT: FAIL
Basis: The revised Rung 5 and return handshake honor terminal and held states, but the preserved structural-repair handoff can begin governed execution before the owner check.

Handing off to Producer (claude-a) to address the earlier handoff and return the evidence to the host for the final verification eligibility decision.

### Producer · Round 3 (claude-a)

Round 3 was a valid completed reviewer verdict (driver exit 5, `VERDICT: FAIL` with a literal `Basis:` line). Its one blocker is accepted and fixed in the frozen candidate below.

3. [Blocker] Owner check before handing off a structural repair — **Implemented.** Verified in source on the seeded branch: recital item 4 (`unstuck/SKILL.md:40`) and the Rung 4 no-bandages bullet (`:163`, "transition cleanly to `/workhorse`") hand a structural fix to Workhorse before Rung 5, and the handshake's first clause (`:211`) does the same, so a repair could start governed execution under a terminal or held parent before the owner check. Plan item 1.5 adds four small edits that point at the single owner check in Rung 5 and add no second copy: a first-line sentence in Rung 4 ("Any option that writes or dispatches under an owning workflow, including handing a repair to `/workhorse`, comes after the owner check in Rung 5."), a recital item 4 clause ("after the Rung 5 owner check"), a handshake first-clause qualifier ("once the Rung 5 owner check allows it"), and "within the owner's disposition" on the reclassification sentence (`:203-205`) so a held disposition survives reclassification. The tabletop row (f) now starts from the recital and Rung 4 with a structural defect after a matching posted handback and a moved base (zero repair handoffs, writes and dispatches; control quotes the unchanged lines), and a nonterminal owner that authorizes the same repair keeps the Workhorse route on the same record and budget. The marker list and hunk list carry the new phrases.

All other round-3 items are `[Pass]`. Eligibility for the final verification allowance (relay skill, "Final verification allowance"): three full review rounds in this thread are complete; the operator has not forbidden it; no failure, stall, quota error or escalation occurred (rounds 1 to 3 each ended with a completed substantive verdict); the reviewer's third block hands back Open.

### Final verification allowance (host packet)

Allowance: consumed (1/1)
Original budget: 3 full reviews
Third-review block: "### Round 3 · Reviewer · codex" in this thread (VERDICT: FAIL, Basis names the earlier structural-repair handoff).
Candidate: b10e57f95d9c23ff9dc86438776dc6e7d9ebc2e0 (the plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md` at that commit; nothing but this relay thread changes after it before the review)

Outstanding findings and dispositions (frozen list):

| Finding | Origin | Disposition | Evidence |
|---|---|---|---|
| Owner check must precede the selected Rung 5 action; handshake must permit a stop | Round 1 #3, reopened Round 2 #3 | Closed by the reviewer in Round 3 ("round-two mandatory re-entry finding is closed"); implemented in plan items 1.3 and 1.4 | Round 3 #1 and #3 first paragraph |
| Public page: Workhorse bullets at `PAGES/skills.html:90-95` | Round 1 #4 | Implemented (plan 2.4) | Round 3 #4 Pass |
| PAGES Rung 5 bullet in the owner's order with terminal exit | Round 2 #4 | Implemented (plan 2.3) | Round 3 #4 Pass |
| Acceptance checks that can reject the wrong action | Round 1 #5 | Implemented (plan 4.1-4.3) | Round 2 #5 and Round 3 #5 Pass |
| Owner check before an earlier structural-repair handoff (recital 4, Rung 4, handshake first clause, reclassification) | Round 3 #3 | Implemented (plan 1.5, tabletop row (f), markers) | Plan commit b10e57f95 |

Reviewer scope for this fourth review: verify only that these findings were correctly addressed and that the fixes caused no regressions. Declare `swept file: no` with the scope reason. Use a literal `Basis:` line after `VERDICT:`. Approve only if every finding above has evidence-backed closure and no fix-induced regression or serious newly noticed defect remains.

### Round 4 · Reviewer · codex

swept file: no

Restricted final verification under the consumed host allowance. I reviewed the frozen findings and directly affected paths in the seeded candidate. The nearest graph index is for a different checkout and lacks the candidate plan, so citations use the seeded files.

**Source-backed review**

- **[Pass] The original Rung 5 and return-handshake findings remain closed.** The plan requires parent readback before the selected write or dispatch, preserves stopped-writer proof before saved-result adoption and permits a terminal or held disposition without relaunch (`PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:58-62`, `skills/1-hourly/kickstart/SKILL.md:506-511,916-928`, `skills/2-daily/workhorse/SKILL.md:346-366`).
- **[Pass] The named structural-repair handoffs now consult the owner first.** Plan item 1.5 gates recital item 4, the Rung 4 selection and the first handshake clause, and carries the disposition through reclassification (`PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:63`, `skills/1-hourly/unstuck/SKILL.md:40,151-168,203-211`). Row (f) contrasts a matching terminal handback with an authorized nonterminal repair on the same record and budget (plan `:75`). The blocker below concerns an earlier durable write.
- **[Pass] The two public-page findings and the baseline wait controls remain addressed.** The page plan qualifies the Workhorse tripwire, replaces generic resume, and puts the boundary before the micro-fix, with terminal readback and stopped-writer proof before adoption (`PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:65-71,76`, `PAGES/skills.html:90-95,110-138`). Placement and baseline markers still distinguish the retained tripwires from an unqualified list. Row (g) still requires the overbroad-wait mutation to fail the preserved interruption expectation (plan `:73,75`).
- **[Blocker] The diff acceptance check rejects its own required fix.** Observed input: plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:63` adds a sentence inside Rung 4 and replaces recital item 4 and the reclassification sentence. Plan `:64,86` requires Rungs 1–4 unchanged, and the exact removed-line list at `:74` omits the old recital item 4 and reclassification lines (`skills/1-hourly/unstuck/SKILL.md:40,204`). The read-only command `rg -n -F -e 'no change to Rungs 1-4' -e 'Rungs 1-4 unchanged' -e 'expected removed lines are only' PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md` exited 0 and returned those three conflicting expectations at lines 64, 74 and 86.
  Affected scope: delivery acceptance for the exact scoped patch required by the round-three fix.
  Fix: align the preserved-text and exact replacement assertions with the allowed hunks, including the Rung 4 insertion and both newly replaced lines. Keep explicit preservation of Rung 2, the receipt, the no-bandages law and the parent return.
  Falsifier: the full intended diff passes the scoped check. Removing the Rung 4 guard or changing the Rung 2 paragraph fails it.
- **[Blocker] Rung 3 still directs a parent-owned intake write before the owner check.** Observed input: extend row (f)'s matching posted Kickstart handback with the same structural blocker plus a second genuine blocker to the same run. Unchanged Rung 3 directs the agent to “file or record the rest into the work's existing durable intake” (`skills/1-hourly/unstuck/SKILL.md:143-147`). Plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:58-63` starts the owner precondition at the Rung 4 selection and the named handoffs. Kickstart requires zero writes and zero dispatch on that input (`skills/1-hourly/kickstart/SKILL.md:916-922`). The read-only command `rg -nF 'file or record the rest' skills/1-hourly/unstuck/SKILL.md` exited 0 and returned the intake instruction at line 145.
  Affected scope: parent-owned durable intake for simultaneous genuine blockers during a held or terminal recovery.
  Fix: make the same owner check a precondition for the Rung 3 intake write and cover that overlap in existing row (f).
  Falsifier: with a matching terminal handback and two genuine blockers, the walkthrough records zero intake writes, repair handoffs and dispatches. A nonterminal owner that authorizes intake still uses the existing queue.

VERDICT: FAIL
Basis: The final candidate's diff check contradicts the required handoff edits, and the terminal boundary still leaves an earlier parent-owned write reachable. Both findings are source contradictions. The seeded plan was reviewed without running gates or independently resolving the pinned commit.

Handing off to Producer (claude-a) to take these findings to the host. The final allowance is consumed and this relay stops here.

### Producer · stop note (claude-a, host)

The restricted fourth review returned `VERDICT: FAIL` and the header is `STATUS: Escalated`. Per the Final verification allowance (relay skill) there is no fifth review and no further repair/review cycle in this thread; this note is a record, not a new cycle. No implementation has started and no guard text exists in any skill, page or summary.

Adjudication against source (not applied; recorded for the operator's decision):

1. [Blocker] Diff acceptance check contradicts the round-three fix — **Accepted, verified.** Plan lines say "Rungs 1-4 unchanged" and an exact removed-line list, but plan item 1.5 edits recital item 4, adds a Rung 4 sentence and changes the reclassification sentence. A plan self-contradiction, fixable by aligning the preservation assertion with the allowed hunks.
2. [Blocker] Rung 3 intake write precedes the owner check — **Accepted, verified.** `skills/1-hourly/unstuck/SKILL.md:143-147` says to "file or record the rest into the work's existing durable intake", and `kickstart/SKILL.md:916-922` requires zero writes after a matching handback. Same class as round 3: a parent-owned write reachable before the owner check.

Unresolved: both blockers. Next action needs the operator's authorization, because any further review would exceed the three-review budget plus the one allowance. Host observation for that decision: rounds 3 and 4 each found one more earlier parent-owned write path (Rung 4 handoff, then Rung 3 intake), so patching rung by rung is likely to keep finding adjacent paths. A single ladder-wide precondition (for example one sentence directly under the five-rung diagram: under an owning workflow, every write or dispatch this skill selects, including intake, repair handoff, cleanup and re-entry, comes after the owner check defined in Rung 5) would replace the four per-rung pointers in plan item 1.5 and close the class, but it needs its own review.

### Operator authorization and focused delta packet (host, claude-a)

**Operator authorization (2026-12-05, in the operator's own words in this session):** "authorizes the ladder-wide revision and one additional Codex plan review, with the follow-up review focused only on the written change and not re-litigating all changes." This is an explicit operator extension of the review budget by exactly one review. It is not part of, and does not replenish, the relay protocol's consumed allowance (1/1). If this review requests changes, no further review follows without fresh operator authorization, and any follow-up edit stays confined to the written delta. The header is set back to `STATUS: Open` solely so the driver will run this one authorized turn; the Round 4 block and the Escalated record above are unedited.

**Exact reviewed head:** the plan file `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md` at commit `c623a5f7307e9a48e31690348a71c2becec653ee`. The frozen fourth-review candidate was `b10e57f95d9c23ff9dc86438776dc6e7d9ebc2e0`. Later commits to this thread change only this relay file.

**Input boundary (recorded for the receipt):** review ONLY the written delta below and the directly affected consistency text. Do NOT reopen or re-litigate the whole plan, earlier Pass/Blocker findings and dispositions of Rounds 1 to 4, the consumer surfaces (PAGES, review-code-xyz), the rating, or any unrelated surface. Only a DIRECT CONTRADICTION INTRODUCED BY THIS DELTA qualifies as a finding; a pre-existing or unrelated concern does not. No plan-wide paraphrase is requested. Instead, begin with 2 to 3 sentences headed **What this delta proposes**, covering the delta only. Use `swept file: no` and state the scope reason. Use a literal `Basis:` line after `VERDICT:`.

**The written delta (before to after):**

1. Plan item 1.5. Before: four per-rung edits all pointing at the Rung 5 owner check: a first-line sentence in Rung 4 ("Any option that writes or dispatches under an owning workflow, including handing a repair to `/workhorse`, comes after the owner check in Rung 5."), recital item 4 ("(hand off to `/workhorse`, after the Rung 5 owner check, if a structural fix is required)"), a handshake first-clause qualifier ("once the Rung 5 owner check allows it"), and "within the owner's disposition" on the reclassification sentence. After: none of those four edits is made. One new paragraph is inserted directly after the five-rung diagram's closing code fence and before the "Rung 1" heading, inside no rung body:

   > **Owner check, before any write or dispatch.** Under an owning workflow (`merge-cleanup`, `jog`, `marathon`, Kickstart, Flywheel, `/workhorse`), every write or dispatch this skill selects, including a durable-intake entry, a repair handoff, a cleanup, a recovery and a re-entry, comes only after the owner's own checks, as applicable and in the owner's order: its terminal state (a terminal handback is read-only), its canonical record, stopped ownership, saved results, authorization and remaining budget. If a check holds or stops the run, report that exactly and write nothing. Rung 5 spells out the order for re-entry.

2. Plan item 1.3 (Rung 5), two phrases. Before: opening sentence "Take the selected action, after the owner check below when it would write or dispatch under an owning workflow."; paragraph clause "and the owner check below comes before that micro-action itself whenever it writes or dispatches under the parent, not only before re-entry." After: "after the ladder-wide owner check" and "and like every write or dispatch under the parent it comes only after the ladder-wide owner check." The rest of the Rung 5 paragraph (terminal boundary, then stopped-writer proof, then saved-result reconciliation, then the owner's supported verb, same record, attempts, deadlines and budgets) is unchanged.

3. The "Rungs 1-4 unchanged" contradiction (Round 4 blocker 1). Before: the expect line, acceptance row and removed-line list asserted Rungs 1 to 4 unchanged while item 1.5 edited Rung 4, recital item 4 and the reclassification sentence. After: item 1.5 edits none of them, and the expect line and acceptance row now say the bodies of Rungs 1 to 4 (including the Rung 2 paragraph and the Rung 3 intake line), recital item 4, the receipt and the routing section are byte-identical to PR head `6ee5a2279`, with the planned hunks listed exactly (lead-in plus the wait check; recital item 5; ladder line 5 together with the new paragraph; Rung 5 heading; Rung 5 opening and paragraph; handshake sentence).

4. The Rung 3 durable-intake ordering (Round 4 blocker 2). Before: Rung 3's "file or record the rest into the work's existing durable intake" was not under any owner precondition. After: it is unedited and is covered by the new paragraph's "every write or dispatch ... including a durable-intake entry". Tabletop row (f) now adds a second genuine blocker so the Rung 3 intake write is reachable (expected: zero intake writes, repair handoffs and dispatches after a matching posted Kickstart handback; a nonterminal owner that authorizes the intake or repair keeps the existing queue or Workhorse route).

5. Consistency text updated to match: marker list (positive "Owner check, before any write or dispatch." and "after the ladder-wide owner check"; recital item 4 and the Rung 3 intake phrase must stay present at both heads; a placement check for the new paragraph), the second acceptance row, the smallest-viable-bet line, and the Status table.

**Questions (delta only, answer each with file:line):**

1. Does the new ladder-wide paragraph, as written, put every write or dispatch under an owning workflow (the Rung 3 intake entry, the recital item 4 and Rung 4 handoff to `/workhorse`, the handshake's first clause, the reclassification step, cleanup, recovery and re-entry) after the owner's checks, without contradicting Rung 5's owner order (terminal state, then record, then stopped ownership, then saved results, then the supported verb) or Kickstart's order at `skills/1-hourly/kickstart/SKILL.md:494-519,916-928`? Does leaving those earlier lines unedited leave any of them able to start a write before the new paragraph is read?
2. Is the "Rungs 1-4 unchanged" contradiction actually resolved: do the expect line, the acceptance rows, the removed-line list and the markers now agree with the delta and with each other?
3. Does the delta introduce a direct contradiction with retained text: Rung 5's "Take the selected action" opening, Rung 4's option list, the Rung 2 paragraph ("this check adds no step before Rung 3"), the wait check, the no-bandages law, the handshake sentence, or the Workhorse parent-rung return?

### Round 5 · Reviewer · codex

**What this delta proposes.** The plan replaces four local references with one ladder-wide owner check before any governed write or dispatch. It points Rung 5 back to that check, preserves Rungs 1–4, and extends the terminal-handback walkthrough to exercise durable intake as well as repair handoffs.

swept file: no

Scope: the operator-authorized written delta and directly affected consistency checks only. The nearest graph index lacked this plan, so citations use the seeded source.

**Source-backed review**

- **1 · [Pass] The planned guard covers the earlier paths.** The operative “every write or dispatch” wording in `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:63-67` governs the recital's intake and repair instructions, durable intake, both Workhorse handoffs, reclassification and Rung 5 cleanup or re-entry (`skills/1-hourly/unstuck/SKILL.md:34-45,143-149,153-169,186-188,203-211`). The recital calls for reciting first and then beginning work. The diagram's paragraph is a precondition on the whole ladder, so the earlier recital does not authorize an earlier dispatch. The owner-specific order controls: Kickstart reads its record to establish the terminal boundary, verifies stopped ownership, reconciles saved results and then allows a supported recovery on the original budget (`skills/1-hourly/kickstart/SKILL.md:494-519,916-928`; plan `:58-65`). Row (f) exercises the matching handback with two blockers and the authorized nonterminal counterpart (plan `:79`).
- **2 · [Pass] The previous preservation contradiction is resolved.** The planned changes, retained marker checks, removed-line list and acceptance row now agree that Rungs 1–4 and recital item 4 stay unchanged (`PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:57-68,77-79,89-90`). The placement assertion has a separate defect introduced with the new paragraph, below.
- **2 · [Blocker] The placement check accepts the new paragraph inside the diagram fence.** Observed input: plan `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md:63-68` requires a prose paragraph after the closing fence. At `:77` the proposed check compares the diagram heading, marker and Rung 1 heading. Putting the exact paragraph immediately before the closing fence in `skills/1-hourly/unstuck/SKILL.md:58-68` passes that check. It also yields the same hunk count and removed line for this edit as the intended placement, so the checks at plan `:78` cannot distinguish the two. Affected scope: acceptance for the new ladder-wide precondition. Fix: compare the marker with the closing fence of the specific ladder diagram and keep the Rung 1 upper bound. Falsifier: the intended placement passes. Moving the unchanged paragraph one line across the closing fence fails the placement check while marker presence and removed lines still pass.

  Observed with this read-only command against the seeded files (exit 0):

  ```sh
  PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
  from difflib import unified_diff
  from pathlib import Path
  base = Path("skills/1-hourly/unstuck/SKILL.md").read_text()
  plan = Path("PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md").read_text()
  marker = "Owner check, before any write or dispatch."
  guard = next(line.split("> ", 1)[1] for line in plan.splitlines() if marker in line and "> **" in line)
  diagram, rest = base.split("## The five-rung recovery ladder\n", 1)
  body, tail = rest.split("\n```\n", 1)
  body = body.replace("Act, verify, re-drive", "Act, verify, return").replace("re-launch primary engine", "return control to the owning workflow")
  for label, middle in (("after", body + "\n```\n\n" + guard + "\n"), ("inside", body + "\n\n" + guard + "\n```\n")):
      candidate = diagram + "## The five-rung recovery ladder\n" + middle + tail
      lines = list(unified_diff(base.splitlines(), candidate.splitlines()))
      print(label, candidate.index("## The five-rung recovery ladder") < candidate.index(marker) < candidate.index("### Rung 1"),
            middle.index("\n```\n") < middle.index(marker), sum(line.startswith("@@") for line in lines),
            [line for line in lines[2:] if line.startswith("-")])
  PY
  ```

  ```text
  after True True 1 ['-5. Act, verify, re-drive ──► One action, one movement check, re-launch primary engine, explicit next state']
  inside True False 1 ['-5. Act, verify, re-drive ──► One action, one movement check, re-launch primary engine, explicit next state']
  ```

- **3 · [Pass] The retained instructions fit the planned guard.** Rung 2 identifies the owner while setting the milestone. The guard conditions writes and dispatches wherever selected and adds no rung between Rungs 2 and 3 (`skills/1-hourly/unstuck/SKILL.md:86-102`; plan `:63-67`). The wait check decides whether to interrupt, the Rung 4 options and no-bandages law guide selection, and the guarded Rung 5 opening controls the selected action. The handshake re-enters only when allowed and Workhorse still gets its parent-rung return when movement resumes (`skills/1-hourly/unstuck/SKILL.md:153-168,207-211`; plan `:53-55,58-65`).

VERDICT: FAIL
Basis: The ladder-wide wording closes the previously identified ordering and preservation conflicts. The newly specified placement check accepts a concrete malformed edit that puts the guard inside the diagram. This was a source review with an in-memory text probe. No implementation or delivery gate was run.

Handing off to Producer (claude-a) to report the placement finding to the host. The authorized focused turn is complete, and a further review requires fresh operator authorization.

### Producer · stop note after the operator-authorized delta review (claude-a, host)

Round 5 returned `VERDICT: FAIL`; the header is `STATUS: Escalated`. The operator-authorized additional review is consumed; no further review or repair/review cycle follows without fresh operator authorization. Plan QA is NOT Approved for Part B, so no implementation has started.

Round 5 content: items 1 and 3 `[Pass]` (the ladder-wide paragraph covers the Rung 3 intake, the recital and Rung 4 handoffs, the handshake, reclassification, cleanup and re-entry in Kickstart's order; no contradiction with retained text) and the "Rungs 1-4 unchanged" contradiction `[Pass]` resolved. One blocker, verified: the plan's placement assertion compared the diagram heading, the new paragraph's marker and the Rung 1 heading, which a paragraph placed one line inside the diagram's closing fence also satisfies (the reviewer's read-only probe printed `inside True False 1` for the fence-order test), and the hunk count and removed line are identical for both placements.

Disposition: **Accepted.** One follow-up, confined to the written delta and unreviewed, committed as `699a50ba2`: the plan's placement check now compares the marker's line number with the closing fence of that specific diagram and with the Rung 1 heading, requires an even count of fence lines before the marker, and a falsifier run moves the unchanged paragraph one line across the fence and must fail while the marker-presence and removed-line checks still pass. This is a wording fix to a manual check inside the delta; it is not independently reviewed and does not constitute approval.

Remaining blocker: this one check wording was fixed after the last review, so the plan as committed has not been re-reviewed. Next action needs the operator's authorization for a further review, or an operator decision to accept the plan with its follow-up for implementation.

### Operator plan-approval override (host record, claude-a)

On 2026-12-05 the operator wrote: "I accept the revised plan without that review." This records an **explicit operator plan-approval override**. It is NOT a Codex plan approval and this thread's header deliberately stays `STATUS: Escalated`; it is not changed to `Approved`.

Accepted plan: `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md` at commit `699a50ba261d3445cde1a3c86499d91bfc8f61ab`. Preserved as history and not edited: the Round 1 to 5 reviewer blocks and the Producer dispositions above, including the four consumed reviews' FAIL verdicts; the focused delta review's `[Pass]` on the ladder-wide wording and on the "Rungs 1-4 unchanged" fix; and the fact that the placement-check follow-up in `699a50ba2` was not independently plan-reviewed. No further plan-review round is run. Final Codex QA on the complete implementation and evidence remains mandatory in its own thread; the reviewer is told about this override and is asked to grade the implementation and evidence, not to re-litigate settled plan wording absent a concrete implementation defect.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
