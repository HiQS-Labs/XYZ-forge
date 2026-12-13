---
title: merge-cleanup read-only --plan mode and thin merge-prepare skill (Delivery 1 merged; Delivery 2 --publish)
status: In progress — Delivery 1 merged (#1907); Delivery 2 final QA Approved, PR ready, awaiting merge
created: 2026-12-12
updated: 2026-12-12
owner: Noel Saw
gh_issue: 1904
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1904
report_url: https://github.com/HiQS-Labs/XYZ-forge/issues/1904
doc_type: feature
branch: feat/XYZ-forge-gh1904-merge-plan-publish-2026-12-12
effort: 3
complexity: 3
risk: 2
phases: 4
goal: >
  `merge_cleanup.py --plan` prints, read-only, every open PR with readiness facts, one of four mechanical
  verdicts and its reasons, the merge sequence, the pinned `--prs` line for READY PRs and the existing
  group proposal with a stable key. A thin `merge-prepare` skill owns the caller's judgment steps.
non_goals:
  - Any change to `--execute`, pins, batch records, teardown or the group build
  - Judging whether a review is independent or cross-model; top-3 ranking; milestones; linked issues
  - Moving code or prose out of merge-cleanup
  - New test files, suites or validate.sh entries (AGENTS.md, GH-831)
---

# GH-1904 — merge-cleanup read-only `--plan` mode (Delivery 1)

## Status

| What was just completed | What's next |
|---|---|
| Delivery 1 merged in #1907. Delivery 2 built on `feat/XYZ-forge-gh1904-merge-plan-publish-2026-12-12`: plan QA Approved (restricted fourth review, `relay-system/2026-12-12/gh1904-d2-plan-qa.md`), final QA Approved round 2 (`relay-system/2026-12-12/gh1904-d2-final-qa.md`), manual checks 32/32 and live smoke (#1918 created, then unchanged) in `TESTS-RESULTS/2026-12-12+GH-1904-publish/`. | Push gate and PR; after merge, re-deploy `merge-cleanup` and `merge-prepare` and point the #1766 daily prompt at `/merge-prepare`. |

## Table of contents

- [Problem summary](#problem-summary)
- [Recon](#recon)
- [Preflight bet check](#preflight-bet-check)
- [Plan](#plan)
- [Verdict rules](#verdict-rules)
- [CI rule](#ci-rule)
- [Verification](#verification)
- [Delivery 2: `--publish`](#delivery-2---publish)
- [Rating](#rating)

## Problem summary

The daily "Merge plan" issue for XYZ-forge and LTVera-Pandas is mostly hand work. In all nine daily plans
read for #1904, the per-PR verdict, the check that a review covers the current head, the staging groups
and the unknowns were worked out by the agent; `merge_cleanup.py` supplied only the order and the pin
line. The full evidence table (E1–E12) is in the issue body and is not repeated here.

## Recon

All paths under `skills/2-daily/merge-cleanup/scripts/`, read at `ff8605c61`.

| Seam | Finding |
|---|---|
| `toposort_prs.py:30 fetch_open_prs` | One `gh pr list`. No `reviews`, `comments`, `commits`, `reviewDecision` or `author`. Honors `MERGE_CLEANUP_GH_BIN`, so saved output can be replayed. |
| `toposort_prs.py:85 toposort_prs` | Returns every open PR ordered, with `_hard_deps`. |
| `merge_cleanup.py:909 deferred_closure` | Drops PRs that hard-depend on a PR outside an eligible set. Reused for "waiting on #N". |
| `merge_cleanup.py:3341 group_eligibility_problem` | Draft, fork, other base, hold label, missing head. Reused as the HOLD rule. |
| `merge_cleanup.py:3428 run_propose_groups` | Fetch, sort, eligibility, deferral, forecast with `propose_files`, print. Already covers NOT READY PRs, because eligibility ignores reviews. No group key. |
| `merge_cleanup.py:3922-3959` | `--check-closers` returns first. Then the primary path is resolved, `ledger_merge.TOOL_FALLBACK_ROOT` is set (`:3933-3934`, read by `ledger_merge.py:262-272,537-556`), and the Jog primary binding runs. `--plan` branches after the `TOOL_FALLBACK_ROOT` assignment and before the binding. |
| `merge_cleanup.py:3997` | `--propose-groups` returns after the binding and the merge-policy parse, before Phase 0 and the checkout scan. |
| `merge_cleanup.py:4297-4299` | The ordinary dry run can persist a selection file (`pin_selection(..., persist=not off_pin)`). `--plan` never calls it. |
| Live sample, LTVera #1542 | `reviews[].commit.oid` is filled. Review receipts are ordinary PR comments naming a full head SHA with a verdict word in the first lines ("BLOCK (1)", "PASS (0 Blockers)"). They are posted from the operator's account, which in XYZ-forge is also the PR author's account. Fix announcements also name a SHA but carry no verdict word. `statusCheckRollup` entries are `CheckRun` with `status` and `conclusion`. |
| Skill registration | The last new skill (`review-merged-xyz`, `689eb2f5d`) needed its `SKILL.md` and one `ARCHITECTURE.md` line. |

Untraced: how `gh pr view --json commits` behaves past 100 commits. Containment is reported as unknown
for a PR at that size rather than guessed.

Triangulate (applied inline, skill file not loaded): recon above; disproof — the consult showed
`latestReviews` has no commit id and that same-account receipts cannot prove independence, both now in
the rules; smallest — Delivery 1 only, no GitHub write, no new fetch path for other modes.

## Preflight bet check

- **Outcome sought:** the daily run reads verdicts and reasons from one command instead of deriving them
  from raw PR pages.
- **Smallest viable bet:** a pure module that turns PR data into facts, verdicts and text, plus about
  60 lines in `merge_cleanup.py` to fetch and dispatch. **Not built:** the plan issue writer, snapshot,
  delta, review-quality judgment, a config key for receipt patterns.
- **Alternatives rejected:** a section in the merge-cleanup `SKILL.md` telling the agent how to judge
  readiness (keeps the hand work); a separate script with its own PR discovery (second copy of the sort
  and grouping).
- **Rollback / containment:** additive mode and a new file. Reverting the commits removes it. No data,
  ledger or schema change.

## Plan

Extends the existing read-only planning path (`run_propose_groups`). No new writer of any kind.
Revised after plan QA round 1 (`relay-system/2026-12-12/gh1904-plan-qa.md`).

1. **`merge_plan.py` (new, pure, no subprocess).**
   - `ci_bucket(rollup)` → `pass | fail | pending | none`, per [CI rule](#ci-rule). The existing display
     reader in `toposort_prs.py:224-233` shows PASS for an empty rollup, a running check and a cancelled
     one; it keeps its own contract and is not reused or changed.
   - `review_facts(pr, detail)` → counted reviews (current, stale), standing changes-requested, receipt
     candidates (author, the one SHA named, current or stale, first non-empty line), and `readable`.
   - `contained_in(prs, details, integration)` → for two integration-based PRs, `A` is contained in `B`
     when `A`'s head SHA is in `B`'s commit list. Two PRs with the same head therefore contain each
     other, and both go to the caller (final QA round 1, finding 6). Unknown when `B` reports 100 or
     more commits or `B`'s detail is unusable.
   - `verdict(pr, facts, hold_reason, contained)` → state and reasons, per [Verdict rules](#verdict-rules).
   - `render_markdown(...)` and `render_json(...)`.
2. **Per-PR detail fetch in `merge_cleanup.py`.**
   `gh pr view N --json headRefOid,author,reviewDecision,reviews,comments,commits` through
   `MERGE_CLEANUP_GH_BIN`, with the existing transient-retry rule. The detail is **usable** only when
   the read succeeded and its `headRefOid` equals the head from the list call. Otherwise the PR's
   review data is "unreadable" (failed read) or "head moved during the read" (mismatch): it supplies
   no review evidence, no absence-of-evidence reason and no containment claim. The existing
   `gh pr list` call is untouched.
3. **`run_plan(primary, integration, fmt)` beside `run_propose_groups`.**
   - Fetch. A list at the 1,000-PR discovery cap is reported incomplete and exits 2 with no pins, as
     `--propose-groups` does (`merge_cleanup.py:3437-3440`).
   - `toposort_prs` over the full queue. Facts and verdicts for every row.
   - Pins: `ready` = READY rows minus `_hard_cycle_members(all_ordered)`; then
     `deferred_closure(all_ordered, ready)` with the **full** ordered queue as the first argument. A READY
     row left out is shown "waiting on #N" (or "in a hard-dependency cycle") and is not pinned.
   - **Consumer-order check.** The run that consumes the pin line re-sorts the full queue itself:
     `effective_sequence(open_prs, pins, integration)` (`merge_cleanup.py:924-930`) feeds the dry-run
     forecast, and `--execute` repeats the same sort and filter (`:4307-4332`). When the queue holds a
     cycle, `toposort_prs` falls back to numeric order for every unresolved row
     (`toposort_prs.py:206-214`), which can put a dependent ahead of its prerequisite; the execute loop
     then skips that dependent (`:2607-2618`). So the plan computes that same consumer order for its
     pins and withholds any pin that appears before one of its own hard prerequisites, together with
     that pin's hard dependents, repeating until no backward hard edge is left. A withheld row reads
     "waiting: the sequencer would run it before #N (HiQS-Labs/XYZ-forge#1905)". The pin line and the
     pinned rows are printed in the consumer order, so what is shown is what a later run will do.
     `_hard_order` is not used. Fixing the fallback itself is #1905, outside this change.
   - Output: the verdict table, the full sequence with verdicts, `--prs N@sha,...` (or "no READY PRs"),
     the existing forecast when 3 or more PRs are pinned, and the group proposal.
   - All diagnostics (`log`, retry notices, forecast progress) go to stderr while the plan runs, so
     stdout is exactly one Markdown document or one JSON value.
   - The driver sets `sys.dont_write_bytecode` before its local imports when `--plan` is on the
     command line, so the read-only run leaves no `__pycache__` beside the driver either.
   - When READY PRs exist but none can be pinned, the pin line says so ("no pins: every READY PR (N)
     is waiting…"); "no READY PRs" is printed only when there are none.
4. **Group proposal reuse.** Move the proposal calculation of `run_propose_groups` (eligibility, cycle
   exclusion, deferral, hard order, waiting list, forecast with `propose_files`) into one helper that
   takes the ordered full queue. `run_propose_groups` keeps its own fetch, cap check, printing and exit
   codes, so its output stays byte-identical. `--plan` formats the same proposal itself and adds
   `key: pr<a>-pr<b>-…` (sorted member numbers) to each group; the legacy formatter is not changed. The
   proposal and the pin forecast are separate calculations because their member sets differ. A proposal
   that is incomplete prints its reason and the plan still exits 0.
5. **Dispatch.** `--plan` and `--plan-format md|json`. Argument validation refuses `--plan` (exit 2,
   with a `--plan`-specific message) alongside every flag `--propose-groups` refuses, plus
   `--propose-groups` and `--checkout`. The `--plan` branch runs right after argument validation and
   primary path resolution, **before** the writer guard on the Jog primary binding and the merge-policy
   parse, so a stale primary binding or an unusable `.merge-cleanup.json` (both writer concerns) cannot
   stop a read-only plan.
   - **Repair history stays the coordinator's.** The forecast reads per-PR repair records from
     `_REPAIR_HISTORY_ROOT`, which the ordinary path points at the pinned Jog primary when `--primary`
     differs from it (`merge_cleanup.py:3920,3933-3956`, read at `:564-565,975-982`). The `--plan` branch
     does the same lookup best-effort: when the binding resolves to another checkout it sets
     `_REPAIR_HISTORY_ROOT` to it, so the plan's forecast and proposal read the same records as
     `--propose-groups` and report the same incomplete reason. When the binding cannot be resolved, the
     plan still runs and prints "coordinator repair history unavailable (the pinned primary cannot be
     resolved): the forecast and groups read this checkout's own repair records, if it has any" above
     both blocks. That is what the code does: the history root stays the passed primary (final QA
     round 2, finding 4). A fresh plan clone has no such records. The lookup never refuses and never warns about `--execute`.
6. **Docs.** `skills/2-daily/merge-prepare/SKILL.md` (checks the driver's help lists `--plan`, else one
   line and stop; then the caller steps: rule on NEEDS RULING rows and on independence, apply
   repository-specific rules and standing holds, rank the top 3 and write the ASK, name groups and their
   QA sweeps, consult on code conflicts, write the plan issue by hand until Delivery 2). One pointer
   paragraph, the two flags in the CLI list and one capability row in the merge-cleanup `SKILL.md`. One
   `ARCHITECTURE.md` line.

## Verdict rules

Evaluated in this order; the first state that applies wins.

| State | Reasons |
|---|---|
| HOLD | The first `group_eligibility_problem` (draft, fork, not based on the integration branch, hold label, no head SHA). That helper returns one reason, and so does this row. |
| NOT READY | Every reason that applies: CI failing; CI pending; CI absent; and, **only when the detail is usable**: changes requested (GitHub decision `CHANGES_REQUESTED`, or a counted reviewer whose latest decisive review is a change request); no evidence on the current head, worded "stale review only, covered `<sha>`" when older evidence exists and "no review or receipt on the current head" otherwise. |
| NEEDS RULING | Every reason that applies: review data unreadable; head moved during the read; a receipt candidate on the current head, with or without a counted approval; head contained in #N. |
| READY | None of the above: usable detail, CI passing, a counted approval on the current head, and no receipt candidate on the current head. |

So a PR with failing CI and unreadable review data is NOT READY for the CI alone, and a green PR with
unreadable review data is NEEDS RULING, never "no review".

Evidence rules:

- **Counted review:** a GitHub review whose author is neither the PR author nor a bot. A reviewer's
  latest `APPROVED` or `CHANGES_REQUESTED` review, by the order GitHub returns, is their decisive one.
  `COMMENTED` and `DISMISSED` reviews are listed (`other_reviews` in the facts, a count in the
  evidence column), not counted. A change request names the reviewer and the commit it covered
  ("on the current head" or `@ <sha>`); a PR with a change request is not also reported as having
  "no review". An approval is current when its commit is
  the head. A change request stands whatever commit it covered, as GitHub treats it; it outranks another
  reviewer's approval.
- **Receipt candidate:** a non-bot PR comment in which the 40-character hex tokens (either letter
  case) that are commits of this PR name exactly one commit. That commit is the reviewed SHA: current when it is the head, stale
  otherwise. Abbreviated SHAs, comments naming two or more PR commits and comments naming none are
  ordinary comments. **The script reads no verdict word from a comment.** Receipt formats on real PRs
  vary too much for a mechanical pass or block reading (plan QA round 1, finding 2), so a current-head
  candidate always goes to the caller with its author and first line. This narrows #1904's F1 and F2,
  which proposed a closed list of verdict words; the issue is updated to match
  (issue comment 7657478563). A candidate is never overridden by an approval: a comment such as
  `BLOCK (1)` / `Head reviewed: <head>` beside a formal approval still goes to the caller (plan QA
  round 2, finding 2). Letting an approval outrank an earlier receipt would be an operator decision
  and is not taken here.
- Conflict state is never read.

### CI rule

Read from each `statusCheckRollup` entry: a check run's `status` and `conclusion`, or a status
context's `state`. Precedence, first match wins:

1. **none** — the rollup is empty.
2. **fail** — any conclusion or state in `FAILURE`, `TIMED_OUT`, `CANCELLED`, `ACTION_REQUIRED`,
   `STARTUP_FAILURE`, `STALE`, `ERROR`.
3. **pending** — any check run whose `status` is not `COMPLETED`, or any state in `PENDING`, `EXPECTED`.
4. **pass** — everything left (`SUCCESS`, `NEUTRAL`, `SKIPPED`).

An entry with an unrecognised value counts as **pending**, so an unknown result is never read as a pass.

## Verification

No new test file or suite. Manual checks, recorded under `TESTS-RESULTS/2026-12-12+GH-1904/` with the
commands, output, a verdict and `provenance.jsonl`. GitHub is replayed by a small stub named by
`MERGE_CLEANUP_GH_BIN` that serves saved JSON and logs every call. Each replay asserts exact PR
numbers, states and reasons, not just an exit code.

| # | Check | What a wrong or empty implementation fails on |
|---|---|---|
| V1 | (Amended in final QA round 1: the saved queue is committed redacted as `queue-redacted.json`, with per-PR expectations in `queue-expected.json`; see the receipt README.) Saved, non-empty LTVera queue behind plan #1557. Expected state and reasons written per PR before the run; differences from the hand plan are limited to named caller rulings (independence, the body approval line, standing holds). | A missing row, a wrong state or a wrong reason. |
| V2 | All gates green; only approval covers an older head → NOT READY "stale review only", not pinned. Same input with the approval's commit set to the head → READY and pinned. | A stale check that never or always fires. |
| V3 | Usable detail, green CI: (a) current-head receipt candidate, no approval → NEEDS RULING naming author and first line; (b) "LGTM on abcdef0; rerun CI" → ordinary comment, NOT READY no evidence; (c) comment naming two PR commits → ordinary comment; (d) change request from one reviewer plus approval from another → NOT READY; (e) one reviewer's change request followed by their approval on the head → READY; (f) counted approval on the head plus a comment `BLOCK (1)` / `Head reviewed: <full head SHA>` → NEEDS RULING, not pinned; the same input with that comment removed → READY and pinned. | Counting any SHA mention; reading verdict words; wrong review order. |
| V4 | Green, approved #8 hard-depends on NOT READY #7 → #8 in the sequence "waiting on #7", absent from pins. Flip only #7 to READY → pins are exactly #7 then #8. #7 and #8 both READY in a cycle → neither pinned, an unrelated READY PR still pinned. Mixed fallback, all READY: #7↔#8 cycle, #20 shares a file with older #7, #10 depends on #20 → #20 is pinned alone, #10 reads "waiting: the sequencer would run it before #20 (#1905)", and `effective_sequence` over the emitted pins has no backward hard edge. With the shared file removed → pins and `effective_sequence` order are both exactly #20 then #10. | Filtering before the closure; pinning a cycle; a pin line the consuming run would reorder and skip. |
| V5 | Green, approved, integration-based PR whose head is in another integration-based PR's commits → NEEDS RULING "head contained in #N". Remove that SHA from the other list → READY. Stacked child → no containment reason. | A fold rule that holds stacks or never fires. |
| V6 | Draft → HOLD row with its reason, exit 0, with one READY PR pinned in the same run. Separate run with zero READY → exit 0, "no READY PRs". | An always-empty pin line; a refusal on drafts. |
| V7 | Failed detail read on a green PR → NEEDS RULING "review data unreadable". Successful empty detail → NOT READY "no review or receipt". List head A with detail head B → NEEDS RULING "head moved", no pin, no containment from it. | Treating unreadable as empty; borrowing evidence across heads. |
| V8 | Rollups: empty → none; one failure and one running → fail; one running → pending; cancelled → fail; unknown value → pending; all success/neutral/skipped → pass. | Reusing the display reader; unknown read as pass. |
| V9 | Disposable primary seeded with an ignored `.tick/merge-cleanup/<slug>/selection-development.json` sentinel and cloned from a local fixture origin, so the forecast's own clone and fetch need no network. Before and after the run: a SHA-256 of every file in the primary outside `.git/objects`, plus all refs. Non-empty plan output; the stub log holds the expected `pr list` and `pr view` calls and nothing else. Red control: changing the sentinel's bytes under the same name makes the comparison fail. | A run that does nothing; a same-path rewrite of ignored state; a hidden write. |
| V10 | One at a time, with a positive control on the same primary: `--plan` with `--execute`, `--prs`, `--landing-plan`, `--build`, `--propose-groups`, `--checkout` → exit 2 with the `--plan` message and no stub call. A stale Jog binding and a malformed `.merge-cleanup.json` → the plan still prints. A 1,000-row list → incomplete, exit 2, no pins. | The old parser's unknown-flag exit; dispatch placed too late. |
| V10b | Two same-origin disposable checkouts, A the pinned coordinator and B the `--primary`. A holds a malformed `.tick/merge-cleanup/<slug>/pr-20.json` (`{`), B has none; clean coupled PRs on a local fixture origin. `--plan` from B and `--propose-groups` from B report the same incomplete reason for #20. With the binding pointing at a removed folder, the plan prints the "coordinator repair history unavailable" line and still exits 0. | Reading zero repairs where the coordinator has history; a refusal on a stale binding. |
| V11 | `--propose-groups` before the refactor (at `ff8605c61`) and after, on a replay with a real group and a waiting row: non-empty and byte-identical. Same replay under `--plan` shows that group with its `key:`. | Step 4 changing the legacy mode; a dropped key. |
| V12 | `--plan-format json` after a forced transient retry: all of stdout parses as one value with the expected rows, reasons, sequence, pins and proposal; the retry notice is on stderr. Saved successful and failed forecasts show both group outcomes. | Diagnostics on stdout; an empty JSON object. |
| V13 | Smoke: live `--plan` from a fresh clone of XYZ-forge (main path) and of LTVera-Pandas (no overlay, 20+ PRs). | A mode that only works on saved data. |
| V14 | Existing suites: `test/gh436-merge-cleanup.py` and the gate selected for the final diff. Regression only; it proves nothing about the new mode. | A break in other modes. |

## Delivery 2: `--publish`

Delivery 1 (above) printed the plan. Delivery 2 makes `/merge-prepare` work with **no parameters**: it
finds the repository's open merge-sequence issue, compares live PR status with it, rewrites its checklist,
and posts what changed. Code and docs ship together in one PR.

### Operator decisions (2026-12-12, asked during plan QA round 1)

| Question | Decision |
|---|---|
| Which issues count as an existing merge sequence | Open issues labelled `merge-plan`, or titled with "Merge plan" or "merge sequence". The `merge-batch` landing records are excluded. (Implemented as "title starts with", see step 1.) |
| How to record a change | **Both:** rewrite the script-owned part of the body, and post a short "what changed" comment. |
| What to do with a hand-written checklist | **Rewrite it** to match the current sequence and verdicts. |
| More than one open merge-sequence issue | Stop and ask which is active; then keep **only one open**: close the others as superseded, linking the active one. |
| Parameters | None from the operator. The repository is the one the skill runs in. |

### Recon (at `development@624ac40bd`)

| Seam | Finding |
|---|---|
| `batch_record.py:27-29,445-500` | The existing pattern: a label, `<!-- …:script:start/end -->` markers, a temp body file, and an update that replaces only the text between the markers. Delivery 2 copies this shape with its own label and markers; it does not reuse the batch record. |
| `merge_cleanup.py` `build_plan` / `run_plan` (`:3685-3758`) | The plan dict has rows, pins and the keyed proposal, but no integration SHA. `run_plan` prints the document; publication goes after that print. |
| `merge_cleanup.py:98-102` `_gh`, `:248-264` `_retry_call` | `_retry_call` retries transient failures. Used for reads only; every write is single-shot (a retried create could open a second issue). `log()` prints to stdout, so stdout stays swapped to stderr during publication too. |
| `group_proposal()` eligibility | Uses the hold rule, not the verdict, so NOT READY and NEEDS RULING PRs are already grouped. #1904's "whole-queue groups" item is already delivered. |
| Existing plan issues (LTVera #1556, #1557; XYZ-forge #1901 and earlier) | Hand-written: no label, no marker, a hand-written checklist. These are the issues the operator wants adopted, not ignored. |

### Plan

1. **Find the issue** (reads, retried): `gh issue list --state open --label merge-plan` and
   `gh issue list --state open --search "merge plan in:title"` and `--search "merge sequence in:title"`,
   each `--limit 1000 --json number,title,body,labels,updatedAt`, search phrases quoted
   (`"\"merge plan\" in:title"`); every read must succeed and a read that returns 1,000 results is refused
   (exit 2, zero writes: the list may be truncated and a create could duplicate); union by number; drop any with label `merge-batch`;
   keep a title match only when the title **starts with** "Merge plan" or "Merge sequence"
   (case-insensitive). "Contains" is too loose: on XYZ-forge today it would match #1766 ("Daily 8 AM merge
   plan automation…"), #1383 ("…optimize merge sequences…") and #1113 ("Post-merge sequence QA…"), and the
   one-open rule would then offer to close them. The daily titles ("Merge plan <date> - <repo>", LTVera's
   "Merge plan: …") all start that way.
   - **None:** create one (below).
   - **One:** use it.
   - **More than one, and no `--plan-issue N`:** write nothing, print the candidates (number, title,
     updated date) and exit **6** ("decision needed"). `--plan-issue N` names the active one; it must be in
     the candidate list, else exit 2.
2. **Read the previous state of that issue:**
   - Exactly one start marker followed by exactly one end marker: its snapshot comment (`<!-- merge-plan:snapshot {…} -->`). A missing or
     malformed snapshot counts as no previous state, and the block is rebuilt.
   - Any other marker layout (one marker, end before start, two or more pairs): refuse, exit 2 naming the
     issue, no write.
   - No markers (a hand-written issue): previous state is the PR numbers in its task-list lines
     (`- [ ]` / `- [x]` lines naming `#N`), with whether each was ticked.
3. **Compute the delta** (`merge_plan.delta`, pure), against the snapshot or the hand-written checklist:
   integration branch moved (old → new SHA), heads moved (old → new), PRs no longer open with their state
   (one `gh pr view N --json state` each: merged, closed or unknown), PRs opened, verdict changes, groups
   added or removed, and a ticked-but-not-merged or merged-but-unticked line for a hand-written checklist.
   The snapshot also stores the integration SHA (`build_plan` records it from
   `git ls-remote <origin> refs/heads/<integration>`; `""` when unreadable, which counts as a change).
   **Unchanged** means: a valid marked issue, no `--plan-issue` closure to do, and the block this run would
   write is identical to the block in the issue once the date line and the history section (either
   "Changes since <date>" or "First published plan") are left out of both. That one comparison catches stale pins or reasons (round 1) and a hand-edited
   checklist (round 2) without a separate digest. When the block differs but no delta line explains it,
   the comment says "plan facts changed (pins, reasons or the checklist was edited by hand)".
4. **Write** (each write single-shot; a failure is reported, not retried):
   - **Unchanged** (definition above): no write. stderr: `merge-plan: issue #N unchanged since <date>`.
     Every other case writes: adoption always writes once, an invalid snapshot is rebuilt with a comment
     saying so, and a `--plan-issue` choice closes the others even when the chosen issue is unchanged.
   - **Marked issue, changed:** `gh issue edit N --title "Merge plan <today> - <repo>" --body-file …` with
     only the marked block replaced, then one `gh issue comment N` with the delta lines.
   - **Hand-written issue (first adoption):** post its old body as a comment ("Previous plan body,
     replaced by merge-cleanup --plan --publish"), then replace the whole body with the marked block plus
     empty caller sections (ASK, Rulings, Top 3, Groups and QA sweeps, Conflicts, Unknowns), add the
     `merge-plan` label, set the title, and post the delta comment (or "Adopted; the hand-written
     checklist matched the open queue" when there is no difference). Nothing is lost: the old checklist is in
     the comment, and the new checklist replaces it, as decided.
   - **None found:** `gh issue create --label merge-plan` with the same body and title.
   - **The label:** `gh label create merge-plan --force` runs once before the first issue write of any
     path that creates or adopts (after any required choice), so adoption's `--add-label` never refers to
     a missing label.
   - **A write fails** (any non-zero exit): stop, exit 2, and print the failed step, the issue, and for a
     failed comment the exact delta text with "check the issue's comments; post this only if it is
     missing". Writes are never retried, so a partial publication is reported, not repaired.
   - **After a `--plan-issue N` choice:** close every other candidate with `gh issue close M --comment
     "Superseded by #N (one open merge plan per repository)"`.
5. **The marked block** (`merge_plan.plan_block`, pure): a summary line, "Changes since <date>" (or "First
   published plan"), the checklist (`- [ ]` per open PR in sequence order with verdict, reasons and head;
   pinned READY PRs first), the pin line, groups, and the snapshot comment. Generated text has `<!--`
   escaped, so a PR title or receipt line can never end the block early. The banner says the issue is
   maintained by `--plan --publish` (not "nothing was written").
6. **CLI:** `--publish` needs `--plan`; `--plan-issue N` needs `--publish`. Each is refused otherwise
   with its own message (exit 2). The issue URL and all diagnostics go to stderr; stdout stays the
   document.
7. **Docs (same PR):** `merge-prepare/SKILL.md`: no parameters; step 3 runs `--plan --publish`; on exit 6 it
   lists the candidates and asks the operator which is active (an unattended run records "decision
   needed" and stops), then re-runs with `--plan-issue N`, which closes the others; rulings are made on that
   run's output; caller sections are edited only when their text changes. `merge-cleanup/SKILL.md`: one
   sentence in the `--plan` section, and `--publish`, `--plan-issue` in the CLI list the parity guard reads.

### Not in this PR

- The 8 AM scheduled prompt (#1766) and re-deploying the skill copies; done after merge.
- An issue body over GitHub's size limit: the edit fails and is reported; no truncation or fallback issue.

### Verification (manual, no new suite, GH-831)

Receipts in `TESTS-RESULTS/2026-12-12+GH-1904-publish/`: a `gh` stub serving `issue list` (with `--label`
and `--search`), `issue create/edit/comment/close/view`, `label create` and `pr view --json state`, logging
every call; a local bare origin for `ls-remote`.

| # | Check | A wrong or empty implementation fails on |
|---|---|---|
| P1 | No candidate: one `label create`, one `issue create` carrying `--label merge-plan`; the new issue has the label, both markers, the snapshot, the checklist and the caller headings; no comment. | No issue, two issues, no snapshot. |
| P2 | Re-run right after P1 (its block says "First published plan"), on the next date, nothing changed: zero `issue create/edit/comment/close` calls; stderr says unchanged. | Writing on an unchanged day. |
| P3 | One head moved: one `edit` and one `comment`; the comment names that PR old → new SHA; caller text outside the markers byte-identical; title date is today; the group key is unchanged. | A missed change; caller text overwritten; a key that moves with heads. |
| P4 | Same snapshot, but #2 gains "depends on #1" (NOT READY): #2 leaves the pins; one edit and one comment containing "plan facts changed". Identical replay after: zero writes. | Stale pins left in the issue. |
| P5 | Merged, closed and new PRs, a verdict change, and an integration-only move (no PR changed): each has its line. | Wrong or missing lines. |
| P6 | Empty label registry (the stub refuses an unknown label). Hand-written issue with `- [x] #1` (still open) and `- [ ] #2` (merged): old body posted as a comment first, body replaced with the marked block, label added, delta names both mismatches. A hand-written issue whose checklist matches exactly: still adopted, with the "Adopted…" comment. A row deleted by hand from a marked block: rewritten. | Losing the hand-written body; missing the mismatch. |
| P7 | One marker removed, the end marker first, or two marker pairs: exit 2 naming the issue, zero writes. | Overwriting a hand-edited issue. |
| P8 | Two candidates, no `--plan-issue`: exit 6, both listed, zero writes. Re-run with `--plan-issue` of the higher number: that one is updated, the other closed with the superseded comment. Same, when the chosen issue is unchanged: no edit, the other still closed. `--plan-issue` not a candidate: exit 2. | Guessing; closing the wrong one. |
| P9 | The candidate is behind 30 newer open issues: that exact number is edited, no create. A search returning 1,000 results: exit 2, zero writes. A `merge-batch` issue titled "Merge sequence…": ignored. Titles "Daily 8 AM merge plan automation…" and "Post-merge sequence QA…": not candidates. | The 30-item default; adopting a landing record. |
| P10 | A PR title containing `<!-- merge-plan:script:end -->`: published twice with a head move; exactly one marker pair and one snapshot remain, and the snapshot has the new head. | The block cut short. |
| P11 | `issue create` fails with "connection reset": exactly one create call, exit 2 reported; a re-run finds the issue if it was made. `issue edit` succeeds and `issue comment` fails: exit 2, and the message holds the delta text and the check-first instruction. | A retried write opening a second issue. |
| P12 | `--publish` without `--plan`, `--plan-issue` without `--publish`: exit 2 with their own messages, no call. `--plan` alone: Delivery 1's `check_gh1904.py` re-run, no issue or label call. | A write without the flag. |
| P13 | Smoke, live, from a fresh clone of XYZ-forge: no candidate is open today, so the first run creates the standing issue; second run reports unchanged. | A path that only works on the stub. |
| P14 | Existing merge-cleanup suites and the push gate on the final commit. | Regressions elsewhere. |

## Rating

`rated 60/35/50/55` (pri/sev/appeal/effort), 2026-12-12.

- **Severity 35:** no defect and no data at risk. The cost is daily agent time and plans that differ
  from day to day (duplicate issues #1556/#1557, group names changing across four plans).
- **Priority 60:** recurs every day in two repositories (9 of 9 plans hand-computed), and the operator
  asked for it directly.
- **Appeal 50:** neutral; none stated.
- **Effort 55:** one new pure module, one dispatch branch, one small refactor, three doc edits.
- Recurrence window: 2026-12-06 to 2026-12-12, nine daily plans. No earlier window compared; trend unknown.

## Merge evidence

- PR #1907 merged 2026-12-12 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1919 merged 2026-12-13 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
