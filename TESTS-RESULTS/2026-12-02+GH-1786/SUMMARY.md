# GH-1786 — `/review-merged-xyz` evidence (2026-12-02)

Base `origin/development` at `34d478c84`; candidate commits on `feat/XYZ-forge-gh1786-review-merged-xyz-2026-12-02`.
No new test file or suite (GH-831): verification is existing suites plus the manual checks below.
Runs were executed by blind sub-agents that were given only the skill path, a target and the report-only rules;
the skill text they followed is the committed `skills/2-daily/review-merged-xyz/SKILL.md` at `b57518de8`
(the later commit only folds their friction notes back in as clarifications).

## Live runs (report-only; one review comment each, nothing else written)

| Run | Target | Verdict | Comment |
|---|---|---|---|
| Real landed batch | merge batch issue #1103 (PRs #1101, #1102, #1104); record `batch-20261017T031558Z-1101` has a stored auto `clean` verdict covering all three landings, range, 6 shared files, repaired conflict sites on #1102 and #1104 | GO, 0 blockers, 1 should | https://github.com/HiQS-Labs/XYZ-forge/issues/1103#issuecomment-7369921594 |
| Real single-PR landing | merged PR #1745 (no batch record) | GO with QA targets, 0 blockers, 2 should | https://github.com/HiQS-Labs/XYZ-forge/pull/1745#issuecomment-7369917408 |
| Seeded regression | throwaway repo, two merges that pass alone and break together (`seed-regression.sh`) | **NO-GO**, 1 blocker naming `#1 × #2` | none (no GitHub target) |
| Seeded negative control | same repo, #2 replaced by a harmless change | **GO**, 0 blockers | none |

Full reports: `reports/`. The batch run read range, shared files, conflict sites and verdict from the record and did not
recompute them; because a verdict covered every landing it wrote no verdict.

## Seeded behavior matrix (`seeded-broken-matrix.txt`, `seeded-control-matrix.txt`)

`check_lane.py` at: A-only PASS · B-only absent (A's file) · A+B **FAIL** (`priority_lane returned []`) in the broken
variant; PASS wherever the lane exists in the control (B-only has no `check_lane.py`, as in the broken variant). `check_worker.py` passes at every state in both variants. An always-GO review
fails the broken variant; an always-NO-GO review fails the control.

## Limits stated plainly

- Step 7 was **not** exercised through a real `merge_cleanup.py` landing: nothing was merged for this task. The batch run
  is a retrospective on an existing batch whose record already holds a covering auto `clean` verdict; the exit-0 routing
  is shown by the committed prose and the unchanged-base replay, not by a live exit-0 trace.
- The live issue-body link is rehearsed on a copy only (operator limit: a comment, nothing more).
- `--record-sweep <file> --batch <id>` needs PR #1791 (GH-1780); only the compact-file format is shown here.
- The two live reports were posted before the skill gained its "observation vs graded finding" rule: batch finding F1
  and PR items S2 and N3 cite GitHub/database/PR-state observations with no source `file:line`. They are kept
  verbatim as posted; under the committed skill text they would be listed as Observations, not graded.

## Receipts (`receipts.sh`; outputs `marker-rehearsal.txt`, `receipt-checks.txt`, `compact-verdict.txt`, `unchanged-base-replay.txt`, `no-copy-check.txt`)

- **Script block byte-identical:** rehearsed on a copy of the live #1103 body (marker spans `cmp`-equal, link in
  `## Regression sweep`); an edit inside the markers makes `cmp` fail (negative control). **The live issue body was not
  edited**: the delegating operator limited live writes to a review comment, so the issue's "linked from the batch
  issue's `## Regression sweep` section" item is *rehearsed, not performed live*.
- **Receipt rejection:** the posted comments were read back with `gh api`; URL removed, wrong target, wrong SHA each
  reject, the real receipts accept.
- **Compact verdict:** accepted by `batch_record.record_verdict` (the function `--record-sweep` calls) on a copy of the
  record; four malformed variants rejected. The `--record-sweep ... --batch <id>` CLI form needs the #1780 fix and was
  not exercised.
- **Unchanged base:** `origin/development`'s `merge-cleanup/SKILL.md` has 0 mentions of the skill; the branch names it at
  the recital, step 6, step 7, the Done rule, a sentence under the exit-code table, the single-PR bullet, the auto-sweep
  bullet and the caller-owned bullet; the template string changed in both `SKILL.md` and `scripts/batch_record.py`.
  This is a text-presence check, not a route walk. The route walk (which entry point reaches which action) is
  `reports/entry-point-walk.md`, read from the merge of this branch with PR #1791 (`reports/merged-with-pr1791-merge-cleanup-SKILL.md`, the merged file; its line numbers are the ones cited).
- **No copy of review-code-xyz:** 0 occurrences of its lane table, categories, schema or Phase 3 text; `xyz_mini_sync.py`
  does not mention the skill.

## Existing suites (`focused/`, run in a disposable full clone of the task branch, unsandboxed)

`test/path-integrity.sh` 3 pass · `test/gh778-review-code-skill.sh` 44 pass · `test/gh798-status-skill.sh` 21 pass ·
`test/gh436-merge-cleanup.py` 249 OK · `test/gh534_phase_a/b/c_tests.py` 46 / 52 / 111 OK · `test/gh267-express-skill.sh` 130 pass.

After the final-QA text fixes (`919d26e7b`) the affected focused suites were re-run: path-integrity 3 pass, gh778 44, gh798 21,
gh436-merge-cleanup 249 OK, gh534 phase b 52 OK (`focused/rerun-at-919d26e7b.txt`). That focused rerun is the evidence for the final skill text
(`919d26e7b` and the head `3c3a7d873` carry the same skill and script bytes). The full run below is earlier evidence at `76ef67f0e`;
the skill text at `76ef67f0e` is **not** the final text (`git diff 76ef67f0e 3c3a7d873` changes `review-merged-xyz/SKILL.md` and one sentence in
`merge-cleanup/SKILL.md`).

## Full gate

Three separate pieces of evidence, each tied to its own commit:

1. **Earlier full run at `76ef67f0e834d0a822ffe70109af3249cde08409`** (skill text predates the final text; see above): `./validate.sh`
(parallel, 4-wide) in a disposable full clone, **exit 0**, 405 suites, identity bracket (HEAD, `core.bare`, origin) unchanged before and after (`full-gate-validate.txt`). One suite,
`poll-relay.sh`, failed in parallel under `.git/relay-driver.lock` contention and passed alone (GH-528 contention warning, counted
as passed by the runner). Not promotion evidence (GH-509). The gate first refused twice for bookkeeping reasons (the rebase moved
the attempt reservation's start SHA; the gate clone's branch name differed from the reserved branch); both were fixed by
re-booking `gate_receipt.py attempt-start` and checking out the reserved branch name, with no bypass.
2. **Final-text rerun at `919d26e7b`:** the focused suites listed above (no full gate); the head `3c3a7d873` adds only evidence files.
3. **Push-time gate on `3c3a7d873`:** the pre-push hook's full gate reported `passed: 408 / 408`. This is **author-reported** (PR body); no
head-bound full-gate log is committed under this folder, so it is not archived evidence here.

## Smoke (GH-1088)

Main path: the batch run above. Adjacent real-world path: the single-PR run with no batch record, and the seeded control
(healthy landing must not no-go).
