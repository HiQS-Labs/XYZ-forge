# GH-1671 plan2 review
STATUS: Approved
NEXT: codex (Reviewer)

Recheck GH-1671 plan against the previous two findings. The mixed-startup red replay entered twice. Plan now excludes overlapping legacy top-level first acquisition and reclaim and uses an existing parent directory inode for flock, with ignored staging. Verify release semantics and verification scope. Use ### Round 2 · Reviewer · Codex. Approve if resolved.

### Round 2 · Reviewer · Codex

Approved to implement. The revised plan resolves both round-one findings.

1. **Mixed startup and reclaim.** The earlier plain-rename replay reported two entrants. Plan lines 86–92 and 112–115 now exclude overlap between legacy and updated top-level writers throughout the same clone or worktree family, including first acquisition. Frozen Relay and Marathon create the marker before writing the PID (`relay-automation/relay-drive.sh:166–195`, `relay-automation/marathon-drive.sh:209–245`). The quiescent window covers upgrade, runtime switches, vendor refresh and rollback. An already-published live marker remains available to legacy readers, and inherited `RELAY_DRIVER_LOCKED=1` keeps nested children under the outer owner.
2. **Tracked-vendor cleanliness.** The resolver maps full clones to their Git directory, worktrees to the common Git directory, and vendors to the vendor root (`utils/py/rtl.py:1235–1257`). Flocking the existing parent creates no sibling. The vendor's own `.tick` has an existing tracked-vendor ignore entry (`relay-automation/xyz-vendor.sh:245–255,355–370`). Refresh replaces the vendor inode at lines 556–566, so it belongs inside the quiescent window. A failed staging operation or rename must refuse entry before setting the inherited-lock flag.
3. **Release.** Plan lines 79–85 require waiting for the same guard, rechecking ownership while holding it, and removing only the owned marker. Apply that contract to Jog's explicit cleanup and both standalone exit hooks (`utils/py/jog_run.py:1798–1807`, `utils/py/marathon_drive.py:1450–1455`, `utils/py/relay_drive.py:718–728`). In candidate verification, exercise release during temporary guard contention, preservation of a foreign marker, and reacquisition after cleanup. Ordinary release alone cannot distinguish a waiting release from one that gives up on contention.
4. **Verification scope.** Replay both red schedules at the actual candidate boundaries, recording both process exits, protected-entry count and the winner PID before release. Cover abandoned and dead-owner recovery, sharing across all three Python entry points, nested bypass, common worktree resolution and tracked-vendor clean release. Run the registered GH-280 Jog adapter, GH-376 lock parity and GH-448 resolver suites in the disposable full macOS clone. GH-280 N6–N8 covers live-holder refusal and ordinary cleanup. GH-376 covers the linked and vendored marker paths and nested bypass. Its source mutation and assertions at lines 175–186 and 269–286 need to stay meaningful if the resolver call moves. Retain candidate receipts and provenance.

Primitive probe on the review host, using independently opened descriptors in one process:

```bash
PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" python3 - <<'PY'
import errno
import fcntl
import os

a, b = [os.open(os.environ["TMPDIR"], os.O_RDONLY) for _ in range(2)]
flags = fcntl.LOCK_EX | fcntl.LOCK_NB
fcntl.flock(a, flags)
try:
    fcntl.flock(b, flags)
except OSError as exc:
    assert exc.errno in (errno.EAGAIN, errno.EACCES)
    print("second descriptor blocked")
else:
    raise AssertionError("second descriptor acquired while first held")
os.close(a)
fcntl.flock(b, flags)
os.close(b)
print("second descriptor acquired after close")
PY
```

Exit 0. Decisive output was `second descriptor blocked` and `second descriptor acquired after close`. The retained baseline read, `cat TESTS-RESULTS/2026-11-29+GH-1671/conveyor/1671-red.log`, exited 0 and showed `resume entered=True exit=0; wake entered=True exit=0` followed by `AssertionError`. The mixed-startup and two-reclaimer results were supplied by the relay and plan. I checked exact worktree source because the nearest graph was for a different checkout (generation 2026-11-29T05:15:28Z), with inbound trace unavailable under the approval policy.

VERDICT: PASS — plan approval. Candidate interleavings and suites remain [Unverified — needs clone run]. No phase gate ran in this review.

### Attestation · relay-drive — 2026-11-30T17:03:52Z
task: RELAY-GH1671-PLAN2
reviewer: codex
status: Approved
reviewed-head: 7597ee5e2dd8d32e32dfb23073702ff31c83ffed
added-range: 400+4040
added-sha256: 287b50c49dd78bb57d2b983aac0c84e0bbdd358d56bf321f58f6eb35a36a39b8
gate-run: undeclared
