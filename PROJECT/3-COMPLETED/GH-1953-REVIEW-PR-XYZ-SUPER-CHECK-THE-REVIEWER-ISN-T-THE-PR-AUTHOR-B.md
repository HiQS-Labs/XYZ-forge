---
title: "GH-1953: review-pr-xyz --super: check the reviewer isn't the PR author before routing to a non-author human or blind control"
status: Complete
created: 2026-12-17
updated: 2026-12-17
owner: operator (via /express)
gh_issue: 1953
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1953
doc_type: documentation
complexity: 2
risk: 2
effort: 2
ratings_provisional: true
goal: >
  Express documentation update (GH-267 lane): review-pr-xyz --super: check the reviewer isn't the PR author before routing to a non-author human or blind control
---

# GH-1953 — review-pr-xyz --super: check the reviewer isn't the PR author before routing to a non-author human or blind control

## Status

| What was just completed | What's next |
|---|---|
| Documentation update qualified for /express; docs gate test/pdda-repo-contract.sh; no runtime coverage claim (green asserted at landing, Step 7; receipt in TESTS-RESULTS/) | Reconcile promotes this doc when issue #1953 closes |

## Acceptance Criteria

- [x] Documentation gate test/pdda-repo-contract.sh verifies doc hygiene, not runtime behavior; manual content/link/rendering evidence belongs in the operator summary. (Step 7 refuses to land unless it is green; the TESTS-RESULTS receipt records the run — express-suite, not the full pre-push gate).
- [x] Bounded diff (express qualification passed).

## Merge evidence

- (recorded at landing by the /express driver)

## PRS proposal

- pri 70: express hotfix critical path priority
- sev 60: express lane bounded fix severity
- appeal 50: express lane neutral appeal default
- effort 85: express lane cheap single-suite effort

## Lessons Learned (For Future Agents)

- Landed via the /express fast lane (GH-267): the fix, its suite and this doc moved as
  one motion (plus the CHANGELOG entry when CHANGELOG_WRITES=branch); consult the .tick express-fired event for the
  run's receipts. Operator-supplied summary: 8-line SKILL.md wording in review-pr-xyz Super Mode §2; gh pr view --json author,commits verified against a live PR; no links/images added; codex attested PASS on b849e708
