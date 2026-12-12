# #1745 baseline (before-rule partial example), captured 2026-12-01 before the first push

command (exit 0): `gh pr view 1745 --repo HiQS-Labs/XYZ-forge --json number,state,isDraft,baseRefName,headRefOid,body,url`
state=OPEN isDraft=False base=development head=15b0cec012357b078322e87039528d9d3c60752c url=https://github.com/HiQS-Labs/XYZ-forge/pull/1745

Authored reference-and-reason line (verbatim): `Refs #1738 (not `Closes`: this is a draft with unreviewed fixes). Plan: `PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md`.`
Body self-label (first line): `**DRAFT: not approved. Final QA round 4: FAIL; the round-4 blocker (a changed base SHA, including a rollback, must force an acceptance re-read at the fresh base) and its nit (stale selector wording) w`
Generated additions in the body (CodeRabbit/release-notes lines): 4 matching line(s).

Reading (MANUAL): an open PR whose body labels itself an unapproved draft, written under the old text (no keyword rule). It uses
`Refs`, and states why (`not Closes: this is a draft with unreviewed fixes`) but not what stays open and where. It is a
before-rule partial example, not a missed closure (it is unmerged and unreviewed).
