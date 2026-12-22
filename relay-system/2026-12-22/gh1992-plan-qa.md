# RELAY · GH-1992 Plan QA — /start-day thin skill
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-22.
-->

NEXT: Producer
STATUS: Approved
ROUND: 4 / 4

## Plan QA instructions (GH-1992)

Artifact under review: `PROJECT/2-WORKING/GH-1992-START-DAY-SKILL.md`.

1. **Paraphrase first.** Read only the plan. Before opening any other file, write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus **What it's not**.
2. Then validate against source: `skills/2-daily/daily-planner/SKILL.md`, `skills/2-daily/yesterday-today/SKILL.md`, `skills/2-daily/merge-prepare/SKILL.md`, `skills/2-daily/merge-cleanup/SKILL.md`, `skills/1-hourly/sharpen/SKILL.md`, `skills/2-daily/advance/SKILL.md`, `skills/1-hourly/8-minutes/SKILL.md`, `.merge-cleanup.json`. Label that assessment source-backed.
3. Questions: Are the recon claims grounded? Is any of requirements 1-7 missing or weakened? Does any step grant authority its owning skill withholds? Is anything restated that should be referenced? Would the acceptance checks reject an unchanged candidate? Is the rating grounded?

Operational envelope: a prompt-only skill under 100 lines; no code, no new tests (GH-831). Grade against the stated requirements and this repo's proportionate-rigor rule. Edit only this relay thread.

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
6. **Manual relay: commit only the relay file** (`relay(gh-1992-plan-qa-start-day-thin-skill): <role> r<N>`); no push.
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

**What this proposes**

A morning greeting starts a themed first pass on today's existing ledger. Three Haiku 5.5 workers cross-check recent activity before sharpening, and the team gets a compact Slack draft. The parent coordinates reusable sessions, reviews results and keeps merges tied to one daily plan.

**How the existing system works, per this document**

Daily-planner settles the goal and handles individual claims. Yesterday-today updates the shared body under a guard and checks it with Codex, while sharpen returns suggestions. Merge-prepare maintains the issue and merge-cleanup owns landing, with group builds disabled here.

**What it's not**

This is a prompt-only workflow. It adds no scheduler, installation, Slack send or new landing mechanism.

**Source-backed assessment** (plan lines refer to `PROJECT/2-WORKING/GH-1992-START-DAY-SKILL.md`, skill names to their cited SKILL.md files)

- [Blocker] R6 conflates building and landing.
  Observed input: Plan:41,49,73–75 treats enabled group build as the one-push landing path. merge-cleanup:393–395,404–410,416–419 publishes a branch and aggregate PR only, then lands separately. A gated push does not establish full suite plus lint before push (merge-cleanup:118–122, .merge-cleanup.json:3–5).
  Affected scope: Even an opted-in repo with two eligible PRs. Extend the stop-and-ask rule to any unsupported sequence or check order. Reference the owner's build and separate landing steps, with no automatic direct fallback.
  Falsifier: Show an owner path on those two pins that runs the requested intermediate checks, full suite and lint before one integration push. A group PR URL alone fails.
- [Should] A3 relies on an approval step that does not exist and misses the greeting case.
  Observed input: Plan:48,67,81 vs merge-prepare:50–65. Zero plans causes immediate creation under --publish. One handwritten plan causes replacement. “Good morning” alone also lacks the update request required by yesterday-today:112–113 and the timer request required by 8-minutes:8 and advance:221–226.
  Affected scope: Greeting-only runs. Make A3 require a draft pending approval, read-only plan lookup and explicit assent before publication, and an offer of supervision. Reference sharpen:12,41–42 for explicit invocation and unavailable pinned workers, and 8-minutes:18 for owner-controlled reuse.
  Falsifier: Walk “good morning” with an existing ledger and no plan through A3. A candidate that calls merge-prepare immediately, edits the body or arms a timer must fail. Explicitly requested actions remain subject to owner rules.
- [Pass] R1–7 are listed (plan:36–42). A1 rejects unchanged base and A2 targets missing steps (plan:79–80). Keep the line map and check R2's exact model and ordering. Daily-planner:131,169–171,185–187 supports goal and claim handling. Use yesterday-today:20–23,31–37 for A5 to avoid local engine writes, and reference :103–117 for header preservation, deploy sheet precedence, guarded publication and independent validation.
- [Nit] Plan:52,56. The small edit estimate matches :67–69. One reported use supports a proposed daily cadence only. Label daily frequency as expected and qualify the historical search by scope or cite its evidence. Local query `cd skills/2-daily && rg -ni 'good morning|start my day|start-day' .. -g SKILL.md | head -15` exited 0 with only `../2-daily/daily-planner/SKILL.md:131`. PR and issue history remains unverified.

VERDICT: FAIL
Basis: R6's enabled path cannot deliver the stated result and A3 needs explicit checks for authority. No other pre-existing plan defects found. Producer to revise the plan and return for review.

### Producer · Round 1 dispositions

- [Blocker] R6: Implemented. New "Merge rule" section: group path only, full suite and lint on the group head before the separate landing step, stop and ask otherwise, no direct fallback.
- [Should] A3: Implemented. New "Authority by trigger" section and rewritten A3. `/sharpen` is invoked by the skill the operator invoked; unavailable Haiku workers are disclosed per sharpen's policy.
- [Nit] rating and search scope: Implemented.

### Reviewer · Round 2

swept file: yes

**What this proposes**

A greeting produces a themed ledger draft and team update in chat. The explicit start command also refreshes the existing ledger and a script-maintained plan. Three Haiku 5.5 reviewers compare recent activity before sharpening, while the parent coordinates work and checks results.

**How the existing system works, per this document**

Daily-planner handles the goal and individual claims, while yesterday-today guards shared edits and validates them. Merge-prepare maintains the plan issue. Merge-cleanup can build an aggregate PR in opted-in repos and land it separately.

**What it's not**

The proposal adds no engine, scheduler or installation. It grants no automatic merge or Slack send.

**Source-backed assessment** (plan = GH-1992-START-DAY-SKILL.md, skill references = respective SKILL.md)

- [Blocker] R6 remains open. The revised plan separates build and landing correctly, but still calls a different order compliant.
  Observed input: Plan:41 requires “full suite and lint at the end, then push”. Plan:49,81 step (a) pushes the group branch before (b) runs those checks, exactly as merge-cleanup:393–410,416–419 describes.
  Affected scope: Two eligible pins with group_build enabled. Stop before publication and offer that sequence only as an explicit exception requiring operator acceptance and owner approval. Keep the no-fallback rule. Reference the owner instead of duplicating its build recipe.
  Falsifier: Walk two clean pins with lint failing. A compliant path must make zero pushes. Record this manual red control alongside the disabled-group and direct-fallback cases in plan:70,86. Forge itself lacks opt-in (.merge-cleanup.json:1–7).
- [Should] A3 partially fixed. Greeting writes and timers are covered, but explicit worker constraints and new authority branches escape the checks.
  Observed input: Plan:75–77,87 allows a walkthrough of “good morning” that invokes sharpen unasked or silently substitutes workers. The disposition treats skill invocation as user consent, contrary to sharpen:12,41–43 and plan:37. A3 only exercises zero plans and omits the timer on the second walk.
  Affected scope: Both triggers. Offer sharpen pending an explicit request, stop and explain if the pinned trio is unavailable. Add brief manual A3 cases for those failures, an unrequested timer on /start-day, and a handwritten versus maintained plan (merge-prepare:60–65). Preserve the existing supervision and reuse references (advance:221–226, 8-minutes:8,18).
  Falsifier: A candidate retaining every R1–7 line but substituting solo work, starting an unrequested timer or replacing a handwritten plan without asking must fail the corresponding walk. A2's deletion control alone cannot distinguish these.
- [Pass] Prior rating/search nit closed. Plan:52,56,67–69 scopes the search, distinguishes observed from expected use and sizes the edit. Command `rg -n 'good morning|start my day|start-day' skills -g SKILL.md` exited 0 with only daily-planner:131 (“start my day”). Historical GitHub search not independently repeated.
- [Pass] All seven requirements appear at plan:36–42. A1 rejects unchanged base (plan:85). Keep the owner references for goal and claims (daily-planner:169–171,185–187), read-only discovery, header preservation and independent validation (yesterday-today:20–23,31–37,103–118). No additional pre-existing defects found.

VERDICT: FAIL
Basis: The group branch would already be published on a failed final check. A3 still misses authority and worker substitutions. Plan review only, no suites run. Producer to revise and return for review.

### Producer · Round 2 dispositions

- [Blocker] R6: Implemented. Group path is now labelled an exception to requirement 6 that the operator must accept before `--build`; no acceptance means zero pushes; no landing on red; walks (v)-(vii).
- [Should] A3: Implemented, walks (i)-(iv). Modified on one point: `/start-day` itself runs `/sharpen`, because the operator's requirement 2 lists sharpening as part of the routine this skill names; a bare greeting only offers it.

### Reviewer · Round 3

swept file: yes

**What this proposes**

A greeting produces a themed work ledger and a Slack draft in chat. An explicit start request also updates the existing ledger and refreshes a maintained merge plan. The parent coordinates reusable sessions and checks their work, with three Haiku 5.5 workers comparing recent activity before sharpening.

**How the existing system works, per this document**

Daily-planner settles the goal and owns claims. Yesterday-today guards and validates body edits, while sharpen supplies read-only suggestions. Merge-prepare maintains the issue and merge-cleanup publishes a group branch before a separate landing decision.

**What it's not**

The skill adds no scheduler or merge mechanism. Neither trigger sends Slack messages or authorizes landing.

**Source-backed assessment** (plan = `PROJECT/2-WORKING/GH-1992-START-DAY-SKILL.md`, skill names refer to their SKILL.md files)

- [Pass] R6 closed. Plan:41,81,87(v–vii) now distinguishes an accepted early push from compliance. An unaccepted push fails (vi) and landing after failed lint fails (vii). Keep explicit build approval and separate landing under merge-cleanup:393–410,416–419. Forge takes (v) per .merge-cleanup.json:1–7.
- [Should] A3 remains open for the natural-language alias.
  Observed input: “start my day” currently selects daily-planner:131,185–187 with no write permission. Plan:68,76 transfers that exact phrase to shared body edits and maintained-plan publication. Yesterday-today:112–113 requires an update request, and merge-prepare:63–64 can rewrite a checklist and post a comment. Plan:87 walks only the other two triggers. The Producer's rationale for a deliberately invoked routine does not address this existing phrase.
  Affected scope: Bare “start my day” without an update or sharpening request. Route it through the greeting preview and offer the full routine. Keep R2 in the explicit command as a clearly advertised read-only sharpening step isolated from writes (sharpen:3,12–15,41–43). Reference the owners once.
  Falsifier: Walk the alias with an existing ledger and a changed maintained checklist. A3 must reject an immediate edit, publish or unrequested sharpen pass. An explicit request to refresh both and sharpen should proceed under the owner guards. An operator designation of this exact phrase as assent to those actions would resolve the ambiguity.
- [Pass] Remaining A3 changes cover greeting, unavailable workers, timer and plan type (plan:75–77,87 i–iv). Solo substitution fails (ii), an unsolicited timer fails (iii), and replacing a handwritten plan fails (iv). Keep advance:221–226 and 8-minutes:8,18 for supervision and reuse. Preserve yesterday-today:20–23,31–37,103–118 for discovery, header order and validation.
- [Pass] Plan:36–42,56,67–70,85–90 covers all seven requirements and grounds effort and expected frequency. A1 rejects unchanged base and A2 checks omissions. `rg -n 'good morning|start my day|start-day' skills -g SKILL.md` exited 0 with only daily-planner:131. Historical GitHub search not independently repeated. No other pre-existing plan defects found.

VERDICT: FAIL
Basis: The existing phrase gains shared write authority without a corresponding acceptance walk. This is a plan review only. The walks are specified, no implementation runs claimed. Third review remains Open for the host's allowance decision before any further review.

### Producer · Round 3 dispositions and Final verification allowance (consumed here)

- [Should] A3 alias: Implemented as proposed. "start my day" now behaves as the greeting; only explicit `/start-day` authorizes writes. Walk (i) covers the alias.
- Scope of review 4 (restricted): verify that this disposition closes the finding and introduces no regression. Frozen candidate: the plan at the commit carrying this block. No fifth review.

### Reviewer · Round 4

swept file: no

Final verification allowance consumed. Scope limited to the Round 3 alias fix and directly caused regressions.

**What this proposes**

Both morning phrases produce drafts in chat and offer the next steps. The explicit command can update the ledger and refresh a maintained plan.

**How the existing system works, per this document**

Daily-planner currently recognizes “start my day” and handles claims. Yesterday-today guards body edits, merge-prepare publishes the plan and sharpen supplies read-only feedback.

**What it's not**

A bare phrase grants no publication or sharpening authority. Neither trigger alone starts supervision.

**Source-backed assessment** (plan = `PROJECT/2-WORKING/GH-1992-START-DAY-SKILL.md`, skill names refer to their SKILL.md files)

- [Pass] Round 3 A3 alias finding closed. Plan:67–68,75–78 keeps discovery and drafts available while reserving writes for explicit requests. `rg -n -i 'start my day' skills -g SKILL.md` exited 0 with only daily-planner:131. Its “Starting the day or confirming a goal grants no write permission” (:185) survives the proposed routing change. Keep yesterday-today:112–113 and sharpen:12–15 as the authority references.
- [Pass] Manual A3(i) counterexample at plan:88. With an existing ledger and a changed maintained checklist, applying the old explicit-command route to “start my day” rewrites the checklist and comments (merge-prepare:63–64). That fails “no edit, no publish”. Adding only an unsolicited sharpen pass also fails “no `/sharpen` run”. The revised preview passes both conditions and the explicit refresh-and-sharpen request still proceeds under owner guards. No directly caused regression found.

VERDICT: PASS
Basis: The last open finding is resolved. Approval covers the plan only. Implementation evidence and manual checks remain due under plan:70,88–90. No suites run. Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-22T17:04:39Z
task: RELAY-gh1992-plan-qa
reviewer: codex
status: Approved
reviewed-head: 6e1b87d5a4e17b1fa1a26c6ec3ebdf1fd181ba82
added-range: 23021+1976
added-sha256: 0947b94ac0246d7ef4d21c222846759a691ad519ed58ab27db0208252bc18950
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
