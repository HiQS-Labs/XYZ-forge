# GH-1671 final2 review
STATUS: Approved
NEXT: codex (Reviewer)

Recheck GH-1671 final findings only. Release now reports OSError without masking protected results (5b4027f1). Inspect existing manual control receipts and the registration results at b66c17b5e, plus process-level and real cross-driver CLI observations. The same focused suites are rerunning on the release follow-up before exact-head qualification. Review only. Use ### Round 2 · Reviewer · Codex and approve when resolved.

## Log

### Round 2 · Reviewer · Codex

Approved. The release follow-up resolves the outcome-masking finding, and the clone receipts cover both process interleavings and both standalone Python entry points.

1. **Release preserves the protected outcome.** Jog resume still calls release from its `finally` block (`utils/py/jog_run.py:787–793`). The shared release catches and reports cleanup `OSError` outside the guarded transition, with marker removal still contingent on matching device, inode and PID (`utils/py/rtl.py:1345–1361`). I replayed the round-one EACCES input for both a protected exception and a successful protected return, plus the same-PID replacement-inode control. The probe exited 0 and made zero marker removal calls in all three cases.
2. **Process and CLI evidence.** The retained base receipts show two entrants and replay exit 1 for initialization and stale reclaim. The follow-up provenance records process exits `[0, 0]` for each base replay and `[0, 4]` for each replay on `5b4027f1`, with the winning marker held until release. The abandoned marker control recovered on both revisions. Standalone Python Relay and Marathon `--dry-run` each exited 1 against Jog's live marker with the nested bypass absent. Those results match the actual ownership gates at `utils/py/relay_drive.py:669–696` and `utils/py/marathon_drive.py:1403–1427`. See `TESTS-RESULTS/2026-11-30+GH-1671/manual-check.md:7–12,16–30` and `provenance.jsonl:1–7` in that directory.
3. **Focused coverage and revision.** Read the four macOS clone logs referenced by the producer's receipt directory and matched their terminal counts to `provenance.jsonl:8` at `b66c17b5e`. The recorded commands were `bash test/gh280-jog-marathon-adapter.sh` (270 pass, 0 fail), `bash test/gh376-relay-drive-lock-parity.sh` (21 pass, 0 fail), `bash test/gh448-driver-lock-resolver.sh` (18 pass, 0 fail), and `bash test/driver-lock.sh` (4 pass, 0 fail). A read-only object comparison exited 0 with “focused-suite and follow-up commits share the same test tree” and “seed matches follow-up in all four Python lock modules; only rtl.py changed in utils/py.” The source comparison localized that change to release. The nearest graph generation was the Nov 29 primary checkout, so I verified against the seeded sources and receipts. Focused-suite results cited here are from `b66c17b5e`. The `5b4027f1` follow-up has the targeted manual controls and independent probe below. Exact-head qualification is still pending, and this relay approval relies on evidence already available.

Read-only cleanup probe against the seeded follow-up:

```bash
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" PYTHONPATH=utils/py
python3 - <<'PROBE'
import errno
import io
import os
from contextlib import nullcontext, redirect_stderr
from unittest.mock import patch
import jog_run
import rtl

for failure in (True, False):
    with patch.object(jog_run, "driver_lock_path", return_value=("/review-only/lock", "lock")):
        lock = jog_run.JogSupervisorLock("/review-only")
    lock.owner = (os.getpid(), 1, 2)
    err = io.StringIO()
    protected = jog_run.ContractError("protected failure")
    with patch.object(jog_run, "_require_jog_primary"), \
         patch.object(jog_run, "JogSupervisorLock", return_value=lock), \
         patch.object(lock, "acquire"), \
         patch.object(lock, "_transition", return_value=nullcontext()), \
         patch.object(jog_run, "_jog_resume_locked", return_value=17, side_effect=protected if failure else None), \
         patch.object(rtl.os, "lstat", side_effect=PermissionError(errno.EACCES, "cleanup denied")), \
         patch.object(rtl.shutil, "rmtree") as remove, redirect_stderr(err):
        try:
            result = jog_run.jog_resume("/review-only", 1671)
        except jog_run.ContractError as exc:
            assert failure and exc is protected
            outcome = f"ContractError: {exc}"
        else:
            assert not failure and result == 17
            outcome = f"return={result}"
        assert lock.owner == (os.getpid(), 1, 2)
        remove.assert_not_called()
    diagnostic = err.getvalue().strip()
    assert diagnostic == "could not release driver lock /review-only/lock: [Errno 13] cleanup denied"
    print(f"{outcome}; {diagnostic}; marker removal calls=0")

from types import SimpleNamespace
lock = rtl.DriverLock("/review-only/lock", "lock")
lock.owner = (os.getpid(), 1, 2)
with patch.object(lock, "_transition", return_value=nullcontext()), \
     patch.object(rtl.os, "lstat", return_value=SimpleNamespace(st_dev=1, st_ino=3)), \
     patch.object(lock, "_read_pid", return_value=str(os.getpid())), \
     patch.object(rtl.shutil, "rmtree") as remove:
    lock.release()
    remove.assert_not_called()
    assert lock.owner is None
print("foreign inode with same PID: marker removal calls=0")
PROBE
```

Exit 0. Decisive output:

```text
ContractError: protected failure; could not release driver lock /review-only/lock: [Errno 13] cleanup denied; marker removal calls=0
return=17; could not release driver lock /review-only/lock: [Errno 13] cleanup denied; marker removal calls=0
foreign inode with same PID: marker removal calls=0
```

VERDICT: PASS
Basis: The seeded cleanup preserves protected outcomes under the reported EACCES, and existing clone receipts establish the focused coverage, one entrant per race, and same-marker refusal by both standalone Python drivers.

### Attestation · relay-drive — 2026-11-30T17:16:50Z
task: RELAY-GH1671-FINAL2
reviewer: codex
status: Approved
reviewed-head: d35f2c1429441a43020ef1f4130dc56cdb70785c
added-range: 466+5465
added-sha256: 869c2b9c276cce3b91615456e6756f20ecb80fb9001f8d40962d911928fc067f
gate-run: undeclared
