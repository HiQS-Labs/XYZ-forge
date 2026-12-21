# GH-1950 · Final instruction walkthrough

From merge-cleanup Step 7 in the disposable verification clone at f3d82e704, follow the batch path and then the individual classifier. These are manual decisions using observed data and counterexamples. The existing suites check surrounding contracts, not these decisions.

## Single and batch

Repeated the baseline queries with REST .commits count per PR, independently paginated pulls/NUMBER/commits and repository activity. Commands use the reporting repository as OWNER/REPO. The Git object database was read with generated trees isolated in the disposable verification folder. No originals were edited.

```text
gh api repos/OWNER/REPO/pulls/NUMBER --jq .commits
gh api --paginate repos/OWNER/REPO/pulls/NUMBER/commits --jq '.[].sha'
gh api --paginate -X GET repos/OWNER/REPO/activity -f ref=refs/heads/development -f activity_type=pr_merge
git show -s --format=%P LANDED
git show BEFORE:.merge-cleanup.json
git merge-tree --write-tree BEFORE HEAD_OID
git rev-parse LANDED^{tree}
```

Counts 6, 2, 4, 32, 16, 13 matched the complete lists ending in their respective PR heads. Checked ordered git patch-id --stable values from git show --format= --no-ext-diff --no-textconv --binary for each PR commit and the last N first-parent commits. None matched. A mismatch alone does not identify the boundary. Of 466 activity rows, exactly one per landing matched its ref and after OID. All six had before equal to the single parent, explicit false policy there, and clean replay equal to the landed tree. All six move from UNKNOWN to that parent. This only permits full review, never automatic GO.

As first-in-batch, 1622 uses the independently verified before OID. The batch range stays as recorded. At f3d82e704 the classifier alone accepted 1607 despite differing head and landed trees, but the standalone entry point rejected it before classification. The [corrected standalone walkthrough](intake.md) at c123d0071 verifies the full route. Stale-base overlap remains a separate check.

## Counterexamples and adjacent routes

- Reuse the same-file A then B rebase in TESTS-RESULTS/2026-12-04+GH-1825/SUMMARY.md. Ordered match and exact independent pre-A pin yield ~2, retaining A. Remove the pin or substitute the derived batch range and the result stays UNKNOWN, even if B's tree matches the PR head. A conflicting pin also fails closed.
- With a patch mismatch, an event spanning A and B starts before A, never at B's parent. The mode-only and binary variants cannot pass merely because paths or resulting trees match.
- Vary the verified case one fact at a time. Missing activity, duplicate or wrong-ref event, wrong after, missing or true policy, replay conflict, empty output, changed tree or a contrary pin each defeats proof. Missing history also stays UNKNOWN. No comparison using that start, only qualified GO if no other blockers.
- A two-parent merge and a single-commit PR with one parent still use the immediate parent. Forge keeps its true policy. No reclassification of a missing or unmerged target.

## Existing checks

bash test/path-integrity.sh → 3 pass, 0 fail (417 cross-folder links).
bash test/gh778-review-code-skill.sh → 44 pass, 0 fail.
HEAD, core.bare, remotes and local user.email matched before and after. No suite added.
