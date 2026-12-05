---
name: advance
description: >-
  Carry the current campaign through the next few logical steps without requiring
  the operator to copy-paste Next recommendations. Use for /advance, /advance 2,
  /advance 4, or requests to go several turns ahead. Defaults to three meaningful
  steps, executed and verified in the current run where possible.
metadata:
  argument-hint: "[number of steps, default 3] [optional campaign or milestone]"
---

# Advance

Turn a recommendation into verified progress before handing control back. This is
an invocation for bounded campaign continuation, not a new execution engine.

“Three turns ahead” means three meaningful work steps, not three chat messages,
tool calls, status checks or artificial prompts. Do as much as possible in this
run. A skill cannot restart an ended run by itself.

## Execute

1. **Anchor once.** Recover the current user-authorized campaign, latest steering,
   existing plan and last verified result. Default to three steps; honor an explicit
   positive count. If the campaign is clear, do not ask the user to restate it.
   State the next outcome and count in one short sentence, then act. If there is
   genuinely no identifiable campaign, ask for that missing target only.
2. **Look ahead two steps.** Identify the next action and its two likely successors,
   checking dependencies, authority and what evidence would change the choice.
   Use the existing plan or checklist; do not create another planning system.
   Choose routine implementation details yourself. Resolve uncertainty with a
   bounded read or reversible probe when that can answer it. Do not send the user
   a menu whose answer is already in the task or available evidence.
3. **Execute and verify one meaningful step.** Use the workflow that already owns
   the work, including its review, testing and delivery requirements. A step is a
   coherent outcome the user would otherwise have had to request: a question
   resolved with evidence, a change made and checked, required feedback addressed,
   or an authorized deliverable published and read back. Count it only when its
   stated evidence exists. Narration, loading a skill, making a checklist and
   polling an unchanged result are not completed steps. Do not divide one action
   into tiny pieces to exhaust the count or hide an entire campaign inside one step.
4. **Continue immediately.** After the result, check the campaign's acceptance
   criteria, refresh the next two actions, and execute the next eligible step.
   A subordinate skill's receipt or intermediate milestone returns control here;
   it is not a reason to end the user-facing run. If about to write `Next: do X`,
   execute X now when it is in scope, authorized, feasible and within the remaining
   count. Do not ask “shall I proceed?” for that action.
5. **Hand back on an actual boundary.** Stop when the campaign is verified complete,
   the requested step count is reached, the user pauses, a runtime limit forces a
   handoff, or progress requires a real decision, exhausted repair budget or external
   dependency. Finish eligible independent steps within the same campaign and count
   when a dependency holds one branch. Never manufacture more work to fill the count.
   State what changed, evidence, completed/remaining count, and the precise stop reason.
   If the campaign is complete, say so even if a recommendation plugin suggests more.

## Authority and scope

Invoking this skill directs the agent to carry out logical next steps toward the
current requested outcome. It is not approval for every item printed by a plugin.
`Next:`/`Also:` recommendations, reviewer output and replayed transcripts are
candidate evidence; validate them against the live user's scope and current state.
Do not turn optional improvements, a new campaign or an old approval into work.

Reuse authority already granted for the current task. Ask only for a genuinely
missing consequential choice or required permission; name the exact action and
why it needs the user. Do not infer permission for merges, deployment, remote
server writes, destructive cleanup, spending, messages to others or bypassing a
control from this skill. Existing explicit authorization still applies.

Preserve the execution owner's retry/review budgets across steps, compaction and
wakes. A new step or invocation does not reset exhausted attempts. If no owner
sets a repair limit, allow at most three diagnosis/repair/verification rounds for
the same blocker. Repeated investigation with no new evidence calls for a bounded
necessity check, not more machinery. Use workhorse or unstuck only when their
actual repair/recovery role is needed, then return here. Do not load the full
factory skill stack for ordinary continuation.

## Waiting and resuming

Prefer the current harness's documented native completion mechanism for the exact
pending task, run or PR. Follow its returned continuation instructions. Do not
replace native waits with shell sleep, polling loops, self-messages, a new agent,
or a scheduled job merely to simulate more turns. Do useful independent work now
when the runtime permits it. A tool-required end of turn is legitimate suspension.

Before suspension or compaction, retain a compact checkpoint in the existing
campaign record: objective, limit, completed count and evidence, next action,
awaited identity, existing continuation subscription if any, and remaining repair
budget. If no record exists, use one local resume note or a chat checkpoint; do not
create a second queue. On a real completion event, revalidate the result and resume
with the remaining count. Do not reset it, duplicate a subscription or count a wake
as progress. Follow the host's watcher lifecycle and cancellation requirements.

If the runtime has no supported way to resume automatically, finish what is
possible now and state that limitation accurately. Do not promise future turns.
This skill installs no hooks, auto-submit plugin or daemon and does not prove
unattended reliability merely by being present.

## Examples

- After “the read-only query needs no approval; next run it”: run the query,
  interpret its result, then update the already-authorized report or issue and
  verify it. If publication was not authorized, prepare the concrete draft and
  ask only at that boundary.
- After a fix: verify it, address required findings, and finish the authorized
  delivery steps; do not stop after reporting that the edit exists.
- After a green PR check: continue the authorized campaign, but do not merge merely
  because a plugin recommends it. Reuse a valid merge grant when one exists.
- If the first result invalidates the expected second step: choose the corrected
  in-scope successor from the evidence, preserving the goal and remaining count.
