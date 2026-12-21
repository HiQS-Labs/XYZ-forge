---
name: handsfree
description: >-
  Keep the current agent moving on an already-authorized task while CI, tests,
  reviews, or other asynchronous work finishes. Arm a native same-conversation
  wake every 10 minutes for at most 3 hours, check live evidence, advance the
  nearest milestone, and cancel the wake when work ends. Use for "handsfree",
  "watch this run and continue", or "keep checking CI without my nudges".
---

# Handsfree

Use the active agent's scheduler to return to **this conversation** every 10
minutes for up to 3 hours. A wake is an action opportunity, not a status-only
notification. Continue useful authorized work now; schedule wakes for periods
when an external result leaves nothing actionable in the current turn.

## Start

1. Infer the active goal from the user's request and the task's canonical plan,
   issue, run, or PR. Name the nearest observable milestone, the exact result
   being awaited, and any relevant commit SHA. If no goal is clear, ask for it
   before arming a schedule. Preserve the task's existing permissions and stop
   gates.
2. Record the start time and a hard deadline no later than 3 hours later. Use
   one unique, non-overwriting `temp/handsfree-YYYY-MM-DD-<session-token>.md`
   file in the current repo (`temp/` is ignored here). Include the goal and
   canonical source, recorded cadence (default 10 minutes), start/deadline with time zone, awaited artifact and SHA,
   current observation, next action, scheduler/job identity and cancellation
   method, and last wake result. Keep this short. It is a local resume note,
   never a replacement for the issue, project plan, CI result, or user message.
   Do not put credentials in it.
   - **Caller subroutine overrides:** A delegating skill (such as
     [`todo-list`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/todo-list/SKILL.md))
     may pass a positive cadence (for example five minutes), a tighter deadline and finite iteration cap (for example `10 x 10 minutes`
     = 100 minutes / 10 wakes max), a caller-named note path
     (`temp/todo-list-YYYY-MM-DD-<session-token>.md`), and a numbered checklist
     payload or caller-supplied wake prompt to advance on each wake. A caller prompt may
     re-enter its owning loop rather than stop after one action, and may request a
     report on every handled wake; otherwise material-only reporting remains the default.
     The cadence must meet the host's documented minimum, the deadline stays no later
     than three hours, and the requested finite cap must be enforceable. Record all
     overrides in the one resume note. Count only handled resumed wakes; ticks while busy
     coalesce into at most one handled wake and never start a second writer. If the host
     cannot support these bounds, leave the job unarmed and explain why.
     When no caller override is supplied, the
     standalone 3-hour (18-wake) default and `temp/handsfree-...md` path apply.
     All scheduler capability, readback, no-duplicate, and cancellation checks
     below remain mandatory under any caller override.
3. Inspect the **current harness's** native scheduling tools or UI. Arm exactly
   one recurring job at the recorded cadence (10 minutes by default) only if it can return to this conversation,
   read the note in this workspace, cancel or disable the job from this
   conversation, and show a creation receipt plus an active-job readback.
   Record the job ID and stop method in the note. Prefer an exact native completion
   event for an awaited result, and do not arm a timer for a wait a suitable event
   continuation already covers. When the operator explicitly asks for a timer,
   including by invoking a timer skill such as `/8-minutes`, arm it as a backup
   alongside the event, never instead of it; each wake first checks live state and
   whether the event path already handled the work, and does nothing if so. Stricter
   host, platform or owner rules take precedence: if one blocks the timer, say so
   and name the rule. A timer grants no new authority to write, merge or deploy.
   Do not claim a wake is armed until those checks succeed.

   - In ChatGPT/Codex **app** chats, request a scheduled task *inside this chat*
     at the recorded interval (10 minutes by default). A standalone scheduled task starts separate runs;
     it is not equivalent. Do not assume that the app's scheduler exists in
     Codex CLI or the IDE extension.
   - In Claude Code, use a session-scoped `/loop 10m` (or the recorded caller cadence) with the wake instruction
     below; keep the session running. Its cron tools can list and delete the
     job. A closed session cannot be promised a live wake.
   - In Antigravity, when arming a recurring cron with the native `schedule`
     tool (for example under Antigravity ACP / T3 Code), you **must** set
     `IsDaemon: true` paired with a finite `MaxIterations` matching the
     recorded wake cap (default `18` for standalone Handsfree, or the caller
     override cap — never arm an unbounded `IsDaemon: true` job without
     `MaxIterations`). Leaving `IsDaemon: false` (the tool's default) creates
     a turn-scoped cron that is silently cancelled as soon as normal follow-up
     user steering interrupts the waiting turn, so it does not qualify. Verify
     the creation receipt and active-job readback via
     `manage_task(Action="list")` confirming the job is active with
     `isDaemon: true`, record `TaskId` and `manage_task(Action="kill", TaskId=...)`
     as the cancellation method in the note, and explicitly cancel via
     `manage_task(Action="kill", TaskId=...)` plus `manage_task(Action="list")`
     inactivity readback on terminal state, wake cap, or hard deadline. If the
     host cannot verify `IsDaemon: true` paired with finite `MaxIterations`
     and `manage_task` readback/kill, cancel any created job (and verify
     inactivity) and leave the wake unarmed. On Antigravity surfaces using
     `/schedule` or the Schedule UI (or Antigravity CLI / Gemini CLI), perform
     the same live same-conversation create, readback, and cancel capability
     check; project scheduled tasks are not proof of same-conversation
     delivery, and do not infer capability from another surface.
   - In Claude Desktop chat and Cowork, scheduled tasks (routines) start
     separate runs and do not return to this conversation, so they never
     satisfy this check; leave the wake unarmed unless a same-conversation
     scheduler passes create, readback, and cancel in that session.
   - For any other harness, use its native same-conversation scheduler only
     after the same create, readback, and cancel checks.

   If a capability check fails **before creation**, leave the wake unarmed,
   record why, continue what can be done now, and tell the user the limitation.
   If creation was attempted but the receipt or active-job readback fails,
   retain any job ID (or look up the job by this note's unique path), then
   cancel it and verify it is inactive. If its state cannot be proven, report
   that it may still be active and give the manual stop action. Do not create
   a replacement until that state is resolved. A harness with only
   standalone scheduled runs may offer that as a separate option using the
   note, clearly labelled as a new run rather than this conversation waking.
   Do not substitute a shell `sleep`, OS cron, a new headless agent, or an unverified background task
   and call it the current agent waking.

Use this as the default scheduled prompt (a caller may supply the bounded loop
continuation described above), substituting the note path and the job's own
identity when known:

> Resume the authorized task in `temp/handsfree-...md` in this conversation.
> Check terminal state and the hard deadline first. A terminal note permits no
> further campaign work; cancel the remaining job and verify it inactive. Read the original task and its live source of
> truth, including the exact CI/test run and commit SHA and, for a backup timer, whether the event path already handled
> the work (if so, only the completion steps below apply). If complete, blocked,
> awaiting user input, stopped by the user, or at the deadline, cancel **this**
> scheduled job after marking the note terminal, verify it is inactive and report
> the result. Otherwise consume one handled wake and take
> the smallest authorized action that advances the next milestone, update the
> note with observed evidence and next action, then return. Never infer a pass
> from a pending, empty, stale, or unrelated result.

## At each wake: observe → act → record → decide

1. Read the note, current user steering, and canonical task state. Check the
   wall clock against the deadline and remaining handled-wake cap **before** starting
   another action. The standalone cap is 18 wakes; caller caps replace it.
2. Query the specific awaited artifact and verify its identity: run/PR ID,
   target SHA, terminal state, and actual result. Compare with the prior wake.
   An empty response, missing run, or pending state is unknown or pending, not
   success. Do not rerun an expensive gate merely to learn whether an existing
   run has finished.
3. If work can advance, make the smallest authorized move toward the goal:
   inspect a failure, fix its grounded cause, run the relevant existing check,
   address review feedback, or complete the next task step. Follow the repo's
   debugging, isolation, review, and approval rules. Do not expand scope or
   take an irreversible action solely because the timer fired. If nothing is
   actionable, record the unchanged state and wait for the next scheduled wake.
4. Update the note with the wake time, observed artifact/result, action and
   evidence, current milestone, and next move. Give the user a concise update
   only when there is material progress, a blocker, or a terminal result; the
   note carries routine no-change ticks.
5. Stop on verified completion, required user decision/approval, a hard blocker,
   a user stop request, the handled-wake cap, or the deadline. For standalone
   Handsfree, these end the run: mark the resume note terminal before cancelling
   the job and verify it inactive. For a caller that explicitly permits its current
   active loop to continue after scheduling exhaustion, cap/deadline exhaustion
   ends scheduling only: record scheduling exhausted, cancel and verify the job
   inactive, then return control to that already-active caller loop. Do not mark
   its campaign terminal until its own terminal handback. No new scheduled work
   starts from an exhausted schedule. Other caller terminal states (including a
   reached step cap or exhausted repair budget) mark the note terminal before
   cancelling too. Keep a job only across a nonterminal suspension that still
   expects permitted continuation. A late queued wake reads terminal or scheduling
   exhausted state and does no task work, even if cancellation failed. If cancellation or
   its readback fails, report that the job may still be active and give the
   exact manual stop action; never report it as stopped. At the 3-hour limit,
   standalone Handsfree hands back the evidence and remaining next step. An
   explicitly continuing active caller follows the scheduling-only exhaustion
   disposition above instead. Neither case renews the schedule automatically.

The deadline is the limit even if delayed wakes mean fewer than the recorded cap
(default 18 runs). A
native scheduler may queue a wake while the agent is busy; never overlap a
second work loop or create another job for the same note.

Scheduler references: [ChatGPT/Codex app scheduled tasks](https://learn.chatgpt.com/docs/automations?surface=app),
[Claude Code `/loop`](https://code.claude.com/docs/en/scheduled-tasks), and
[Antigravity `/schedule`](https://codelabs.developers.google.com/getting-started-google-antigravity).
