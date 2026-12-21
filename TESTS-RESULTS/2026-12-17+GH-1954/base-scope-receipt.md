# GH-1954 base and scope receipt

candidate HEAD: 17372e6d19f144795145e069801594faa25c0b93 (the receipt commit after this adds only files under TESTS-RESULTS/2026-12-17+GH-1954/ and relay-system/)
base: 50ddc0d49a09bc7fd38471039469b0afc2af23c9

## 1. step9-before.txt vs base slice
$ git show 50ddc0d49:skills/1-hourly/start-task/SKILL.md | sed -n 425,433p | cmp - TESTS-RESULTS/2026-12-17+GH-1954/step9-before.txt
exit=0 (0 = byte-identical)

## 2. step9-after.txt vs HEAD slice
$ sed -n 425,438p skills/1-hourly/start-task/SKILL.md | cmp - TESTS-RESULTS/2026-12-17+GH-1954/step9-after.txt
exit=0 (0 = byte-identical)

## 3. Complete changed paths
$ git diff --name-status 50ddc0d49..HEAD
```
A	PROJECT/2-WORKING/GH-1954-START-TASK-RISK-DISCLOSURE.md
A	TESTS-RESULTS/2026-12-17+GH-1954/manual-check.md
A	TESTS-RESULTS/2026-12-17+GH-1954/pdda-run.log
A	TESTS-RESULTS/2026-12-17+GH-1954/provenance.jsonl
A	TESTS-RESULTS/2026-12-17+GH-1954/step9-after.txt
A	TESTS-RESULTS/2026-12-17+GH-1954/step9-before.txt
A	relay-system/2026-12-17/gh1954-final.codex.md
A	relay-system/2026-12-17/gh1954-plan.codex.md
M	releases.db
M	releases.sql
M	skills/1-hourly/start-task/SKILL.md
```
exit=0

$ git diff --stat 50ddc0d49..HEAD
```
 .../GH-1954-START-TASK-RISK-DISCLOSURE.md          | 114 +++++++
 TESTS-RESULTS/2026-12-17+GH-1954/manual-check.md   |  27 ++
 TESTS-RESULTS/2026-12-17+GH-1954/pdda-run.log      | 336 +++++++++++++++++++++
 TESTS-RESULTS/2026-12-17+GH-1954/provenance.jsonl  |   2 +
 TESTS-RESULTS/2026-12-17+GH-1954/step9-after.txt   |  14 +
 TESTS-RESULTS/2026-12-17+GH-1954/step9-before.txt  |   9 +
 relay-system/2026-12-17/gh1954-final.codex.md      | 123 ++++++++
 relay-system/2026-12-17/gh1954-plan.codex.md       | 178 +++++++++++
 releases.db                                        | Bin 2433024 -> 2437120 bytes
 releases.sql                                       |   9 +-
 skills/1-hourly/start-task/SKILL.md                |   6 +
 11 files changed, 816 insertions(+), 2 deletions(-)
```

## 4. Skill diff
$ git diff 50ddc0d49..HEAD -- skills/1-hourly/start-task/SKILL.md
```diff
diff --git a/skills/1-hourly/start-task/SKILL.md b/skills/1-hourly/start-task/SKILL.md
index 7bd19613d..044cda7ef 100644
--- a/skills/1-hourly/start-task/SKILL.md
+++ b/skills/1-hourly/start-task/SKILL.md
@@ -430,6 +430,12 @@ in Step 1. Apply it during clone provisioning, final verification and every push
    query `gh pr list --head <branch>` to verify whether the PR was registered before
    re-executing. Include the problem/result, issue mapping,
    relevant validation and relay evidence, dependencies and remaining limitations.
+   When the target's review-routing or Slow Path policy gates on a per-issue rating (for example
+   PDDA frontmatter `risk` / `ratings_provisional`), read each tracked issue's value from the one
+   place that policy names, never a copy (in a PDDA repo that is the plan doc's frontmatter, not
+   `releases.db`), and state it in the PR body. When it is missing or provisional, name the route
+   the policy assigns (for example its Human-Mandatory Floor) so the author can rate the plan doc
+   before review (GH-1954). This writes no rating and changes no routing; with no such policy, skip it.
    For each tracked issue, write `Closes #N` only when the issue map shows it fully delivered
    and either proof holds: the Step 8 final review's Approved verdict, from a reviewer chosen
    and recorded as [merge-cleanup](../../2-daily/merge-cleanup/SKILL.md) Step 5 requires of an
```

## Classification
- `skills/1-hourly/start-task/SKILL.md`: the change (6 insertions, 0 deletions).
- `PROJECT/2-WORKING/GH-1954-*.md`: plan doc (intake).
- `releases.db`, `releases.sql`: GH-1954 row written by `roadmap pickup` and `roadmap update --accepted-start` (canonical writer).
- `TESTS-RESULTS/2026-12-17+GH-1954/*`: evidence.
- `relay-system/2026-12-17/gh1954-*.md`: QA transcripts.
- No script, no `test/` file, no `validate.sh` change.
