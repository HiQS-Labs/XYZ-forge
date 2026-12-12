---
name: anti-stall
description: >-
  Name which kind of stall a session is in and route it to the one existing
  skill or contract that gets it moving. Classifies the stall (a time limit
  already passed, a long job tied to the session, a red result that is
  undiagnosed or repeated, waiting on the operator for each retry, a child
  session waiting with no wake source, scope creep, a plain no-progress loop),
  examines the blocker once with /triangulate, then takes exactly one move through /unstuck,
  /workhorse, /todo-list, /handsfree, /sanity-check, /laser-focus, Kickstart's
  background-job and deadline contract, Flywheel's verified continuation, or an
  operator-approved retry budget. Manual only: trigger on /anti-stall, "why do
  we keep stalling", "how could we have caught this sooner", or "we're blocked
  again". It does not self-fire; /unstuck keeps the self-firing tripwires. Not a
  way to raise a cap, skip a gate, or replace the skill that already owns a
  stall you can name.
metadata:
  argument-hint: "[the stalled task, run or blocker]"
---

# /anti-stall — name the stall, route it once

`anti-stall` is a router, not a recovery framework. It answers one question:

> **Which kind of stall is this, and which existing skill or contract owns the way out?**

It owns no rule of its own. Every move below belongs to the skill or contract named beside it;
read that owner for the procedure. One pass, in order: **classify, examine, route, receipt.**

## 1. Classify the stall

Read the rows top to bottom and take the **first** one that fits. The order is the tie-break: a
stall that fits two rows is the earlier row, and the later one is handled after the session moves.
The one exception is stated under the table.

| # | Class | It fits when |
|---|---|---|
| a | Time limit already passed | The system clock, read now, is past a wall-clock cutoff or supervision deadline the run set. |
| b | Long job tied to the session | A job that will outlive this turn (a full gate, a gated push, a long build) is running as a child of the session, was already killed with it, or is about to start as one with nothing in row c or row d holding it back. |
| c | Red result, undiagnosed or repeated | A gate, test or publish attempt failed and its cause has not been read from the logs, or the last two reds in a row failed the same suites. A single red whose cause is already known is not this row. Its queued retry is, while attempts remain and nothing has changed since that red. |
| d | Waiting on the operator for each retry | An attempt cap is reached, the cause is already diagnosed, and every further attempt waits for a fresh approval. |
| e | Child session waiting with no wake source | A delegated session ended its turn "waiting" and nothing verified will wake it. |
| f | Scope creep | The work has grown past the request or the confirmed release target. |
| g | Plain no-progress loop | Turns pass with activity and no milestone change, and none of a-f fits. |

Row a is about time and row d is about a count: a reached attempt cap is row d, not row a, and
an expired run cutoff is row a even when a cap is also reached. Two identical reds in a row are
row c whether or not the cause is known, a cap is reached, or more attempts are already approved.

One exception to the order: a job that has **not started yet** is row c or row d, not row b, when
either fits (its red is undiagnosed or repeated, or its attempt still waits for approval). Nothing
is launched, in the foreground or the background, until that row's move is done.

If no row fits and the session is waiting on a wake source it has verified, say
`anti-stall: none, waiting on <source>` and stop. A healthy wait is not a stall.

## 2. Examine the blocker once

Run [triangulate](../triangulate/SKILL.md) on the blocker, one time. It is the only examination
step here: do not stack a second review, consult or recon pass on top of it.

Honour its Step 0 (0a and 0b). When triangulate routes to a single skill or stops there, that
result is the examination. A purely mechanical stall (re-reading the clock, checking for a wake
source, moving a job to the background) has no opposing lenses, so it exits at Step 0 and goes
straight to routing.

For a red result (row c), capture the failing log first: it is the evidence the examination runs
on. The examination may change two things only: the class, if the evidence shows a different row
(reclassify once, then route), and, inside row c, whether the cause is small and known or large
or unclear. Learning the cause is not a different row: a stall that entered as row c stays row c
through its retry decision, and its queued retry stays held until something has changed.

## 3. Route to exactly one move

| Class | The one move | Owner |
|---|---|---|
| a | Re-read the system clock, hold, and ask the operator for an explicit extension, naming the limit and how far past it the run is. On resume keep the original absolute deadline; never reset or extend it yourself. An attempt budget replaces a wall-clock cutoff only when the operator says so. | [kickstart](../kickstart/SKILL.md) section 6, "Step 8. Resume under the original deadline" |
| b | Still live or not yet started: put the job on the owning workflow's supported background path and keep its logs while it runs. The owner's continuation rules decide the wait (see below). Already killed: owner recovery first, and no fresh launch on its still-active reservation until that is done. | [kickstart](../kickstart/SKILL.md) "Long Operations (Background-Only Execution, KS-07)" and section 6 Step 7; Flywheel "Wait on the result that can unlock work"; for the killed job, Kickstart "Transition 4: Interruption & Session Recovery" |
| c | Two identical reds in a row (the same suites failing): stop and report before any retry or budget decision, even when the cause is known, a fix was tried between them, another is proposed, or attempts remain approved. Otherwise diagnose before retry: capture the failing logs (per-suite gate logs are removed when the gate exits) and run the step 2 examination on them, then spend another attempt only if something changed since the last red. A cause that is large or unclear goes to workhorse, with those logs. | [workhorse](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/workhorse/SKILL.md) |
| d | Ask the operator **once** for a bounded retry budget, in one sentence: "up to N attempts; stop after 2 consecutive reds failing the same suites". If it is granted, the override is the operator's, the workflow owner applies it only through its reservation path (see below), and the receipt repeats the bound. If it is not granted, park the blocked item with todo-list and continue the rest. | [flywheel](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/flywheel/SKILL.md) "Accounting belongs to the operation's owner"; [todo-list](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/todo-list/SKILL.md) |
| e | Check that the child has a wake source that will notify (a background task or a native watcher). If it has none, nudge it once. On wake, verify the live head and the actual terminal result before resuming; if no continuation can be armed, say so instead of promising a wake. | [flywheel](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/flywheel/SKILL.md) "Wait on the result that can unlock work" |
| f | One branch rule: new input measured against a confirmed release target goes to laser-focus, even when it is also claimed to block the milestone. Anything else is one claimed blocker whose necessity is in doubt, and goes to sanity-check. | [laser-focus](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/laser-focus/SKILL.md); [sanity-check](../sanity-check/SKILL.md) |
| g | Hand the session to unstuck and follow its ladder. | [unstuck](../unstuck/SKILL.md) |

**Row b, the background path.** The owner decides how a long job runs; this skill defines no
mechanism. Kickstart's contract is the host's native background execution with a completion
notification that survives the turn, a host-native detached operation where the background tool
kills long jobs, and a halt (never a foreground run, never a timer standing in for completion)
where the host offers neither. A verified native completion event is the wait: consume it as is.
[handsfree](../handsfree/SKILL.md) is only the timer fallback Flywheel allows when no event
continuation exists and its capability checks pass. For a job already killed with its session,
Kickstart's recovery comes first: prove the job and its children stopped, adopt any saved result,
and reconcile the reservation through its owner (Flywheel "Accounting belongs to the operation's
owner"), which keeps the consumed attempt.

**Row d, where a retry budget is applied.** An approved budget changes what the reservation admits
only at the owner's booking step. For the publish cap that is the `attempt-start` booking command in
[`utils/py/gate_receipt.py`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/utils/py/gate_receipt.py),
which reads `LANE_MAX_ATTEMPTS` when it books. The workflow owner sets the approved value on that
command alone, never in the environment of the gate, test or push commands: a cap that leaks into
the gate breaks the gate (#1734). The operator or the owning orchestrator records the approval and
its bound in the run record or the issue; this router books nothing. An approved extra round
that finishes `completed` archives the whole record, which clears older stuck rows
(`gate_receipt.py attempt-status --task T --accounting-root PRIMARY` lists them). Re-firing a parked lane is an
explicit operator override under the "Commit to the QUEUE" rail in
[AGENTS.md](https://github.com/HiQS-Labs/XYZ-forge/blob/development/AGENTS.md).

## 4. Receipt

```text
ANTI-STALL
Class:    <a-g, or none>
Evidence: <the fact that decided the class: clock reading, log line, token or job state>
Move:     <the one move taken and the owner it was handed to>
Earlier:  <what would have caught this stall sooner>
```

After the receipt, the owner's skill or contract runs the recovery. If the session stalls again,
run this router again from row a; do not carry the old class forward.

## Limits

- **It routes; it does not own.** No scripts, no state of its own, no new definition of a detached
  job, a deadline, a child handoff or an attempt reservation. Those stay with Kickstart, Flywheel
  and the reservation's owner.
- **It never widens authority on its own initiative.** It does not raise a cap, pass an override
  flag, reset attempt history, or change a gate. An override the operator has explicitly
  authorized is the operator's act, applied by the workflow owner as row d describes.
- **It never bypasses the push gate.** No `--no-verify` and no `XYZ_SKIP_PREPUSH`, with or without
  an override.
- **It grants no permission** to push, publish, merge, delete or spend. The session's existing
  authorization and safety boundaries are unchanged.
- **It does not self-fire.** `/unstuck` keeps the self-firing tripwires; this skill runs when the
  operator asks.

## Neighbors

- [unstuck](../unstuck/SKILL.md): the self-firing interrupt and recovery ladder; row g ends there.
- [triangulate](../triangulate/SKILL.md): the single examination step.
- [laser-focus](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/laser-focus/SKILL.md):
  replaced `/finish-line` in this repo (GH-1585); `/finish-line` survives only as a retired personal alias.
- Origin: the five stalls of Flywheel Run D ([#1719](https://github.com/HiQS-Labs/XYZ-forge/issues/1719)),
  rows a-e, filed as [#1742](https://github.com/HiQS-Labs/XYZ-forge/issues/1742).
