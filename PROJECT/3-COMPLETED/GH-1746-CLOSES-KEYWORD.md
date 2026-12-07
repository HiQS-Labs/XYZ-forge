---
title: "GH-1746: start-task Step 9 writes `Closes #N` when a PR fully delivers its issue (Refs only for partial)"
status: Complete
created: 2026-12-01
updated: 2026-12-03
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
| Plan QA Approved round 3 of 3 (reviewed `d6e9f474b`). Step 9 passage built; manual checks, red control and smoke recorded under `TESTS-RESULTS/2026-12-01+GH-1746/`. Final QA Approved round 3 of 3 (reviewed `dc44d3fe9`), asserting the PR covers the whole of #1746. | Qualify and push from a disposable clone, open the ready PR (`Closes #1746`, `Refs #1340`), record `pr-readback.md`. Not merged here. |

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

Order follows start-task Steps 7 to 9 (smoke and qualification before publication, readback after it).

1. Insert the passage into Step 9 after the sentence ending "dependencies and remaining limitations." It keeps the
   default-branch condition (the keyword acts when the PR merges into the default branch, `development`) and the
   either/or proof. Verify inline: `git diff` shows only that insertion in `SKILL.md`.
2. Manual check (no new test, GH-831): read Step 9 from the skill entry point as an agent about to write a PR body and
   record, under `TESTS-RESULTS/2026-12-01+GH-1746/manual-checks.log`, the form chosen for four cases and the sentence of
   Step 9 that answers each: (a) Approved whole-issue assertion -> `Closes`; (b) partial delivery -> `Refs` + one line;
   (c) nonempty all-checked Acceptance, no assertion -> `Closes`; (d) empty/missing Acceptance, no assertion -> `Refs`.
   Red control: the same read-through of the base text (`git show origin/development:...`) cannot cite any sentence, and
   a Python count over the Step 9 span gives `Closes #`=0, `Refs #`=0, `leaves #N open`=0 (command and output recorded).
3. Capture the before-rule partial example before the first push: `gh pr view 1745` (state, base, head SHA, the authored
   `Refs #1738 (not Closes ...)` line and the generated additions in its body) into
   `TESTS-RESULTS/2026-12-01+GH-1746/pr-1745-baseline.md`. Describe #1745 as an open PR whose body labels itself an
   unapproved draft, not as a missed closure.
4. Smoke (docs-only), recorded as `TESTS-RESULTS/2026-12-01+GH-1746/smoke-run.log`: main path = read the new Step 9 from
   the top of `SKILL.md` (Workflow list item 9); adjacent path = the closeout-comment bullet and `todo-list` §4 still
   agree ("Never close or relabel here" vs the `Closes` keyword acting at merge).
5. Commit the intended PR body as `TESTS-RESULTS/2026-12-01+GH-1746/pr-body.md` (`Closes #1746`, `Refs #1340` + one line
   on what stays open and where) and the `provenance.jsonl` for steps 2 to 4 (command, exit, decisive excerpt, verdict).
   Run final Codex QA (Step 8); its Approved verdict must state whether the PR covers the whole of #1746.
6. Qualify the exact approved commit and push from a disposable full clone (Step 9; the hook picks the gate route from the
   actual diff, `pdda.sh run` for docs). Open the ready PR with the `pr-body.md` text.
7. Post-publication readback receipt. After the PR exists, run `gh pr view <n> --json baseRefName,headRefOid,body` and
   record in `TESTS-RESULTS/2026-12-01+GH-1746/pr-readback.md` (plus a `provenance.jsonl` line): PR number, base
   (`development`), head SHA, the matched authored issue-map lines (`Closes #1746`; `Refs #1340` and its remaining-work
   line), a scan of the full emitted body for any unintended closing keyword, and any generated additions reported
   explicitly if the body differs from `pr-body.md`. Complete kind = this PR for #1746; partial kind = this PR for #1340,
   with #1745's baseline from step 3 as the before-rule example. Commit and push this evidence-only update through the
   ordinary qualification route, classified by its actual diff (TESTS-RESULTS only), not assumed to be the full gate.
   It does not change the approved skill text; the PR head moves by that one evidence commit and the closeout comment
   names both SHAs.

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

## Merge evidence

- commit d0a74c78041a landed 2026-12-02 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
