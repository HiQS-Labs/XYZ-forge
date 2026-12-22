---
name: review-merged-xyz
description: >-
  Report-only post-merge regression review of an already-landed range (one merged PR or a
  merge-cleanup batch). It asks what the landed changes broke in each other or in what was already
  there, ranks the likely suspects, tests them against the pre-landing base, and ends in a go / no-go
  for pre-deployment QA. Runs after /merge-cleanup (also after a clean automatic sweep) and on any
  landing that did not go through it. Trigger on /review-merged-xyz <batch issue # | merged PR # | SHAs>,
  "review what just merged", or "post-merge review". Unmerged PR? Use review-pr-xyz. Local diff or
  branch? Use review-code-xyz. Multi-model panel? Use review-xyz.
metadata:
  argument-hint: "<batch issue # | merged PR # [PR # ...] | <pre-landing SHA>..<landed SHA>>"
---

# /review-merged-xyz — Post-Merge Regression Review

Each PR is reviewed alone before it merges, and `/merge-cleanup` runs a suite after a batch. Neither
asks the question that matters once the code has landed: *did PR B silently undo an assumption PR A
relied on, or break something that was already there?* That regression class is invisible to a
single-PR, pre-merge review by construction.

`/review-merged-xyz` owns two things: **intake** of a landed range (Phase 0) and **suspect ranking**
(Phase 1). Blast radius, ground-truth testing and grading are reused by link from
[`review-code-xyz`](../review-code-xyz/SKILL.md) (Phases 1, 2 and 4), the same way
[`review-pr-xyz`](../review-pr-xyz/SKILL.md) does. Those definitions live there once and are not
copied here. **Never run `review-code-xyz` Phase 3**: it edits the tree in place, and a review of landed
code is report-only.

**Which review skill:** code already merged (one PR or a batch) → this skill. An open GitHub PR →
[`review-pr-xyz`](../review-pr-xyz/SKILL.md). A local diff or branch →
[`review-code-xyz`](../review-code-xyz/SKILL.md). A multi-model reviewer panel →
[`review-xyz`](../review-xyz/SKILL.md).

**Why a separate skill (GH-1299 mode-before-skill).** `review-pr-xyz` is the closest fit, but its unit
is one open PR's claims and its Novelty claim treats "already landed" as grounds to reject, which is the
normal state here; a `--merged` mode would need its own intake, claim rechecks and verdict, leaving
little of the host in use. `review-code-xyz` Phase 3 edits in place. `merge-cleanup` is already 800+
lines and the review must also run on landings that did not go through it. Both the trigger (a landing)
and the unit judged (a merged range, including cross-PR interactions) differ. Decided by the operator,
GH-1786; the fallback if reversed is `review-pr-xyz --merged` with this Phase 0 and Phase 1 text.

---

## Recite this — verbatim, as the first thing in your first response

> **Review-Merged Discipline:**
> 1. **Ingest the landing (Phase 0).** Read the batch record (or resolve the merged PR through `gh`), pin the pre-landing, landed and tested SHAs, and work in a disposable full clone at the tested SHA.
> 2. **Rank the suspects (Phase 1).** Order the review by where regressions concentrate: repaired conflicts, files touched by two or more PRs, cross-PR contract edges, weakened tests, each PR's own fix re-checked.
> 3. **Map the blast radius (Phase 2).** Run review-code-xyz Phase 1 on the suspects, with Lane C and Step N+1 applied across PRs.
> 4. **Test against the base (Phase 3).** Run review-code-xyz Phase 2 at the tested SHA with the pre-landing SHA as the base. Never run review-code-xyz Phase 3.
> 5. **Report, never fix (Phase 4).** Grade with review-code-xyz Phase 4, end in a go / no-go for pre-deployment QA, post the report, render it on-screen. Never commit, revert, push or merge.
>
> **Overall Goal:** A go / no-go on the combined landing, grounded in runnable proof, with named regression suspects for pre-deployment QA.

Then begin work. Subordinate skills ([`/recon`](../../1-hourly/recon/SKILL.md),
[`/debug-mantra`](../../1-hourly/debug-mantra/SKILL.md)) are loaded for their mechanics without their
own recitals.

---

## The Ladder

```text
Phase 0: Intake & Isolation   ──► batch record or merged PR(s); pin 3 SHAs; disposable full clone at the tested SHA
                 │
                 ▼
Phase 1: Suspect Ranking      ──► order the review where regressions concentrate (the only new thinking)
                 │
                 ▼
Phase 2: Blast Radius         ──► review-code-xyz Phase 1, Lanes A–E + Step N+1, over the suspects
                 │
                 ▼
Phase 3: Ground Truth         ──► review-code-xyz Phase 2 at the tested SHA, base = pre-landing SHA
                 │
                 ▼
Phase 4: Verdict (report-only)──► review-code-xyz Phase 4 grading; post; go / no-go for QA
```

---

## Phase 0: Intake & Isolation

**Target.** The argument is a batch issue number, one or more merged PR numbers, or an explicit
`<pre-landing SHA>..<landed SHA>` range. When `/merge-cleanup` invokes this skill it passes the PRs
*that run* landed (its summary's merged-and-reconciled set) plus the batch the run opened or adopted.
Select the review target from that, in this order:

1. A batch the invocation opened or adopted → that batch's **whole** recorded landed set (earlier
   landings included), every merge OID verified in its record.
2. Otherwise review each named, verified merged PR over its own `<start>..<merge OID>` range.
   Use **Classify every landing separately** below to determine the start.
3. A QA-pending batch that was only *surfaced* (foreign debt) is **never** the target: report it, and
   do not review it, post to its issue or record a verdict for it.

**Refuse, with the reason, when:** a named PR is not `MERGED` (use `review-pr-xyz`); a selected landing
has no recorded merge OID; the run landed nothing (preview, empty queue, teardown-only); the tested SHA
does not contain every selected merge OID; or the landing is not on the integration branch. Evidence
that is missing or mismatched skips the review. It is never guessed.

**A batch (two or more landed PRs).** Read the script's record; do not recompute what it already
holds. The record is `<primary>/.tick/merge-cleanup/<owner>-<repo>/batch-<utc>-<pr>.json`, matched by
its `issue` field (`scripts/batch_record.py`). Take from it:

- the **landed set** and each `outcomes[<pr>].merge_oid`: use the record's canonical set
  (`batch_record.landed`: `landed_order` plus any outcome with `status == merged` or a `merge_oid`),
  not `landed_order` alone, which omits legacy merged outcomes;
- `sweep_inputs.range` (`<first landing>^1..<last landing>`), `shared_files` (files touched by two or
  more landed PRs) and `conflict_sites` (repaired conflict files per PR), plus `gate` and `command`;
- `verdict` (value, `covers`, body) if one is recorded, so the suite result is **read, never re-run**.

If the record is missing or unreadable, read the same fields from the batch issue's script block
(`<!-- merge-batch:script:start -->`). If `sweep_inputs.range` says `unknown`, resolve each merge commit
with `gh pr view <PR#> --json mergeCommit`. Say so in the report.

The recorded range starts at the first landing's immediate parent, so for the **first** landing of a batch
whose PR has more than one commit it is unproven: a rebase landing's earlier patches sit before that start and are
omitted. Do not accept the recorded range alone for that landing; use the same classifier below as for an individual PR
(verify the PR's commit count and the shape of its tip), and list full-range attribution **unknown** if that fails.
The classified start, not the recorded one, is that landing's baseline and attribution start; the recorded range
stays the evidence of what the suite covered.

**Classify every landing separately**, including each PR in a batch. Resolve the merged PR in the
target repository and verify its integration branch and exact `mergeCommit` against the landing:

```bash
gh pr view <PR#> --json number,title,body,state,mergedAt,mergeCommit,baseRefName,baseRefOid,headRefOid,closingIssuesReferences,files
```

Use the classified **start** for selection, attribution and comparisons. For a one-parent tip,
confirm the original PR commit count N from `gh api repos/OWNER/REPO/pulls/NUMBER --jq .commits`.
Never infer N from a truncated list. Missing or conflicting classification evidence means **UNKNOWN**.

For N > 1 on a one-parent tip, obtain the original PR head before comparing patches or replaying
the merge. In the disposable clone, check `git cat-file -e '<headRefOid>^{commit}'`. If absent,
run `git fetch --no-tags origin refs/pull/NUMBER/head` from the target repository and immediately
verify that `git rev-parse --verify 'FETCH_HEAD^{commit}'` equals the full `headRefOid` from the merged
PR. A failed fetch, missing commit or mismatch means **UNKNOWN**. Use the pinned OID for the rest
of the review, even if later fetches change `FETCH_HEAD`.

1. **Merge commit or one-commit PR.** A two-parent merge, or a one-parent tip with N = 1, starts at
   `<landed>^1`.
2. **Rebase.** For N > 1 and one parent, compare the ordered `git patch-id --stable` values of all N
   PR commits with the last N single-parent commits ending at the landing. A match requires an
   independently confirmed receipt or batch pin of the pre-landing OID equal to `<landed>~N`.
   Use that start. A match without that proof stays **UNKNOWN**. Do not retry it as a squash.
   The batch's derived range never proves the start.
3. **Verified squash.** For a multi-commit, one-parent landing without an ordered match, use
   `<landed>^1` only when **all** of the following hold in the disposable clone.

   - The target's `.merge-cleanup.json` at that parent explicitly sets `preserve_commit_history`
     to JSON `false`. This permits a squash but also allows an explicit rebase.
   - Verify the actual branch update with [repository activity](https://docs.github.com/en/rest/repos/repos#list-repository-activities).
     Use `gh api --paginate -X GET repos/OWNER/REPO/activity -f ref=refs/heads/BRANCH -f activity_type=pr_merge`.
     Require one unambiguous event for that integration ref with `after` equal to the full merge OID
     and `before` equal to its sole parent. Reject conflicting pins. A rebase moving the branch by
     several commits starts earlier, even if the last patch touches all the same files.
   - Replay the complete change with `git merge-tree --write-tree <before> <headRefOid>` using
     the original PR head. Require exit 0 and a single tree OID equal to `git rev-parse <landed>^{tree}`.
     This accounts for intervening base changes. Head-tree equality alone cannot prove the boundary.

4. **Otherwise UNKNOWN.** This includes incomplete history, unavailable activity, an ambiguous
   update, a failed or conflicted replay, and any other unproved one-parent shape.

For an UNKNOWN start, report the pre-landing SHA as **UNKNOWN**, mark full-range attribution and coverage
**unknown** under **Unknowns**, skip any comparison that needs that base, never fall back to the one-commit range,
and never issue an unqualified **GO** (the verdict line names the unreviewed scope). Repaired conflict files for
that PR, if any, are in `<primary>/.tick/merge-cleanup/<owner>-<repo>/pr-<N>.json` (`conflict_files`); absent
record means none known, listed under **Unknowns**.

**Pin three SHAs and name them in the report header:**

| SHA | Meaning |
|---|---|
| **pre-landing** | The first landing’s classified start, or **UNKNOWN** if unproved. This is the integration tip just before the range and the **base** for every comparison. |
| **landed** | each merge commit in the range. |
| **tested** | the integration-branch commit this review runs against: the last landed commit, unless the branch has moved on, in which case still review the last landed commit and list later commits as **Unknowns**. If the batch record or the suite names a different SHA the suite ran at (for example after reconcile-only commits), report that SHA too and say which one the probes used. |

**Per-PR attribution.** Attribute each change to its PR by diffing that PR's landing from its classified start
(`git diff <start> <merge>`; `<start>` is `<merge>^1` only where the rule above says so), never from `<pre-landing>..<tested>` alone: that range
also holds reconcile and bot commits. For the second and later landings in a range, the PR's own range from the rule above
is its own landing against its own pre-landing endpoint.

Verify `git merge-base --is-ancestor <merge OID> <tested SHA>` for every selected landing and
`git merge-base --is-ancestor <tested SHA> origin/<integration>` before reviewing.

**Stale-base overlap.** For a true merge commit the fork point is recoverable
(`git merge-base <merge>^1 <merge>^2`); `baseRefOid` is then just the first parent and proves nothing.
With a squash or rebase landing the PR's original fork point is not recoverable from history: check
overlap only when PR metadata supplies a base SHA that is an ancestor of the landed commit, and
otherwise list the check under **Unknowns**.

**No GitHub target** (an explicit SHA range in a repository with no PR to resolve): skip `gh`, take the
integration branch from the clone, attribute by merge commit as above, and deliver per Phase 4 as
`NO GH TARGET — report on-screen only` plus the report file. Claims you cannot read (no PR body, no
closing issue) are **Unknowns**, not assumed.

**Isolation (required before running anything):** clone the repository fresh into a throwaway
directory under `$TMPDIR` from the canonical origin and `git checkout --detach <tested SHA>` there.
Every reproduction, mutation and suite run happens in that clone. Never run them in the operator's
primary clone or a linked worktree (GH-564 rail), and never push from it.

---

## Phase 1: Suspect Ranking

Rank where regressions concentrate, then spend the review there. This is the budget control: lanes run
on the suspects, not on every changed line, and anything not reviewed is listed under **Unknowns**.
Record the ranking as a table (suspect, source, PRs involved, why ranked here). In order:

1. **Repaired conflict file paths.** Taken from `conflict_sites` (batch) or `pr-<N>.json` (single PR).
   A hand-resolved conflict is where one PR's intent most often overwrites another's.
2. **Files touched by two or more landed PRs.** Taken from `shared_files`; not recomputed.
3. **Cross-PR contract edges.** A symbol, flag, schema, status value or error code changed by one PR
   and read by code another PR added or changed. This is `review-code-xyz` Lane C plus Step N+1 applied
   *across* PRs rather than within one.
4. **Tests modified, weakened or deleted anywhere in the range.** The test-invariance row of
   [`review-pr-xyz`](../review-pr-xyz/SKILL.md) Phase 1, checked against the combined result: does a
   later PR's change make an earlier PR's test meaningless?
5. **Each PR's own fix, re-checked at the tested SHA.** Re-run its repro (the defect claim in its body
   or closing issue); do not re-review its code on its own merits.

A change in the range that matches none of these and cannot be attributed to a PR is listed under
**Unknowns**, not assumed safe.

---

## Phase 2: Blast Radius ([`/recon`](../../1-hourly/recon/SKILL.md))

Run [`review-code-xyz`](../review-code-xyz/SKILL.md) **Phase 1 — Seam & Blast Radius Recon** over the
Phase 1 suspects: Lanes A–E and the Step N+1 downstream checks, with its evidence standard (every
caller, consumer and callee cited exists at `file:line`; anything unread goes under **Unknowns**). The
question for each lane is cross-PR: what does PR A's change assume that PR B's change removed?

---

## Phase 3: Ground Truth ([`/debug-mantra`](../../1-hourly/debug-mantra/SKILL.md))

Run [`review-code-xyz`](../review-code-xyz/SKILL.md) **Phase 2 — Meticulous Ground-Truth Testing** in
the disposable clone. A regression is behavior that is correct at the **pre-landing SHA** and wrong at
the **tested SHA**: reproduce it on both, and mutate to red where a guard is involved (*a check that
cannot fail is not a check*). A suspect that cannot be reproduced is `[Pass]` only if its negative
control also ran; otherwise it stays under **Unknowns**. Where a landing adds new behavior with no
base counterpart (a new file or feature), the base side is "absent": use the PR's own commit as its
baseline, then compare it with the tested SHA.

Mutations are experiments: make them in the disposable clone, record the result, discard them. This
skill is not a test runner: the batch's suite command and its recorded verdict belong to
`/merge-cleanup`; read that result, never execute the record's stored sweep `command` (it can be the
hosted promotion dispatch), and run only the targeted probes the suspects call for. In a repo
that forbids new tests (XYZ-forge, `AGENTS.md` *No new tests*, GH-831) ask for an existing suite or a
recorded manual check, never a new test file.

---

## Phase 4: Verdict (report-only)

Grade with the [`review-code-xyz`](../review-code-xyz/SKILL.md) **Phase 4** categories
(`[Blocker]`, `[Should]`, `[Nit]`, `[Pass]`) and report schema, with these changes:

1. **Header and verdict line.** `**Review Mode:** Post-Merge Regression Review (/recon + /debug-mantra), report-only`,
   then `**Range:** <range>`, `**PRs:** #…`, and the three pinned SHAs (pre-landing, landed, tested).
   The verdict is **GO** or **NO-GO** (table below), replacing review-code-xyz's
   `Approved | Changes Requested | Comment`.
2. **Suspect Ranking** section directly under the summary table (the Phase 1 table, with each row's
   outcome), and an **Unknowns** section: unreviewed scope, unattributable changes, a stale-base check
   skipped for want of a base SHA.
3. **Every graded finding cites `file:line` and the PR or PR pair it is attributed to** (`#A` or `#A × #B`).
   An observation that has no defensible source anchor (a GitHub-only state, a database row, a CI result)
   is listed as an **Observation** or under **Unknowns**, not graded.
4. Replace "Reversible Adaptations Executed" with **Suggested Fixes**: concrete, `file:line`-anchored
   changes for the operator. Nothing is applied.
5. **Go / no-go for pre-deployment QA**, as the verdict line:

   | Result | Hand-off |
   |---|---|
   | no findings above `[Pass]` | **GO**: proceed to pre-deployment QA (name any **Unknowns** coverage gap on the verdict line). |
   | findings, none `[Blocker]` | **GO**, with the suspects listed as QA targets (and any **Unknowns** coverage gap named on the verdict line). |
   | any `[Blocker]` | **NO-GO**: do not proceed. The operator decides. |

   A `[Blocker]` is a **written** no-go in the report and in chat. Nothing mechanical holds the batch
   (`qa_pending` ignores the verdict value); do not change `run_auto_sweep`, `record_sweep`,
   `qa_pending` or the batch threshold.
6. **QA targets.** Derived suspects get their own section, separate from the post-deployment
   carry-overs, which `/merge-cleanup` transcribes verbatim from PR bodies and which this skill never
   edits.

### Where the result goes

The suite result and the review result are two different facts and stay in two different places.

- **The report is caller-owned.** The inherited rule "post only when the reviewed bytes are the PR head"
  does not apply: the tested SHA differs from a merged PR's head by design, and the report describes the
  landing, so it posts to the batch issue or the merged PR. Write it to `temp/review-merged-<batch#|PR#>-<YYYYMMDD-HHMM>.md`
  (kept out of git) and post it with `--body-file` per
  [`review-code-xyz`](../review-code-xyz/SKILL.md) Phase 4 "Verdict Delivery": a batch →
  `gh issue comment <batch issue#> --body-file <file>`; a single landing →
  `gh pr comment <PR#> --body-file <file>`. Capture the comment URL and render the same report
  on-screen followed by `Posted: <url>`. A failed post prints the report, the exact `gh` error and
  `NOT POSTED: <reason>`.
- **Link it from the batch issue** only when invoked from `/merge-cleanup` (the caller sections are
  its to fill) or when the operator asks: put a short summary and the comment link in the issue's
  `## Regression sweep` section, **outside** the `<!-- merge-batch:script:start/end -->` markers. Read
  the body first, change nothing between the markers, and confirm the marker block is byte-identical
  before and after that edit (compare the two fetched bodies' marker spans with `cmp`; a script write in
  between is a separate change). Never paste the report into the script block.
- **Only the `/merge-cleanup` caller records a verdict, and only when the batch you reviewed is QA-pending.**
  Decide this first: compare the record's `verdict.covers` with its canonical landed set (a new landing
  makes an older verdict partial). If a verdict covers every landing (including an automatic `findings` or
  `deferred` one), write nothing: the report still posts and the suite verdict stays script-owned. If the
  batch is uncovered (the automatic sweep opted out or was deferred), the suite step and the one verdict
  write belong to `/merge-cleanup` step 6, outside this skill: the printed sweep has already run before you start
  (or the batch's Sweep inputs say it is deferred to the promotion dispatch), so read that and do not run it again. Hand that step a
  **compact** verdict file: the first line `verdict: clean|findings|deferred` per `merge-cleanup`'s rules,
  what ran (the suite result you read plus this review), and one `- [ ]` per finding linking to the report;
  never the full report. **Exception, terminal deferral:** when step 6 records with `--defer-to-promotion`, write
  no compact file. Hand it this review's result in plain words with **no** `verdict:` line; step 6 puts that in its
  focused-check evidence file, and the script composes the `deferred` verdict and refuses a `verdict:` header.
  Name the `batch-<utc>-<pr>` record id from Phase 0 in the handoff; if you cannot, or
  more than one batch is QA-pending and the reviewed one is not provably named, hand off no verdict and
  report it. That step's `--record-sweep` command is the **one write**; do not run a second.
  **Standalone** (no `/merge-cleanup` caller), never execute the record's stored `command` and never run
  `--record-sweep` or any batch writer against the primary: consume the verdict if one is recorded,
  otherwise report "no sweep verdict recorded; batch still QA-pending" under **Unknowns** and emit the
  report. A recorded `findings` clears "QA pending" exactly as `clean` does, so the `[Blocker]` no-go lives
  in the report.
- **Single PR, no batch:** there is nothing to record. Post the report to the merged PR.

---

## Operating Rules & Safety Rails

1. **Lead with the verdict.** First sentence: GO / NO-GO, blocker count, range reviewed.
2. **Report-only.** Never commit, revert, push, force-push, rebase or open a revert PR; never approve,
   merge or close anything. The only writes are the review comment and, when invoked by `/merge-cleanup`,
   the caller-owned issue section and one compact hand-off (the verdict file, or plain words for a terminal deferral); a standalone run never executes the stored
   sweep command or writes batch state.
3. **Disposable clone for everything that runs.** The operator's clones are read-only to this skill
   (GH-564, GH-527 rails).
4. **Read the suite, do not re-run it.** The suite verdict stays script-owned; a green suite with a red
   review is the case this skill exists to surface.
5. **Verified beats plausible.** An unverified suspect is an Unknown; unreviewed scope is named.
6. **Forge-only.** Not published downstream (`utils/py/xyz_mini_sync.py` is untouched).
7. **Not in scope:** pre-deployment QA, production verification, fixing, a second pre-merge review of
   each PR, or a mechanical hold on `[Blocker]`.
