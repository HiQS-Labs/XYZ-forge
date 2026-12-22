---
gh_issue: 1984
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1984
title: "handsfree: honor explicit timer requests as a backup to native completion events"
status: Implemented — awaiting final Codex QA and PR
created: 2026-12-21
updated: 2026-12-21
owner: Noel Saw
doc_type: feedback
branch: docs/XYZ-forge-gh1984-handsfree-timer-backup-2026-12-21
effort: 1
complexity: 1
risk: 2
phases: 1
non_goals:
  - Editing skills/2-daily/advance/SKILL.md, skills/1-hourly/8-minutes/SKILL.md, flywheel or anti-stall (conflicts are reported as follow-ups)
  - Any new scheduler mechanism, section, flag, test, suite or tool (no new tests, GH-831)
  - Any new authority to write, merge or deploy
related:
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1842
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1852
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1879
goal: >
  Let an explicit operator timer request arm a backup timer alongside the native completion event in
  skills/1-hourly/handsfree/SKILL.md, with every wake checking live state first and doing nothing when the
  event path already handled the work.
---

# GH-1984 · handsfree: explicit timer requests as a backup to events

## Status

| What was just completed | What's next |
|---|---|
| Codex plan QA PASS in round 1 (`relay-system/2026-12-21/gh1984-plan-qa.codex.md`); handsfree edited in commit `946d6cbd4`; manual smoke recorded in `TESTS-RESULTS/2026-12-21+GH-1984/` | Final Codex QA, qualification gate on the approved commit, ready PR |

## Rating

`rated 45/20/50/90` (pri/sev/appeal/effort), 2026-12-21. Severity 20: an explicit operator request is refused
today, with no data loss and a safe fallback (the operator can re-ask or poll by hand). Priority 45: operator-requested,
but not blocking. Appeal 50: neutral, no operator preference supplied. Effort 90: a few sentences in one file.
Recurrence: no distinct incident count found; trend unknown. Related issues #1842, #1852 and #1879 touch the
event-first policy but none reports this refusal.

## Observed problem

`skills/1-hourly/handsfree/SKILL.md` Start step 3 (lines 54-57 at base `6f2e550e`):

> Prefer an exact native completion event for an awaited result. Do not arm a timer for a wait already covered by a
> suitable event continuation; stricter host/owner rules take precedence. Explicit timer requests do not create a
> heartbeat exemption from those rules.

The last sentence turns an explicit operator request for a timer into a refusal whenever an event covers the wait.

## Recon

- In handsfree, a grep of `event|exempt|heartbeat|covered|duplicate|backup|explicit` finds the contradiction only at
  lines 55-57. The default wake prompt (lines 111-120) reads "the live source of truth" but does not mention an
  event path that already did the work.
- Other skills that cite handsfree and carry their own event-first rule (not edited here; follow-ups):
  `advance` 228-231 ("no duplicate timer for an event-covered wait, even if periodic updates were requested") and the
  example at 292-294; `8-minutes` line 16 ("Only when no job or event covers the wait may the normal launch contract
  apply"); `flywheel` 163-165 ("only when no suitable event continuation exists ... Do not arm duplicate
  watchers/timers"); `anti-stall` 88-90 ("only the timer fallback Flywheel allows when no event continuation exists").
  `todo-list` 98 means a second parallel job, not an event, so it does not conflict.
- Because handsfree defers to "stricter host/owner rules", these owner rules keep blocking a backup timer in their own
  runs until each is aligned. Handsfree then says so and names the rule, which is the requested behaviour.

Triangulate: cell reversible x crossing, floor recon-lite + falsify. Falsified "advance and 8-minutes are the only
conflicting consumers" (flywheel and anti-stall conflict too); "line 56-57 is the only in-file contradiction" survived.

## Plan (one ordered list, verification inline)

Existing subsystem and writer: `skills/1-hourly/handsfree/SKILL.md`, edited in place. No new section or mechanism.

1. Replace lines 54-57 so they read:
   > Prefer an exact native completion event for an awaited result, and do not arm a timer for a wait a suitable event
   > continuation already covers. When the operator explicitly asks for a timer, including by invoking a timer skill such
   > as `/8-minutes`, arm it as a backup alongside the event, never instead of it; each wake first checks live state and
   > whether the event path already handled the work, and does nothing if so. Stricter host, platform or owner rules take
   > precedence: if one blocks the timer, say so and name the rule. A timer grants no new authority to write, merge or
   > deploy.
2. In the default wake prompt, extend "Read the original task and its live source of truth, including the exact CI/test
   run and commit SHA" with "and, for a backup timer, whether the event path already handled the work (if so, only the
   completion steps below apply)". This keeps the rule alive after context compaction.
3. Leave every other line alone. The "Do not claim a wake is armed until those checks succeed" sentence and the
   one-job, cap, deadline, readback and cancel rules are untouched.

Verification (no new tests): re-grep handsfree for the removed sentence and for contradictions; `git diff` shows only
steps 1-2; `utils/pdda/pdda.sh run` and the classified gate run on the final commit; manual read-through from the
consumer entry point recorded in `TESTS-RESULTS/2026-12-21+GH-1984/`.

## Preflight bet check

- Outcome sought: an operator's explicit timer request works as a backup, not a refusal.
- Smallest viable bet: reword step 3 and add one prompt clause. Not built: any flag, mode, second scheduler or edit to
  other skills.
- Alternative rejected: leaving handsfree alone and fixing each consumer separately. Handsfree is the scheduling owner
  that every consumer composes, so the consumers' rules would stay unreachable.
- Rollback: `git revert` of one commit restores the old sentence.

## Risks

- A backup timer lets a wake fire when the event already acted. Mitigated by the check-first rule in step 1 and the
  prompt clause in step 2; the timer stays bounded by the existing cap and deadline.
- Owner rules in advance, 8-minutes, flywheel and anti-stall still block it until aligned. This is reported, not hidden.

## Plan QA disposition

Codex round 1: PASS on all six questions; no findings to disposition. Two qualifications adopted into the follow-up list:
the `8-minutes` line 16 conflict applies to its factory-observation paragraph only, and an agent's general wish for
progress updates does not by itself activate the exception (only an explicit timer request does).

## Proposed follow-ups (not in this PR)

Each owner skill has its own event-first rule that handsfree defers to, so a backup timer stays blocked inside these
skills until each is aligned (handsfree names the rule when it refuses):

1. `skills/2-daily/advance/SKILL.md` 228-231 ("timer is fallback continuation only when no suitable native event ... even
   if periodic updates were requested") and the example at 292-294: allow an explicit backup timer, keep "no check-in request
   means no timer".
2. `skills/1-hourly/8-minutes/SKILL.md` line 16, factory observation ("Only when no job or event covers the wait may the
   normal launch contract below apply"): an explicit `/8-minutes` is itself the explicit timer request.
3. `skills/2-daily/flywheel/SKILL.md` 163-165 ("only when no suitable event continuation exists ... Do not arm duplicate
   watchers/timers") and `skills/1-hourly/anti-stall/SKILL.md` 88-91: add the explicit-request backup exception or leave
   as is if Flywheel runs should keep refusing.

## Result

Final diff: `skills/1-hourly/handsfree/SKILL.md` (step 3 reworded; one clause added to the default wake prompt), this doc,
the plan and final QA relay threads, the smoke receipt, and the ledger row. No test, suite or tool added.

## Lessons Learned (For Future Agents)

- Changing the scheduling owner does not change the skills that carry their own stricter rule. `advance`, `8-minutes`,
  `flywheel` and `anti-stall` still block a backup timer; see "Proposed follow-ups" above.
