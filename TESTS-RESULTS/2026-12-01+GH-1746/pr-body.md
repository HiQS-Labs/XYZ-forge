## Problem and result

`start-task` Step 9 listed what a PR body should carry but said nothing about a closing keyword, so agents defaulted to `Refs` and fully delivered issues stayed open after merge. Step 9 now tells the author, per tracked issue, to write `Closes #N` only when the issue map shows it fully delivered and either proof from #1340 task 7 holds: the Step 8 final review's Approved verdict states the PR covers the whole issue, or the issue has a nonempty `## Acceptance` checklist with every item checked. Otherwise it writes `Refs #N` plus one line on what stays open and where, says "leaves #N open" instead of the negated form GitHub still treats as a close, and uses the issue's identity from the issue map in every form (`OWNER/REPO#N` for another repository), and records the form used in the closeout comment. Docs-only: one passage in `skills/1-hourly/start-task/SKILL.md`; no test, script or registry entry (GH-831).

## Issue map

| Issue | Form | Why |
|---|---|---|
| #1746 | `Closes #1746` | Final QA Approved verdict states this PR covers the whole issue (Done-when: a fully delivering start-task PR closes its issue on merge; a partial one leaves it open with the reason). #1746 has no `## Acceptance` section, so it rests on the review assertion. |
| #1340 | `Refs #1340` | #1746 is one folded task of #1340. The rest of #1340 (its other tasks and task 7's merge-step closing logic) stays open and is tracked on #1340. |

Closes #1746

Refs #1340 (this PR delivers only the start-task PR-body task folded into it on 2026-12-01; the merge-step work of task 7 and the other tasks stay open on #1340.)

## Validation

- Plan QA (Codex relay): Approved on round 3 of 3, reviewed head `d6e9f474b` (`relay-system/2026-12-01/gh1746-plan-qa.md`).
- Final QA (Codex relay): Approved on round 3 of 3, reviewed head `dc44d3fe9` (`relay-system/2026-12-01/gh1746-final-qa.md`); rounds 1 and 2 found the dropped foreign-repo identity on the partial route and thin provenance rows, both fixed. Its Approved verdict states the PR covers the whole of #1746.
- Manual checks (`TESTS-RESULTS/2026-12-01+GH-1746/`): nine read-through cases (including a foreign-repo partial route) each answered by one quoted Step 9 sentence, with a red control on the base text (`Closes #`, `Refs #`, `leaves #N open` all 0); smoke of the entry point and the closeout bullet; the #1745 before-rule partial example; a post-publication readback of this PR body (`pr-readback.md`, pending: recorded after this PR is opened).

## Limitations

- Jog lane PRs still write `Refs` for a named issue: `utils/py/jog_run.py:497-523` strips `--lane-closes-issue` (GH-1344), which post-dates the premise in #1746. That stays with #1340 task 7 and is out of scope here.
- The issue closes only when this PR merges into `development`; nothing here closes it earlier.
