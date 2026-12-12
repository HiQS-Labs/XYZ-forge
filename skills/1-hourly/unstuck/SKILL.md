---
name: unstuck
description: >-
  Interrupt a stalled AI work session and restore movement toward the original
  outcome. Use proactively when the agent is passive, trapped in narration,
  halting on tool exits, or reporting activity without milestone change, as well as
  when overengineering, inventing machinery around work, or reopening settled decisions.
  Fires autonomously on self-trigger tripwires (two turns without milestone change,
  tool exit code inertia, passive waiting narration, false completion, or re-litigating a reviewed plan), and on
  operator triggers /unstuck, "we're stuck", "rabbit hole", "stop overengineering",
  "the cogs are moving but the goal isn't", or "get back to the plan". Do not use
  for a new ambiguous problem that needs the full /workhorse ladder, a still-unknown
  failure that needs /debug-mantra, or ordinary implementation minimization that
  /ponytail already covers.
metadata:
  argument-hint: "[original goal or current stalled session]"
---

# /unstuck — Goal-Movement Interrupt

`unstuck` is a mid-flight interrupt, not another planning framework. It stops a session that is
optimizing its own machinery instead of changing the state of the user's task.

The governing question is:

> **What is the smallest action that changes the original goal's observable state?**

Activity is not movement. More findings, helpers, review rounds, scaffolding, or stronger controls
do not count unless they enable the next milestone or prevent a demonstrated correctness or safety
failure.

---

## Recite this — verbatim, as the first thing in your first response

> **Unstuck Discipline:**
> 1. **Freeze the cogs (Rung 1).** Immediately stop inventing machinery, abstractions, helpers, review loops, or new plans; preserve working state, and record the true requested outcome, nearest milestone, last real movement, and current time sink.
> 2. **Re-anchor the finish line (Rung 2).** State the nearest observable task milestone in one sentence (e.g. "failing test passes", "PR exists", "operator chose A vs B"); strip all self-created prerequisites from the critical path.
> 3. **Test the claimed blocker (Rung 3).** Ask *"If this item were fixed now, could the next milestone proceed?"*; strictly classify items as Goal Blocker, Required Correctness/Safety, External Dependency, Polish, or Cog; park cogs/polish and queue genuine blockers into durable intake.
> 4. **Execute foundational resolution — no bandages (Rung 4).** Select the single smallest action that resolves the true root blocker gating the milestone; strictly forbid painkillers, silencing hacks, bypassed invariants, or symptom patches that kick the can down the road (hand off to `/workhorse` if a structural fix is required).
> 5. **Act once, verify movement & exit (Rung 5).** Execute the single move, check whether the milestone itself changed, emit the structured UNSTUCK receipt, and return control to the owning workflow under its own rules (or to the parent `/workhorse` ladder).
>
> **Overall Goal:** Stalled session interrupted and durable goal movement restored immediately via the simplest foundational action that advances the milestone, with zero added machinery, zero symptom bandages, and zero bypassed safety invariants.

Then begin work.

---
## Autonomous Trigger Tripwires

Models must self-invoke `/unstuck` as an immediate blocking interrupt when any of these tripwires fire — **do NOT wait for the operator to intervene**.

**Wait check for Tripwires 1–3.** These three detect inactivity, so check the affected work before acting on them. Missing movement or waiting language is not a stall while a supported continuation is currently verified for the exact awaited result, with its current owner, watch or job identity, next action and unexpired deadline recorded in the existing handoff. Honor a pending operator decision, a required confirmation or a documented hold only while its condition applies, and let independent work follow the parent's rules. A lost, expired or mismatched continuation, a required failed check, or an authorized next step left unattended is not a protected wait; apply the owner's existing disposition. Do not arm another watcher or poll to manufacture verification. This check never excuses Tripwire 4 or 5.

1. **Two-Turn No-Milestone Tripwire:** The agent has communicated with the operator across two consecutive turns without advancing the observable milestone (e.g. outputting progress updates, narrating next steps without executing them, asking redundant permission for an already-authorized goal).
2. **Tool Exit Code Inertia:** A CLI tool, test, or runner script exited non-zero (e.g., rc=2, rc=3), and the agent stops, narrates waiting, or asks what to do rather than diagnosing the error and executing an unblocking action.
3. **Passive Narration Detection:** The agent catches itself typing passive waiting phrases ("Waiting for the run to finish...", "Now I will wait for...", "Let me know how to proceed", "Should I continue?") on an active in-flight task.
4. **False Completion Detection:** The agent is about to report "Done" or "Complete", but the original prompt's core deliverables (e.g., merging PRs, running test suites) were bypassed or unattempted.
5. **Reviewed-Plan Re-litigation:** The agent is about to reopen a settled decision in a sound plan reviewed at least once, without identifying new contradictory evidence or an explicit changed user requirement. Interrupt immediately, before adding another review round or prerequisite; apply the reviewed-plan check in Rung 3.

## The five-rung recovery ladder

```text
1. Freeze the cogs       ──► Stop adding machinery, reviews, and scope; preserve current work
2. Re-anchor the goal    ──► Original outcome, current milestone, last verified movement
3. Test the blocker      ──► Required to advance, required for safety, polish, or machinery?
4. Choose one next move  ──► Smallest bounded action that changes task state (foundational, no bandages)
5. Act, verify, return   ──► One action, one movement check, return control to the owning workflow, explicit next state
```

**Owner check, before any write or dispatch.** Under an owning workflow (`merge-cleanup`, `jog`, `marathon`, Kickstart, Flywheel, `/workhorse`), every write or dispatch this skill selects, including a durable-intake entry, a repair handoff, a cleanup, a recovery and a re-entry, comes only after the owner's own checks, as applicable and in the owner's order: its terminal state (a terminal handback is read-only), its canonical record, stopped ownership, saved results, authorization and remaining budget. If a check holds or stops the run, report that exactly and write nothing. Rung 5 spells out the order for re-entry.

### Rung 1 — Freeze the cogs

Pause invention before diagnosing the stall. Do not add a helper, abstraction, cache, wrapper,
review round, orchestration layer, new plan, or new acceptance gate during this rung. Do not discard
working changes either.

Record four lines:

- latest authoritative requested outcome, including subsequent user changes;
- current milestone;
- last action that measurably advanced it;
- activity consuming time now.

A cap exhausted **without qualifying movement** is a boundary, not an invitation to raise the cap.
Cap exhaustion alone is not proof of a stall: if the governing workflow grants bounded extensions
while evidenced correctness findings are still being resolved, honor that policy. A settled
decision stays settled unless new evidence contradicts it.

### Rung 2 — Re-anchor the finish line

Before naming the milestone, use Rung 1 and current evidence to briefly restate the latest authorized outcome and identify the workflow that owns the next action, its existing record, and its supported recovery path, where applicable. Choose the milestone within that owner's scope, gates, and remaining budget; this check adds no step before Rung 3.

State the nearest observable milestone in one sentence. It must describe changed task state, such
as “the accepted plan is launched,” “the failing test passes,” “the PR exists,” or “the operator has
chosen between A and B.” “Improve the helper,” “make the review cleaner,” and “investigate further”
are activities, not milestones.

List only what must be true for that milestone. Preserve explicit user requirements and repository
gates; delete self-created prerequisites from the critical path.

### Rung 3 — Test the claimed blocker

For every claimed blocker, ask:

> **If this item were fixed now, could the next milestone proceed?**

Then ask whether required evidence exposed the blocker or optional activity begun after the stall
manufactured it. A newly discovered issue still blocks when it demonstrates an acceptance failure,
safety invariant, or required gate; otherwise classify the new work as polish or a cog.

Classify it from evidence, not discomfort:

| Class | Meaning | Disposition |
|---|---|---|
| Goal blocker | Its absence directly prevents the next milestone | Fix the narrow blocker |
| Required correctness or safety | A failing check, violated contract, data-loss/security risk, or explicit gate | Satisfy it or name the exact external dependency; never dismiss it as a cog |
| External decision or dependency | Progress genuinely requires authority, input, credentials, or outside state | Ask one exact question or name the dependency |
| Polish | Improves confidence or elegance but does not gate the milestone | Park it |
| Cog | New machinery, process, or review about doing the work | Stop it and use the existing path |

A review finding is not automatically blocking because a reviewer found it. Tie it to an acceptance
criterion, observable failure, safety invariant, or required gate. Conversely, do not relabel a real
failure as polish merely to create motion.

When a blocker's requirement value or necessity is non-obvious or contested, invoke [sanity-check](../sanity-check/SKILL.md) to obtain a formal `Fix now`, `Defer`, `Simplify`, or `Dismiss` disposition rather than debating necessity in prose. In a flat installed collection, resolve `sanity-check` by name.

**Reviewed-plan check.** Treat a sound plan reviewed at least once as the execution baseline.
Before spending more work on each reopened topic, the agent must identify, in the existing thread:

- the settled decision and its review or acceptance reference (use the existing context; do not demand a new sign-off artifact);
- what evidence or explicit user requirement changed since that decision, and which acceptance criterion, safety invariant, required gate or next milestone it affects;
- whether the plan already covers the concern, and whether the proposed response resolves the evidenced gap or merely adds ceremony.

No qualifying change, or an already-covered concern: stop re-litigating it and execute the next
accepted step. A different preference, speculative edge case or repeated reviewer objection is not
new evidence. Do not create a checklist file, new gate, recon pass or review round to prove that
nothing changed. Record the disposition briefly in the existing thread or UNSTUCK receipt.

New contradictory evidence or an explicit changed user requirement: reopen only the affected
decision and retain the rest of the plan. Diagnose a genuinely unknown failure with
[`/debug-mantra`](../debug-mantra/SKILL.md); if resolving it requires changing existing code whose
impact is not yet traced, use a bounded [`/recon`](../recon/SKILL.md) on that seam before revising the
step. These are conditional routes, not mandatory reviews of an unchanged plan. Never use prior
approval to dismiss a demonstrated failure, changed requirement or required safety check.

A fan of simultaneous genuine blockers is itself a stall signal — working them in parallel is
activity without movement. Rank them by critical path to the re-anchored milestone, act only on
the first, and file or record the rest into the work's existing durable intake (issue tracker,
queue, or ledger — never a new artifact). They are **queued**, not parked: queued items are real
outstanding work with a recorded home; parked items are cogs or polish that may never be done.
This queue rule covers blockers to the current goal. An incidental finding outside that goal goes
to root `PARKED/` under `PARKED/README.md` and may be promoted during later triage.

### Rung 4 — Choose one goal-moving action

Choose the first safe option that applies:

1. execute the already accepted plan or next committed step;
2. fix one narrow, evidenced foundational blocker, then resume the plan;
3. use an existing seam, supported command, or bounded manual bridge instead of building machinery;
4. ask the operator one crisp decision that genuinely cannot be inferred.

**No Bandages / No Painkillers Law.** Never apply temporary hacks that kick the can down the road:
- Do NOT disable tests, silence type/lint errors (`@ts-ignore`, `# noqa`, suppressed asserts), or weaken contracts to simulate progress.
- Do NOT patch call-site symptoms when the root cause is a broken invariant.
- If the blocker requires a multi-file structural or architectural remedy, do NOT apply an inline hack—transition cleanly to `/workhorse` to execute the governed 7-rung solution.

**Recurrence tripwire.** A narrow fix stops being the smallest move the second time the same
*class* of blocker appears: a repeated narrow fix is symptom relief with a demonstrated failure
rate. If the ledger, changelog, or issue history shows this blocker's class was narrowly fixed
before, hand the thread to `/workhorse` for the durable root-cause fix — or file the gap and take
the bounded bridge once, explicitly labeled a bridge, not a fix.

Do not produce a new multi-step plan unless the old one is invalidated by evidence. Park optional
ideas in the current thread or existing project document; do not create a new artifact merely to
park them.

If two plausible paths remain and the choice materially affects the outcome, run **one** `/consult`
with a binary question: “Which option advances the stated milestone with fewer new assumptions?”
The coordinator breaks the tie. Do not retry if consult failed or is part of the stall; choose the
simpler safe path or ask the operator directly. No review of the review and no cap extension.

Before acting, retain normal authorization and safety boundaries. `/unstuck` removes self-created
process debt; it never grants permission to push, publish, delete, spend money, bypass a gate, or
perform an irreversible operation.

### Rung 5 — Act once, verify movement, return control, exit

Take the selected action, after the ladder-wide owner check when it would write or dispatch under an owning workflow. Then check the milestone itself, not the machinery around it.

**Return control through the owning workflow.** For batch runners or orchestrators (`merge-cleanup`, `jog`, `marathon`, Kickstart, Flywheel), a micro-action such as resolving one conflict, granting a permission or deleting a stale lock is only the first beat of the recovery, and like every write or dispatch under the parent it comes only after the ladder-wide owner check. First re-read the parent's existing record and apply its terminal boundary: a terminal handback is read-only, and uncertain terminal or prior-outcome state holds. Before replacing a writer, prove the prior writer and its associated writers stopped under the owner's rules; live, paused or unknown ownership holds, and diagnosing it does not transfer it. Then reconcile any saved result before a rebuild. Re-enter only through the owner's supported verb for the item's actual state (Workhorse step 5, Jog's recovery order), on the same record, attempt history, absolute deadlines and remaining budgets, never creating a second writer, a fresh allowance or an extended deadline. The recovery is complete when the owner's loop is moving again under its own rules, or its hold, terminal state or exact blocker is reported.

Return this receipt:

```text
UNSTUCK
Goal: <original outcome>
Stall: <what was consuming motion>
Move: <single action taken or exact decision requested>
Evidence: <observable milestone change or named blocker>
Queued: <genuine blockers filed to durable intake, or none>
Parked: <non-blocking cogs/polish, or none>
Next: <one next task state>
```

If the action did not move the goal, do not invent another mechanism. Name the falsified assumption,
reclassify the blocker once, and either take the now-obvious existing path or stop on the exact
external dependency. The skill ends when movement resumes or the real blocker is legible.

If `/workhorse` invoked this skill, return to that parent ladder once movement resumes. Resume at the
appropriate rung for the action; its governance, preservation, verification, and ledger closeout
still apply. `/unstuck` is a blocking interrupt, not an escape from the parent workflow.

**Bi-directional watchdog handshake:** If the stall stemmed from a recurring defect class, architectural flaw, or broad dependency conflict, hand off to `/workhorse` for the durable root-cause fix; `/workhorse` must report and follow the owning workflow's disposition, re-entering that workflow by its own rules (Workhorse step 5) only when the owner allows it.

## Routing boundary

- Start a complex problem from scratch with `/workhorse`.
- Minimize an implementation that is otherwise moving with `/ponytail`.
- Diagnose an unknown failure with `/debug-mantra`.
- Park scope creep against a confirmed release target with `/laser-focus`.
- Interrupt a live process whose activity no longer advances its goal with `/unstuck`.

The shortest path back to the plan is the product.
