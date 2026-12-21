# GH-1950 · Phase 0 evidence

At 3670d35d6 the reporting copy matches Forge. Read review-merged-xyz/SKILL.md:115–145 as the merge-cleanup Step 7 caller. All six reported PRs are merged, have multiple commits, and have a one-parent landing. Rule 1 excludes them, rule 2 cannot prove a multi-commit rebase, and rule 3 always yields UNKNOWN. The earlier #1825 walkthrough deliberately accepts this for squash. This is an instruction trace, not a claim of a live skill invocation.

## Read-only observations in the reporting project

Used gh pr view with number, state, baseRefName, baseRefOid, headRefOid, mergeCommit and commits. Matched each merge OID to one pr_merge activity on refs/heads/development from gh api repos/{owner}/{repo}/activity filtered by ref and activity_type. Checked the before OID against the sole parent from git show -s --format=%P, policy from git show BEFORE:.merge-cleanup.json and ancestry to origin/development. Compared git merge-tree --write-tree BEFORE HEAD_OID to git rev-parse LANDED^{tree} with replacements disabled, generated objects isolated and original objects read-only. All were clean merges. No customer contents or private Git objects are included.

| Reported PR | Commits | Policy false, event before = sole parent | Head tree matches | Replayed tree matches |
|---|---:|---|---|---|
| 1622 | 6 | yes | yes | yes |
| 1607 | 2 | yes | no | yes |
| 1636 | 4 | yes | yes | yes |
| 1611 | 32 | yes | yes | yes |
| 1612 | 16 | yes | yes | yes |
| 1614 | 13 | yes | yes | yes |

The report overstates head equality. For 1607 the base moved. A clean replay preserves the intervening work. None of these six showed matching ordered patch IDs across the last N commits and the PR range. A differing patch ID is never itself proof of a squash.
