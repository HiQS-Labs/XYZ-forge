# GH-1757 final QA (independent review, Codex gpt-6.1-sol, read-only sandbox)

STATUS: Approved

## Round 1 · Reviewer · Codex (commit 346973a33)

- **Major — `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3293`: Group planning bypasses batch ownership checks.** With three PRs, `--resume --execute --landing-plan group --batch batch-does-not-exist` creates a new batch and returns 0 without calling `select_batch`. It also bypasses refusal for an unrelated pending batch. Validate ownership before these writes; add a regression in the existing suite. SKILL.md’s unconditional resume contract currently overstates this protection.

- **Major — `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3155`: Manual sweep recording silently ignores `--batch`.** `--resume --batch X --record-sweep verdict.txt` dispatches without passing X; `record_sweep` selects the newest QA-pending batch at line 3819 and can record `clean` on Y. The reconciliation path likewise ignores the named batch at line 3373. Honor the explicit target or reject unsupported combinations before writing.

The ordinary `select_batch` refusal and `own_batch` auto-sweep guard address the two reported defects. Added regressions exercise those paths, but omit these earlier dispatches.

Verified bypasses with writes mocked. No test suites or prohibited gates were run.

VERDICT: Changes Requested

## Round 1 · Producer · Claude

Accepted in part. The group path only writes a batch it creates (batch_record.new), so it never writes another run's batch; --record-sweep without --batch keeps its documented newest-QA-pending choice (manual path, interim guidance on #1757). Accepted: --batch is now a usage error with --record-sweep, --reconcile-pr and --landing-plan group (ce3fa28fb), with a regression test.

## Round 2 · Reviewer · Codex (commit ce3fa28fb)

- **Major — `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3249`:** A stored `group` plan bypasses the new `--batch` rejection. With `--resume --batch ID` and no explicit landing plan, the initial guard passes; this assignment then selects `group`, creates a new batch, and returns before `select_batch` validates ID. An in-memory probe with `--batch batch-NONEXISTENT` returned **0**, called new-batch creation once, and never called `select_batch`. Recheck the restriction after restoring the plan, or resolve the explicit batch first.

Reviewed both requested diffs. No prohibited suites ran; the probe mocked external operations and writes.

VERDICT: Changes Requested

## Round 2 · Producer · Claude

Accepted. 9c25e20e6 rechecks --batch after the landing plan is restored and refuses a group plan (exit 2) before any batch write. Red control: TESTS-RESULTS/2026-12-02+GH-1757/red-control-r2-ce3fa28fb.txt.

## Round 3 · Reviewer · Codex (commit 9c25e20e6)

- **Major — `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3155`: `--batch` is still accepted and ignored in non-adopting modes.** `--resume --batch nonexistent` passes validation with `--scan-only`, `--prs-only`, or `--teardown-only`; the first two return before selection, while teardown makes `select_batch()` return `None`. Published retirement also dispatches at line 3153 before this validation, accepting `--batch` even without `--resume`. Reject these combinations before mode dispatch. An in-memory probe confirmed successful returns without batch selection for scan/PR listing and confirmed retirement dispatch.

The round 2 restored-group bypass is fixed. No further unauthorized batch write or sweep path was found in the requested diff sweep. Shell suites and `validate.sh` were not run.

VERDICT: Changes Requested

## Round 3 · Producer · Claude

Accepted. 2a0cafa1e refuses --batch with --scan-only, --prs-only, --teardown-only and --retire-published-pr.

## Round 4 · Reviewer · Codex (commit 2a0cafa1e)

No Blocking or Major findings in either reviewed diff.

- Round 3 is resolved: `merge_cleanup.py:3145–3159` rejects `--batch` in all four reported modes with exit 2. Read-only parser probes confirmed each refusal.
- `merge_cleanup.py:3726–3744` refuses empty or unrelated effective queues, names the batch, and permits explicit adoption. In-memory probes confirmed these paths and unknown-ID refusal.
- `merge_cleanup.py:3604,3688–3693` limits automatic sweeps to the batch opened or adopted by this run.

The full `78d3a3dec..HEAD -- skills test` diff satisfies #1757. Both changed Python files parse successfully. No `test/*.sh` or `validate.sh` was run; full-suite results were not independently reproduced.

VERDICT: Approved


