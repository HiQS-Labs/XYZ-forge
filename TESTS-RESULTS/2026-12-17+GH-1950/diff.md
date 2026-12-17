# GH-1950 · Production patch

The only changed skill from 3670d35d6 to c123d0071. Zero context preserves the exact patch without blank context lines becoming trailing whitespace in Markdown.

```diff
diff --git a/skills/2-daily/review-merged-xyz/SKILL.md b/skills/2-daily/review-merged-xyz/SKILL.md
index e6201a92fe7595a94ac5661bf0f41db790356ab0..c57cd07f22ed4f7a15112ec0e1b9a46f5954d8fc 100644
--- a/skills/2-daily/review-merged-xyz/SKILL.md
+++ b/skills/2-daily/review-merged-xyz/SKILL.md
@@ -90,2 +90,2 @@ Select the review target from that, in this order:
-2. Otherwise the verified merged PR(s) named → each reviewed over its own landing range (`<start>..<merge OID>`; the start is classified under
-   "A single PR" below, and is `<merge OID>^1` only for a merge commit or a one-commit PR).
+2. Otherwise review each named, verified merged PR over its own `<start>..<merge OID>` range.
+   Use **Classify every landing separately** below to determine the start.
@@ -117 +117 @@ whose PR has more than one commit it is unproven: a rebase landing's earlier pat
-omitted. Do not accept the recorded range alone for that landing; classify it with the single-PR rule below
+omitted. Do not accept the recorded range alone for that landing; use the same classifier below as for an individual PR
@@ -122 +122,2 @@ stays the evidence of what the suite covered.
-**A single PR, or SHAs with no batch record.** Resolve the PR through `gh`, not git alone:
+**Classify every landing separately**, including each PR in a batch. Resolve the merged PR in the
+target repository and verify its integration branch and exact `mergeCommit` against the landing:
@@ -128,14 +129,27 @@ gh pr view <PR#> --json number,title,body,state,mergedAt,mergeCommit,baseRefName
-Classify the landing and use its **start** everywhere below (selection, attribution, the pre-landing SHA and the
-Phase 3 baseline), never from equal file lists (a rebase landing's last patch can touch the same paths as the whole PR):
-
-1. **Merge commit or one-commit PR:** a true merge commit (two parents), or a one-commit PR
-   (`gh pr view <PR#> --json commits`) on a one-parent tip, starts at `<landed>^1`.
-2. **Rebase:** a multi-commit PR on a one-parent tip landed as N single-parent commits, so `<landed>^1..<landed>`
-   would keep only the last patch. It is a rebase only when the last N commits' `git patch-id --stable` values equal
-   the PR commits' in order **and** a receipt or the batch record pins the pre-landing OID itself (the batch
-   record's derived range start does not) and that OID equals `<landed>~N`; the start is then `<landed>~N`. A match
-   with no such pin, or a pin that disagrees or is itself unconfirmed, is UNKNOWN: the match alone cannot tell the
-   PR's commits from earlier integration history that already holds the same patches.
-3. **Anything else is UNKNOWN**, including a multi-commit PR that landed as one squashed commit. That squash is
-   conservatively UNKNOWN because this repo lands with merge commits (`.merge-cleanup.json`
-   `preserve_commit_history`), so it is rare and the safe failure is a qualified **GO**.
+Use the classified **start** for selection, attribution and comparisons. For a one-parent tip,
+confirm the original PR commit count N from `gh api repos/OWNER/REPO/pulls/NUMBER --jq .commits`.
+Never infer N from a truncated list. Missing or conflicting classification evidence means **UNKNOWN**.
+
+1. **Merge commit or one-commit PR.** A two-parent merge, or a one-parent tip with N = 1, starts at
+   `<landed>^1`.
+2. **Rebase.** For N > 1 and one parent, compare the ordered `git patch-id --stable` values of all N
+   PR commits with the last N single-parent commits ending at the landing. A match requires an
+   independently confirmed receipt or batch pin of the pre-landing OID equal to `<landed>~N`.
+   Use that start. A match without that proof stays **UNKNOWN**. Do not retry it as a squash.
+   The batch's derived range never proves the start.
+3. **Verified squash.** For a multi-commit, one-parent landing without an ordered match, use
+   `<landed>^1` only when **all** of the following hold in the disposable clone.
+
+   - The target's `.merge-cleanup.json` at that parent explicitly sets `preserve_commit_history`
+     to JSON `false`. This permits a squash but also allows an explicit rebase.
+   - Verify the actual branch update with [repository activity](https://docs.github.com/en/rest/repos/repos#list-repository-activities).
+     Use `gh api --paginate -X GET repos/OWNER/REPO/activity -f ref=refs/heads/BRANCH -f activity_type=pr_merge`.
+     Require one unambiguous event for that integration ref with `after` equal to the full merge OID
+     and `before` equal to its sole parent. Reject conflicting pins. A rebase moving the branch by
+     several commits starts earlier, even if the last patch touches all the same files.
+   - Replay the complete change with `git merge-tree --write-tree <before> <headRefOid>` using
+     the original PR head. Require exit 0 and a single tree OID equal to `git rev-parse <landed>^{tree}`.
+     This accounts for intervening base changes. Head-tree equality alone cannot prove the boundary.
+
+4. **Otherwise UNKNOWN.** This includes incomplete history, unavailable activity, an ambiguous
+   update, a failed or conflicted replay, and any other unproved one-parent shape.
@@ -153 +167 @@ record means none known, listed under **Unknowns**.
-| **pre-landing** | the first landing's classified start (`<first landing>^1` only for a merge commit or one-commit PR; **UNKNOWN** when the start is): the integration branch just before the range. The **base** for every comparison. |
+| **pre-landing** | The first landing’s classified start, or **UNKNOWN** if unproved. This is the integration tip just before the range and the **base** for every comparison. |
```
