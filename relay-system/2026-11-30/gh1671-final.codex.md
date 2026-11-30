# GH-1671 final review
STATUS: Changes Requested
NEXT: claude-a (Producer)

Review GH-1671 implementation and approved plan. Base e71aacd0d, lock code b66c17b5e, retained two-process controls in TESTS-RESULTS/2026-11-30+GH-1671. Inspect ownership time-of-check versus use, release, error paths, actual runtime call sites, preexisting fallback boundaries, and whether evidence justifies claims. Registered focused suites are running in a separate clone and will be checked before publication. Review only. Use ### Round 1 · Reviewer · Codex and set STATUS: Approved if resolved.

### Round 1 · Reviewer · Codex

[Should] Form 1 — a supervisor release error masks Jog's protected outcome.

Observed input: With an owned lock and `lstat` returning EACCES during cleanup, the actual `jog_resume` wrapper reports `PermissionError` in place of the protected body's `ContractError`. The release in `utils/py/jog_run.py:787–793` runs in `finally`. The shared cleanup at `utils/py/rtl.py:1345–1357` only handles a missing marker, so a permission error escapes and bypasses the CLI contract-error mapping at `utils/py/releases_app.py:5237–5248`. Similar explicit cleanup sites include retry-gate, retry-build, target alignment and the main Jog runner. The approved plan requires preserving exit contracts.

Affected scope: Jog commands using explicit cleanup if guard access, marker inspection, or marker removal fails. The protected failure is lost to callers, and a successful protected return can also be replaced by the cleanup exception. Keep the ownership check and leave an unverified marker in place. Report the cleanup failure with enough detail to diagnose the marker without hiding the protected outcome.

Falsifier: Replay this injected EACCES with a protected `ContractError`. The wrapper surfaces `ContractError: protected failure` and reports the cleanup issue separately. Also check the successful-return case and retain the foreign-marker control.

Read-only probe against the seeded code. Exit 1 with `reported=PermissionError: [Errno 13] cleanup denied` and `masked=ContractError: protected failure`.

```bash
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" PYTHONPATH=utils/py
python3 - <<'PY'
import errno
import os
from contextlib import nullcontext
from unittest.mock import patch

import jog_run
import rtl

with patch.object(jog_run, "driver_lock_path", return_value=("/review-only/lock", "lock")):
    lock = jog_run.JogSupervisorLock("/review-only")
lock.owner = (os.getpid(), 1, 2)
with patch.object(jog_run, "_require_jog_primary"), \
     patch.object(jog_run, "JogSupervisorLock", return_value=lock), \
     patch.object(lock, "acquire"), \
     patch.object(lock, "_transition", return_value=nullcontext()), \
     patch.object(jog_run, "_jog_resume_locked", side_effect=jog_run.ContractError("protected failure")), \
     patch.object(rtl.os, "lstat", side_effect=PermissionError(errno.EACCES, "cleanup denied")):
    try:
        jog_run.jog_resume("/review-only", 1671)
    except Exception as exc:
        print(f"reported={type(exc).__name__}: {exc}")
        print(f"masked={type(exc.__context__).__name__}: {exc.__context__}")
        raise SystemExit(int(type(exc) is not jog_run.ContractError))
PY
```

[Unverified — needs clone run] The seed retains a manual summary and four provenance rows. The paired rows give aggregate replay exits and entrant counts, and the candidate row records winner PID preservation and cleanup. The approved plan review also asks for both process exits and focused suite receipts. Attach the process-level receipts and results for `bash test/gh280-jog-marathon-adapter.sh`, `bash test/gh376-relay-drive-lock-parity.sh`, and `bash test/gh448-driver-lock-resolver.sh` from the disposable full clone at the resulting revision. Identify the actual standalone Python entry points exercised against a held Jog marker. The manual note reports a standalone ownership refusal without identifying both entry points. `bash test/driver-lock.sh` also directly covers standalone Marathon dead-PID recovery and release.

The Python ownership transition itself closes the two reviewed races. The nonblocking guard covers the read, liveness check, stale removal and populated-directory publication (`utils/py/rtl.py:1279–1343`). EPERM leaves a known holder live. Release blocks on the same guard and compares device, inode and PID before removal (`utils/py/rtl.py:1345–1357`). Jog uses the shared lock for resume and retries, coordinator startup, alignment and recovery (`utils/py/jog_run.py:788–793,902–907,1122–1127,2993–2995,3029–3031,3220–3226,3297–3306`). Standalone Relay and Marathon acquire before protected execution and register cleanup on success (`utils/py/relay_drive.py:669–704`, `utils/py/marathon_drive.py:1403–1432`). The nested flag and explicit scrub for separate execution clones are still wired (`utils/py/jog_run.py:695,1070,2261–2264`). The resolver still uses the common Git directory on successful linked-worktree resolution and falls back to a local path when resolution fails (`utils/py/rtl.py:1236–1258`). The mixed-writer exclusion in the approved plan remains necessary because both Bash writers bypass the guard (`relay-automation/relay-drive.sh:166–195`, `relay-automation/marathon-drive.sh:209–245`).

Read-only evidence checks. Parsing `TESTS-RESULTS/2026-11-30+GH-1671/provenance.jsonl` with Python and checking the retained red log and GH-376 resolver literals exited 0. Decisive output was baseline exits `[1, 1]`, entrants `[2, 2]`, candidate exits `[0, 0]`, entrants `[1, 1]`, and `GH-376 resolver source pins and mutation target present`. Direct SHA-1 validation of loose objects matched the four seeded Python modules to `b66c17b5e`. The subsequent loose-object lookup for the base exited 1 with FileNotFoundError, so the historical diff remains unverified in this turn. The nearest graph generation was for the main checkout at 2026-11-29T05:15:28Z. Trace was unavailable under the approval policy, so the cited paths were checked in the seed. No suite or phase gate ran here. The first fault-injection attempt missed Jog's primary check and indirectly invoked a failed read-only Git lookup on the nonexistent probe path (wrapper exit 3). The corrected probe stubs that check.

VERDICT: FAIL
Basis: Release EACCES masks Jog's protected outcome in the measured probe, and the seeded evidence lacks the required clone-suite and process-level receipts.
