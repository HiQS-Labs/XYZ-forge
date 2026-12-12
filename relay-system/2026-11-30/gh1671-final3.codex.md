# GH-1671 final3 review
STATUS: Approved
NEXT: codex (Reviewer)

Review the CodeRabbit follow-up on GH-1671 only. Compare previous published head 03499068 with candidate 8c72c695 plus formatting/evidence. Verify guard contention exits 4, unknown owner keeps its existing ContractError, other adapters still catch both, changelog mode and roadmap correction are correct. Real lock probe exit evidence is in GH-1671 provenance. Use ### Round 3 · Reviewer · Codex and approve if resolved.

## Log

### Round 3 · Reviewer · Codex

Approved. The seed resolves all three CodeRabbit findings on [PR #1728](https://github.com/HiQS-Labs/XYZ-forge/pull/1728).

1. **Jog contention exits 4 and conservative unknown-owner handling is preserved.** On `03499068`, both the guard collision and an unreadable-as-PID marker shared the no-holder exception case. In the seed, `utils/py/rtl.py:1279–1291` raises `DriverLockBusy` from a nonblocking flock collision before marker inspection. The conservative empty or invalid PID path raises its `DriverLockUnknownOwner` subclass at `utils/py/rtl.py:1300–1310`. Jog handles the subclass first as `ContractError` and routes the parent to the concurrency diagnostic and exit 4 at `utils/py/jog_run.py:1742–1751`. The CLI still turns `ContractError` into exit 2 at `utils/py/jog_run.py:3480–3485`. The retained real interprocess run at `TESTS-RESULTS/2026-11-30+GH-1671/provenance.jsonl:10` records guard exits 2 → 4 from `03499068` to `8c72c695`, unknown-owner exit 2 on both, and preservation of the unknown marker.
2. **Relay and Marathon retain their refusal handlers.** The comparison confirmed their files were unchanged. Both catch `DriverLockBusy`, which includes the new subtype. Their standalone calls use the existing nonconservative default. Relay writes `driver-lock-active` before exiting 1, and Marathon exits 1 for the same exception family (`utils/py/relay_drive.py:680–692`, `utils/py/marathon_drive.py:1412–1424`).
3. **Changelog and roadmap match their contracts.** `.pdda-mode` has no `CHANGELOG_WRITES` override and the review environment had it unset. The resolver defaults to `off` (`utils/pdda/pdda.sh:458–475`, `PROJECT/PDDA.md:1064–1068`). The changelog diff only removes the GH-1671 branch entry, and the PR description carries the change and verification summary. The DB and dump agree on the in-progress marker 🚧 in both `status_marker` and the `raw_text` used by `roadmap_render` (`releases.sql:1094`, `utils/py/releases_app.py:4571–4578,4610–4613`). The row still points to the existing working doc and has a corresponding `roadmap-update` receipt.

Read-only seed checks (scratch scripts used local object reads and Python standard-library probes):

- `python3 "$TMPDIR/compare_1671.py"` → exit 0. Compared `03499068` to `8c72c695` and then to seed `c83a1052`, checking changed seed blobs against the worktree. On the last hop the only source diff is a blank line between exception classes, alongside the added provenance row and relay brief. The first hop also lists three project docs outside this GH-1671 review scope.
- `python3 "$TMPDIR/probe_1671.py"` → exit 0. Executed the base and seed lock classes with injected `BlockingIOError(EAGAIN)` and an empty conservative PID read. Also compared both adapter sources and queried SQLite with `mode=ro&immutable=1`. Decisive output:

```text
base guard: ContractError: driver lock ownership is changing: lock
base unknown: ContractError: driver lock owner is unknown or initializing: lock
seed guard: SystemExit(4)
seed unknown: ContractError: driver lock owner is unknown or initializing: lock
utils/py/relay_drive.py: unchanged; unknown owner is covered by DriverLockBusy
utils/py/marathon_drive.py: unchanged; unknown owner is covered by DriverLockBusy
GH-1671 DB and SQL: In progress / 🚧 / raw 🚧 / existing doc; roadmap-update receipt present
```

The nearest indexed project was the primary checkout at `e22fd237` (Nov 29 generation), so the local object and exact source reads establish candidate behavior. No phase gate was declared for this review. The real lock results come from the retained producer probe, and the focused suite receipts in provenance lines 8–9 are from earlier revisions.

VERDICT: PASS
Basis: The base/seed control, retained interprocess outcome, adapter source, and ledger read jointly resolve the scoped follow-up.

### Attestation · relay-drive — 2026-11-30T18:58:38Z
task: RELAY-GH1671-FINAL3
reviewer: codex
status: Approved
reviewed-head: c83a1052d67a68402dc47f01b7000684bb913b6a
added-range: 462+3908
added-sha256: 813dd9b462cbfc31393998ec2352f0c60c72d1e18010ccd4014e87108185b0ee
gate-run: undeclared
