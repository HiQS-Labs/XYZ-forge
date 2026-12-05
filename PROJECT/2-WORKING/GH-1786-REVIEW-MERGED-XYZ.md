---
title: "GH-1786: new skill /review-merged-xyz — post-merge regression review before pre-deployment QA"
status: in-progress
created: 2026-12-02
updated: 2026-12-02
owner: operator (via /start-task, implementation sub-agent)
gh_issue: 1786
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1786
doc_type: feature
complexity: 3
risk: 2
effort: 3
ratings_provisional: false
non_goals:
  - Any change to `run_auto_sweep`, `record_sweep`, `qa_pending`, `finalize_sweep_inputs` or the batch threshold (operator decision 2026-12-02)
  - Implementing `--batch` for `--record-sweep` (sibling PR for #1780 owns it)
  - A mechanical hold on `[Blocker]` (written no-go only; follow-up)
  - Publishing downstream (`utils/py/xyz_mini_sync.py` is untouched)
  - New test suites or registry entries (GH-831)
goal: >
  Give the harness one report-only skill that reviews an already-merged range (one PR or a batch)
  for regressions in the combined result and ends in a go / no-go for pre-deployment QA, reusing
  review-code-xyz Phases 1, 2 and 4 by link and chained from merge-cleanup on verified landings.
---

# GH-1786 — `/review-merged-xyz`

The issue body is the spec; its first comment records the two-reviewer dispositions. This doc records
what this PR does, what it reuses, and how it is proved. Reversibility: **Easy** (one new skill folder,
pointer text and one index row; revert the PR).

## Status

| What was just completed | What's next |
|---|---|
| Intake: issue #1786 read with its consult comment; fresh clone off `origin/development` (`34d478c84`); ledger row picked up (rated 55/45/50/45); line numbers re-located (merge-cleanup `SKILL.md` moved since `4f9044852`). | Codex plan QA, then write the skill and pointer edits, focused suites, three live runs under `TESTS-RESULTS/2026-12-02+GH-1786/`, final QA, classified gate, ready PR. |

## Observed problem (base `34d478c84`)

- `merge-cleanup/SKILL.md` step 6 (exit 4) gives the cross-PR review one sentence ("run the `/debug-mantra`
  cross-PR review"); the issue template's `## Regression sweep (debug-mantra)` is one empty `- [ ]`.
- `run_auto_sweep` records `verdict: clean` on a pass and the run exits 0, so the exit-4 prompt is never
  reached; a single-PR run opens no batch. The review has no trigger on either path.

## Existing subsystem extended

- Review ladders: `review-code-xyz` Phase 1 (Lanes A–E, Step N+1, Unknowns), Phase 2 (ground truth), Phase 4
  (categories, report schema, delivery). Linked by section, never copied. Phase 3 (edits in place) is never run.
- Reuse pattern: `review-pr-xyz` (its Phase 0 clone rule, header override, delivery sentence).
- Inputs already computed by the script and read, not recomputed: batch record `sweep_inputs.range`,
  `shared_files`, `conflict_sites`; per-PR attempt record `conflict_files` (`attempt_record.py:98` initializer, `:166` populated).
- Verdict recording stays the existing `--record-sweep` (compact file only). The sibling #1780 PR makes it
  require `--batch <id>`; the skill is written to that form.

## Mode before skill (GH-1299)

Checked, and why each cannot carry it:

- `review-pr-xyz` — closest fit. Its unit is one open PR's claims; its Novelty claim treats "already landed"
  as grounds to reject, which is the normal state here. A `--merged` mode would need its own intake, claim
  rechecks and verdict, leaving little of the host. Trigger (a landing, not a PR) and unit judged (a merged
  range, including cross-PR interactions) both differ.
- `review-code-xyz` — Phase 3 edits the tree in place; a review of landed code must be report-only.
- `merge-cleanup` — 800+ lines, and the review must also run on landings that did not go through it.
- `review-xyz` — a multi-model panel over a diff/PR; no landed-range intake. Panel variant deferred.

Close call, recorded in the issue; operator decided: separate skill. Fallback if reversed:
`review-pr-xyz --merged` with the same Phase 0 / Phase 1 text.

## Plan QA round 1 dispositions (Codex, `relay-system/2026-12-02/gh1786-plan-qa.md`)

All four findings accepted; the plan below is the revision. Originals keep their severity.

| # | Finding | Disposition |
|---|---|---|
| 1 | [Blocker] trigger needs a verified-landing / target-identity predicate; exit 4 and batch membership do not prove the target | Accepted: step 3 defines the predicate; skill Phase 0 refuses on unknown merge OID or a tested SHA that excludes a selected landing |
| 2 | [Blocker] verdict recording and delivery must be in the ordered steps | Accepted: step 1 records the coverage check, the no-second-write rule, the merged-PR delivery override and the independent marker comparison; #1780 stated as a hard dependency |
| 3 | [Should] live-run checks must distinguish an unchanged candidate | Accepted: step 6 adds report/link/marker receipts, an unchanged-base replay, A-only / B-only / A+B behavior check and both negative controls |
| 4 | [Should] more caller text conflicts (Done rule, exit table, exit 0 row, seam table) | Accepted: step 3 adds one-sentence cross-references at those rows, outside the `--record-sweep` spans |
| - | Citation fixes | `attempt_record.py:166` (populated `conflict_files`), `review-code-xyz` delivery at `:378`, current merge-cleanup anchors adopted |

## Plan QA round 2 dispositions (Codex, same thread)

| # | Finding | Disposition |
|---|---|---|
| 1 | [Blocker] batch report must be linked on the live issue's `## Regression sweep` section, with before/after bodies | **Rejected in part (operator constraint).** The delegating session limits live runs to a review comment ("nothing more"), so no live issue-body edit is made. The splice is rehearsed on a copy of the live body (byte-identical marker block, link in the right section, `cmp` receipt) and the issue's acceptance item is reported "rehearsed, not performed live". The live batch is chosen to have exit-0-equivalent state: a stored auto `clean` verdict covering the landings (`batch-20261017T031558Z-1101`, issue #1103) |
| 2 | [Blocker] ownership and coverage must be the first branch before any caller sweep or verdict write | Accepted: step 6's lead-in is conditioned ("for a batch this run opened or adopted whose landings no verdict covers; a foreign batch is reported, never swept or recorded, GH-1757"); a sentence is appended to the exit-4 bullet and the Done rule; the `--record-sweep` spans are not edited. The landed set is the record's canonical one (`landed_order` plus any `merged` / `merge_oid` outcome, `batch_record.py:235-247`) |
| 3 | [Should] trigger vs resumed batch target | Accepted: the run-local merged set says a landing happened; if the invocation opened or adopted a batch, review that batch's whole landed set and verify every selected merge OID in the record (earlier landings included); otherwise review the verified single PR(s) from `<merge OID>^1..<merge OID>`; foreign QA debt never selects the target |
| 4 | [Should] acceptance controls for manual and single-PR paths; keep multiple-pending refusal; three-outcome handoff | Accepted with one adjustment: the skill refuses to record unless the batch id comes from the record read in Phase 0, and refuses when more than one batch is QA-pending and that id cannot be named (the issue scoped "exactly one pending" to "until #1780 lands"; the sibling `--batch` form is the operator-set contract). Compact-file acceptance is shown on a copy via the same `record_verdict` the CLI uses; receipts for both live runs get a missing-URL / wrong-target rejection check |

## Plan QA round 3 disposition (Codex; cap reached, recorded `Escalated`)

| # | Finding | Disposition |
|---|---|---|
| 1 | [Blocker] ownership and coverage guard must precede every actionable caller instruction (step 6, exit-4 table row, protocol intro `SKILL.md:~537`, Done rule); use the canonical landed set | Accepted. The same leading condition ("for a batch this run opened or adopted whose landings no verdict covers; otherwise report only, run no sweep and write no verdict") is added to step 6, the exit-4 table cell and the protocol intro sentence; the `--record-sweep` tokens are not edited. Canonical landed set used throughout (see step 1). No fourth round: the fix is mechanical and final QA re-checks it |
| 2 | [Should] named-CLI check after #1780; keep three-outcome QA wording | Accepted: three outcomes are in the skill's hand-off table; the named `--batch` CLI path is not exercisable before #1780 and is reported "unverified" (the compact-file format is shown via `record_verdict` on a copy) |
| - | Round 2 #1 | Closed by the reviewer under the operator's comment-only limit; the rehearsal-only status is disclosed in the final receipts |

Plan QA ended `Escalated` at the 3-round cap (precedent: GH-1729), not `Approved`. The one open item above is an accepted in-plan fix, not a disputed one.

## Implementation (ordered, verification inline)

1. `skills/2-daily/review-merged-xyz/SKILL.md`: recital; Phase 0 Intake (batch record or merged PR number /
   SHAs; pins pre-landing, landed and tested SHAs; disposable full clone at the tested SHA; stale-base check
   only when a base SHA is known, else Unknowns); Phase 1 Suspect ranking (five suspects, in order); Phases 2-3
   by link to `review-code-xyz` Phase 1 / Phase 2; Phase 4 by link to its Phase 4 with header and delivery
   overrides; go / no-go wording; "Where the result goes"; operating rules. Also:
   - **Target identity (finding 1).** Phase 0 refuses when a selected landing has no recorded merge OID, when
     the tested SHA does not contain every selected merge OID (`git merge-base --is-ancestor`), or when the PR is
     not `MERGED`. A batch is reviewed only when named (batch issue number or record id) or when the caller
     passes this run's landed PRs; a surfaced foreign batch is never reviewed.
   - **Delivery override (finding 2).** The inherited "post only when the reviewed bytes are the PR head" rule
     does not apply: the tested SHA differs from the PR head by design. The report posts to the batch issue or
     the merged PR, and the URL is captured and verified.
   - **Verdict recording (finding 2).** Only when the batch record shows landings no verdict covers
     (`verdict.covers` vs the record's canonical landed set, `batch_record.landed`: `landed_order` plus any `merged` / `merge_oid` outcome; a new landing makes an older verdict partial); a batch whose auto sweep already recorded any verdict (including
     `findings`) gets its report and no second write. Compact file, `--batch <id>`, refuse when the batch cannot
     be named or more than one is pending and none is provably the reviewed one.
   - **Marker bytes (finding 2).** When the caller fills `## Regression sweep`, compare the script block before
     and after that edit independently of any script write.
   -> expect no lane table, category list or report schema copy; `grep` for the lane names and `Blocker`
   definition shows links only.
2. `ARCHITECTURE.md` Skills Index row; "which review skill" blurbs in `review-code-xyz`, `review-pr-xyz`,
   `review-xyz`. -> expect `test/gh778-review-code-skill.sh`, `test/gh798-status-skill.sh` pass.
3. `merge-cleanup/SKILL.md` and the template string in `scripts/batch_record.py`, one decision step as the
   single source and short cross-references elsewhere:
   - **New drive-loop step 7 (the predicate).** Chain `/review-merged-xyz` only for PRs *this invocation*
     landed: each reads `MERGED`, has a recorded merge OID, is reconciled under the existing "Evidence before
     Done" rule, and its OID is contained in the integration tip. Applies after exit 0 and after exit 4. It
     does **not** fire for a preview or empty queue, a teardown-only run, or an exit 4 that only surfaces a
     foreign QA-pending batch (report it, do not review or post to it); a verified single landing reviews its
     merged PR even when the driver also surfaces unrelated debt. Missing or mismatched evidence skips the
     chain with a stated reason.
   - Step 6 (exit 4): replace only the clause "run the `/debug-mantra` cross-PR review over the recorded
     inputs, write the verdict file, and" and leave the `--record-sweep` sentence for #1780.
   - One-sentence cross-references at: recital item 6, the Done rule, the exit-code table rows 0 and 4 (outside
     the `--record-sweep` text), the auto-sweep bullet, the caller-owned bullet, the single-PR trigger bullet,
     the issue template, the caller seam row `batch-regression-sweep`.
   - **Target selection (round 2 #3).** Run-local merged set established, then: batch opened/adopted by this
     invocation -> review its whole recorded landed set, verifying every merge OID; otherwise -> the verified
     single PR(s). Foreign QA debt never selects the target.
   - **First-branch conditions (round 2 #2, round 3 #1).** The same leading condition goes on step 6, the exit-4 table cell and the protocol intro sentence; one sentence appended to
     the exit-4 bullet ("a covering auto `findings` verdict needs no second write; the review still runs");
     one sentence under the exit-code table (exit 0 and exit 4 both pass through step 7); one clause in the
     Done rule.
   -> expect the focused merge-cleanup suites (`test/gh436-merge-cleanup.py`, the batch-record suite) pass;
   a read of the recital, drive loop, exit table and Done rule each as an entry point reaches the same step 7.
4. `merge-cleanup-deep/SKILL.md` Phase 4: one line under the PR-WORTHY row (lands through `/merge-cleanup`,
   gets the post-merge review there). -> expect `path-integrity.sh` passes.
5. Verification: existing suites above + `test/path-integrity.sh` + `utils/pdda/pdda.sh run`; full gate in a
   disposable clone (the merge-cleanup `SKILL.md` edit routes there). No new test file.
6. Live runs, report-only (a comment on a batch issue or merged PR at most), provenance committed under
   `TESTS-RESULTS/2026-12-02+GH-1786/`:
   a. a real landed batch with a stored covering auto `clean` verdict (`batch-20261017T031558Z-1101`, issue #1103;
      range, 6 shared files and conflict sites read from the record): nonempty report, the posted comment URL, and
      the script block byte-identical before/after the caller-section splice, rehearsed on a copy of the live body
      (`cmp` receipt; the live body is not edited, per the operator's comment-only limit). Unchanged-base replay: the pre-change `merge-cleanup/SKILL.md` at `origin/development` has no
      exit-0 review route (grep receipt); the revised text does.
   b. a real single-PR landing: report names pre-landing, landed and tested SHAs, corroborated against
      `gh pr view` and `git rev-parse`.
   c. seeded regression in a throwaway repo built by a probe script (own `EXIT` trap, canonical non-empty path):
      commits A and B; one named behavior check run at A-only, B-only and A+B (status and decisive output);
      a blind sub-agent follows the skill and must say no-go naming both A and B. Negative control:
      interaction removed (B' that does not conflict with A) -> go. Always-go fails the first; always-no-go
      fails the control.
   d. receipt rejection checks for (a) and (b): a receipt with the report URL removed, or pointing at the wrong
      issue/PR, or with a wrong SHA, fails a small checker kept in the receipt directory (manual check, not a suite).
   e. compact verdict acceptance: the compact file for the live batch is accepted by `batch_record.record_verdict`
      (the function `--record-sweep` calls) on a copy of the record; a malformed file is rejected. The CLI form with
      `--batch` depends on the #1780 PR and is not exercised here.
   f. every finding in the three reports carries `file:line` and the PR or PR pair; unattributable or unreviewed
      scope is under Unknowns; derived QA targets are separate from verbatim carry-overs.

## Final QA dispositions (Codex, `relay-system/2026-12-02/gh1786-final-qa.md`; 3 rounds, cap reached, `Escalated`)

| Round | Finding | Disposition |
|---|---|---|
| 1 | [Blocker] manual sweep and verdict need one guarded route; foreign debt guard at every entry point | Accepted in part. Double "record" instruction removed (one write, owned by step 6); coverage-first branch added to step 6; pointers at recital item 7, step 6, under the exit-code table, Done rule, trigger and auto-sweep bullets. **Declined (Out of Scope):** forbidding merge-cleanup's own pre-existing GH-1757 duty for surfaced debt: the issue forbids changing `record_sweep` / `qa_pending` behavior and #1791 already scopes it |
| 1 | [Blocker] full gate | Accepted; `./validate.sh` exit 0 at `76ef67f0e` (405 suites); the push hook runs the gate again on the final commit |
| 1 | [Should] provenance, evidence wording, report attribution | Accepted; `provenance.jsonl`, SUMMARY "Limits stated plainly", skill rule that an anchorless observation is not graded |
| 2 | [Blocker] same guard, unqualified write is pre-#1791 text | Accepted in part: coverage check added; the unqualified `--record-sweep` lines belong to #1791 (merged file and route walk committed for review) |
| 3 | [Blocker] owned uncovered batch could sweep twice (step 6 and the review skill) | Accepted and fixed after the cap: the review skill never sweeps when invoked from merge-cleanup (reads the suite result); a sentence under the exit-code table states sweep once, review once, write once. The fix is text-only and is covered by the full gate at push |

Not exercised: the named `--batch` CLI (needs #1791), a real `merge_cleanup.py` exit-0 landing, the live issue-body edit.

## Risks and rollback

- Cost of a five-lane review per landing: bounded by Phase 1 ranking; unreviewed scope goes under Unknowns.
- Collision with the #1780 PR on `merge-cleanup/SKILL.md`: minimal spans; lands after #1780 (stated in the PR body).
- Rollback: revert the PR (pointers, index row, `batch_record.py` template string, folder).

## Merge evidence

- PR #1792 merged 2026-12-05 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
