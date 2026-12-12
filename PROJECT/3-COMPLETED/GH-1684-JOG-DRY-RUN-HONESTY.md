---
gh_issue: 1684
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1684
title: "jog run --dry-run skips hold_refusal and stale_evidence_refusal, so its readiness output is misleading"
status: Complete
created: 2026-11-29
updated: 2026-11-29
owner: Conveyor preparation (Flywheel Run C; ledger #1695)
doc_type: bug
complexity: 1
risk: 1
effort: 1
phases: 1
ratings_provisional: true
non_goals:
  - Acquiring leases, modifying releases.db, or changing live jog run refusal semantics
  - Adding a new test suite
goal: >
  Evaluate hold_refusal and stale_evidence_refusal read-only in jog run --dry-run when --target-root
  is supplied, printing the exact refusal reason the live path would give with zero state mutation.
---

# GH-1684 · jog run --dry-run evaluates hold and stale-evidence refusals read-only

## Status

| What was just completed | What's next |
|---|---|
| Conveyor recon and Preflight Contract grounded at `66c750b21a41`. | Evaluate `hold_refusal` and `stale_evidence_refusal` read-only in `jog run --dry-run` (`utils/py/jog_run.py`) and add tests in `test/gh280-jog-marathon-adapter.sh`. |

## Acceptance

- [ ] On a held row, dry-run prints the `hold:` reason.
- [ ] On a stale packet, dry-run prints the `stale-evidence:` reason and the changed paths.
- [ ] Dry-run changes no queue state and no attempt count.
- [ ] The red-then-green proof is in the existing suite `test/gh280-jog-marathon-adapter.sh`.

## Recon

- Grounded at `origin/development` commit `66c750b21a41a6757a1d12023384010d5dd5f115` (2026-11-29).
- In `utils/py/jog_run.py:3335-3336`, the live `jog run` loop evaluates `hold_refusal(target, gh_num) or stale_evidence_refusal(target, gh_num, deadline=deadline)` before acquiring a lease or promoting a 1-INBOX doc.
- In `utils/py/jog_run.py:3219-3222`, the `--dry-run` branch (when `dry_target` is supplied) calls only `_dry_run_preflight(dry_target, r['gh_number'])`, skipping both `hold_refusal` and `stale_evidence_refusal`, so held rows print `unreviewed-probe-contract` and stale packets print `preflight: ready (exit 0)`.
- Existing suite: `test/gh280-jog-marathon-adapter.sh` (covers `--dry-run` around line 1106).

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "66c750b21a41a6757a1d12023384010d5dd5f115",
  "gate": "bash test/gh280-jog-marathon-adapter.sh",
  "artifacts": [
    "utils/py/jog_run.py",
    "test/gh280-jog-marathon-adapter.sh"
  ],
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "utils/py/jog_run.py",
      "pattern": "^\\s+status, summary = _dry_run_preflight\\(dry_target, r\\['gh_number'\\]\\)\\s*$"
    },
    {
      "type": "grep_absent",
      "path": "test/gh280-jog-marathon-adapter.sh",
      "pattern": "1684"
    }
  ],
  "remediation": {
    "source": "issue#1684",
    "criteria": "In utils/py/jog_run.py --dry-run mode when dry_target is provided, evaluate hold_refusal(dry_target, gh_num) and stale_evidence_refusal(dry_target, gh_num) read-only before _dry_run_preflight (matching live admission order). When refused, print the exact hold: or stale-evidence: reason (including changed paths for stale-evidence) and mark dry-run failed (exit 2) without mutating queue state, attempt counts, leases, or 1-INBOX docs. Keep hermetic --dry-run without --target-root unchanged. Add red-then-green coverage in test/gh280-jog-marathon-adapter.sh (tagged GH-1684) proving held row prints hold: reason, stale packet prints stale-evidence: reason with changed paths, and queue state/attempt_count stay untouched. No new test suite."
  }
}
```

## Phase 1

- [ ] Update `utils/py/jog_run.py` `--dry-run` loop (when `dry_target` is set) to evaluate `hold_refusal` and `stale_evidence_refusal` read-only and print the live refusal reason before `_dry_run_preflight`.
- [ ] Add regression tests in `test/gh280-jog-marathon-adapter.sh` (tagged GH-1684) for held row, stale packet, and zero mutation.
- [ ] Verify `bash test/gh280-jog-marathon-adapter.sh` passes.

## Execution-owner adaptation note (gh1684-exec1 pre-advance failure)

- `gh1684-exec1` was approved by `agy` (`5637021427c7`) and failed the pre-advance gate `bash test/gh280-jog-marathon-adapter.sh` on `FAIL: C1 approved run exit=4`.
- Root cause: `utils/py/jog_run.py:532` exports `XYZ_HARNESS=<target_root>` when invoking `marathon-drive`, `utils/py/marathon_drive.py` `GATE_SCRUBBED_ENV` does not scrub `XYZ_HARNESS`, and `test/gh280-jog-marathon-adapter.sh:12` omits `XYZ_HARNESS` (and `XYZ_VENDORED`, `XYZ_CALLER_ROOT`) from its `unset` line. As a result, `C1`'s nested `marathon-drive.sh` resolved `harness_home()` to `<target_root>` instead of its temp fixture `$FR`.
- Adaptation within declared artifact `test/gh280-jog-marathon-adapter.sh`: include `XYZ_HARNESS XYZ_VENDORED XYZ_CALLER_ROOT` on the existing `unset` line (`test/gh280-jog-marathon-adapter.sh:12`) alongside `MARATHON_ROOT`/`TICK_BIN` so the suite remains hermetic when run as `marathon-drive`'s pre-advance gate.
