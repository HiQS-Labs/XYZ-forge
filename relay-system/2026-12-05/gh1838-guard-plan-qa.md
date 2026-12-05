# RELAY · GH-1838 guard plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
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
2. Is the Wait check for Tripwires 1-3 observable and bounded: does it protect exactly a verified exact-result continuation, exclude false completion, re-litigation, required failed checks and lost/expired/mismatched continuations, avoid inviting duplicate watchers or polling, and leave Tripwire 2 (a non-zero exit) correctly handled? Is replacing the colon with a period before the list a safe edit, and is leaving the front-matter description unchanged right?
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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
