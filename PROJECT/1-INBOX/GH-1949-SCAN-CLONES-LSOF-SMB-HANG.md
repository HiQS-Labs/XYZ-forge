---
title: merge-cleanup: scan_clones.py lsof +D hangs indefinitely on stale macOS SMB mounts
status: Proposed (1-INBOX — not yet active)
created: 2026-12-17
owner: Noel Saw
gh_issue: 1949
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1949
doc_type: bugfix
complexity: 2
risk: 3
effort: 2
phases: 1
ratings_provisional: true
reported_from: LTVera-Pandas
harness_commit: 3670d35d6
non_goals:
  - Weakening fail-closed checkout preservation (GH-534); unverified checkouts must still be preserved, never deleted
  - Reworking Ubuntu overlay2 stderr classification (already addressed by GH-1597)
related:
  - GH-534
  - GH-1597
goal: >
  Prevent inspect_open_handles() in skills/2-daily/merge-cleanup/scripts/scan_clones.py from hanging
  merge_cleanup.py when stale macOS network mounts (smbfs/NFS) exist on the host, while preserving
  fail-closed checkout safety (verified=False preserves checkouts instead of deleting them).
---

# GH-1949 — merge-cleanup: scan_clones.py lsof +D hangs indefinitely on stale macOS SMB mounts

> **1-INBOX capture**, not the active-work doc — no `## Status` table yet. On promotion to
> `PROJECT/2-WORKING/`, add the status table + per-phase QA gates and carry `gh_issue` forward
> (`PROJECT/PDDA.md` → GitHub issue intake).

## Symptom
`scan_clones.py` `lsof +D` hangs indefinitely on stale macOS SMB mounts (caused Wave A's stuck PID `56491`).

## Environment
- **Observed from:** `LTVera-Pandas` (vendored `.xyz/` at `624ac40b`, tier 2)
- **Harness commit:** `3670d35d6`
- **Worker/CLI:** `merge_cleanup.py` → `skills/2-daily/merge-cleanup/scripts/scan_clones.py`
- **Runtime:** Python (default) — matches `runtime:python` issue label
- **Sandbox:** off at the time of failure

## Reproduction
1. On a macOS host with stale SMB shares mounted under `/Volumes/...`:
   ```text
   //<redacted>@<redacted>._smb._tcp.local/Documents on /Volumes/Documents (smbfs, nodev, nosuid)
   //<redacted>@<redacted>._smb._tcp.local/Macintosh%20HD on /Volumes/Macintosh HD (smbfs, nodev, nosuid)
   ```
2. Run `/merge-cleanup` (`merge_cleanup.py` dry-run or execute teardown scan) without overriding `MERGE_CLEANUP_LSOF_BIN`.

**Expected:** `inspect_open_handles()` finishes promptly or fails closed cleanly without wedging `merge_cleanup.py`.
**Observed:** `scan_clones.py:465` invokes `[lsof, "-F", "pcn", "+D", str(repo_path)]` without `-b` and with `LSOF_TIMEOUT_S = 120` per scanned checkout/temp dir; `merge_cleanup.py` (PID `56491`) hung indefinitely until killed. Passing `MERGE_CLEANUP_LSOF_BIN=/nonexistent` immediately unblocked every subsequent run by failing closed.
**Frequency:** every time (while stale SMB mounts remain mounted)

```text
skills/2-daily/merge-cleanup/scripts/scan_clones.py:40: LSOF_TIMEOUT_S = 120
skills/2-daily/merge-cleanup/scripts/scan_clones.py:465: proc = subprocess.run([lsof, "-F", "pcn", "+D", str(repo_path)], ...)
```

## Impact
Blocks every unattended `/merge-cleanup` run on macOS hosts with stale SMB mounts unless the operator knows to pass `MERGE_CLEANUP_LSOF_BIN=/nonexistent`. Using that workaround also prevents automatic pruning of old temp landing directories because all handle checks fail closed.

## Phase 0 — Diagnose & scope
> Discovery phase: its findings are written **back into this doc** before its QA gate can pass
> (`PROJECT/PDDA.md` → Discovery & spike phases).

### Checklist
- [ ] Reproduce it in the intake repo (not just in the reporting repo)
- [ ] Locate the responsible script/path — confirm whether `skills/2-daily/merge-cleanup/scripts/scan_clones.py` (and vendored copy) is the complete write-set
- [ ] Evaluate fix options (`lsof -b` on macOS, bounded timeout / process-group kill on timeout, or mount pre-check) while preserving GH-534 fail-closed semantics (`/ponytail`)
- [ ] Set/correct the triage ratings; clear `ratings_provisional` once real

### QA checklist — Phase 0
- [ ] The repro is confirmed from the report, not assumed
- [ ] An existing suite, or a recorded manual check, covers the failure path before the fix lands (no new test suites: `AGENTS.md` *No new tests*, GH-831)
- [ ] The fix composes with the existing harness rather than adding a parallel path
