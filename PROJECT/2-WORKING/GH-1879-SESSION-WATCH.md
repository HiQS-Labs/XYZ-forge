---
gh_issue: 1879
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1879
title: "Add 8-minutes skill for bounded supervision and safe teardown"
status: "Active (2-WORKING — implementation, final QA pending)"
created: 2026-12-08
updated: 2026-12-08
owner: 8-minutes skill maintainer (skills/1-hourly)
doc_type: feature
effort: 1
complexity: 1
risk: 3
phases: 1
ratings_provisional: false
goal: "Compose existing supervision, GitHub remediation, and scoped retirement workflows into the 8-minutes skill: 8-minute cadence, up to 20 handled wakes."
rating: "pri/sev/appeal/effort 70/75/50/85 · calc 280"
rating_ovr:
is_manual_override: false
---

# GH-1879 · 8-minutes

## Status

| What was just completed | What's next |
|---|---|
| Codex implemented factory observation and owner-controlled sub-session reuse. Claude build-QA round 2 approved `94847f6b7b67f6bc6feca105e1da89be30f29ca4`; evidence ties all factory/reuse controls to skill blob `499cfe3ee3d97d83b84928d3318cd8cef114dd0f`. Baseline head `049a8ee5c` previously passed 408/408. | Run full qualification on the final receipt head in a disposable clone, push/link the PR, then run Fable 5.2 high-effort `/review-pr-xyz`, remediate findings, merge locally, and push development. |

## Request

Create a Forge-owned skill that sets an 8-minute timer for 20 handled wakes to inspect sub-session progress and recent GitHub updates needing remediation, and safely removes full clones, linked worktrees, and marathon folders finished by the current session or its sub-sessions.

## Acceptance

- [ ] Add `skills/1-hourly/8-minutes/SKILL.md` as a thin composition of existing mechanisms, not a new scheduler or deletion subsystem.
- [ ] Use `handsfree` caller overrides for 8-minute cadence and up to 20 handled wakes, with same-conversation scheduler proof, disclosed exact-interval or `*/8` cron realization, coalescing, cancellation, and no automatic renewal.
- [ ] Inspect current native sub-session state and fresh relevant GitHub updates on each wake; take only already-authorized remediation and surface new scope or reserved decisions.
- [ ] Retire only recorded session-family-owned finished artifacts through existing preview/inspect/apply safety paths. Full clones go to recoverable Trash, worktrees use native Git removal, and plain marathon/run folders use existing scoped checks.
- [ ] Preserve primaries, peers, active or unverifiable work, local-only evidence, and failed safety queries with exact reasons.
- [ ] Stop on terminal state, user stop, required decision, hard blocker, 20 handled wakes, or the 168-minute hard deadline (160 nominal plus at most one cadence of arming/scheduler grace); late wakes do no work.
- [ ] Add no daemon, automatic merge/deploy, unrelated remediation, broad clone sweep, `rm -rf`, new test suite, or registry entry.

## Rating rationale

Rated **70/75/50/85** (priority/severity/appeal/effort-cheapness), no override. Unsafe cleanup could lose work, while missed sub-session or GitHub updates leave authorized work stalled. The implementation should be inexpensive because it composes existing workflows. Searches for exact prior art and for clone/worktree-cleanup issues in 2026-11-24..2026-12-08 and 2026-11-10..2026-11-23 returned no rows; recurrence trend is unknown, not zero-risk.

## Implementation plan

Plan author: Codex `gpt-6.1-terra`, 2026-12-08; plan-QA revisions adjudicated by the orchestrator. The requested 8-minute × 20 schedule is a **maximum budget of 20 handled wakes**, with a 160-minute nominal window plus at most one cadence of arming/scheduler grace (168-minute hard deadline), not a promise that all 20 will be handled: verified completion, user stop, blockers, required decisions, delayed wakes, and busy-tick coalescing can end or reduce the count. The skill must report the actual count and must not renew the schedule to reach 20.

### Observed problem and Recon Map

A session supervising its own children and related GitHub artifacts lacks a single bounded instruction that brings together periodic observation, authorized remediation, and retirement of artifacts the session family finished. The risk is either missing actionable updates or deleting another session's work or the evidence needed to resume or substantiate a result.

The current-state radius is the **instruction layer** and the local session's recorded artifacts. No scheduler implementation, GitHub automation, deletion driver, or tracked marathon-document lifecycle needs to change.

- `skills/1-hourly/handsfree/SKILL.md:33-47` accepts a positive cadence, deadline, finite handled-wake cap, caller note, and wake prompt. It requires same-conversation scheduler proof and coalesces ticks while busy. `skills/1-hourly/handsfree/SKILL.md:105-147` checks the deadline before work and explicitly permits fewer wakes when delayed.
- `skills/2-daily/pr-minder/SKILL.md:1-20` provides a manually invoked, current-repository PR pass, plan-only by default. Its apply mode writes to GitHub, so invocation alone does not authorize those writes.
- `skills/1-hourly/start-task/SKILL.md:451-595` scopes retirement to its manifest and provides checks for plain scratch directories, recoverable Trash, and native worktree removal.
- `skills/2-daily/flywheel/SKILL.md:335-392` limits closeout to its recorded inventory, preserves blocked runs, and protects cited run-folder evidence.
- `skills/2-daily/merge-cleanup/SKILL.md:141-147` supplies the exact-checkout published-PR route; `skills/2-daily/merge-cleanup/SKILL.md:458-465` requires fresh fail-closed inspection, native worktree removal, and Trash-only full-clone retirement.
- `skills/3-weekly/marathon-cleanup/SKILL.md` audits and archives verified tracked project documents; it is not authority to delete runtime folders.

Triangulate classified the change **reversible × crossing**, requiring recon-lite plus falsification. The belief that existing contracts can carry the request survived, with one boundary: generic plain-directory checks cover disposable marathon runtime folders; tracked `PROJECT/**` marathon plans remain governed by `marathon-cleanup` and are never runtime-folder deletion candidates. Nested `debug-mantra` and `ponytail` skill loads hit the runtime depth limit, so the already-loaded triangulate checklists were applied directly.

### Requirements and non-goals

Add `skills/1-hourly/8-minutes/SKILL.md` as the operational implementation and its required one-line pointer in `ARCHITECTURE.md`'s Skills Index. Compose existing mechanisms and preserve their stricter owner-specific rules. Record observed state and actual results, stop safely, and report preserved paths with reasons.

Do not add a scheduler or deletion executable, daemon, new test suite, test registry entry, or broad filesystem cleanup. Do not automatically merge, deploy, or remediate unrelated GitHub work. Do not turn tracked marathon plans into disposable runtime folders. Do not treat a timer request as authority for GitHub writes, new scope, reserved decisions, or exceptions to an owning workflow.

### Design

**Launch and record.** On explicit invocation, identify the current session, its authorized objective and repository, known child-session identities, relevant issue/PR/run identities, and existing task manifests or run inventories. Create one unique ignored `temp/8-minutes-<date>-<session-token>.md` resume note outside every candidate retirement path. Record the start time and timezone, cap of 20 handled resumed wakes, count initially zero, ownership evidence, GitHub cursor, scheduler identity, and cancellation method. For each GitHub artifact, record the allowed write classes and permitted writer; anything unrecorded defaults to report-only. Append later-created children and artifacts when their ownership is recorded. Record unknowns rather than inferring ownership or authority.

Call `handsfree` as a subroutine with cadence **8 minutes**, cap **20 handled wakes**, that note path, and the wake instructions below. Require its same-conversation create receipt, active readback, cancellation capability, no-duplicate check, and coalescing rules. Accept either an exact 8-minute interval or the standard five-field cron realization `*/8 * * * *`; the cron form has one 4-minute interval at each hour wrap, which must be recorded in the note and disclosed. Rounding to another step, such as 6 or 10 minutes, is a cadence change and leaves the timer unarmed. Record the reported first next-run time and scheduler jitter, project all 20 occurrences using the actual cron/interval behavior including hour wraps and maximum documented delay, and disclose when fewer than 20 wakes are possible. Anchor the deadline to the scheduler creation receipt at **160 minutes plus at most one cadence of arming/scheduler grace**, with a hard outer bound of 168 minutes from launch. If the host cannot meet them, changes the cadence, or a stricter host rule precludes the timer, leave it unarmed and explain the limitation; do not substitute a shell loop, separate scheduled run, or new agent.

**Each handled wake**, after reading the note and user steering and checking terminal state, deadline, and cap:

1. Consume one handled wake. Query each recorded child through the **current host's available native session/delegation interface**, respecting that interface's continuation and wait rules. Record child identity, observed status, revision/artifact, and actionable result. If a host has no suitable interface or a child is inaccessible, mark it unknown and preserve its artifacts; do not invent a universal API or treat silence as completion.
2. Read recent updates only for the recorded relevant repository artifacts: current session-family issues, PRs, review/check runs, and explicitly awaited items. Use a recorded timestamp cursor with a small overlap and deduplicate by stable event or artifact identity; retain repository, issue/PR or run ID, update identity/time, and head SHA where applicable. Re-read the live artifact and current head before acting. Advance the cursor only after successful, complete reads; a failed or incomplete query remains unknown and is retried within existing budgets. A changed head invalidates conclusions tied to the previous SHA.
3. Take the smallest already-authorized, in-scope remediation allowed by the owning workflow, its budgets, and the note's per-artifact writer grant. `pr-minder` may inform an assessment in plan-only mode with `--pr <N>` for a recorded PR, run from a checkout that is not a retirement candidate; do not apply its writes merely because the watch ran, and do not let its stack traversal authorize unrelated remediation. An artifact owned by a live child is routed to that child through its native continuation or surfaced; the parent never writes it directly. Surface new scope, reserved decisions, and hard blockers instead of acting on them.
4. For each recorded family-owned artifact whose **owning workflow's completion boundary** has been verified, require either an owning child observed terminal through the native session interface or, for an artifact owned by the current session, the current session's owning workflow to have passed that boundary. Read the owner's own `Checkouts retired` / `Checkouts preserved` report before considering cleanup. Act only on a path the owner did not audit or explicitly left for later retirement under its own contract; a current-session path qualifies only when that report leaves it for later retirement. An owner whose contract reserves one retirement audit to itself, including Flywheel/Kickstart, is report-only for 8-minutes. A child finishing or a green PR does not override an enclosing owner's hold, required gate, active retirement pass, or retained landing checkout.
5. Record the wake number/time, observed identities and results, actions, cleanup dispositions, and next action. Report material progress or blockers. If the objective is terminal, a decision is required, a hard blocker or user stop occurs, the twentieth wake is handled, or the deadline is reached, mark the note terminal and cancel the job; verify inactivity and report any uncertainty and manual stop action. A late queued wake performs no work. Never renew automatically.

### Cleanup safety contract

Only exact absolute paths recorded in a contemporaneous session-family manifest or inventory qualify. The record must tie each path to its creating session or child, role, owning workflow, and completion evidence. A name, directory location, age, or shared repository alone is not ownership. Preserve primary checkouts, peer-owned or unrecorded paths, blocked or resumable runs, and any candidate whose ownership or terminal status is uncertain.

For every candidate, preview the exact path and inspect it before apply; immediately recheck the applicable conditions before retirement. Record the evidence, outcome, and exact preservation reason and next action. A failed, unavailable, stale, or unparseable safety query is preservation, never an empty result. Do not override a driver refusal with a manual route.

- **Full clones:** Use the existing exact-checkout published-PR preview and execution route where eligible; otherwise use only the applicable owner's documented independent verified-Trash route when its affirmative provenance requirements are met. Verify clean tracked and untracked state, stashes, all local refs and HEAD against fresh appropriate remote evidence, dependent worktrees, processes/open handles, locks, and claims. Preserve local-only work or evidence, unknown remote state, and active dependencies. Move eligible clones to recoverable Trash with the working directory outside the target; if Trash is unavailable, preserve.
- **Linked worktrees:** Inspect through the parent repository and existing fresh safety path, including ignored files, refs, claims, processes, and dependencies. Preserve ignored or otherwise unrecoverable content. Remove an eligible worktree using native `git worktree remove` from its parent, without force, and verify registration afterward. Never move or recursively delete a linked worktree.
- **Plain marathon/run folders:** Confirm the exact inventory path and applicable owner's placement constraints; verify it is a real absolute directory without a symlink alias, is neither the current directory nor its ancestor, contains no nested `.git`, and has no active process, lock, or claim. A failed inspection preserves it. Confirm no completion report, receipt, or other retained record cites evidence that would be lost. Apply the existing scoped scratch-directory checks and move only an eligible folder to recoverable Trash. Tracked `PROJECT/**` marathon plans and their archive lifecycle are outside this route.

### Ordered implementation and verification

1. Read the full referenced contracts, this document, and applicable docs/skill gate guidance; confirm the task clone and baseline. -> expect the plan's citations and constraints to match the live files.
2. After independent plan QA and adjudication, add the single skill with invocation, launch note, handsfree overrides, wake checklist, scoped remediation, and the cleanup contract above; add its one-line Skills Index row. -> expect no new runtime mechanism or test registry entry.
3. Perform an instruction-level main-path smoke against a recorded fictional session-family inventory and relevant artifact updates: walk launch with at least one second of arming delay, a `*/8 * * * *` readback with its hour-wrap gap disclosed, the projected wake-20 timeline including a 4-minute scheduler delay, one wake, scoped remediation decision, and eligible cleanup preview without creating a real timer or deleting data. -> expect a 20-cap/168-minute outer-bound configuration whose actual cron projection permits wake 20, correct identities, and bounded actions.
4. Perform adjacent terminal/rerun and writer-race smokes: walk a terminal or exhausted note and a late wake; a repeated invocation with an existing unresolved job; a green PR whose child is still live; and a failing child-owned PR with a live child. -> expect no further task work, no duplicate or automatic renewal, `preserve: owner active`, and route/surface with no parent write.
5. Run a manual red-control matrix with one row for each preservation class: primary checkout; peer/unrecorded path; active child/process; driver lock; tick claim; dirty/untracked state; unpublished/local-only ref or evidence; failed safety query; linked worktree with ignored files; receipt-cited runtime folder; tracked `PROJECT/**` marathon plan; path already audited by its owner; and terminal Flywheel/Kickstart-owned path. -> expect each row's named preservation or report-only reason and no apply. Add a parent-owned clone left for later retirement and require an eligible preview, then show the same clone already audited produces no action. Flip one other fully evidenced eligible candidate to prove the disposition can change, and record all inputs and observed decisions against the skill blob at the checked revision.
6. Retain the manual checks and results under `TESTS-RESULTS/2026-12-08+GH-1879/`, with a nonempty `provenance.jsonl` identifying the checked revision, inputs, commands or manual procedure, outcomes, and limitations. -> expect reproducible evidence that does not claim real scheduler execution or a 168-minute wait.
7. Run the applicable PDDA checks for this plan and the repository's existing docs/skill qualification route, including the Small registry where required, in a separate disposable full clone under `WORKTREE-SAFETY.md`; capture pre/post clone identity and actual results. -> expect passing applicable checks or a disclosed blocker. Add no suite or registry entry. Obtain independent final QA before delivery.

### Acceptance checks

- The skill explicitly passes the stated cadence, cap, deadline, note, and wake prompt to `handsfree`, and requires scheduler create/readback/cancel proof. It accepts only an exact 8-minute interval or disclosed `*/8 * * * *` cron behavior, projects the actual wake-20 timeline with wraps and scheduler delay, and reports actual handled wakes, including fewer than 20 after early stop, coalescing, or scheduler constraints.
- Every wake checks current native child state and fresh relevant GitHub identity; failed reads remain unknown, and a changed head requires fresh assessment.
- Remediation is restricted to existing authority, relevant artifacts, and recorded writer grants; a live child owns its artifacts, and the timer grants neither GitHub writes nor merge/deploy authority.
- The main-path, terminal/rerun, writer-race, and complete red-control receipts above are present and nonempty. They demonstrate instructions, not actual scheduler execution.
- Every cleanup disposition is tied to recorded family ownership, a terminal child or completed current-session owner boundary, the owner's own retirement report, and the owner's terminal boundary; parent-owned paths left for later retirement remain eligible, while unsafe, self-retiring-owner, already-audited, active, or unverifiable candidates remain in place with reasons.
- No new scheduler, deletion executable, test suite, registry entry, broad sweep, or tracked-plan deletion is introduced.

### Risks, rollback, and gate route

The consequential risk is loss of work or evidence through mistaken ownership or stale inspection. Containment is exact recorded paths, owner completion, fresh fail-closed checks, and recoverable retirement; linked-worktree removal remains dependent on proving its contents recoverable. The implementation is **Easy to roll back** as an instruction-only file, but an already retired artifact has its own recovery cost: restore eligible clones or folders from Trash, while a removed worktree must be recreated from proven retained Git state. Report uncertain scheduler cancellation rather than claiming the job stopped.

Run the applicable `utils/pdda/pdda.sh` checks for the canonical plan and the existing Small skill/docs qualification route for the skill change. Record actual local results and limitations, not a configured gate as a passing result.

### Preflight Bet Check

- **Outcome:** A session can supervise its own relevant work and retire verified finished artifacts within a bounded watch.
- **Smallest viable bet:** One instruction skill delegates timing and safety to existing contracts, with one local resume note and an exact ownership inventory.
- **Rejected simpler alternative:** A generic periodic cleanup or unrestricted `pr-minder --apply` cannot establish session ownership or limit remediation authority. Calling `handsfree` alone is smaller but omits the requested GitHub and cleanup behavior.
- **Rollback and containment:** Remove or revert the skill if its instructions prove unsuitable; cancel and verify the individual scheduler job, preserve uncertain candidates, and recover eligible retired directories from Trash.

### Plan QA dispositions

Independent reviewer: Claude `claude-opus-5-5`, round 1, `STATUS: Changes requested` on four Should findings.

- **S1 — Accepted.** The hard deadline now permits one cadence of arming/scheduler grace, the outer bound is 168 minutes, scheduler readback must prove the actual 8-minute cadence, and the main-path smoke includes arming delay and wake 20.
- **S2 — Accepted.** Cleanup requires native-terminal child state and the owner's retirement report. Owner-audited paths are excluded, self-retiring Flywheel/Kickstart owners are report-only, and a green PR with a live owner is preserved.
- **S3 — Accepted.** The note records per-artifact write classes and permitted writers, defaults to report-only, and routes live-child-owned remediation to the child or operator rather than writing from the parent.
- **S4 — Accepted.** The manual red control now covers every named preservation class and an eligible flip, tied to the checked skill blob.
- **Optional 1 — Accepted.** Scoped `pr-minder --pr <N>` plan mode runs outside retirement candidates.
- **Optional 2 — Accepted.** Later-created children and artifacts join the note when ownership is recorded.
- **Optional 3 — Rejected (Out of Scope / Ponytail).** A live driver preview needs external PR state and duplicates existing driver coverage; the instruction-level smoke and red control test this skill's new routing without claiming driver execution.
- **Optional 4 — Accepted.** `ARCHITECTURE.md` explicitly promises a one-line pointer to every skill, so the index row is required.

Round 2 returned `STATUS: Changes requested` on two new Should findings after confirming S1–S4 closed.

- **S5 — Accepted.** Standard `*/8 * * * *` cron is an explicitly disclosed realization despite its 4-minute hour-wrap interval; other cadence steps are refused. The note projects actual occurrences and documented scheduler delay before claiming wake 20 is possible.
- **S6 — Accepted.** Current-session-owned artifacts can qualify when the current session's owning workflow crosses its completion boundary and its retirement report leaves the path for later. Native-terminal child state remains required for child-owned paths.
- **Round-2 optional matrix additions — Accepted.** Owner-already-audited and terminal Flywheel/Kickstart report-only rows join the red control; a parent-owned left-for-later clone is the positive control.
- **Round-2 optional ledger-title sync — Partially completed.** The displayed `raw_text` now uses `8-minutes`. The current CLI preserves the internal title on idempotent pickup and `roadmap update` has no title field; no hand edit or new writer was added for this optional metadata cleanup.

Round 3 returned `STATUS: Approved` with no Blocker or Should findings. Its optional `*/10` readback smoke row is accepted: the expected disposition is unarmed with a cadence-change explanation.


## Factory observer mode addendum

Plan author: Codex `gpt-6.1-terra`, responding to the operator's request for an opt-in, compatible, recognized factory mode. Reversibility is **Easy** because the addition is instruction-only. The primary risk is an ambiguous handoff creating a second writer, timer, or cleanup audit; the mode therefore preserves every owner boundary and defaults factory observation and Flywheel/Kickstart cleanup to report-only.

### Design and recognition

1. Add `/8-minutes factory` and “watch this factory batch” as explicit opt-ins, leaving default `/8-minutes` behavior unchanged. Require the exact batch owner and identity, child identities, repository and PR IDs/current heads, per-artifact writer grants, and links to existing inventories and handoff. Unknown identity or authority remains unknown and report-only.
2. Factory mode observes and routes. A live child's failing PR goes to that child through permitted native continuation or is surfaced to the owner; the parent never writes it, even when the parent holds an exact writer grant for that artifact. GitHub observation and remediation routing default to report-only, and any non-default write outside a live child's ownership still requires an exact-artifact writer grant and owner permission. Flywheel/Kickstart retirement is always owner-only and report-only. Unrelated discoveries are reported for issue intake/Daily Planner, then Conveyor when preparation is needed; the observer files no issue without a grant and never adds work to the active batch automatically.
3. Reuse the owner's existing handsfree job only when the host and owner support supplying the bounded prompt to that same continuation without a duplicate or conflicting writer. Retain the owner's actual cadence and stricter deadline, cap, stop, and cancellation rules; never claim 8 minutes when the existing job differs. On observer stop, cap, deadline, or R9, mark only the observer note terminal: the owner retains cancellation control and the shared job stays active on readback unless the owner stops it. The next shared wake does no observer work. If an existing job cannot carry the observer prompt, leave observation unarmed and do not create a replacement timer. Prefer a suitable native completion event. Only when no job or event covers the wait may the existing 8-minutes launch contract apply, subject to host capability. Factory observation has at most 20 handled wakes, stops at the applicable earlier limit, and requires an explicit new request to rearm.
4. Add a Daily Planner pointer after `skills/2-daily/daily-planner/SKILL.md:165`, outside the engine-only behavior list: an explicitly requested factory watch may receive the selected batch and existing identities, while Daily Planner retains selection and unrelated findings are reported for intake.
5. Add a Conveyor Handoff pointer: the next owner remains Jog, start-task, or the existing batch owner, exactly as Conveyor already requires. For an explicitly requested factory watch, the observer also receives the prepared packet's identities by reference; it neither dispatches nor admits execution. This is recognition only, with no schema, readiness, or output change.
6. Add a Flywheel pointer beside native continuation and no-duplicate rules: pass existing batch identities, grants, and inventory by reference to the explicitly requested observer. Flywheel/Jog/start-task retain execution, attempts, writes, and terminal handoff. R9 viable-PR handoff ends factory observation of that run: no landing, merge sequencing, or post-handback refresh. Flywheel/Kickstart's one-time retirement audit remains solely with its owner. Handsfree needs no edit because its existing caller-prompt and no-duplicate contract already provide the seam.
7. Emit one concise observation result containing batch identity, children/PR heads, actions or routes, preserved paths with reasons, and next owner.
8. When starting a new task in the current session, only the new task's normal execution owner may optionally reuse an already completed sub-session through the host's native resume/continuation mechanism, under that owner's admission and attempt tracking. The factory observer never resumes or dispatches; it only records prior child and new run identities. The task must be compatible with the child's repository, role, model, and authorization. Confirm native-terminal status and that the prior owning workflow has released the child, read its final result and canonical state, reconcile saved effects against live repo/PR/head state, and verify no dependent live work. A child whose inventory or retirement audit an owner still holds, including Flywheel/Kickstart, is not reused without that owner. Reuse preserves the old task's history and never resets attempts, budgets, absolute deadlines, holds, or evidence. The execution owner gives the resumed child a fresh explicit objective, intake/admission where required, path scope, and per-artifact writer grants; never inherit stale write authority or treat a new run as approval for the old task's unapproved work. A read-only terminal owner, unknown state, incompatible task, or unsupported native resume means start fresh through the normal owner or hold. Reuse is optional, never a reason to bypass a fresh task's required review or to create duplicate work.

### Ordered implementation and verification

1. Add the factory invocation and observer subsection to `skills/1-hourly/8-minutes/SKILL.md`, preserving the default invocation and lifecycle. -> expect no inferred batch membership, duplicate timer, or expanded authority.
2. Add the minimal recognition pointers to `skills/2-daily/daily-planner/SKILL.md`, `skills/1-hourly/conveyor/SKILL.md`, and `skills/2-daily/flywheel/SKILL.md`. -> expect selection, preparation, execution, and retirement ownership to remain with their existing owners.
3. Extend the existing manual receipt under `TESTS-RESULTS/2026-12-08+GH-1879/` with fictional factory records and completed-sub-session reuse cases, then tie it and `provenance.jsonl` to the revised skill commit/blob. -> expect nonempty evidence without a real scheduler, driver, network action, sub-session dispatch, or deletion.
4. Run applicable existing documentation checks and the required final-head gate and independent QA under the repository's existing process. -> expect the earlier gate and approvals to be identified as baseline-only for the older scope.

### Factory acceptance and red controls

| Acceptance | Falsifier / manual red control |
|---|---|
| Existing owner timer is reused only when it can carry the prompt; actual bounds are reported. | Attempting a second job, silently changed cadence, or unsupported prompt change fails arming. Observer stop/cap leaves a reused job active on owner-controlled readback, and the next shared wake does no observer work. |
| Child owns its failing PR. | A failing child-owned PR produces route/surface and no parent write, even when the parent's exact grant names that PR. |
| Conveyor's next owner is unchanged. | The handoff still names Jog, start-task, or the batch owner; the observer receives identities only and neither dispatches nor admits. |
| Completed sub-session reuse is bounded. | Only the new task's execution owner can resume a compatible released child with fresh scope/grants and preserved history; observer-started reuse is refused. Live dependent work, repository/role/model incompatibility, unsupported native resume, read-only or owner-retained state, carried-forward old grants, or a budget reset also refuses reuse. |
| Unrelated findings return to intake. | An unselected issue is neither admitted nor dispatched in the running batch, and the observer files no issue without a grant. |
| Flywheel/Kickstart cleanup is report-only. | An apparently eligible inventoried checkout produces no observer retirement or second audit. |
| R9 ends at viable-PR handoff. | A terminal manifest produces no landing, merge sequencing, or post-handback refresh. |
| Cap and rearm are explicit. | Wake 20, an expired deadline, or a queued late wake performs no work and creates no renewal without a new request. |
| Default `/8-minutes` remains intact. | Compare default invocation, remediation, and retirement text before and after; unintended default changes fail. |

Non-goals are a registry, schema, daemon, scheduler, queue, execution owner, new test suite, automatic batch expansion, or automatic landing. A new observer adapter or replacing an owner's existing timer would be over-engineering and incompatible with existing continuation contracts. Manual checks demonstrate instruction behavior, not host scheduler support.
