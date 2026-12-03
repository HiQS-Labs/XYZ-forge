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
  `shared_files`, `conflict_sites`; per-PR attempt record `conflict_files` (`attempt_record.py:98`).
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

## Implementation (ordered, verification inline)

1. `skills/2-daily/review-merged-xyz/SKILL.md`: recital; Phase 0 Intake (batch record or merged PR number /
   SHAs; pins pre-landing, landed and tested SHAs; disposable full clone at the tested SHA; stale-base check
   only when a base SHA is known, else Unknowns); Phase 1 Suspect ranking (five suspects, in order); Phases 2–3
   by link to `review-code-xyz` Phase 1 / Phase 2; Phase 4 by link to its Phase 4 with header and delivery
   overrides; go / no-go wording; "Where the result goes"; operating rules. -> expect no lane table, category
   list or report schema copy; `grep` for the lane names and `Blocker` definition shows links only.
2. `ARCHITECTURE.md` Skills Index row; "which review skill" blurbs in `review-code-xyz`, `review-pr-xyz`,
   `review-xyz`. -> expect `test/gh778-review-code-skill.sh`, `test/gh798-status-skill.sh` pass.
3. `merge-cleanup/SKILL.md`: recital item 6, drive-loop step 6, a new step 7 (chain on verified landings, exit 0
   or 4), auto-sweep bullet, caller-owned bullet, issue template; same template string in
   `scripts/batch_record.py`. Edits kept to the smallest spans so the #1780 PR (which edits the
   `--record-sweep` wording) merges cleanly. -> expect `test/gh436-merge-cleanup*.sh` and the batch-record suite pass.
4. `merge-cleanup-deep/SKILL.md` Phase 4: one line under the PR-WORTHY row (lands through `/merge-cleanup`,
   gets the post-merge review there). -> expect `path-integrity.sh` passes.
5. Verification: existing suites above + `test/path-integrity.sh` + `utils/pdda/pdda.sh run`; full gate in a
   disposable clone (the merge-cleanup `SKILL.md` edit routes there). No new test file.
6. Live runs, report-only (comment on a batch issue or merged PR at most), provenance committed under
   `TESTS-RESULTS/2026-12-02+GH-1786/`:
   a. a real landed batch (record has range / shared files / conflict sites; auto sweep `clean`; script block byte-identical);
   b. a real single-PR landing (three pinned SHAs named);
   c. seeded regression in a throwaway repo: two commits that each pass alone and break together -> no-go naming both.
   Red control: run (c) once with the interaction removed (second commit reverted) and show it does not fire a no-go.

## Risks and rollback

- Cost of a five-lane review per landing: bounded by Phase 1 ranking; unreviewed scope goes under Unknowns.
- Collision with the #1780 PR on `merge-cleanup/SKILL.md`: minimal spans; lands after #1780 (stated in the PR body).
- Rollback: revert the PR (pointers, index row, `batch_record.py` template string, folder).
