---
gh_issue: 1768
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1768
title: "Flywheel scope ends at a viable-PR handoff (skills and generator edits)"
status: In progress
created: 2026-12-02
updated: 2026-12-02
owner: start-task
doc_type: decision-implementation
effort: 1
complexity: 1
risk: 2
phases: 1
goal: "Make Kickstart, Flywheel and build_queue.py stop a live-repo Flywheel run at a viable-PR handoff manifest (#1328 R9), with no merge grant and no merge verbs."
---

# GH-1768 · Flywheel handoff seam: skills and generator edits

## Status

| What was just completed | What's next |
|---|---|
| Kickstart Step 4b, Step 6 banner, Step 8.6, R9 scoping; Flywheel scoped; `build_queue.py --handoff-only`. Codex relay: 4 rounds, Escalated at the cap (3 rounds of findings fixed and re-reviewed; the round-4 finding fixed after the cap, unreviewed). Walkthrough and red controls recorded. | Operator: review the round-4 fix or authorize one more review round, then merge; the supervisor redeploys `kickstart` and `flywheel` via `/skills-army-hq` after merge. |

## Rating (2026-12-02, from the #1768 proposal)

`pri 80 / sev 55 / appeal 50 / effort 80`. Every Flywheel day on a live repository repeats the stale-head loop until this lands; Days 8 and 9 start Dec 3.

## Decision being implemented

Operator accepted #1768 and #1328 R9 on 2026-12-02: a Flywheel run on a live repository delivers viable PRs plus a handoff manifest, then stops; posting the handback is terminal. Landing and merge sequencing belong to the receiving side (daily merge plan #1766, merge-cleanup, the operator and maintainers). This doc covers only the "Skills and generator" items of the #1768 checklist.

## Change

- `skills/1-hourly/kickstart/SKILL.md`: new section 6 **Step 4b** (manifest template, V1-V6, run-level invariants, `BASELINE: handoff` mirror before the Step 5 checkpoint, one refresh per PR per run, terminal rule); Step 6 scope banner (6.1-6.4 unchanged); Step 8.6 (a resume after the handback only re-reads and checks the terminal state); one R9 scoping sentence each in Parent steps 2 and 8, Child steps 5-6, KS-08, KS-09, KS-10, KS-11a/b, the section 6 intro and Step 1 (`LANDING_CLONE:` still pinned as the Jog primary); Step 2 item 5 (`--handoff-only`, the immediate fix for records already built). Step numbers unchanged.
- `skills/2-daily/flywheel/SKILL.md`: step 6 and the completion clause scoped to R9 for live-repo runs.
- `skills/1-hourly/kickstart/scripts/build_queue.py`: `--handoff-only` replaces the merge grant with "Merge nothing", drops the Flywheel per-PR approval line and rewords the own-PR queue verbs; it fails closed if the grant text it strikes has drifted; the replay command carries the flag. Default output is byte-identical.

No new file type, schema, script or test. Reversibility: Easy (text plus one opt-in flag; revert the commit).

## Verification

Manual checks under `TESTS-RESULTS/2026-12-02+GH-1768/` (no suite pins these Kickstart steps; GH-831): queue replay with and without the flag, default output identical to `origin/development`, fail-closed red control, a launch-and-resume walkthrough (moved base, zero dispatches, withheld draft untouched) and the `MERGED`/`PARKED` progress-log red control; `utils/pdda/pdda.sh run`; the existing `test/gh280-jog-marathon-adapter.sh` (loads `build_queue.py`).
