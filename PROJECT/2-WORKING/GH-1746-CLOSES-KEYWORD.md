---
title: "GH-1746: start-task Step 9 writes `Closes #N` when a PR fully delivers its issue (Refs only for partial)"
status: active
created: 2026-12-01
updated: 2026-12-01
owner: operator (via /start-task)
gh_issue: 1746
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1746
doc_type: feature
complexity: 1
risk: 1
effort: 1
ratings_provisional: false
branch: docs/XYZ-forge-gh1746-closes-keyword-2026-12-01
non_goals:
  - Any change to `utils/py/marathon_drive.py` (Jog lane PRs are already fixed by GH-1234)
  - Merge-cleanup, `jog land`, or the rest of #1340 (the merge step that closes issues stays task 7)
  - Closing any issue from start-task itself (`Closes` is a merge-time keyword; the existing "do not close issues prematurely" rule stands)
  - #1745 (the stale-issues skill PR)
  - Scripts, new suites, registry entries (GH-831)
goal: >
  A start-task PR that fully delivers its issue closes it on merge into the default branch, and a
  partial one leaves it open with the reason stated.
---

# GH-1746 — closing keyword in start-task Step 9

## Status

| What was just completed | What's next |
|---|---|
| Intake, rating (`rated 45/30/50/90`) and plan written. Plan QA round 1: FAIL (1 blocker, 2 should, 1 nit), all accepted and the plan revised. | Plan QA round 2, then the Step 9 edit, readback, final QA, PR. |

## Observed problem (base `4f6df7a0b`)

`skills/1-hourly/start-task/SKILL.md` Step 9 asks the PR body for "the problem/result, issue mapping, relevant
validation and relay evidence, dependencies and remaining limitations" and says nothing about a closing keyword.
Agents therefore default to `Refs #N`, and fully delivered issues stay open after merge (issue #1746 evidence: a
2026-11-30 sweep of 75 open issues in another repo found no merged PR using a closing keyword; two fully fixed their
issue and said `Refs`; this repo's own open draft PR #1745 for #1738 says `Refs #1738`, which is a reference form but
not a third missed closure because it is unmerged and unreviewed). Counts come from the issue body and were not re-derived
here.

Already covered elsewhere (not touched): the Marathon writer emits `Closes` only when `--lane-closes-issue` is passed
(`utils/py/marathon_drive.py:137-143`, flag opt-in at `:1209-1211`; GH-1234 added it). **Current Jog baseline:** Jog
removes that flag before dispatch (`utils/py/jog_run.py:497-523`, "A one-phase lane is not proof of whole-issue delivery
(GH-1344)"), so a Jog lane PR for a named issue writes `Refs` today; that is GH-1344's deliberate choice and #1340 task 7's
domain, and it is out of scope here. `express` writes `Closes` (`utils/py/express.py:1148`). The broad
closing owner is #1333 / #1340 task 7, which is decided but not implemented (`PROJECT/PDDA.md`, "Closing an issue at
merge"). Prior-art recon listed #1343 and #1562 as possible existing fixes; both are policy-only text for other
asks (PDDA decisions 4-6; Kickstart defaults) and neither touches start-task's PR body. Operator decision on scope:
fold into #1340 as a tracked task delivered here (#1340 comment 7328618730; #1746 comment 7328619476).

## Preflight bet

- **Outcome sought:** a fully delivered start-task issue closes at merge; a partial one stays open and says why.
- **Smallest viable bet:** one added passage (two sentences) in Step 9 of `SKILL.md`. Not built: any script, validator,
  hook or test that inspects PR bodies; any change to the merge step.
- **Alternatives rejected:** (a) leave it to the merge step alone (task 7) — rejected because the PR body is where
  GitHub's keyword lives and the merge step cannot add it retroactively without an extra edit; (b) a PR-body linter —
  rejected as machinery out of proportion to a two-sentence instruction and forbidden as a new test (GH-831).
- **Rollback / containment:** revert the one commit; the only effect is on PR bodies written by future start-task runs.

## Requirements (issue #1746, with operator answers)

1. R1: Step 9 tells the agent to write `Closes #N` for each tracked issue the PR's issue map shows fully delivered,
   judged per issue (a shared PR can close one issue and only reference another). The reference is `#N` for an issue in
   the PR's own repository and `OWNER/REPO#N` for a tracked issue in another repository, using the identity already in the
   issue map (Step 1).
2. R2: "Fully delivered" uses #1340 task 7's proof conditions, **either** of which suffices: condition one, a reviewed
   whole-issue coverage assertion (here: the Step 8 final review's Approved verdict states the PR covers the whole of #N;
   an issue with no `## Acceptance` section, like #1746, can only use this one); condition two, a **nonempty**
   `## Acceptance` checklist with every item checked (empty or missing list is not proof).
3. R3: Otherwise write `Refs #N` plus one line on what stays open and where.
4. R4: Never write "does not close #N" (GitHub still closes on that phrase, #1333); write "leaves #N open".
5. R5: The closeout comment records which form was used, per issue.
6. R6: This PR's own body follows the rule: `Closes #1746` if it fully delivers, `Refs #1340`.

## Smallest affected surface

`skills/1-hourly/start-task/SKILL.md` Step 9 only (the PR-body sentence, near line 401), plus the usual PDDA plan doc,
ledger row, relay threads and `TESTS-RESULTS/2026-12-01+GH-1746/` evidence. The Step 9 closeout-comment bullet list
already names "what stays open"; R5 is carried by the same inserted passage, so no second edit site.

## Ordered implementation list

1. Insert the passage into Step 9 after the sentence ending "dependencies and remaining limitations." Verify inline:
   `git diff` shows only that insertion in `SKILL.md`.
2. Manual check (no new test, GH-831): read Step 9 from the skill entry point as an agent about to write a PR body and
   record, under `TESTS-RESULTS/2026-12-01+GH-1746/manual-checks.log`, the form chosen for four cases: (a) issue with
   Approved whole-issue assertion -> `Closes`; (b) partial delivery -> `Refs` + one line; (c) nonempty all-checked
   Acceptance, no assertion -> `Closes`; (d) empty/missing Acceptance and no assertion -> `Refs`. Red control: the
   unchanged base text (`git show origin/development:skills/1-hourly/start-task/SKILL.md`) gives no instruction for any
   of the four and no `leaves #N open` wording (grep count 0), so the check detects the missing rule.
3. Two-PR readback (the issue's own verification, "read one PR of each kind"). Commit the intended PR body as
   `TESTS-RESULTS/2026-12-01+GH-1746/pr-body.md` before the push. After Step 9 emits the PR, run `gh pr view <n> --json
   baseRefName,headRefOid,body` and diff the emitted body against that file; record the output in the closeout comment and
   handoff (a second push would re-run the full gate, so the post-emit readback is not committed). Complete kind: this PR,
   `Closes #1746` (final QA Approved states it covers the whole issue) with base `development`. Partial kind: this PR's
   `Refs #1340` plus one line on what stays open (tasks other than the folded #1746 task) and where (#1340), and the
   existing open draft PR #1745 (`Refs #1738`, body states what is unreviewed) read as the before-rule partial example.
   The red side is the base text (zero `Closes #` / `Refs #` / `leaves #N open` in Step 9, measured in step 2).
4. Smoke (docs-only): main path = read the new Step 9 from `SKILL.md`'s top (Workflow list item 9); adjacent path = the
   closeout-comment bullet and `todo-list` §4 still agree ("Never close or relabel here" vs `Closes` keyword at merge).
5. Run the docs gate route (`utils/pdda/pdda.sh run`) on the final diff; qualification per Step 9 in a disposable clone.

## Risks

- A reader could take `Closes` as permission for start-task to close issues now. Mitigation: the passage says the
  keyword takes effect on merge, and the existing "Do not close issues ... prematurely" sentence is unchanged.
- Task 7 is decided but unimplemented; the passage cites its conditions rather than restating the merge-step logic.

## Rating (2026-12-01)

`rated 45/30/50/90` (pri/sev/appeal/effort). Severity 30: no data loss; consequence is fully delivered issues staying
open until swept by hand. Priority 45: recurring across several PRs per the issue, and #1340 task 7 depends on the PR
body agreeing with the merge step. Appeal 50 (neutral, no operator value). Effort 90: one passage. Recurrence: the
issue's sweep names two fully fixed LTVera cases closed by hand (#1300 -> #1299, #1302 -> #1250) plus the SP1-SP4 fold PRs
that used `Refs`; those counts are from the issue, not re-derived, and the trend is unknown (no prior-window count). No
operator override.

## Checkout Manifest

- Task clone: `XYZ-forge-gh1746-closes-keyword-2026-12-01` (sibling of the primary, branch `docs/XYZ-forge-gh1746-closes-keyword-2026-12-01`, base `4f6df7a0b`). Hooks installed and checked.

## Per-issue acceptance map (issue #1746 "Done when")

| Item | Where satisfied |
|---|---|
| A fully delivering start-task PR closes its issue on merge | R1/R2 passage in Step 9; this PR's own body uses `Closes #1746` |
| A partial one leaves it open with the reason stated | R3/R4 passage (`Refs #N` + one line, "leaves #N open") |
| Verify by reading one PR of each kind; no new test | Two-PR readback of this PR (`Closes #1746`, `Refs #1340` + line) and the #1745 partial example (step 3), plus `TESTS-RESULTS/2026-12-01+GH-1746/manual-checks.log` (four read-through cases) |
