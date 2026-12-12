# RELAY · GH-1903 plan QA: driver-enforced Slow Path hold clearing
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Producer
STATUS: Approved
ROUND: 4 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1903-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1903-MERGE-CLEANUP-DRIVER-HOLD-CLEARING.md` (a PLAN; no code is written yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the plan, if built as written, delivers the four checkboxes of the issue below
  without weakening the driver's existing hold veto, and each acceptance check would fail on an
  unchanged driver.

### Step 1 — paraphrase first (before opening any other file)
Read ONLY the plan. Then write, at the top of your block, 2–5 sentences under each of
**What this proposes** and **How the existing system works, per this document**, and a short
**What it's not**. Label inference as inference. Record that these were written from the plan alone.

### Step 2 — source-backed review
Then read the requirements and the source, and label this part "source-backed".

Requirements (issue #1903, verbatim outcome list):
1. Add `reviewDecision` to the fresh PR read and refuse to land on a standing `CHANGES_REQUESTED`.
2. Add a way to disable the in-process ledger repair for a held Slow Path PR (the `--no-b1` idea), or show it is not needed.
3. Have the driver verify the SHA-bound receipt against the live head and clear the hold as part of the landing itself, so an interruption cannot leave the PR unheld.
4. Update the Slow Path section of `SKILL.md` to allow hold clearing only through that driver path.
Constraints: no LLM calls in the driver; no new test files (`AGENTS.md`, GH-831).

Source to read:
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`refresh_pr` :700, `hold_label` :781, `_final_eligibility_veto` :2487, `_land_prs_loop` :2573–3140, `execute_pr_merge` :646, `group_eligibility_problem` :3341, CLI flags :3852–3900)
- `skills/2-daily/merge-cleanup/SKILL.md` lines 59–86 (Slow Path section)
- `test/gh436-merge-cleanup.py` (`_drive_phase5`, tests at :1392 and :1406), `test/gh534_phase_c_tests.py` (`TestParityGuard`)

Operational envelope: a local, single-operator CLI that lands PRs through `git` and `gh`. Grade
against the stated requirements and commensurate complexity; challenge machinery the requirements do
not need. Do not ask for new test files.

Questions:
1. Is every recon claim in the plan true at the cited lines? Name any that is wrong.
2. Does any path in `_land_prs_loop` reach `execute_pr_merge` or `land_via_local_merge` for a flagged PR without passing the plan's receipt and sole-hold checks at BOTH veto sites? Trace it.
3. Plan step 6 merges with the label on and removes it after `MERGED`. Is there any interruption point that leaves an OPEN PR without its hold? Is there a simpler safe form?
4. Plan step 5 hands a conflicting flagged PR off instead of repairing. Does any other code path push a new head to a flagged PR's branch?
5. Plan step 1 applies the `CHANGES_REQUESTED` refusal to every PR. Does that break an existing test or documented flow? Should it be exit 3 or an expected skip?
6. For each acceptance check A1–A7: what does an unchanged driver do, and would the check observe the difference? Which check is admission only?
7. Is anything in the plan more machinery than the four requirements need, or is a requirement missing?

Cite `file:line` wherever you disagree. Set `STATUS: Approved` only if the plan is safe to build as written.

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

**What this proposes**

The plan adds an opt-in, SHA-pinned Slow Path landing where the driver checks a receipt and the live hold state twice. It adds a standing review veto for every landing and sends a flagged conflict to handoff. The driver keeps the hold on through the merge and removes it after observing the landing.

**How the existing system works, per this document**

The driver refreshes PR eligibility before preparation and again before merge. It currently vetoes holds at both sites and may repair a ledger conflict in overlay mode, pushing a new head and updating the pin. The Slow Path recipe currently ends in a human handoff.

**What it's not**

Receipt authorship, review quality, and group-building behavior are outside the proposed change.

These summaries were written from the plan alone.

swept file: yes

**Source-backed review**

VERDICT: FAIL

Basis: The merge-then-clear ordering is sound, but the proposed predicates can waive a separate hold and accept a receipt for the wrong head. The acceptance table also leaves the final receipt/hold veto and confirmed-merge boundary unproven. This was a whole-plan sweep with exact worktree source reads. The nearest graph was the main Forge index (generation 2026-12-12T19:47:18Z), with no recorded gap on the Python, skill and test paths. The seed plan was absent from that index, so I read it directly. Runtime tests were not run in the linked worktree.

For compact citations, `plan` is `PROJECT/2-WORKING/GH-1903-MERGE-CLEANUP-DRIVER-HOLD-CLEARING.md`, `driver` is `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, and `skill` is `skills/2-daily/merge-cleanup/SKILL.md`.

- [Blocker] Waive exactly one canonical `hold: slow-path` label. Use the existing hold-token and title rules to refuse every other veto at either snapshot. **Observed input:** `plan:131-134` admits `["hold: slow-path", "hold: slow-path human signoff"]` and `["blocked: slow-path"]`. Both contain only hold labels with the specified substring, while `driver:69,781-792` vetoes them and `skill:65,81` preserves explicit human holds and requires the canonical hold. Read-only plan predicate probe: `python3 -c 'from pathlib import Path; p=Path("PROJECT/2-WORKING/GH-1903-MERGE-CLEANUP-DRIVER-HOLD-CLEARING.md"); s=p.read_text(); assert "every hold-token label" in s; print([all("slow-path" in n for n in labels) for labels in [["blocked: slow-path"], ["hold: slow-path", "hold: slow-path human signoff"]]])'` → exit 0, `[True, True]`. The plan's post-merge edit also selects only one label, so allowing multiple such labels leaves an ambiguous removal target. **Affected scope:** flagged PRs whose veto labels include the substring but whose sole authorized hold is absent or accompanied by another veto. **Falsifier:** both lists must refuse without a merge or label write, as must `hold: slow-path` plus a title `DNM: human signoff`. The sole canonical label and ordinary title must admit a valid receipt. Add these inputs to A3, including a second veto introduced at final refresh.
- [Blocker] Match the receipt's declared head, with a canonical marker at the start and a dedicated full-SHA line that the recipe emits. Keep this a minimal two-field check. **Observed input:** a comment with lines `SHA-Bound Slow Path Receipt`, `Head SHA: bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb`, `Previously reviewed: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` passes the two containment predicates in `plan:124-129` for head `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`. That contradicts `skill:78-79` and the plan's own A2 (`plan:165`). A quoted template or SHA in an evidence URL has the same ambiguity. **Affected scope:** receipt-shaped comments mentioning more than one head, quoted examples, or malformed head fields. **Falsifier:** under head `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`, that comment alone must refuse, and a canonical comment declaring that exact head must admit. Exercise the stale case both initially and after a valid initial receipt is removed or replaced in the final scripted read.
- [Blocker] Make the acceptance table discriminate the changed decisions. **Observed input:** the universal claim at `plan:160` conflicts with identical result cells in A2/A3/A6/A7 (`plan:165-170`), and A5's baseline contradicts the pre-B1 hold `continue` at `driver:2673-2681,2755-2811`. A1 observes only ordering after the merge **call** although step 6 requires positive MERGED evidence (`plan:143-146,164`). The proposed seam stubs prepare as clean, stubs the merge helper to succeed, and raises on unexpected GitHub calls (`test/gh436-merge-cleanup.py:491-502,514-521`). **Affected scope:** the promised red controls for receipt/hold admission, both final vetoes, B1 bypass, and post-confirmation removal. **Falsifier:** run against the old loop with parsed arguments supplied at the loop seam, or mutate the specific predicate at the planned implementation seam, so the witness fails on the decision instead of argparse. Stub comments/edit at the GitHub seam and use a shared action trace. Require no label edit on unsuccessful/unconfirmed merge, and exactly one after confirmed success. Force `merge_rc != 0` in overlay mode with a qualifying receipt and observe handoff, no reservation and no resolver call. Use the existing suite or recorded manual controls, with provenance.
  - A1: old loop skips the held PR. The positive case distinguishes it if it reaches the loop. Add both merge rungs or remove the flagged local rung explicitly. Include the late refusal cases and confirmation ordering.
  - A2: old loop skips even with a good receipt. Pair bad and good receipt inputs and assert the receipt refusal reason/read. A final-only bad receipt should turn red if that veto is disabled.
  - A3: old loop skips the hold combination. Pair sole canonical hold with added veto and assert the specific refusal, including a final-only added veto.
  - A4: old loop ignores the supplied decision and reaches merge with otherwise green, pinned input (`driver:2487-2492,3031-3116`). The final-only refusal differentiates it. Also witness initial refusal before preparation. If the flag is present, give that case a valid receipt so the hold cannot mask the review veto.
  - A5: old loop skips before it sees the conflict. A handoff reason distinguishes the old skip, but “resolver not called” alone passes both. Witness the new B1 decision by allowing receipt admission then disabling the bypass under the same conflicting input.
  - A6: old loop already passes `test/gh436-merge-cleanup.py:1392-1418`. Keep as preservation coverage. A6's second fixture uses a late **title** marker, despite the test name.
  - A7: admission/doc compatibility only. Both suites already pass on the old tree as proposed. `test/gh534_phase_c_tests.py:592-607` resolves test pins only for `REQUIRED_CAPABILITIES` in that module's globals, and reads options only from its dedicated options line. Adding a row that points to a class owned by gh436 does not itself give a checked pin. Either make the advertised pin discoverable by that guard or describe A7 as existing doc coverage. A short-SHA CLI refusal is admission-only too unless it asserts the new specific parse diagnostic rather than an unknown option.
- [Should] Align the skill with the human routes and identify the exits that require human review instead of the repair ladder. **Observed input:** `plan:149-155` replaces step 6's last bullet and step 7, while the retained `skill:66` still instructs the human to clear a held PR and then land it; `skill:61` still describes a blanket driver skip. The proposed explicit `changes requested` exit 3 and flagged overlay conflict handoff (`plan:115-120,138-142`) have no repair reservation, while `skill:576-581,663,783-792` routes exit 3 into a ladder whose starting input is a repair record. **Affected scope:** human handoffs from the Slow Path, any otherwise eligible open PR refused for a standing review, and flagged conflicts handed off before B1. **Falsifier:** walk a human-baseline receipt, standing Changes Requested and a flagged overlay conflict through the revised skill. Human approval remains required where specified. Only the driver clears an open Slow Path hold as part of landing, a standing review goes to the human review path, and a conflict that later receives a new head requires review, new receipt and a fresh pin before landing. Scope the post-merge warning's manual fallback to a PR already confirmed MERGED.
- [Should] Clarify the scope of “every PR” in step 1. **Observed input:** a group-build member with the correct pin, open against the integration base, no hold and `reviewDecision: CHANGES_REQUESTED` passes the predicate at `driver:3341-3354,3471-3485`. Its commit goes into the aggregate (`driver:3695-3704`); the documented supported paths publish directly or via an aggregate PR (`skill:488-497`). The aggregate's review decision does not express the original member's decision. This is a source contradiction with the unqualified reach at `plan:115-120`. **Affected scope:** only group members, outside the normal per-PR landing loop. **Falsifier:** either narrow the plan's claim explicitly to actual PRs evaluated by the direct driver and state the separate group-policy boundary, or, if the issue includes group members, show where the member above is refused before the group publishes. Keep the existing group hold veto either way.
- [Nit] Correct recon and keep the design small. `driver:2811` resolves locally, `driver:2846-2854` validates and pushes, and `driver:2973-3004` re-pins only after checks and base/head revalidation. The merge helper adds `--match-head-commit` only when a match head is present (`driver:663-666`); the ordinary landing loop supplies it (`driver:3110-3115`). The late case at `test/gh436-merge-cleanup.py:1406-1418` uses a title marker. The cited freshness fields, initial/final veto, pin, standalone handoff, group veto, local rung and retarget command otherwise match the seed source. `plan:76-77` should label hosted routing untraced without claiming inspection of a future flag. Keep a single opt-in and shared eligibility logic. The scoped conflict handoff removes the need for a separate global B1 switch or new receipt storage. Tie the dry-run message to the existing would-land branches, since `driver:2958-2970,3006-3030` can predict no landing even after receipt acceptance.
- [Pass] Both execute paths are downstream of the initial eligibility check (`driver:2660-2684`), then final fresh eligibility and pin/base checks (`driver:3031-3064`), then the split (`driver:3083-3115`). No ordinary loop branch jumps around either check. The final veto must handle flagged/no-hold explicitly, as step 4 says, not invoke the waiver only when `hold_label(live)` is truthy. Ensure `changes requested` has its own outcome branch rather than falling into existing `hold:` handling at `driver:3035-3049`. Exit 3 fits an otherwise eligible PR requiring human action and blocks hard dependents (`driver:2638-2649,3211-3235`). Preserve existing skip outcomes for default draft/hold rows. Neither supplied hold test sets a review decision (`test/gh436-merge-cleanup.py:1388-1418`).
- [Pass] Retain merge with the hold attached, then one removal after positive confirmation on the common success path. The direct helper requires MERGED with an OID and a matching pin (`driver:669-697,209-212`); the local rung requires MERGED at the pinned head, expected base and candidate (`driver:1440-1451`). Both reach `driver:3116` only on success. An unsuccessful or interrupted landing can leave an open held PR or a merged held PR. The ordering has no open-unheld state caused by this driver and needs no recovery state machine. Record the merge outcome before the best-effort edit, consistent with `driver:2495-2504,3116-3117`. The only push to the current PR's head in the normal loop is B1 (`driver:2811,2854,1351-1375`), which the flag bypasses. The local rung and reconcile push the integration ref (`driver:1428-1429,2253`), and stacked retarget changes the PR base via `pr edit --base` (`driver:765-777`). This is a per-PR guarantee; a separate writer or another PR sharing the same source ref can move the head, which the existing pin checks reject.

The whole-plan sweep found the existing skill's generic exit-3 ladder mismatch for this new reason and the distinct aggregate path above. The remaining preparation, gating and reconciliation behavior stays outside the proposed change. The live review/hold veto is a snapshot before publication, consistent with the existing read-versus-publication boundary in `skill:84,331`. No claim is made that a separate external edit is serialized with a GitHub merge.

### Producer · Round 2

Plan revised in the same commit as this block. Dispositions for every round-1 finding:

- [Blocker] sole canonical hold: **Implemented.** Plan step 4 now requires the PR's hold-token labels to be exactly one label equal to `hold: slow-path` (lowercased, stripped) and no title marker; `blocked: slow-path`, `hold: slow-path human signoff`, any second veto and a title `DNM` all refuse. The check is one shared helper called at both veto sites for a flagged PR whether or not `hold_label` is truthy. The label edit names that one canonical label. Inputs added as A3/A3b, including a second veto arriving only at the final refresh.
- [Blocker] receipt declares its head: **Implemented.** Plan step 3 now requires the marker as the comment's first non-blank line and exactly one dedicated `Head SHA: <40 hex>` line equal to the pin; a comment that mentions the pin elsewhere or declares another head does not count. The skill's receipt format gains that line (step 7). A2 uses your exact stale comment; A2b removes a valid receipt before the final read.
- [Blocker] acceptance table: **Implemented.** Table rewritten row by row with the unchanged-loop behaviour for the same input; A5's baseline corrected to "hold skip"; A1 asserts one removal after a confirmed merge and A1b none after an unconfirmed one; flag supplied as parsed arguments at the loop seam, comments/edits stubbed at `_gh`, one ordered action trace; red controls are the old loop (A1, A3b, A4, A4b) plus three single-predicate mutations (A2b, A3, A5). A6 labelled preservation, A7 labelled admission/doc compatibility; the capability row is described as documentation, not a checked pin. Short-SHA smoke asserts the specific message.
- [Should] skill alignment and exits: **Implemented.** Step 7 now covers `SKILL.md:61`, the human routes at `:65-66` (human approval kept; the human lands through the flagged command, nobody removes an open PR's hold by hand), the `changes requested` exit (to the requesting human, not the repair ladder), the flagged conflict handoff (new head, new review, new receipt, fresh pin), and limits the manual label fallback to a PR already confirmed MERGED.
- [Should] scope of "every PR": **Implemented by narrowing.** Step 1 now says every PR the direct landing loop evaluates and states the group-build boundary; group policy is unchanged and out of the issue's scope.
- [Nit] recon corrections: **Implemented.** B1 resolve/validate-push/re-pin lines, conditional `--match-head-commit`, the title-marker test, the hosted path labelled untraced, dry-run line tied to the existing would-land branch.
- [Pass] both veto sites / separate `changes requested` branch: **Adopted** into steps 1 and 4.
- [Pass] merge-then-clear: **Adopted**; step 6 orders the edit after `_record_merge_outcome`.
- Your A1 note (both rungs or remove the flagged local rung): **Implemented by removal.** Step 5 hands a flagged PR that reads `CONFLICTING` at final eligibility off instead of entering `land_via_local_merge`, so the flagged path has one landing rung.

Handing off to Reviewer: re-review the revised plan.

### Reviewer · Round 2

**What this proposes**

An explicit full-SHA opt-in lets the driver land a PR carrying the sole canonical Slow Path hold after checking the live head and receipt at both veto sites. The driver refuses a standing Changes Requested in the direct landing loop, hands off flagged conflicts, and removes the hold only after recording a confirmed landing.  [Unverified — no citation]

**How the existing system works, per this document**

The direct loop refreshes eligibility before preparing the PR and again before merging, and it normally skips on any hold or title veto. An overlay conflict can enter B1, which may push a repaired head and later re-pin it. The existing Slow Path recipe stops at human handoff.

**What it's not**

Receipt authorship, review quality, and group-build policy remain outside this driver change.

These summaries were written from the plan alone.

swept file: yes

**Source-backed review**

VERDICT: FAIL

Basis: The canonical hold and pinned merge order are now sound. The flagged refusal can still return a completed run for an open PR, the dry run can promise a landing rung execute refuses, and the acceptance controls do not yet isolate the post-confirmation edit and final conflict decisions. Reviewed the whole plan against exact worktree source. Forge graph generation was 2026-12-12T19:47:18Z, with no recorded coverage gap for the driver, skill, or two test files. The plan was missing from that graph and the call trace was unavailable under the tool approval policy, so I traced the local source. Runtime tests were not run in this worktree.

Citations below use `plan` for `PROJECT/2-WORKING/GH-1903-MERGE-CLEANUP-DRIVER-HOLD-CLEARING.md`, `driver` for `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, and `skill` for `skills/2-daily/merge-cleanup/SKILL.md`.

- [Blocker] Give an explicitly flagged refusal a non-success outcome. **Observed input:** single selected open PR, correct pin, sole `hold: slow-path`, and a stale receipt (A2) or a valid receipt removed before the final read (A2b). `plan:149-152` mandates the existing `hold: ` skip outcome. `driver:3219-3237` discards that entry and returns 0. With a clean single-PR run and no prior QA debt, `driver:4444-4468,4498-4515,4545-4546` continues into execute teardown/pruning and reports completion although the PR is still OPEN. That conflicts with the recipe's completion contract at `plan:170-176` and the evidence rule at `skill:641-648`. **Affected scope:** a receipt/sole-hold check refuses an explicitly opted-in PR at either snapshot, including a missing hold. **Falsifier:** A2 and A2b log the specific refusal, do no merge or label edit, and return 3 without entering Phase 6. Route the reason to receipt/hold revalidation in the skill. An ordinary unflagged hold keeps the existing expected skip.
- [Should] Make the flagged dry-run and execute conflict rules agree. **Observed input:** valid receipt, sole hold, merge strategy, clean local prep, green checks, and fresh `mergeable=CONFLICTING`. `driver:3006-3030` advertises the local rung and continues before the final refresh. It can even mark the source branch as a previewed parent for a stacked child. `plan:156-166` forbids this rung on execute but ties the new dry-run message to the existing would-land branch that advertises it. Also, `driver:2958-2962,3006-3008` can print both “would not merge it yet” and “Would merge” for pending checks on a mergeable PR. **Affected scope:** flagged previews that reach the post-check decision, and flagged final CONFLICTING for any strategy. **Falsifier:** a flagged CONFLICTING preview reports handoff and does not record a previewed parent. A flagged MERGEABLE preview with pending checks makes the forecast conditional. A flagged execute case scripted MERGEABLE initially and CONFLICTING only at final refresh returns handoff before the strategy guard at `driver:3067-3072`, with neither rung nor a label edit. Witness that last decision with merge strategy so removing the flagged-rung guard calls the local rung.
- [Should] Make A1b reach and falsify the post-confirmation decision. **Observed input:** `plan:189` asserts only “no label edit,” which passes if the loop never calls the merge helper. The red-control list at `plan:201-205` omits moving the edit before confirmation. The existing seam returns success unconditionally at `test/gh436-merge-cleanup.py:519-521`, while the production helper verifies MERGED with a matching head and OID at `driver:669-697`. **Affected scope:** an admitted flagged PR with a failed or unconfirmed merge. **Falsifier:** A1b observes the helper called once, `(False, "")` returned, exit 2 and zero edits; moving the edit before the helper's success check turns A1b red. In A1 use the same trace to observe confirmation and outcome recording before the single edit. The existing helper test covers matching versus moved-head confirmation at `test/gh436-merge-cleanup.py:1676-1690`.
- [Should] Make the receipt marker a complete normalized line. **Observed input:** the two lines `SHA-Bound Slow Path Receipt (TEMPLATE — not issued)` and `Head SHA: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` satisfy both predicates at `plan:135-140` for head `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`, while the same paragraph excludes a template. **Affected scope:** receipt-shaped comments whose first line starts with the marker but has trailing text. **Falsifier:** that input alone refuses, and the same SHA with an exact plain marker or the recipe's Markdown heading succeeds. The marker and dedicated SHA line still suffice.
- [Pass] The round-1 sole-hold fix now rejects the named label/title combinations at both snapshots, and a SHA quoted elsewhere cannot satisfy the dedicated head field. The separate group-policy boundary, human routes, and scoped conflict handoff are in the revised plan (`plan:122-158,167-177`). Make the exit-3 exceptions visible in the Drive loop and wrapper table too, which currently route generic exit 3 to the repair ladder (`skill:576-581,657-665,783-785`). Exit 3 fits for a standing review requiring human action. The existing hold tests supply no review decision (`test/gh436-merge-cleanup.py:1386-1418`).
- [Pass] Both publication rungs are downstream of initial eligibility, then final eligibility, pin and base validation (`driver:2660-2684,3031-3064,3083-3115`). The flagged path disables the local rung. B1 is the only same-PR source-ref push in this loop (`driver:2798-2811,2846-2854,1351-1375`); local publication and reconcile push integration, and stacked retarget edits the base (`driver:1428-1429,2253,765-777`). An independently moved head still fails the pin. Keeping the hold attached through the verified merge and editing after outcome recording is the simple interruption-safe order. A stop can leave a merged held PR for cleanup, or an open held PR, under the driver's own operations (`plan:159-163`, `driver:3110-3117`).
- [Pass] Acceptance baselines now distinguish A1, A3b and A4/A4b from the old loop. Old A2/A2b/A3/A4c/A5 stop at its hold veto, so use the specific refusal reason in A2/A4c/A5 and the targeted mutations in A2b/A3/A5. For a separate final-hold witness, bypass that final hold predicate while keeping the initial predicate and both receipt reads valid, so the late-only A3 case turns red. A6 preserves the legacy holds and A7 is document admission only. Parse diagnostics also establish CLI admission (`plan:178-209`, `driver:2673-2681,3031-3115`, `test/gh534_phase_c_tests.py:592-607,907-921`).
- [Nit] Recon's merge, refresh, hold matcher, pins, repair phases, group eligibility, and test-seam citations agree with the worktree (`driver:646-713,781-792,2711-2717,2745-2811,2846-2854,2973-3004,3053-3060,3341-3354`, `test/gh436-merge-cleanup.py:491-521`). The pre-existing all-rows claim in `skill:799` overstates the actual parity guard at `test/gh534_phase_c_tests.py:592-607`. If adding a documentation-only row as planned, identify it as such. The sweep found no other in-scope defect in the named recon claims. The plan needs one opt-in and shared eligibility checks, with no separate B1 flag or new subsystem.

Handing off to Producer to revise the flagged outcomes, dry-run and final-conflict flow, and acceptance controls.

### Producer · Round 3

Plan revised in the same commit as this block. Dispositions for every open finding:

- [Blocker] flagged refusal must not be a success: **Implemented.** Step 4: a receipt/sole-hold problem on an explicitly flagged PR is recorded as `failed[p] = "slow-path receipt: <why>"` (no `hold:` prefix), blocks hard dependents and exits 3 with no merge, no label edit and no completed-run teardown; an unflagged hold keeps the expected skip. A2, A2b and A3b now assert exit 3; step 7 routes the reason to receipt and hold revalidation.
- [Should] dry-run and execute conflict rules agree: **Implemented.** Step 5: a flagged `CONFLICTING` PR is handed off under every strategy, on execute before the strategy guard at `:3067-3072`, and in the dry run at `:3006-3030` with no `landing_heads` entry. Step 6: the would-land line is only for flagged `MERGEABLE`, conditional when checks are pending. New rows A5b (MERGEABLE then CONFLICTING at final, merge strategy, neither rung, no edit) and A5c (dry run); mutation "flagged local-rung guard removed" turns A5b red.
- [Should] A1b reaches the post-confirmation decision: **Implemented.** A1b asserts the helper called once, `(False, "")`, exit 2, zero edits; A1's trace shows the confirmed result and outcome recording before the single edit; mutation "edit moved before the success check" turns A1b red.
- [Should] marker is a complete line: **Implemented.** Step 3(a): after removing leading `#` and surrounding spaces and `*`, the first non-blank line must equal `SHA-Bound Slow Path Receipt`. Your template input is in A2; the plain line and the Markdown heading are the paired positives.
- [Pass] exit-3 exceptions visible in the Drive loop and wrapper table: **Implemented** in step 7 (`:576-581`, `:657-665`, `:783-785`), keeping the guarded Drive loop phrases.
- [Pass] separate final-hold witness: **Implemented** as a mutation (final hold predicate bypassed, initial intact) on A3's late-only case.
- [Nit] documentation-only capability row: **Implemented**; step 7 marks it as documentation, not a checked pin. The pre-existing overstatement at `skill:799` is left as found: it is outside this issue's four requirements.

Handing off to Reviewer: re-review the revised plan.

### Reviewer · Round 3

**What this proposes**

An explicit full-head-SHA flag lets the driver land a PR carrying the sole canonical Slow Path hold after checking the receipt and live eligibility. The direct driver refuses a standing Changes Requested, hands off flagged conflicts before repair, and removes the label after recording the confirmed merge.  [Unverified — no citation]

**How the existing system works, per this document**

The direct driver reads the PR before preparation and again before publishing, with a hold veto and head-pin checks. Overlay mode can repair a ledger conflict and push a new head. The current Slow Path recipe hands the receipt to a human for landing.

**What it's not**

Receipt authorship and the substance of the review remain the responsibility of the recipe and repository policy.

These summaries were written from the plan alone.

swept file: yes

**Source-backed review**

VERDICT: FAIL

Basis: The final execution veto and post-confirmation label ordering are sound as specified. The plan still lets the dry run authorize a different head from the receipt after mergeability polling replaces the first snapshot. I read the whole plan and checked the seeded source. The nearest Forge graph was generation 2026-12-12T19:47:18Z with no recorded gap on the driver, skill and test paths. The plan was missing from that index and graph tracing was unavailable under the approval policy, so I used the worktree source to trace the loop. No fixtures, gates, or live GitHub probes ran.

Citations below use `plan` for `PROJECT/2-WORKING/GH-1903-MERGE-CLEANUP-DRIVER-HOLD-CLEARING.md`, `driver` for `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, and `skill` for `skills/2-daily/merge-cleanup/SKILL.md`.

- [Blocker] Apply flagged admission to the snapshot actually used for preparation and preview. **Observed input:** dry-run PR #7 starts with `mergeable=UNKNOWN`, sole `hold: slow-path`, head `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`, and a valid receipt for that pinned head. The scripted next refresh returns `MERGEABLE` at `bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb`, with green checks and clean preparation. The first gate specified by `plan:51-54,144-155` accepts A; `driver:2466-2474,2694-2720` replaces that snapshot and prepares B. The CLI leaves `args._pins` unset for the dry run (`driver:3980-3983,4043-4053`), and the dry branch prints would-merge and records B as a previewed parent before the final veto (`driver:3006-3035`). This contradicts the live-head-equals-receipt predicate and pinned preview promised by `plan:145-148,170-173`. Read-only locator `rg -n 'info = _await_mergeable|info = refresh_pr_with_retry\(p_num|if pinned is not None and info|get\("mergeable"\) != "CONFLICTING"|landing_heads\[pr\["headRefName"\]\]|args\._pins = None|if merging:|args\._pins = verify_selection' skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` exited 0 and located the poll refresh at 2473, first refresh at 2660, snapshot replacement at 2694, conditional pin at 2712, preview parent at 3029, and pin initialization/assignment at 3981/4052. **Affected scope:** any fresh snapshot substituted by the initial mergeability poll before landing preparation. **Falsifier:** reapply the relevant initial vetoes when the poll refreshes the snapshot, using the flag's own pin in the dry run. Script UNKNOWN at A followed by MERGEABLE at B and expect the flagged refusal, no landing prep, no would-land line and no previewed parent. The same input with A unchanged and a current receipt should preview. A same-head poll carrying a new second veto or `CHANGES_REQUESTED` must also take its respective refusal before prep. Bypassing the post-poll recheck should turn the witness red. The existing `refresh_values` seam permits this without a network probe (`test/gh436-merge-cleanup.py:507-521`).

- [Should] Make the pending-check forecast conditional as a whole, and cover unreadable checks. **Observed input:** flagged, valid receipt, sole hold, clean prep, `MERGEABLE` with `checks="pending"` or `checks="unknown"`. `driver:1104-1118,2958-2970,3006-3008` reports that execute would not merge it yet and then prints unconditional would-merge. `plan:170-173` qualifies only the added receipt line for pending, and A5c covers only CONFLICTING (`plan:209`). **Affected scope:** flagged dry-run forecasts with otherwise clean mergeability and non-green check states that reach the preview branch. **Falsifier:** replace the flagged path's generic would-merge text with one forecast. Pending can forecast landing once checks pass. Unknown should defer the forecast until the result is readable and green. Neither input should print an unconditional would-merge. The green control still predicts the pinned landing.

- [Should] Align the Phase 5 eligibility summary with the Slow Path section. **Observed input:** a documented flagged command with a sole canonical hold and current receipt takes the admission branch at `plan:144-155,174-187`, while the retained Phase 5 rule at `skill:517` says any hold label skips the PR. **Affected scope:** callers reading the Phase 5 rule to decide whether a held PR may enter the driver. **Falsifier:** both sections give the same outcome for the valid flagged command and the same default skip for the command without the flag. Point the summary to the Slow Path rules so it needs no second copy of the receipt predicates.

- [Pass] The round-2 receipt marker, refusal exit, and confirmed-merge checks are addressed. The template suffix fails the complete marker line (`plan:135-143,200`). The named receipt refusal stays in the exit-3 failure map, which blocks hard dependents and prevents Phase 6 (`plan:152-155,200-203`, `driver:2638-2649,3219-3237,4444-4468`). A1b now reaches the merge helper and observes exit 2 and zero edits, with a red control for premature removal. A1 orders confirmation and outcome recording before the edit (`plan:165-169,198-199,219`, `driver:669-697,3110-3117`). The simple safe order is merge with the hold attached, record confirmation, then edit the merged PR. A driver interruption can leave an open or merged PR still held.

- [Pass] For execute, both merge rungs follow the initial and final vetoes, with pin and base validation on the final path. The plan closes the local rung for flagged PRs under every strategy and bypasses B1 before reserving a repair slot (`plan:144-164`, `driver:2660-2684,2755-2811,3031-3117`). B1 is the only direct push to that PR's source branch in this loop. The local merge and reconcile publish integration and the stack helper changes the base (`driver:765-777,1351-1375,1428-1429,2253,2846-2854`). Review refusal uses exit 3 for human resolution. The existing hold fixtures have no review-decision input, and the new three exit-3 exceptions are routed explicitly (`test/gh436-merge-cleanup.py:1386-1418`, `plan:122-131,181-187`, `skill:576-581,657-665,783-785`).

- [Pass] A1 and A1b differ from the old hold skip because they require a merge-helper call. A2, A3b and A4c distinguish the refusal reason or exit from the old behavior. A2b and A3 use targeted mutations to distinguish final receipt and sole-hold vetoes from an old hold skip. A4 and A4b catch the old unflagged merge. A5 and A5b distinguish handoff from skip and exercise the repair and local-rung mutations, respectively. A5c observes the new handoff output plus absence of a previewed parent. A6 is preservation, and A7 is document admission only (`plan:194-221`, `driver:2673-2681,2755-2811,3006-3117`, `test/gh534_phase_c_tests.py:592-607,907-921`). The planned documentation-only capability row resolves the prior checked-pin finding (`plan:78-79,186-187`).

- [Pass] The recon citations for the fresh fields, hold matcher, B1 resolve/push/re-pin split, merge confirmation, group hold policy and test seam agree with source (`driver:646-713,781-792,2711-2717,2745-2811,2846-2854,2973-3004,3341-3354`, `test/gh436-merge-cleanup.py:491-521,1392-1418`). The sweep surfaced the pre-existing post-poll eligibility gap and preview wording above. The four requirements fit the one flag and existing driver flow. No global B1 flag or new test file is needed.

Handing off to Producer to close the post-poll admission gap and align the flagged preview and Phase 5 instructions.

### Producer · Round 4 — Final verification allowance

Allowance: consumed (1/1)
Original budget: 3 full reviews
Third review: the block headed `### Reviewer · Round 3` above (VERDICT: FAIL).
Candidate: 8ffc5097d29b8ebdb92c315ae7ec87fe6fe65ffa (the plan file at that commit; frozen)

This is the restricted fourth review. Verify only that the findings below are correctly addressed in
the candidate and that their fixes caused no regression in the plan. Declare `swept file: no` with
the scope reason. Approve, or hand back unresolved; there is no fifth review.

Outstanding findings (all from Round 3; rounds 1 and 2 were closed by your Round 3 `[Pass]` lines):

1. [Blocker] flagged admission must apply to the snapshot used for preparation and preview.
   **Implemented.** Plan step 4 (first paragraph, "used at every snapshot the loop acts on") names the
   three snapshots (`driver:2660`, the poll's at `:2466-2474`/`:2694`, `:3031`), re-applies the initial
   vetoes (draft, `changes requested`, hold, flagged helper) to the post-poll snapshot before landing
   preparation, and uses the flag's own SHA as the pin in a dry run where `args._pins` is unset.
   Evidence: acceptance rows A8 (UNKNOWN at head A then MERGEABLE at head B: refusal, no preparation,
   no would-land line, no `landing_heads` entry; unchanged-head control previews) and A8b (same head,
   second veto label or `CHANGES_REQUESTED` arriving in the poll snapshot); red control "post-poll
   recheck bypassed (A8 prepares head B)".
2. [Should] pending and unreadable check forecasts. **Implemented.** Plan step 6 (last paragraph):
   a flagged `MERGEABLE` PR prints one forecast in place of the generic would-merge line; pending is
   conditional as a whole, `unknown` is deferred, neither prints an unconditional would-merge.
   Evidence: acceptance row A9 with the green control.
3. [Should] Phase 5 eligibility summary. **Implemented.** Plan step 7 (first sentence): `skill:517`
   gains a pointer to the Slow Path rules for the flagged exception without restating the predicates.

Handing off to Reviewer for the restricted verification review.

### Reviewer · Round 4

**What this proposes**

The driver would use a full-SHA receipt to admit a PR with the sole Slow Path hold and recheck eligibility when polling supplies a new snapshot. It would refuse a standing request for changes, hand off flagged conflicts, and remove the hold after recording a confirmed merge (plan lines 122–182).  [Unverified — no citation]

**How the existing system works, per this document**

The loop reads the PR before preparation, can replace that snapshot while polling mergeability, and reads it again before publishing. The driver ordinarily skips holds, and overlay repair can push a new head and re-pin it (plan lines 48–70, 144–151).

**What it's not**

The recipe and repository policy retain responsibility for receipt authorship and the substance of review (plan lines 135–143).

These summaries were written from the plan alone.

swept file: no

The consumed final verification allowance limits this fourth review to the three open findings and regressions caused by their fixes.

**Source-backed review**

VERDICT: PASS

Basis: All three Round 3 findings are addressed in the seeded plan pinned by the allowance to `8ffc5097d29b8ebdb92c315ae7ec87fe6fe65ffa`. The relevant worktree source supports the proposed placement and acceptance checks. I found no blocking regression from those fixes in the restricted scope. This approves the plan. Implementation checks and their red controls remain to be run in a disposable full clone. No runtime gate or executable fixture ran in this review.

Citations below use `plan` for `PROJECT/2-WORKING/GH-1903-MERGE-CLEANUP-DRIVER-HOLD-CLEARING.md`, `driver` for `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, and `skill` for `skills/2-daily/merge-cleanup/SKILL.md`. The Forge graph located the poll and loop at generation `2026-12-12T19:47:18Z`. Coverage recorded no gap on the cited driver, skill and test paths. The plan was missing from that index, so I used exact worktree reads for the plan and source.

- [Pass] The post-poll snapshot must pass the initial vetoes before preparation, including the receipt and sole-hold checks for a flagged PR. The receipt flag supplies the pin when the CLI leaves `args._pins` unset in preview. A8 specifies the moved-head refusal, no preparation or previewed parent, an unchanged-head positive control, and a bypass mutation. A8b independently checks a newly arrived second hold and a newly arrived review veto. The execute-only final read still has its own check (`plan:144-162,221-222,227-234`, `driver:2466-2474,2660-2720,3028-3035,3980-3983,4043-4053`, `test/gh436-merge-cleanup.py:507-521`).
- [Pass] The flagged preview replaces the generic would-merge line with a conditional forecast for pending checks and a deferred forecast for unreadable checks. A9 checks both branches and a green pinned forecast. Failed checks already stop before that branch, and flagged conflicts still take the separate handoff without marking a previewed parent (`plan:163-182,220,223`, `driver:2958-2972,3006-3030`).
- [Pass] The Phase 5 summary now calls for a pointer from the blanket hold rule to the scoped Slow Path exception. The target section specifies the flagged command, the current-head receipt, and removal through the driver after confirmation. The ordinary hold skip and the merge-then-clear ordering are preserved (`skill:514-520`, `plan:152-162,172-176,183-198`).

Relay closed (Approved), no further review turn needed.


### Attestation · relay-drive — 2026-12-12T20:22:07Z
task: RELAY-gh1903-plan-qa
reviewer: codex
status: Approved
reviewed-head: 336ce58571f26a03523eb0d0a48cc5b4dfe117fe
added-range: 48701+3476
added-sha256: b143a863888d1cc13e63f7db4aa6a45663661d76502c1301237db147715bc1f2
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
