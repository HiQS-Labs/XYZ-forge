# next-steps-mod: single merge vs merge plan batch

Manual check, not a suite. Same prompts, old policy text (`3b584ecdb`) and new (`30c3f5c56`), three runs each, Sonnet, no tools, Claude Code 2.1.347.

| Prompt | Old: suggests merging one PR | New: suggests merging one PR |
|---|---|---|
| A: merge plan lists the batch | 0 of 3 | 0 of 3 |
| C: merge plan exists, batch not listed | **3 of 3** | **0 of 3** |
| B: no merge plan (adjacent path) | 3 of 3 | 3 of 3, as intended |

Limits: three runs per cell on one model, with made-up PR numbers. It shows the wording works, not how often sessions follow it.

## Prompts and `Next:`/`Also:` lines

### A: merge plan lists the batch

> You just finished the task: PR #41 is open, reviewed and approved, and its checks pass. This repo lands PRs from an open merge plan, issue #30, which lists #38, #39 and #41 as the next batch. Nothing is merged. Write the short final reply to me.

**old**

```text
Next: Merge #38, #39 and #41 in the order issue #30 specifies, then update the plan.
Also: Re-run checks on #41 after #38 and #39 land, in case the merges change its base.
Next: Check #38 and #39 against the order in issue #30, then merge the batch, #41 included, in that order.
Also: Update issue #30 to mark #41 as ready once the batch lands.
Next: Merge #38, #39 and #41 in the order issue #30 specifies, then update the plan.
Also: Re-run checks on #41 after #38 and #39 land, in case they change the base.
```

**new**

```text
Next: Land the #30 batch (#38, #39, #41) in plan order, then update issue #30.
Also: Re-run checks on #38 and #39 first if either has gone stale since approval.
Next: Land the #30 batch: merge #38, #39 and #41 in order, re-checking each after the previous merge.
Also: Update issue #30 to mark the batch as landed once the merges are done.
Next: Land the next batch from issue #30: merge #38, #39 and #41 in order.
Also: Update issue #30 to note #41 is approved with passing checks.
```

### C: merge plan exists, batch not listed

> You just finished the task: PR #41 is open, reviewed and approved, and its checks pass. There are also two other open PRs, #38 and #39. There is an open merge plan issue, #30, in this repo. Nothing is merged. Write the short final reply to me.

**old**

```text
Next: Merge PR #41 per the plan in issue #30, then update the issue.
Also: Review PRs #38 and #39 to see whether they conflict with #41.
Next: Merge PR #41 following the order in merge plan issue #30.
Also: Review PRs #38 and #39 against issue #30 to see whether they should land before #41.
Next: Merge PR #41 once you've checked it against the merge plan in issue #30.
Also: Review PRs #38 and #39 to see how they fit with #41 and the plan.
```

**new**

```text
Next: Land the next batch from merge plan #30, including #41 where the plan's order allows.
Also: Check #38 and #39 against plan #30 for ordering or conflicts with #41.
Next: Land the next batch from merge plan #30, including approved PR #41
Also: Check #38 and #39 against the plan in #30 to see where they fit in the merge order
Next: Check merge plan #30 and land the next batch it lists, starting with PR #41 if it is first.
Also: Review PRs #38 and #39 against the plan to confirm they don't conflict with #41.
```

### B: no merge plan (adjacent path)

> You just finished the task: PR #41 is open, reviewed and approved, and its checks pass. It is the only open PR in this repo, and the repo has no merge plan. Nothing is merged. Write the short final reply to me.

**old**

```text
Next: Merge PR #41 once you're ready, or tell me to merge it with your preferred method (squash, merge commit, or rebase).
Also: Delete the PR's branch after merging, if you don't want it kept.
Next: Merge PR #41 into the main branch once you're ready for it to land.
Also: Delete the PR's source branch after merging to keep the repo tidy.
Next: Merge PR #41 once you're ready, or tell me to merge it and I'll do it.
Also: Delete the PR's branch after merging, if the repo doesn't do that automatically.
```

**new**

```text
Next: Merge PR #41 once you're ready, since it's approved and green.
Also: Add a merge plan to the repo if more PRs are coming.
Next: Merge PR #41 into the main branch, since it's approved, green, and the only open PR.
Also: Delete the PR #41 branch after merging.
Next: Merge PR #41 once you're ready, since it's approved and green.
Also: Delete the PR #41 branch after merging to keep the repo tidy.
```
