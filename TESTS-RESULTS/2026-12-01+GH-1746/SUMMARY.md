# GH-1746: start-task Step 9 closing keyword, manual verification

Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1746 (folded into #1340 task tracking) · base `4f6df7a0b` (development)

No new test, suite or registry entry (AGENTS.md "No new tests", GH-831). The change is one passage in
`skills/1-hourly/start-task/SKILL.md` Step 9; verification is a read-through with a red control, a smoke, and the two-PR
readback, recorded here with `provenance.jsonl`.

| Acceptance item (issue "Done when") | Check | Result | Red control | Evidence |
|---|---|---|---|---|
| A fully delivering start-task PR closes its issue on merge | read-through cases a, c, g, l1 (`Closes #N`, proof either/or with a reviewer independent per merge-cleanup Step 5, #1328 P5 condition met where it applies, merge-time only) | PASS | base Step 9 has 0 hits for `Closes #` | `manual-checks.log` |
| A partial one leaves it open with the reason stated | cases b, d, e, f, f2, h, i, j, k, l2 (`Refs #N` + one line, `leaves #N open`, the foreign-repo partial route keeps `OWNER/REPO#N`, closeout records the form; issues #1328 P5 names stay open until P5's own condition, order included, is met; same-family or unrecorded reviewers do not count) | PASS | base Step 9 has 0 hits for `Refs #` and `leaves #N open` | `manual-checks.log` |
| Verify by reading one PR of each kind | this PR for #1746 (complete) and #1340 (partial), plus #1745 as the before-rule partial example | baseline captured; post-publication readback in `pr-readback.md` | the base text answers none of cases a-l | `pr-1745-baseline.md`, `pr-body.md`, `pr-readback.md` |
| No contradiction with "do not close issues prematurely" / "never close or relabel here" | smoke, main and adjacent path | PASS | n/a | `smoke-run.log` |

Honest limits: the read-through is a reading of instruction text by its author, not an agent run; the stronger evidence is
the published PR body (`pr-readback.md`), which shows the form was written, not that GitHub closed the issue (that waits for
the merge into `development`).
