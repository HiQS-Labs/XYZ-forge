---
gh_issue: 1692
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1692
title: "merge-cleanup: a --standalone dry run writes /.tick/ into the primary's .git/info/exclude despite SAFE DRY-RUN"
status: "captured 2026-11-29"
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
  - Changing default (non-standalone) merge-cleanup behavior
  - Adding a new test suite
goal: >
  Make merge_cleanup.py --standalone dry-run report that /.tick/ would be added to .git/info/exclude
  without mutating the primary's git metadata, while --execute still adds the entry once idempotently.
---

# GH-1692 · merge-cleanup standalone dry-run hygiene

## Status

| What was just completed | What's next |
|---|---|
| Conveyor recon and Preflight Contract grounded at `66c750b21a41`. | Implement dry-run guard for `ensure_tick_ignored` and add red-then-green coverage in `test/gh436-merge-cleanup.py`. |

## Acceptance

- [ ] A standalone dry run leaves `.git/info/exclude` byte-identical.
- [ ] `--execute` still adds the entry once, idempotently.
- [ ] The red-then-green proof is in `test/gh436-merge-cleanup.sh`, with no new suite.

## Recon

- Grounded at `origin/development` commit `66c750b21a41a6757a1d12023384010d5dd5f115` (2026-11-29).
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1642-1670` defines `ensure_tick_ignored(primary: Path) -> Optional[str]`, which appends `/.tick/` to `.git/info/exclude` whenever `.tick/merge-cleanup/` is not already ignored.
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3074-3078` calls `ensure_tick_ignored(primary_repo)` whenever `lands or args.execute` is true — so `--standalone --prs N` without `--execute` mutates `.git/info/exclude` despite printing `SAFE DRY-RUN`.
- Existing test wrapper `test/gh436-merge-cleanup.sh` execs `test/gh436-merge-cleanup.py` (which currently has no test covering `info/exclude` or `ensure_tick_ignored`).

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "66c750b21a41a6757a1d12023384010d5dd5f115",
  "gate": "bash test/gh436-merge-cleanup.sh",
  "artifacts": [
    "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py",
    "test/gh436-merge-cleanup.py"
  ],
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py",
      "pattern": "^def ensure_tick_ignored\\(primary: Path\\) -> Optional\\[str\\]:$"
    },
    {
      "type": "grep_absent",
      "path": "test/gh436-merge-cleanup.py",
      "pattern": "info/exclude"
    }
  ],
  "remediation": {
    "source": "issue#1692",
    "criteria": "In merge_cleanup.py --standalone dry-run mode (args.execute is False), check tracked records and check-ignore as today, and when /.tick/ is not yet ignored, log/report that /.tick/ would be added to .git/info/exclude without writing to .git/info/exclude (e.g. pass dry_run=not args.execute to ensure_tick_ignored). Under --execute, add /.tick/ once idempotently as before. Add red-then-green tests in test/gh436-merge-cleanup.py proving standalone dry-run leaves .git/info/exclude byte-identical and --execute adds /.tick/ once idempotently. No new test suite."
  }
}
```

## Phase 1

- [ ] Update `ensure_tick_ignored` and its `--standalone` call site in `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` so dry-run reports without writing `.git/info/exclude`, while `--execute` still writes `/.tick/` once idempotently.
- [ ] Add regression tests in `test/gh436-merge-cleanup.py` covering both dry-run byte-identity and `--execute` idempotent write.
- [ ] Verify `bash test/gh436-merge-cleanup.sh` passes.
