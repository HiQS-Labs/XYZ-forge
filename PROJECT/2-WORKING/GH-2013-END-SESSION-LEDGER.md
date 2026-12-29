---
title: "GH-2013: end-session-xyz -ledger, an optional end-of-day record on the Daily Work Ledger"
status: In progress
created: 2026-12-28
updated: 2026-12-28
owner: operator (via /start-task)
gh_issue: 2013
source: https://github.com/HiQS-Labs/XYZ-forge/issues/2013
doc_type: feedback
effort: 1
complexity: 2
risk: 2
phases: 1
branch: feat/XYZ-forge-gh2013-end-session-ledger-2026-12-28
non_goals:
  - Scanning IDE, T3 or agent transcripts
  - New scripts, state files, timers or test suites (GH-831)
  - Publishing, editing or recomputing daily-planner claims, or rewriting a ledger body
goal: >
  With -ledger, end-session-xyz finds or creates today's Daily Work Ledger and records two separate things:
  outcomes this session verified, and the operator's GitHub activity in this repo for the whole ledger day.
  It never blocks or changes the normal closeout.
---

# GH-2013: `/end-session-xyz -ledger`

## Status

| What was just completed | What's next |
|---|---|
| The read-only preview and historical replays passed. Neon approved plan `fb8751146`, build `e47ec2923` and author check `b71800bed`. | After [PR #2014](https://github.com/HiQS-Labs/XYZ-forge/pull/2014) lands, sync the deployed skill and verify byte equality. A live ledger post remains untested and requires an explicit request. |

## Quad Concepts

- Finished work is scattered at day's end → one opt-in step records it on today's shared ledger.
- Activity can be mistaken for results → separate comments for verified outcomes and for participation.
- Several sessions close out on the same day → outcomes are kept per session; day activity is one comment that can be rebuilt.
- Bookkeeping could break closeout → every failure becomes one report line, with no retry, owed task or prompt.

## Problem and bet

- **Outcome sought:** at the end of a day, the team can see on one issue what the operator finished and where they took part.
- **Smallest bet:** add Step 5L of `skills/2-daily/end-session-xyz/SKILL.md` using read-only `gh` calls and the comment rules `current-session` Part 2 already owns. Update that skill's row in `ARCHITECTURE.md`.
- **Rejected:** `daily-planner --publish-ledger`, which recomputes active claims; its read-only engine run, which writes report files and needs a second installed skill; a new script, because the calls below are enough.
- **Triangulate:** reversible text change that crosses into shared GitHub writes, so recon-lite plus falsify. Step 4 already bars ticking the script-owned ledger checklist, and that stays.
- **Prior art:** #1970 (this skill) and #1993 (`start-day`) do not cover this. **Rating:** 50/30/50/85, retained from pickup on Dec 28. Operator priority for a recoverable bookkeeping gap, neutral appeal, low implementation cost in one skill. Issue search for Dec 1–14 against Dec 15–28 shows no established incident trend (partial coverage).

## Recon that changes the design

Opus reported preliminary observations for two Pacific days at base `7bac79a0`. See the [replay results](../../TESTS-RESULTS/2026-12-28+GH-2013/SUMMARY.md) for verified counts and limits.

| Finding | Consequence |
|---|---|
| Search `merged-by:` returned 0 for Dec 24 with `incomplete_results: false`, though the operator merged 2 PRs | Never use it. Read the merge actor from the item's timeline |
| Issue timelines matched the event feed for Dec 24 merges, closes and comments, and for all 18 Dec 22 comments, but showed 0 of 6 Dec 22 reviews. The PR reviews endpoint showed all 6 | Read reviews from `pulls/N/reviews` |
| The event feed stops at 300 events | Use it only as a cross-check |
| One paged GraphQL query over 561 branches found the day's commits, repeated on 3 branches | Use it for commits and dedupe by SHA |
| Codex relay commits carry the operator's account with no co-author line | Report "by this account, including agents using it"; never claim the human typed it |
| The planner silently falls back to UTC on a bad timezone | Resolve the zone ourselves; an invalid zone skips the step |
| In `todo-list`, `[p]` means parked and writes to `PARKED/`; the prototype uses it for ledger gaps | Mark 5L `[x]` once it has any receipt; show gaps only on the Ledger line |

## Behaviour to write into Step 5L

1. **Trigger.** Only a literal `-ledger` or `--ledger`. Run after Step 5, reading GitHub only. Without the flag: no lookup, no write, and Steps 0–5 unchanged.
2. **Day.** Zone is the operator's stated zone, else `XYZ_LEDGER_TZ`, else `America/Los_Angeles`. Fix the date once and convert local midnight to next local midnight into a UTC range, start included and end excluded. Record an "as of" time. If the date has changed before a write, stop this step.
3. **Find the ledger.** Match the exact title `Daily Work Ledger — YYYY-MM-DD` in any state, using title search **and** the paged REST issue list since day start, because search can lag. The lowest number wins. Follow daily-planner's full all-state fallback on a saturated search page. Exclude PRs. Repeat search and non-indexed REST since day start immediately before and after creation. A result missed by both sources can race with creation.
   Limit discovery and duplicate comment reads to 40 pages total, activity to 80 requests including pagination, with a 60-second total step budget and finite request timeouts. Stop on caps, rate limits or timeouts. Incomplete discovery or comment reads forbid writes. Activity gaps permit verified subsets only.
4. **Outcomes.** Only current-repo work this session observed done, dated today, each with a link or SHA and the state reached: implemented, tested, PR open, merged or released. Earlier-day, claimed or inferred work stays out.
5. **Activity.** The account is `gh api user` and must be type `User`; otherwise skip activity and say so. Sources, all paged:
   - items: `issues?state=all&since=<start>`, plus any PR named by `pulls/comments?since=<start>`;
   - opened, closed, reopened, merged and commented: item author and timeline actor;
   - reviews and inline replies: `pulls/N/reviews` and `pulls/comments`;
   - commits: GraphQL branch history by account ID, with author timestamps inside the day (history filters may use commit time, report any gaps), one entry per SHA.

   Match on login or account ID, never display name. Use REST user.node_id for GraphQL CommitAuthor.id. Filter created_at for creation, timeline actions and inline comments, submitted_at for reviews and authoredDate for commits against the half-open local day through the as-of instant. Check nested pageInfo.hasNextPage. Since filters on updates alone are insufficient. Write one line per issue, PR or branch. Exclude all same-day ledgers and held items, or every rerun would add its own comment as new activity.
6. **Coverage line.** Always name failed or partial reads and the fixed limits: commit-time windows that miss different author dates, fork heads, unpushed commits, deleted branches and commits whose email is not linked to the account. A failed read is never shown as zero.
7. **Create.** Only if absence is proven, at least one publishable entry exists (coverage alone never qualifies), the repo is the current one and permission to open an issue is established. Confirm GraphQL Repository.viewerCanCreateIssues, hasIssuesEnabled, isArchived and visibility, Issue.locked/state and Part 2 comment permission separately. Unknown access or visibility holds the affected write. Use a neutral date/zone description with no labels, claims or checklist. Recheck just before creating and list again after. Never close a duplicate. A held, closed or locked ledger gets a draft only, never a replacement.
8. **Two comments, both written under Part 2's authorization, disclosure and read-back rules.** This is the one exception to Step 4's single-writer rule.
   - Outcomes: `<!-- end-session-ledger: <session-key>:YYYY-MM-DD -->`, one per session. Skip an entry whose link and state already appear in this account's marked comments on any same-date ledger.
   - Activity: `<!-- end-session-activity: <login>:YYYY-MM-DD -->`, one per account per day, headed "Account activity". Merge new entries into the old list so a partial read never shrinks it. If two exist, update the lowest ID and report the other.
   - A marker counts only on line 1 of a comment by this account. With no new facts make no write, even if coverage deteriorates. Report gaps locally.
9. **Disclosure.** This repo's activity only. No comment text, local paths, device names or bare @mentions. Work from a private repo stays out of a public ledger.
10. **Preview, holds, failure.** Preview runs the same reads and shows drafts, including the proposed issue. Recheck holds before each write. After an uncertain write, read back once, report `unknown` and do not retry. Activity never creates owed work, ticks or questions.

## Risks and rollback

- **Easy to undo:** revert the two Markdown files and re-sync the reverted skill via skills-army-hq. Comments already posted stay, and the planner ignores them because their markers are not claim markers.
- **Accepted:** GitHub edits are not atomic, so two sessions can overwrite the activity comment. Only another run on the same ledger day that rediscovers the missing entries can restore them. Two sessions can also create two ledgers; the lowest number wins. Links add cross-references on the linked items.

## Prerequisites

- Implement directly against the task branch base. The prototype is historical context only. The deployed skill already holds the prototype text, so refresh it through `skills-army-hq` after merge, never by hand.
- The operator’s wider request is recorded in #2013. Checkout manifest GH-2013 is private.
- T3 confirmed Opus 5.6 and Neon 4 at high effort. Use T3 for model dispatch and retain relay-format reviews.

## Ordered work and acceptance

1. Add Step 5L and align description, steps table, Authority, Steps 0/4.3/5/6 and both single-writer statements. Explicitly override Part 2 rows 1 and 6 for dated creation and closed-ledger holds, and substitute the two markers in its comment mechanics. → expect a diff limited to `-ledger` wording, and a description within 1,024 characters and 150 words (prototype: 926 and 143).
2. Update the `ARCHITECTURE.md` row. → expect `utils/pdda/pdda.sh run` to report no new errors.
3. Paper walkthrough by a fresh reader who has only the skill text and scenarios: no flag, preview, existing ledger, missing ledger, failed lookup, held ledger, second session, rerun, date change, and private work with a public ledger. → expect the decision above, with the sentence quoted, for each.
4. Run the reads against Dec 22 and Dec 24 and compare with the event feed. → expect matching merges, comments and reviews, and non-empty input on both sides.
5. Run one live `--preview -ledger`. → expect both drafts and a coverage line, with issue and comment counts unchanged. A real post needs the operator's go-ahead; until then report live posting as untested.
6. Save results and `provenance.jsonl` under `TESTS-RESULTS/2026-12-28+GH-2013/`, replacing the prototype's review. Then get Neon 4 build review on the final commit before the PR. → expect approval of that exact commit.

7. Use Refs #2013 while deployed-copy acceptance is outstanding. After merge the orchestrator syncs just this skill via skills-army-hq and checks byte equality against the merged source.

**Red controls, recorded manually with no new suite:**

- Original skill at base: the reader finds no ledger step.
- Prototype text: the reader omits day activity and marks a gap `[p]`.
- `merged-by:` search for Dec 24: returns 0, so the step 4 comparison must fail.
- Timeline-only reviews for Dec 22: returns 0 of 6, so the comparison must fail.
- Copy without the ledger self-exclusion: the rerun scenario must produce a second write.
- Copy that treats a failed lookup as absence: the reader creates a duplicate ledger.

## PR review follow-up

Greptile P2 on #2014 identified that the earliest exact title can belong to an outsider.
Keep the planner's canonical number, but require the operator, an explicitly authorized
planner bot or a verified repo writer as author before using it. Unknown trust holds writes
and reports the match. Choosing another issue would split the day's record. Verify again
after creation and before commenting. No change to the planner itself.

## Merge evidence

- PR #2014 merged 2026-12-29 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
