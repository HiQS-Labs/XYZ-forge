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
