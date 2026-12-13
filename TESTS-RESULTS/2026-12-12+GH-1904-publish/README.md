# GH-1904 Delivery 2 manual checks — `merge_cleanup.py --plan --publish`

No new registered suite or test file (AGENTS.md *No new tests*, GH-831). These are the manual checks for the
Delivery 2 verification table in `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md` (rows P1–P14).

## How to re-run

```bash
python3 TESTS-RESULTS/2026-12-12+GH-1904-publish/check_publish.py "$PWD"
```

`check_publish.py` builds disposable fixtures under `$TMPDIR` (a bare origin and a primary cloned from it)
and replays PR and issue state through `gh_stub.py`, named by the existing `MERGE_CLEANUP_GH_BIN` hook. The stub
serves `pr list/view`, `issue list/view/create/edit/comment/close` and `label create`, logs every call, refuses
a label that was never created, and exits 9 on anything else.

## Result

`check-output.txt`: **32/32 passed** (26 before final QA round 1 added cases); each `provenance.jsonl` line carries the revision it ran against.

| Row | What was witnessed |
|---|---|
| P1 | No candidate: exactly `label create` then `issue create --label merge-plan`; the issue has the label, one marker pair, the snapshot, the checklist and the caller headings, and no comment. |
| P2 | Immediate re-run: zero writes, stderr "unchanged". A plan with a real proposed group (`key: pr71-pr72`) published from one dated clone and re-run from another: zero writes; the issue shows `<clone>`, never the local path. |
| P3 | One head moved: one edit and one comment naming that PR old → new; text written below the markers by hand is byte-identical; title is exactly "Merge plan <today> - origin"; new head in the body. A group member's head moves: one edit, same `key: pr71-pr72`. |
| P4 | A verdict change edits and comments; then a new "depends on #1" that removes #2 from the pins with heads and verdicts unchanged edits with "plan facts changed"; an identical replay writes nothing. |
| P5 | Merged, closed and opened PRs each get their line; an integration-only move gets "integration branch moved". |
| P6 | A hand-written "Merge plan: December" issue: label created first, old body posted as a comment, body replaced, label added, comment names a ticked-but-open PR, a merged-but-unticked PR and an open PR missing from the list. A matching hand-written checklist is still adopted ("matched the open queue"). A checklist row deleted by hand is rewritten. |
| P7 | One marker, end before start, two marker pairs: exit 2 naming the issue, zero writes. |
| P8 | Two candidates: exit 6 listing both, zero writes. `--plan-issue 51`: #51 adopted, #50 closed "Superseded by #51". A third candidate with #51 unchanged: only the close is written. A non-candidate number: exit 2. |
| P9 | The candidate is older than 35 look-alike issues ("Daily 8 AM merge plan automation", "Post-merge sequence QA…"), which are left alone; a `merge-batch` issue titled "Merge sequence z" is ignored; a lookup at the 1,000 cap exits 2 with zero writes. |
| P10 | A PR title containing the end marker, published twice with a head move: one marker pair, one snapshot, holding the new head. |
| P11 | A failed `issue create`: one attempt, exit 2. A create reported failed after the issue was made: the replay finds it and creates nothing. An edit followed by a failed comment: exit 2, and the message holds the comment text and "post this text only if it is missing". |
| P12 | `--publish` without `--plan`, `--plan-issue` without `--publish`: exit 2 with their own messages and no call. `--plan` alone: no issue or label call. Delivery 1's `TESTS-RESULTS/2026-12-12+GH-1904/check_gh1904.py` re-run at this revision: 97/97 (its receipt files are left at their Delivery 1 revision). |
| Helpers | Pinned PRs come first in the checklist (pin order), the rest in sequence order; a bare `- [x]` does not take the next line's `#N`; a CRLF copy of a block compares equal and keeps its date. |
| P13 | Live, from a fresh clone of XYZ-forge at `development@624ac40bd`: run 1 created https://github.com/HiQS-Labs/XYZ-forge/issues/1918 (label `merge-plan`, 1 open PR, NOT READY); run 2 printed "issue #1918 unchanged since 2026-12-12, not edited". Clone left clean. `live-run1.*`, `live-run2.*`. |
| P14 | Existing suites and the push gate: recorded with the PR. |

One defect was found by these checks before review: the pattern that strips the history section ran to the end of
the block when the heading was "Changes since …", so every second run looked changed (P2 failed). Fixed in the
commit after the first run of this checker.
