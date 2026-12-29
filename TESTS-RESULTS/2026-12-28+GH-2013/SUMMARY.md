# GH-2013 manual verification

The entry point is an instruction file. Walked the proposed /end-session-xyz --preview -ledger step directly from skills/2-daily/end-session-xyz/SKILL.md. No live write, whole-session cleanup, or planner engine execution. No new suite.

## Live missing-ledger preview

Ran the embedded Python date snippet with America/Los_Angeles and the embedded gh api graphql query, substituting the authenticated User node ID and the repository. Queried gh api -X GET search/issues with the exact dated title, is:issue, in:title and repo filter. Also read issues?state=all&since=2026-12-28T08:00:00Z, pulls/comments, issue timelines and PR reviews as specified. Checked complete pages, advanced branch cursors and filtered by actor and action time. Repository visibility PUBLIC, issues enabled, viewerCanCreateIssues true, not archived. The read-only walkthrough took 14.75 seconds.

- Date 2026-12-28 Pacific, UTC range [Dec 28 08:00, Dec 29 08:00), as of Dec 29 04:15:34Z. No exact issue in either source before or after. Proposed Daily Work Ledger — 2026-12-28, date and zone body only.
- Outcomes draft excerpt — #2013 plan reviewed at fb8751146. Implementation under review, no merge claim.
- Account activity draft excerpt — opened #2010, #2011, PR #2012 and #2013, commented on #2011, 24 distinct commits including 1679b14b and 1708fbff. No inline or submitted reviews found. Includes agents sharing the login. Limited to visible branches, linked authors and the commit-time window.
- Same issue/PR numbers and comment counts before and after for the day’s updated items, respectively 2010/0, 2011/1, 2012/2, 2013/0. Only GET and query operations used.

## Adjacent paths and negative controls

Walked from the invocation and Steps 0, 4, 5, 5L and 6. Asked the fresh build reviewer to independently check the decisions.

- Without a literal flag, “no lookup and no write”. Base 7bac79a0 lacks 5L altogether. Replaying the earlier prototype omits the account’s work outside the session and parks failures, so it fails the day and optionality checks.
- Existing open same-date issues 11 and 12 select 11. Read both comment sets. The same link/state in our marked comment on 12 is old. A fresh session adds only new outcomes. A rerun with no new actions does nothing even with changed coverage. Removing the same-date exclusion lets a new ledger comment feed back into Activity.
- Incomplete discovery, even with an empty page, forbids writes. Interpreting that as successful absence would create a duplicate. A held, locked or closed canonical issue yields drafts, never a substitute. A date rollover stops the step. Failed activity can leave verified outcomes eligible. Empty streams give no comment and coverage alone cannot create an issue.
- Current-repo scope and disclosure strip private work from public drafts. Older comments edited today fail the created_at filter. Preview cannot publish claims or write local planner files.

## Read-only source replay

On 2026-12-28, used gh api on HiQS-Labs/XYZ-forge, authenticated User account from GET user. The Pacific day was [08:00Z, next 08:00Z) in December. The temporary multi-day commit query stopped on a nested history page with more results. Discarded that incomplete sample. Replayed each day separately. No publication.

- GET repos/{repo}/events?per_page=100 --paginate returned 300 events back to Dec 20 UTC. Compare by event actor and action time against independent endpoints. The feed is a bounded cross-check, never proof of absence.
- GET repos/{repo}/issues?state=all&since=2026-12-22T08:00:00Z plus pulls/comments since that time. Paginated 34 issues and PRs, 10 PRs. For each item read issues/N/timeline, for PRs also pulls/N/reviews. Matched account and timestamps on individual events, using submitted_at for reviews. Compared issue comment IDs, review IDs and merged PR numbers. Dec 22 had 18 comments and 6 reviews, Dec 24 had 3 comments and 2 merges (#1999 and #2006). All three sets matched the event feed on both days.
- Negative controls. Timeline-only review extraction found 0 of 6 on Dec 22. GET search/issues with q=repo:HiQS-Labs/XYZ-forge is:pr merged-by:noelsaw1 merged:2026-12-24T08:00:00Z..2026-12-25T07:59:59Z returned total_count 0, incomplete_results false, missing both merges.
- gh api graphql, repository.refs(refPrefix:"refs/heads/", first:50, after:cursor) over 561 branches. Each target Commit.history(first:100, author:{id:accountNodeId}, since:start, until:lastSecond) returned oid, authoredDate and pageInfo. Checked every nested hasNextPage was false for these single-day reads, filtered author timestamps again, deduplicated by oid. Dec 22 had 384 rows / 64 distinct, Dec 24 had 22 / 8, Dec 28 had 24 / 24. This sample can miss commits whose commit and author dates cross the window. No claim of exhaustive history or manual authorship.

## PR #2014 author check, manual red control

At fd549a22, walk item 2 with two exact dated titles, lower number 11 opened by an outsider
and 12 by the operator. Both open, unlocked, no comments. The first issue wins and item 8
allows posting to 11. With the revised instructions, a read-only outsider or failed permission
read stops before comment ingestion and produces drafts only. No replacement or post to 12.
A newly discovered lower untrusted match after creation has the same effect.
With the operator as author of 11, proceed to read comments. A mismatched user ID on the
permission response or changed author on recheck holds the write. Live read-only field check
using gh api user, repos/HiQS-Labs/XYZ-forge/issues/2013 and collaborators/noelsaw1/permission
returned matching IDs and admin permission. No issue or comment was created for the exercise.
