# GH-1879 factory-mode plan QA — Claude round 1

Reviewer: Claude `claude-opus-5-5` through Claude Code delegate
Frozen addendum: `16df7b163ee79fb9ea0e860a868095253ee2b6cd`
Verdict: **STATUS: Changes requested** (three Should findings)

## What this proposes

An opt-in `/8-minutes factory` mode watches a batch another owner already controls, using exact batch, child, PR/head, and writer-grant identities. It observes and routes without executing, admitting, landing, or retiring. It reuses the owner's existing timer or native completion event, falls back to the normal 8-minutes launch only when uncovered, caps observation at 20 handled wakes, and requires explicit rearm. Daily Planner, Conveyor, and Flywheel receive one recognition line each; handsfree is unchanged.

## How the existing system works, per this document

Daily Planner selects and takes intake; Conveyor prepares without admission; Flywheel/Jog/start-task own execution, attempts, writes, and terminal handoff. Flywheel/Kickstart own the one-time retirement audit. Default `/8-minutes` supervises children, remediates within grants, and retires eligible artifacts. Handsfree accepts caller prompts and refuses duplicate jobs. R9 ends at a viable-PR handoff manifest.

## What it's not

No registry, schema, daemon, scheduler, queue, adapter, execution owner, or new test suite. It does not expand batches, land automatically, replace an owner's timer, or prove host scheduling.

Phase 1 used only the addendum at `16df7b163`, without author history or supplementary sources.

## Source-backed findings

### Should 1 — observer could cancel the owner's reused timer

The addendum did not assign cancellation ownership, while the base wake prompt cancels at terminal/stop. An observer stopping a shared Flywheel job could silently strand the owner's CI wait.

Required correction: observer stop marks only its note terminal; only the owner cancels the shared job. Control: shared job remains active on readback and the next wake does no observer work.

### Should 2 — writer-race control missed an exact grant on the live child's PR

The control tested only a grant for a different artifact, leaving the impression that an exact grant allows a parent/child race.

Required correction: a live child's artifact is never parent-written, even with an exact grant. Extend the control to that exact case.

### Should 3 — Conveyor could hand its packet to a report-only observer as next owner

Conveyor's next owner remains `/jog N` or `/start-task N`; giving it to the observer could stall or dispatch incorrectly.

Required correction: next owner remains unchanged and the observer only also receives identities by reference. The observer neither dispatches nor admits.

## Optional corrections

- If an existing job cannot carry the observer prompt, observation stays unarmed rather than getting a replacement timer.
- Put the Daily Planner pointer after line 165, outside engine-only behavior claims.
- Unrelated findings are reported for intake; the observer files no issue without a grant.

All seven original manual controls were present, ownership sources otherwise matched, default behavior remained intact, and Conveyor needed only a Handoff sentence.

STATUS: Changes requested
