# GH-2013 plan QA via T3, Gemini 4 Neon high

## Round 1, e4bd5c41c

### Paraphrase (from `PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md` at `e4bd5c41c` only)

#### What this proposes
This plan adds an opt-in `-ledger` (or `--ledger`) mode to `skills/2-daily/end-session-xyz/SKILL.md` (Step 5L) and updates its row in `ARCHITECTURE.md` so closeout can record end-of-day work on today's shared `Daily Work Ledger — YYYY-MM-DD` issue without changing normal closeout or adding scripts, state files, timers, or test suites. After Step 5, Step 5L fixes the ledger day in the resolved timezone (operator-stated, `XYZ_LEDGER_TZ`, or `America/Los_Angeles`), finds today's ledger across states via title search and paginated REST issue listing (creating one only if absence is proven, content exists, and permissions allow), and posts up to two comments under `current-session` Part 2 authorization, disclosure, and read-back rules. One comment (`<!-- end-session-ledger: <session-key>:YYYY-MM-DD -->`, per session) records verified same-day outcomes observed in this session with links/SHAs and reached states, while the second (`<!-- end-session-activity: <login>:YYYY-MM-DD -->`, one per account per day, merged non-destructively) summarizes the account's whole-day GitHub participation in the current repo from paginated REST issues, timelines, PR reviews/comments, and GraphQL branch history, excluding the ledger issue itself and appending a coverage line for failures and fixed blind spots. Failures, invalid timezones, date rollovers, and held, closed, or locked ledgers never block closeout, retry uncertain writes, or create owed tasks or `[p]` parked entries; `--preview -ledger` runs the same reads and renders drafts without writing. Verification uses manual receipts under `TESTS-RESULTS/2026-12-28+GH-2013/` (paper walkthroughs, Dec 22/Dec 24 replays against the event feed, one live `--preview -ledger`, red controls, PDDA check, and a final build review).

#### How the existing system works, per this document
Per this document, `end-session-xyz` currently runs Steps 0–6 to close out a session, with Step 4 enforcing a single-writer rule and barring edits to the script-owned ledger checklist, while `current-session` Part 2 owns authorization, disclosure, and read-back rules for GitHub comments. An uncommitted prototype in the primary checkout (already reflected in the deployed skill copy) added a session-only Step 5L that omits whole-day GitHub activity and marks ledger gaps `[p]`, conflicting with `todo-list` where `[p]` means parked and writes to `PARKED/`. Separately, `daily-planner` manages claim markers, offers `--publish-ledger` (which recomputes active claims) and a read-only engine run (which writes report files and requires a second installed skill), silently falls back to UTC on an invalid timezone, and ignores comments without claim markers. On GitHub's API side, the document reports that `merged-by:` search missed Dec 24 merges, issue timelines captured merges, closes, and comments but missed Dec 22 PR reviews (which appear on `pulls/N/reviews`), the event feed caps at 300 events, GraphQL branch history finds commits across branches (needing SHA deduplication), and Codex relay commits carry the operator's account without co-author attribution.

#### What it's not
It is not a new script, runtime, state file, timer, or test suite (per GH-831); it does not scan IDE, T3, or agent transcripts; and it does not publish or recompute `daily-planner` claims, tick script-owned ledger checklists, rewrite ledger bodies, close duplicate ledgers, or alter `end-session-xyz` when `-ledger` is omitted.

---

### Source-Backed Assessment

**STATUS: Changes requested**

**What holds up well (GH-831 & issue fit):**
- Scope and verification fit Forge GH-831 cleanly: Markdown-only skill edit, no new runtime/scripts/test suites, counts treated as hypotheses until Step 4 replay, manual receipts plus concrete red controls. (Live check confirms the repo's 300-event feed currently reaches back to `2026-12-20T03:05:10Z`, so the Dec 22 / Dec 24 replay is feasible now.)
- Core design matches `HiQS-Labs/XYZ-forge#2013`: literal `-ledger`/`--ledger` opt-in, default closeout untouched, Outcomes separated from Activity ("Participation, not outcomes"), accurate agent attribution, `[p]` conflict with `skills/2-daily/todo-list/SKILL.md:72,139-144` fixed, `daily-planner` claim markers preserved (verified `skills/3-weekly/weekly-planner/scripts/planner_core.py:2080-2082` ignores non-claim comments), and `planner_core.py:2085-2093`'s silent UTC fallback avoided.
- Prior art (`#1970`, `#1993`), privacy rules (no comment text, local paths, device names, or bare `@mentions`; cross-reference note), concurrency trade-offs, and rating (`50/30/50/85`, `effort: 1`, `complexity: 2`, `risk: 2`) are grounded and proportionate.

---

### Findings

#### 1. High — Unbounded API cost on missing-ledger discovery and activity fan-out
- **Contradiction:** `PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md:66` requires paginating `"all issues in all states without a since filter, excluding PRs"` before concluding absence. Live repo counts show 1,214 issues + 793 PRs = 2,007 items on REST `repos/{owner}/{repo}/issues?state=all` (REST cannot exclude PRs server-side), forcing 21+ pages on every missing-ledger run (including `--preview -ledger`) and growing unboundedly. By contrast, `skills/3-weekly/weekly-planner/scripts/planner_core.py:2213-2260` (`skills/2-daily/daily-planner/SKILL.md:153`) only falls back to full pagination when a 100-row search page is full. Likewise, `PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md:68-72` paginates `issues?state=all&since=<start>`, per-item timelines/reviews, and all `refs/heads/*` (561 branches today) with no page/item cap or degraded-coverage cutoff on bulk-update days or huge repos. Also, `:76` (`"Recheck just before creating and list again after"`) does not specify using the non-lagging REST `since=<start>` list rather than search, which `:66` notes can lag.
- **Affected scope:** Step 5L items 3, 5, and 7 (discovery, activity reads, creation reconciliation) and `--preview -ledger`.
- **Falsifier:** Run Step 5L on a missing-ledger day in this repo (2,007 REST items) or after a 250-issue bulk label edit: literal execution performs 21+ full-history REST pages per missing-ledger check and 250–500+ per-item timeline/review calls with no stop rule. Bounding discovery (search + REST `since=<start>` for lag; full fallback only if search hits its cap, or GraphQL issues-only with an explicit page cap) and defining an explicit page/item cap that emits a partial-coverage line removes the unbounded cost.

#### 2. High — Actual GitHub API semantics underspecified or mismatched
- **Contradiction:**
  - `PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md:68,72,74` says `gh api user` + `"GraphQL branch history by account ID"` + `"Match on login or account ID"`, conflating REST integer `.id` with GraphQL `.node_id`. Live test of GraphQL `Commit.history(author:{id: ...})` with REST `.id` (`56978803`) errors with `NOT_FOUND: Could not resolve to a node with the global id of '56978803'`; only `.node_id` succeeds.
  - `:76` requires `"permission to open an issue is established"` and `:77` inherits `skills/1-hourly/current-session/SKILL.md:116-127` (requiring live verification of comment access, `locked`, `archived`, and repo visibility), but names no read/fields (unlike `skills/2-daily/end-session-xyz/SKILL.md:126-130`). Live check shows `gh issue list --json locked` fails (`Unknown JSON field: "locked"`), `Repository` exposes `viewerCanCreateIssues`, `isArchived`, `hasIssuesEnabled`, `isPrivate`/`visibility`, and `Issue` exposes `locked` and `state` (no `viewerCanComment`).
  - `:69-72` does not specify endpoint timestamp fields: `pulls/comments?since=<start>` filters by `updated_at` (edited older comments leak in unless filtered on `created_at`); `pulls/N/reviews` uses `submitted_at` (no `created_at`); and GraphQL `Commit.history(since:, until:)` has inclusive bounds and filters on `committedDate`, so commits authored inside the day whose `committedDate` lies outside cannot be *detected* as gaps by that query (they are a fixed blind spot like deleted branches and fork-PR heads, whereas `pageInfo.hasNextPage` is a detectable truncation gap).
- **Affected scope:** Step 5L items 5, 6, 7, and 8.
- **Falsifier:** Pass `gh api user --jq .id` to GraphQL `CommitAuthor.id` → fails with `NOT_FOUND`. Query `gh issue list --json locked` → fails with `Unknown JSON field: "locked"`. Omit `created_at` filtering on `pulls/comments?since=` → an older inline comment edited today is logged as today's activity.

#### 3. Medium — Internal `end-session-xyz` & `current-session` Part 2 contradictions omitted from Ordered Work item 1
- **Contradiction:** `PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md:77` makes Step 5L `"the one exception to Step 4's single-writer rule"` under Part 2's rules, yet `:97` (Ordered work item 1) only aligns `"the description, Authority, Step 0 and Step 6 text"`. It omits:
  1. The Steps table (`skills/2-daily/end-session-xyz/SKILL.md:21-29`, which stops at Steps 0–6);
  2. Both single-writer assertions (`skills/2-daily/end-session-xyz/SKILL.md:159`: `"It is this skill's only comment writer"` and `:206`: `"current-session Part 2 is still this skill's only writer for everything else"`);
  3. Explicit deltas from `skills/1-hourly/current-session/SKILL.md` Part 2: row 1 forbids creating issues (`:101`), row 6 allows posting to closed issues when material missing evidence matters (`:114`, weaker than Step 5L `:76`'s draft-only rule for closed ledgers), and Comment mechanics (`:141-159`) hardcodes `<!-- current-session update: <session-key> -->` (`:148`) while owning the lookup/PATCH/preserve-earlier-entries rules Step 5L also needs.
- **Affected scope:** `skills/2-daily/end-session-xyz/SKILL.md` edits and Ordered work item 1 (`PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md:77,97`).
- **Falsifier:** Implement `:97` literally and run Step 3's paper walkthrough: a fresh reader hits direct contradictions between Step 4/Step 5 ("only comment writer") and Step 5L, and between Part 2 row 6 (closed-issue writes allowed) and Step 5L `:76` (closed ledger draft-only).

#### 4. Medium — Issue #2013 deployed-copy acceptance, rollback gap, and primary-checkout coupling
- **Contradiction:** `HiQS-Labs/XYZ-forge#2013` requires `[ ] Update the canonical and supplied deployed skill copies.` While `PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md:91` properly routes deployed-copy updates through `skills-army-hq` post-merge rather than hand-editing, `:95-102` (Ordered work and acceptance) has no post-merge `skills-army-hq` handoff step and does not note that the 5th acceptance box remains unticked at PR time (affecting `Closes #2013` authority per `skills/2-daily/end-session-xyz/SKILL.md:147`). Likewise, `:86` (Risks and rollback) says only `"revert the two Markdown files"`, omitting the matching `skills-army-hq` re-sync needed to roll back the deployed copy (which currently holds the prototype). Additionally, `:91` (`"Move the prototype edit from the primary checkout to the task branch"`) and `:97` (`"Rewrite Step 5L"`) couple task-branch edits to an uncommitted prototype in the primary checkout rather than writing Step 5L cleanly on top of base `7bac79a0d`.
- **Affected scope:** `PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md:86,91,95-102` and `#2013` closeout/rollback.
- **Falsifier:** Complete Ordered work 1–6: `#2013`'s 5th acceptance box has no recorded resolution or post-merge owner step, and reverting only the two repo Markdown files after merge leaves the deployed copy un-reverted.

#### 5. Medium — Edge-case gaps in creation guard, partial-read reruns, duplicate-ledger self-exclusion, and Outcomes scope
- **Contradiction:**
  - **Empty create on failed reads (`:76`):** `"there is something to record"` does not exclude a coverage-failure notice alone (0 outcomes, 0 activity entries because reads failed), risking creating an empty ledger issue solely to report a failed read.
  - **Created issue body/labels (`:76`):** Does not specify the created ledger's body (or confirm zero labels) to stay neutral and compatible with `skills/3-weekly/weekly-planner/scripts/planner_core.py:2324-2333` (no claim markers, no script-owned checklists).
  - **Partial-read rerun overwrite (`:79-80`):** Merging new entries (`:79`) + `"If nothing but the 'as of' time changed, write nothing"` (`:80`) causes a rerun that hits a partial read (0 new entries, coverage line degraded from complete to partial) to PATCH and downgrade the previously complete Activity comment instead of skipping the write and reporting the partial read on Step 6's Ledger line.
  - **Duplicate-ledger self-exclusion (`:74` vs `:78`):** `:78` checks `"any same-date ledger"` for Outcomes dedup, but `:74` only excludes `"the ledger issue itself"` (singular); excluding *all* same-date ledger issues prevents duplicate-ledger comments from feeding back as activity.
  - **Outcomes repo scope (`:67` vs `:81`):** `:81` restricts activity to `"This repo's activity only"` and keeps private-repo work out of a public ledger, but `:67` does not specify whether Outcomes includes public sibling repos or only this repo (or remind that unknown repo visibility holds under `current-session` Part 2 row 3).
- **Affected scope:** Step 5L items 4, 5, 7, 8, and 9 (`PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md:67,74,76,78-81`).
- **Falsifier:** Replay a rerun where Run 1 succeeded with full coverage and Run 2 fails `pulls/N/reviews` with 0 new items → `:80` triggers a PATCH that degrades the stored coverage line. Replay a missing-ledger run with 0 outcomes and all activity reads failing → `"something to record"` allows opening an empty ledger.

---

### Minimal Fixes Needed for Approval
1. Bound missing-ledger discovery and activity fan-out (explicit fallback trigger/page caps + non-lagging REST `since=<start>` for pre/post-create rechecks).
2. Pin exact API mechanics: GraphQL `.node_id` for `CommitAuthor.id`; explicit permission/lock/visibility reads (`viewerCanCreateIssues`, `isArchived`, `hasIssuesEnabled`, `visibility`/`isPrivate`, `Issue.locked`); per-endpoint timestamp fields (`created_at` on `pulls/comments`, `submitted_at` on `pulls/N/reviews`, client-side `[start, end)` filter, `hasNextPage` truncation vs fixed commit-time/fork-PR blind spots).
3. Extend Ordered work item 1 to align the Steps table, Step 4.3/Step 5 single-writer wording, and explicit Part 2 deltas (rows 1, 6, Comment mechanics).
4. Clarify `#2013`'s deployed-copy post-merge `skills-army-hq` step/rollback and drop primary-checkout coupling from Prerequisites.
5. Tighten `:67,74,76,79-81` for the five edge cases above (no empty ledger on failed reads, neutral created body matching `daily-planner`, no coverage-downgrade PATCH on partial-read rerun with 0 new entries, exclude all same-date ledgers, and state Outcomes repo scope).

## Producer disposition

All five findings accepted. 1 high — bound API pages and refresh REST. 2 high — pin timestamps, identifiers, permissions and gaps. 3 medium — reconcile writer statements and inherited rules. 4 medium — task branch independent of primary draft, post-merge sync and rollback. 5 medium — require content, neutral creation, exclude all duplicates, scope both streams and preserve fuller results.

## Round 2

**Round 2 Plan Review (`fb8751146`)**

**STATUS: Approved**

All five Round 1 findings in `relay-system/2026-12-28/gh2013-plan.codex.md` are resolved in `PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md` with no blocking regressions and full alignment with Forge GH-831 (Markdown-only scope, manual receipts, no new test suites or runtime):

1. **Bounded discovery & fan-out (`:66-67,77`):** Uses title search plus non-indexed REST `since=<start>` (repeated pre/post-create), reserves full all-state fallback for a saturated search page, caps discovery/comment reads at 40 pages and activity at 80 requests within a 60s budget, and forbids writes on incomplete discovery/comment reads.
2. **Exact API mechanics (`:69-77`):** Pins REST `user.node_id` for GraphQL `CommitAuthor.id`; explicit GraphQL `viewerCanCreateIssues`, `hasIssuesEnabled`, `isArchived`, `visibility`, `Issue.locked`/`state`, and Part 2 comment-permission checks; per-endpoint timestamps (`created_at`, `submitted_at`, `authoredDate`) over the half-open local day through as-of; nested `pageInfo.hasNextPage` checks; and fixed blind spots (commit-time windows, fork heads, unpushed/deleted branches, unlinked emails).
3. **Internal & Part 2 alignment (`:98`):** Ordered work item 1 covers the steps table, Steps 0/4.3/5/6, both single-writer statements, explicit Part 2 row 1/6 overrides, and comment-mechanics marker substitution.
4. **Deployed copy & independence (`:87,92,105`):** Drops primary-checkout coupling, uses `Refs #2013` until post-merge `skills-army-hq` sync/byte-equality verification, and adds `skills-army-hq` re-sync to rollback.
5. **Edge-case guards (`:68,75,77,79-82`):** Blocks empty creation on failed reads, specifies a neutral label-free body, skips PATCH on 0-new-facts coverage degradation, excludes all same-day ledgers/held items, scopes markers to line 1 by this account, and limits Outcomes to the current repo.

*Non-blocking nit:* `:43` still reads `"rewrite Step 5L"` instead of `"add Step 5L"` (`:92,98`); no re-review needed.

Producer disposition: accepted the wording nit. Approved plan stands.
