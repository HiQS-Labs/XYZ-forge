---
gh_issue: 1879
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1879
title: "Add session-watch skill for bounded supervision and safe teardown"
status: "Active (2-WORKING — plan QA)"
created: 2026-12-08
updated: 2026-12-08
owner: session-watch skill maintainer (skills/1-hourly)
doc_type: feature
effort: 1
complexity: 1
risk: 3
phases: 1
ratings_provisional: false
goal: "Compose existing supervision, GitHub remediation, and scoped retirement workflows into one 8-minute by 20-wake session-watch skill."
rating: "pri/sev/appeal/effort 70/75/50/85 · calc 280"
rating_ovr:
is_manual_override: false
---

# GH-1879 · Session watch

## Status

| What was just completed | What's next |
|---|---|
| Codex `gpt-6.1-terra` wrote the surgical plan below after prior-art, recon-lite, and triangulate checks. The plan treats 20 as a handled-wake cap within 160 minutes, not a guarantee that overrides early stop or coalescing. | Claude Code performs independent paraphrase-first plan QA; adjudicate findings and obtain approval before any skill implementation. |

## Request

Create a Forge-owned skill that sets an 8-minute timer for 20 handled wakes to inspect sub-session progress and recent GitHub updates needing remediation, and safely removes full clones, linked worktrees, and marathon folders finished by the current session or its sub-sessions.

## Acceptance

- [ ] Add `skills/1-hourly/session-watch/SKILL.md` as a thin composition of existing mechanisms, not a new scheduler or deletion subsystem.
- [ ] Use `handsfree` caller overrides for exactly 8 minutes by 20 handled wakes, with same-conversation scheduler proof, coalescing, cancellation, and no automatic renewal.
- [ ] Inspect current native sub-session state and fresh relevant GitHub updates on each wake; take only already-authorized remediation and surface new scope or reserved decisions.
- [ ] Retire only recorded session-family-owned finished artifacts through existing preview/inspect/apply safety paths. Full clones go to recoverable Trash, worktrees use native Git removal, and plain marathon/run folders use existing scoped checks.
- [ ] Preserve primaries, peers, active or unverifiable work, local-only evidence, and failed safety queries with exact reasons.
- [ ] Stop on terminal state, user stop, required decision, hard blocker, 20 wakes, or 160 minutes; late wakes do no work.
- [ ] Add no daemon, automatic merge/deploy, unrelated remediation, broad clone sweep, `rm -rf`, new test suite, or registry entry.

## Rating rationale

Rated **70/75/50/85** (priority/severity/appeal/effort-cheapness), no override. Unsafe cleanup could lose work, while missed sub-session or GitHub updates leave authorized work stalled. The implementation should be inexpensive because it composes existing workflows. Searches for exact prior art and for clone/worktree-cleanup issues in 2026-11-24..2026-12-08 and 2026-11-10..2026-11-23 returned no rows; recurrence trend is unknown, not zero-risk.

## Implementation plan

Plan author: Codex `gpt-6.1-terra`, 2026-12-08. The requested 8-minute × 20 schedule is a **maximum budget of 20 handled wakes within 160 minutes**, not a promise that all 20 will be handled: verified completion, user stop, blockers, required decisions, delayed wakes, and busy-tick coalescing can end or reduce the count. The skill must report the actual count and must not renew the schedule to reach 20.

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

Add only `skills/1-hourly/session-watch/SKILL.md` as the operational implementation. Compose existing mechanisms and preserve their stricter owner-specific rules. Record observed state and actual results, stop safely, and report preserved paths with reasons.

Do not add a scheduler or deletion executable, daemon, new test suite, test registry entry, or broad filesystem cleanup. Do not automatically merge, deploy, or remediate unrelated GitHub work. Do not turn tracked marathon plans into disposable runtime folders. Do not treat a timer request as authority for GitHub writes, new scope, reserved decisions, or exceptions to an owning workflow.

### Design

**Launch and record.** On explicit invocation, identify the current session, its authorized objective and repository, known child-session identities, relevant issue/PR/run identities, and existing task manifests or run inventories. Create one unique ignored `temp/session-watch-<date>-<session-token>.md` resume note outside every candidate retirement path. Record the start time and timezone, deadline at start plus 160 minutes, cap of 20 handled resumed wakes, count initially zero, ownership evidence, GitHub cursor, scheduler identity, and cancellation method. Record unknowns rather than inferring ownership.

Call `handsfree` as a subroutine with cadence **8 minutes**, deadline **160 minutes**, cap **20 handled wakes**, that note path, and the wake instructions below. Require its same-conversation create receipt, active readback, cancellation capability, no-duplicate check, and coalescing rules. If the host cannot meet them or a stricter host rule precludes the timer, leave it unarmed and explain the limitation; do not substitute a shell loop, separate scheduled run, or new agent.

**Each handled wake**, after reading the note and user steering and checking terminal state, deadline, and cap:

1. Consume one handled wake. Query each recorded child through the **current host's available native session/delegation interface**, respecting that interface's continuation and wait rules. Record child identity, observed status, revision/artifact, and actionable result. If a host has no suitable interface or a child is inaccessible, mark it unknown and preserve its artifacts; do not invent a universal API or treat silence as completion.
2. Read recent updates only for the recorded relevant repository artifacts: current session-family issues, PRs, review/check runs, and explicitly awaited items. Use a recorded timestamp cursor with a small overlap and deduplicate by stable event or artifact identity; retain repository, issue/PR or run ID, update identity/time, and head SHA where applicable. Re-read the live artifact and current head before acting. Advance the cursor only after successful, complete reads; a failed or incomplete query remains unknown and is retried within existing budgets. A changed head invalidates conclusions tied to the previous SHA.
3. Take the smallest already-authorized, in-scope remediation allowed by the owning workflow and its budgets. `pr-minder` may inform a scoped PR assessment in plan-only mode; do not apply its writes merely because the watch ran, and do not let its stack traversal authorize unrelated remediation. Surface new scope, reserved decisions, and hard blockers instead of acting on them.
4. For each recorded family-owned artifact whose **owning workflow's completion boundary** has been verified, perform the cleanup contract below. A child finishing does not override an enclosing owner's hold, required gate, or retained landing checkout.
5. Record the wake number/time, observed identities and results, actions, cleanup dispositions, and next action. Report material progress or blockers. If the objective is terminal, a decision is required, a hard blocker or user stop occurs, the twentieth wake is handled, or the deadline is reached, mark the note terminal and cancel the job; verify inactivity and report any uncertainty and manual stop action. A late queued wake performs no work. Never renew automatically.

### Cleanup safety contract

Only exact absolute paths recorded in a contemporaneous session-family manifest or inventory qualify. The record must tie each path to its creating session or child, role, owning workflow, and completion evidence. A name, directory location, age, or shared repository alone is not ownership. Preserve primary checkouts, peer-owned or unrecorded paths, blocked or resumable runs, and any candidate whose ownership or terminal status is uncertain.

For every candidate, preview the exact path and inspect it before apply; immediately recheck the applicable conditions before retirement. Record the evidence, outcome, and exact preservation reason and next action. A failed, unavailable, stale, or unparseable safety query is preservation, never an empty result. Do not override a driver refusal with a manual route.

- **Full clones:** Use the existing exact-checkout published-PR preview and execution route where eligible; otherwise use only the applicable owner's documented independent verified-Trash route when its affirmative provenance requirements are met. Verify clean tracked and untracked state, stashes, all local refs and HEAD against fresh appropriate remote evidence, dependent worktrees, processes/open handles, locks, and claims. Preserve local-only work or evidence, unknown remote state, and active dependencies. Move eligible clones to recoverable Trash with the working directory outside the target; if Trash is unavailable, preserve.
- **Linked worktrees:** Inspect through the parent repository and existing fresh safety path, including ignored files, refs, claims, processes, and dependencies. Preserve ignored or otherwise unrecoverable content. Remove an eligible worktree using native `git worktree remove` from its parent, without force, and verify registration afterward. Never move or recursively delete a linked worktree.
- **Plain marathon/run folders:** Confirm the exact inventory path and applicable owner's placement constraints; verify it is a real absolute directory without a symlink alias, is neither the current directory nor its ancestor, contains no nested `.git`, and has no active process, lock, or claim. A failed inspection preserves it. Confirm no completion report, receipt, or other retained record cites evidence that would be lost. Apply the existing scoped scratch-directory checks and move only an eligible folder to recoverable Trash. Tracked `PROJECT/**` marathon plans and their archive lifecycle are outside this route.

### Ordered implementation and verification

1. Read the full referenced contracts, this document, and applicable docs/skill gate guidance; confirm the task clone and baseline. -> expect the plan's citations and constraints to match the live files.
2. After independent plan QA and adjudication, add the single skill with invocation, launch note, handsfree overrides, wake checklist, scoped remediation, and the cleanup contract above. -> expect no new runtime mechanism or registry entry.
3. Perform an instruction-level main-path smoke against a recorded fictional session-family inventory and relevant artifact updates: walk launch, one wake, scoped remediation decision, and eligible cleanup preview without creating a real timer or deleting data. -> expect an 8-minute/20-cap/160-minute configuration, correct identities, and bounded actions.
4. Perform an adjacent terminal/rerun smoke: walk a terminal or exhausted note and a late wake, then a repeated invocation with an existing unresolved job. -> expect no further task work, no duplicate or automatic renewal, and cancellation/readback disposition.
5. Run a red control with an unowned, active, or unverifiable candidate. -> expect a named preservation reason and no apply; verify that changing the candidate to a fully evidenced eligible one changes the instruction-level disposition. Record the inputs and observed decisions.
6. Retain the manual checks and results under `TESTS-RESULTS/2026-12-08+GH-1879/`, with a nonempty `provenance.jsonl` identifying the checked revision, inputs, commands or manual procedure, outcomes, and limitations. -> expect reproducible evidence that does not claim a 160-minute timer execution.
7. Run the applicable PDDA checks for this plan and the repository's existing docs/skill qualification route, including the Small registry where required, in a separate disposable full clone under `WORKTREE-SAFETY.md`; capture pre/post clone identity and actual results. -> expect passing applicable checks or a disclosed blocker. Add no suite or registry entry. Obtain independent final QA before delivery.

### Acceptance checks

- The skill explicitly passes the stated cadence, cap, deadline, note, and wake prompt to `handsfree`, and requires scheduler create/readback/cancel proof. It reports actual handled wakes, including fewer than 20.
- Every wake checks current native child state and fresh relevant GitHub identity; failed reads remain unknown, and a changed head requires fresh assessment.
- Remediation is restricted to existing authority and relevant artifacts; the timer grants neither GitHub writes nor merge/deploy authority.
- The main-path, terminal/rerun, and red-control receipts above are present and nonempty. They demonstrate instructions, not actual scheduler execution.
- Every cleanup disposition is tied to recorded family ownership and the owner's terminal boundary; unsafe or unverifiable candidates remain in place with reasons.
- No new scheduler, deletion executable, test suite, registry entry, broad sweep, or tracked-plan deletion is introduced.

### Risks, rollback, and gate route

The consequential risk is loss of work or evidence through mistaken ownership or stale inspection. Containment is exact recorded paths, owner completion, fresh fail-closed checks, and recoverable retirement; linked-worktree removal remains dependent on proving its contents recoverable. The implementation is **Easy to roll back** as an instruction-only file, but an already retired artifact has its own recovery cost: restore eligible clones or folders from Trash, while a removed worktree must be recreated from proven retained Git state. Report uncertain scheduler cancellation rather than claiming the job stopped.

Run the applicable `utils/pdda/pdda.sh` checks for the canonical plan and the existing Small skill/docs qualification route for the skill change. Record actual local results and limitations, not a configured gate as a passing result.

### Preflight Bet Check

- **Outcome:** A session can supervise its own relevant work and retire verified finished artifacts within a bounded watch.
- **Smallest viable bet:** One instruction skill delegates timing and safety to existing contracts, with one local resume note and an exact ownership inventory.
- **Rejected simpler alternative:** A generic periodic cleanup or unrestricted `pr-minder --apply` cannot establish session ownership or limit remediation authority. Calling `handsfree` alone is smaller but omits the requested GitHub and cleanup behavior.
- **Rollback and containment:** Remove or revert the skill if its instructions prove unsuitable; cancel and verify the individual scheduler job, preserve uncertain candidates, and recover eligible retired directories from Trash.
