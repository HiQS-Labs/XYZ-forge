---
gh_issue: 1685
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1685
title: "jog retry re-queues a row behind held rows, so held rows use up --max-tasks slots first"
status: Complete
created: 2026-11-29
updated: 2026-12-06
owner: Conveyor preparation (Flywheel Run C; ledger #1695)
doc_type: bug
complexity: 1
risk: 1
effort: 1
phases: 1
ratings_provisional: true
non_goals:
  - Adding a new CLI subcommand or changing attempt_count semantics
  - Adding a new test suite
goal: >
  Keep a retried row at its original queue position (or ahead of hold rows) in cmd_jog_retry
  without resetting attempt_count, and prove it in test/jog-queue.sh.
---

# GH-1685 · jog retry preserves queue ordering ahead of hold rows

## Status

| What was just completed | What's next |
|---|---|
| Conveyor recon and Preflight Contract grounded at `66c750b21a41`. | Fix `cmd_jog_retry` position restoration in `utils/py/releases_app.py` and add coverage in `test/jog-queue.sh`. |

## Acceptance

- [ ] Retrying a row that sits before a hold row keeps it before the hold.
- [ ] The attempt count is unchanged by the retry, as today.
- [ ] The proof is in the existing Jog suite.

## Recon

- Grounded at `origin/development` commit `66c750b21a41a6757a1d12023384010d5dd5f115` (2026-11-29).
- In `utils/py/releases_app.py:5106-5135`, when `jog_set_status` parks/fails a row, it decrements `position` on higher pending/running rows while leaving the parked row's own `position` column intact (e.g. `1`).
- In `utils/py/releases_app.py:4938-4977`, `cmd_jog_retry` selects `id,global_id,repo_id,gh_number,status` (omitting `position`) and unconditionally assigns `new_pos = (max_pos or 0) + 1`, placing the retried row at the tail of the queue behind held pending rows.
- Existing Jog queue suite: `test/jog-queue.sh` (covers `jog retry` at lines 143-148).

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "66c750b21a41a6757a1d12023384010d5dd5f115",
  "gate": "bash test/jog-queue.sh",
  "artifacts": [
    "utils/py/releases_app.py",
    "test/jog-queue.sh"
  ],
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "utils/py/releases_app.py",
      "pattern": "SELECT id,global_id,repo_id,gh_number,status$"
    },
    {
      "type": "grep_absent",
      "path": "test/jog-queue.sh",
      "pattern": "1685"
    }
  ],
  "remediation": {
    "source": "issue#1685",
    "criteria": "Update cmd_jog_retry in utils/py/releases_app.py to preserve the retried row's original queue position (shifting active pending/running rows at or after that position up by 1, clamped cleanly to valid 1..max+1 bounds; keeping already-pending rows stable and leaving attempt_count unchanged) so retrying a row that sat ahead of a hold row keeps it ahead of the hold row. Add regression coverage in test/jog-queue.sh verifying position preservation ahead of a later/hold row and unchanged attempt_count. No new command and no new test suite."
  }
}
```

## Phase 1

- [ ] Update `cmd_jog_retry` in `utils/py/releases_app.py` to select and restore the row's original position (shifting active rows as needed) while keeping `attempt_count` unchanged.
- [ ] Add regression test in `test/jog-queue.sh` (tagged GH-1685) proving retried row stays ahead of a later/hold row and `attempt_count` is preserved.
- [ ] Verify `bash test/jog-queue.sh` passes.

## Merge evidence

- PR #1702 merged 2026-11-29 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1699 merged 2026-11-29 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- commit 52c04d7a25c5 landed 2026-11-29 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- commit c66d8553a305 landed 2026-11-29 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
