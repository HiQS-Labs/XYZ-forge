---
title: "merge-cleanup: scan_clones.py lsof +D hangs indefinitely on stale macOS SMB mounts"
status: In progress
updated: 2026-12-21
created: 2026-12-17
owner: Noel Saw
gh_issue: 1949
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1949
doc_type: bugfix
complexity: 2
risk: 3
effort: 2
phases: 1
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

## Status

| What was just completed | What's next |
|---|---|
| Fixed the incomplete-record gap found by the 2026-12-21 Codex review (#1980) in the existing GH-534 fixture | Independent Codex re-review of the new head, then landing |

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
- [x] Reproduce it in the intake repo (not just in the reporting repo)
- [x] Locate the responsible script/path — confirm whether `skills/2-daily/merge-cleanup/scripts/scan_clones.py` (and vendored copy) is the complete write-set
- [x] Evaluate fix options (`lsof -b` on macOS, bounded timeout / process-group kill on timeout, or mount pre-check) while preserving GH-534 fail-closed semantics (`/ponytail`)
- [x] Set/correct the triage ratings; clear `ratings_provisional` once real

### QA checklist — Phase 0
- [x] The repro is confirmed from the report, not assumed
- [x] An existing suite, or a recorded manual check, covers the failure path before the fix lands (no new test suites: `AGENTS.md` *No new tests*, GH-831)
- [x] The fix composes with the existing harness rather than adding a parallel path

## Findings and scope

At 3670d35d6 the reporting checkout's vendored scanner matches Forge. See TESTS-RESULTS/2026-12-17+GH-1949/baseline.md for the bounded failure on this Mac. The scanner's timeout at scan_clones.py:465 ends in an unbounded POSIX wait inside subprocess.run. A timeout per path also multiplies across clones. Neither -b nor -S2 solved this. Mount detection would inspect fragile state without proving a local checkout idle. Prior art found only #1949 for lsof SMB. #1597 handles unrelated warnings, which stay unchanged.

Triangulate routes this live deletion boundary to full evidence. inspect_checkout at 1244–1259 preserves an unverified session. merge_cleanup.py at 321 and 445 keeps scratch on uncertainty. Only the standalone scanner and its existing coverage need changes. Leave consumers, vendored copies and Git process policy unchanged.

| Issue | Scope and dependency | Checkout and plan | Acceptance | State and PR |
|---|---|---|---|---|
| [#1949](https://github.com/HiQS-Labs/XYZ-forge/issues/1949) | First, independent scan fix | fix/XYZ-forge-gh1949-scan-clones-lsof-smb-hang-2026-12-17, this plan | Bounded failure preserves checkouts | Plan approved, healthy recheck passed |
| [#1950](https://github.com/HiQS-Labs/XYZ-forge/issues/1950) | Next, separate squash review rule | Separate GH-1950 branch and review | Prove the full landing boundary | [PR #1951](https://github.com/HiQS-Labs/XYZ-forge/pull/1951) |

Private checkout manifest GH-1949. PRS read-back 2026-12-17 rated 85/82/50/72. Blocks unattended cleanup, recoverable with manual preservation. First by request, neutral appeal and localized change. Issue search Dec 4–17 found #1949 and a Nov 20–Dec 3 comparison found #1597 on a different warning. No reliable trend from partial comment and reopening coverage.

## Implementation and QA

1. Keep the existing +D probe and parser. Run lsof in its own session via Popen and communicate with a 10 second macOS deadline, retaining 120 elsewhere. On timeout discard partial output, use the existing _kill_group with zero grace, close pipes and bound reaping to one second without a Popen context manager. Clean up interrupts too. Expect an unverified result even if the kernel has not released the child.
2. Remember only timeouts for this binary for the process, preserving subsequent targets without spawning more blocked probes. Never reuse a clean verdict. Expect a fresh CLI to retry. This intentionally preserves extra paths after a slow scan. A kernel-stuck child can remain until the OS recovers.
3. Extend the existing GH-534 incomplete-exit case with a short sleeping executable through the real environment seam, including a second checkout inspection. Expect unverified then PRESERVE_UNVERIFIED_SESSION without another launch. Keep signal, idle, active and warning coverage. No new suite. Exercise real stalled lsof if still present, otherwise a controlled stall, and the scratch refusal path. Verify a real holder at the checkout root when lsof is healthy. Check a simulated still-unreaped wait against the old and new path under an independent guard. Run final Codex QA and the classified push gate. Never infer idle from a timeout.

Rollback is an easy revert of the scanner and fixture. Preserve suspect folders manually if the earlier hang returns. No automatic mount changes or downstream deployment.

## Unplaced lsof records (#1980, 2026-12-21)

The independent Codex review of `8b0de0943` found that `inspect_open_handles()` called a checkout idle when a process record
named no file. A second round, on `cd3807326`, found two more routes to the same false idle: an empty or cut-off name, and a path
`lsof` prints escaped (a clone named `a\b` with a live shell in it read `SAFE_REMOVE_CLONE`). The gap predates this PR but sits in
the same deletion decision, so it is fixed here.

- `lsof +D` lists only files it matched inside the checkout. Every record that is not ours or an ancestor's is therefore a
  holder. If its name is in the checkout the result is ACTIVE_PROCESS; otherwise it is unverified, which preserves the checkout.
- Only empty output, or records of our own process and its ancestors, is idle.
- The controls sit in the existing `test_xiii` case (no new suite, GH-831), including a real `lsof` run on an escaped path. The
  scanner at `cd3807326` fails five of them; the fixed scanner passes all.

## Lessons Learned (For Future Agents)

- A deletion check must treat a record it cannot place as "not proven idle". Two rounds of parsing individual `lsof` name forms
  each left a route to a false idle; the rule "any record that is not ours is a holder or unverified" closed them all.
- `lsof` prints escaped names, so a plain path comparison misses a live process in a folder such as `a\b`. Test with a real
  process in a real folder, not only with canned output.
- A timeout around `subprocess.run` does not bound the wait for a child stuck in the kernel. Bound the reaping step as well.
