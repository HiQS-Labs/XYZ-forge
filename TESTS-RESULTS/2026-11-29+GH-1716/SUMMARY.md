# GH-1716 verification

All runs used disposable full clones. The live GitHub smoke used read-only lookups and dry-run reconciliation.
The live candidate used `2d14665c1e5d`. The later production diff updates only docstrings; the final focused suites exercised `7fc73e1e531a`.
The red control used the final regression fixture with the pre-fix reconciler. Clone identity checks passed.

## Red control with the final test and original reconciler

```text
  FAIL: GH-1716 deleted:4002: expected successful reconciliation (rc=6): wave-reconcile: Starting wave reconciliation (dry_run=False, root=<disposable fixture>)
  PASS: GH-1716 deleted:4002: keeps missing issue doc, merge evidence and roadmap intact
  FAIL: GH-1716 missing:4003: expected successful reconciliation (rc=6): wave-reconcile: Starting wave reconciliation (dry_run=False, root=<disposable fixture>)
  PASS: GH-1716 missing:4003: keeps missing issue doc, merge evidence and roadmap intact
  FAIL: GH-1716 deleted:4004: expected successful reconciliation (rc=6): wave-reconcile: Starting wave reconciliation (dry_run=False, root=<disposable fixture>)
  PASS: GH-1716 deleted:4004: keeps missing issue doc, merge evidence and roadmap intact
  PASS: GH-1716 auth: exits 6 with state untouched
  PASS: GH-1716 network: exits 6 with state untouched
  PASS: GH-1716 transferred: exits 6 with state untouched
  PASS: GH-1716 blocked: exits 6 with state untouched
  PASS: GH-1716 rest-network: exits 6 with state untouched
  gh202-wave-reconcile-issue-state: 48 pass, 4 fail
```

## Candidate and adjacent catch-up smoke with the same test

```text
  PASS: live gh FAILURE: reconcile dies loudly instead of promoting blindly (fail-closed)
  PASS: live gh FAILURE: no mis-promotion occurred
  PASS: GH-1716 deleted:4002: continues the landing with ordinary missing-issue diagnostics
  PASS: GH-1716 deleted:4002: keeps missing issue doc, merge evidence and roadmap intact
  PASS: GH-1716: the next landing's OPEN closer receives merge evidence and stays active
  PASS: GH-1716 missing:4003: continues the landing with ordinary missing-issue diagnostics
  PASS: GH-1716 missing:4003: keeps missing issue doc, merge evidence and roadmap intact
  PASS: GH-1716 deleted:4004: continues the landing with ordinary missing-issue diagnostics
  PASS: GH-1716 deleted:4004: keeps missing issue doc, merge evidence and roadmap intact
  PASS: GH-1716 auth: exits 6 with state untouched
  PASS: GH-1716 network: exits 6 with state untouched
  PASS: GH-1716 transferred: exits 6 with state untouched
  PASS: GH-1716 blocked: exits 6 with state untouched
  PASS: GH-1716 rest-network: exits 6 with state untouched
  gh202-wave-reconcile-issue-state: 52 pass, 0 fail
```

## Existing GH-421 catch-up and workflow suite

```text
Ran 36 tests in 4.726s
OK
```

## Existing GH-646 terminal-state suite

```text
Ran 42 tests in 9.688s
OK
```

## Live PR #1586 read-only baseline

```text
wave-reconcile: Processing PR #1586...
wave-reconcile:   PR #1586 closes [1585]; references [831]
wave-reconcile: ERROR — gh issue view #1585 failed (exit 1): GraphQL: Could not resolve to an issue or pull request with the number of 1585. (repository.issue); refusing to guess issue state — fix gh access or pass --offline with an issues[] manifest
```

## Live PR #1586 read-only candidate

```text
wave-reconcile: Processing PR #1586...
wave-reconcile:   PR #1586 closes [1585]; references [831]
wave-reconcile:   Issue #1585 is missing on GitHub — leaving issue artifacts untouched
wave-reconcile: Wave reconciliation completed successfully! ✅
```

## Post-review catch-up ordering regression

The new GH-421 fixture runs PR #4004 first as the newer owner, followed by recovered PR #4002. Both close GH-3003. Only PR #4004 looks it up and receives `NOT_FOUND`. The planner returns exit 4 with a structured finding for GH-3003.

With the new fixture and the previous reconciler at `0d1385078793`, the planner attributed GH-3003 to this run and reconciliation exited 6. With the fix at `721e4d2cfc9f`, the planner received only GH-421, treated the GH-3003 finding as unrelated, and preserved GH-421's doc promotion. Clone identity matched before and after the focused suites.

| Suite | Result |
| --- | --- |
| `test/gh421-auto-wave-reconcile.sh` | 37 passed, including the new regression |
| `test/gh202-wave-reconcile-issue-state.sh` | 52 passed |
| `test/wave-reconcile.sh` | 23 passed |
| `test/gh646-status-label.sh` | 42 passed |

### Independent review follow-up

Agy verified the two-PR regression and withheld overall approval because it reproduced a separate ownership gap by source inspection. In a disposable-clone variant of the GH-421 fixture, omit the explicit `--pr 4004` so discovery still supplies PR #4004 in metadata but only older PR #4002 runs. Give PR #4004 only `Closes #3003` and PR #4002 both `Closes #3003` and `Closes #421`. Keep the planner stub, issue states, and owner metadata. Override `GH421_WAVE` with each production revision in turn. Both the pre-fix and candidate revisions produced the same attribution error for GH-3003 and exited 6. Neither revision reaches this run's issue-state lookup for GH-3003 because its owner is absent from the work list. The broader ownership change is outside the requested three-line fix.
