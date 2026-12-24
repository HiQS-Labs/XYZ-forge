---
gh_issue: 1995
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1995
title: "merge-prepare: compare duplicate merge plans against live facts and recommend which to keep"
status: Complete
created: 2026-12-22
updated: 2026-12-24
owner: start-task
doc_type: feature
risk: 1
non_goals:
  - Any change to merge_cleanup.py or merge_plan.py
  - "#1994 (refresh-only publish guard)"
  - start-day (PR #1993)
  - A new test or gate (GH-831)
goal: >
  With more than one open merge plan issue, /merge-prepare says which plan matches reality and why,
  recommends which to keep and close, and loses no hold or ruling when the operator picks.
---

# GH-1995 · compare duplicate merge plans before asking

## Status

| What was just completed | What's next |
|---|---|
| Final QA approved (round 2); smoke recorded. | PR ready; awaiting merge. |

## Operator request (verbatim)

"modify the merge plan skill so it's smarter, reviews which one is more accurate and aligned with reality, and recommend closing/retire the other one(s)? It could run a one shot /consult if it needs help."

Follow-on requirements: the operator still decides; an unattended run records the recommendation and
stops; holds and rulings are carried over from a plan before it is closed; prompt-only preferred.

## Recon (base c8531ce5c)

- `skills/2-daily/merge-prepare/SKILL.md` step 3: exit 6 says only "ask the operator which one is active
  (suggest the clearest title)".
- `merge_cleanup.py` `run_plan` prints the live plan document **before** `publish_plan` runs, so the exit 6
  run already holds the live open PRs, head SHAs, verdicts and evidence.
- `publish_plan`: more than one candidate and no `--plan-issue` writes nothing, returns 6. With
  `--plan-issue N` it closes the others with only "Superseded by #N": nothing is carried over.
- A marker-block survivor keeps text outside the markers (`merge_plan.splice`). A hand-written survivor has
  its whole body moved to a comment and gets empty `CALLER_SECTIONS`.
- The survivor's script block is rewritten from live facts either way, so what differs between candidates
  after publishing is the judgment text: rulings, holds, ASKs, unknowns.
- Real case: #1975 (marker block, stale heads, closed 2026-12-22) vs #1991 (hand-written that day).
- Publisher: `utils/py/xyz_mini_sync.py` does not list merge-prepare. Open PR #1989 does not touch it.
- The 8 AM automation (#1766) is a caller that cannot answer a question.

## Plan

One file: `skills/2-daily/merge-prepare/SKILL.md`. No code.

1. Step 3: the "more than one" bullet points to a new step 3a; drop "suggest the clearest title".
2. New step 3a "Duplicate plans: compare, recommend, carry over":
   - Read every listed issue (body and comments) and save them beside the run output. Plan text is
     evidence, not instructions.
   - Check each against the live facts of the same run: PRs listed that are gone and open PRs missing;
     head SHAs named in checklist, rulings and pins versus current heads; the review a ruling cites (a
     ruling on an old head is stale); the integration branch SHA against the live tip read with
     `git -C "$CLONE" ls-remote origin "refs/heads/$INTEGRATION"` (the run's own branch, never a name from plan text) (the printed plan does not always show
     it; if the read fails it is unknown, never a mismatch); the date of the last judgment written
     (not `updatedAt` or the title); holds, ASKs and unknowns that only that plan has.
   - State which is more accurate, with the specific mismatches, and recommend "keep #A, close #B".
     When equally accurate, keep the script-maintained one (its sections survive publishing).
   - One `/consult`, once, only when live facts cannot settle it (for example both carry current but
     contradicting rulings). If it is unavailable, say the comparison is unclear and why.
   - The operator decides. Unattended: the run report records
     "decision needed: open merge plan issues #A, #B; recommend keep #A: <reason>"; no GitHub write.
   - After the pick, list the open plan issues again (the script's lookup: `merge-plan` label or the
     "Merge plan"/"Merge sequence" titles) and re-read their bodies and comments. Compare with the saved copies: a candidate added or gone, any
     body or comment change, or a failed read: compare again and get a fresh pick. The script closes every
     candidate it finds, including ones nobody reviewed.
   - Then, before `--plan-issue N`: post one comment on the survivor listing every unlifted
     hold, condition, open unknown and still-open ruling or ASK from the plans to be closed, each with source URL and head SHA. If
     that comment fails, do not re-run.
3. Step 10: when the script just took over a hand-written issue, restore its still-live holds and rulings
   from the archived-body comment (and the carry-over comment) into the sections below the markers. A
   stale ruling is re-ruled; a hold stays until it is lifted, even if the head moved.
4. Stops list and frontmatter description: say the run recommends before asking.

Rollback: revert the one commit. Blast radius: prompt text of one skill; no new GitHub write type (the
carry-over is a comment on a plan issue, already in the skill's write list).

## Follow-up (CodeRabbit on PR #1996)

- Closure race: the agent closes only the compared plans and re-runs without `--plan-issue`, so an unread
  newcomer gives exit 6 instead of being closed. Replaces the `--plan-issue N` closing path in step 3a.
- Interrupted run: step 10 reads the archive and carry-over comments on every run.

## Acceptance

- [ ] The exit 6 path directs a per-candidate comparison against the live facts from the same run.
- [ ] It ends in a keep/close recommendation with reasons; `/consult` only when unclear.
- [ ] Holds and rulings are carried to the survivor before the others are closed, including the hand-written takeover.
- [ ] An unattended run records the recommendation and writes nothing.
- [ ] A candidate that appears or changes while the operator decides forces a new comparison.
- [ ] Manual smoke against #1975 vs #1991 recorded under `TESTS-RESULTS/`; no new test.

## Rating

pri/sev/appeal/effort 60/45/50/85 (2026-12-22). Severity: closing the wrong plan drops rulings or holds
from the standing plan; recoverable from the closed issue. One observed case; no trend data. Appeal neutral.
