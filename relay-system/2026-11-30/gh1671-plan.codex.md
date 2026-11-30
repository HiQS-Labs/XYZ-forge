# GH-1671 plan review
STATUS: In Progress
NEXT: claude-a (Producer)

Review GH-1671 plan in PROJECT/2-WORKING. Paraphrase the plan and existing behavior from the doc alone first, then validate against source. Both baseline red controls reproduced in a separate full clone. Judge concurrency under pauses, expiry, simultaneous reclaim, marker/path compatibility, mixed runtime limits, blast radius, existing gates and rollback. Discriminate hard failures from deferred legacy migration. Use heading ### Round 1 · Reviewer · Codex with substantive text immediately below it. Set STATUS: Approved if adequate.

### Round 1 · Reviewer · Codex
The plan needs revision before implementation. From the plan alone, Jog currently creates the shared directory before publishing the PID. An unsupervised wake can take an empty marker after ten seconds even though the first owner is alive. Two stale-PID reclaimers can also independently decide to delete the same marker. The proposal uses one stable advisory guard for transitions in Jog, Python Marathon and Python Relay, publishes a populated directory in one step, preserves the public path and PID, and keeps nested drivers under the outer owner's lock. Legacy writers retain their current protocol.

[Should] Form 2 — pending probe verification. The mixed-runtime exclusion needs to cover ordinary first acquisition.

Observed input: Plan lines 79–92 serialize only the three Python writers, call for same-parent rename, and state the mixed-writer limitation for recovery. The shared marker resolves through `utils/py/rtl.py:1235–1257`. Start with the path absent. The candidate holds the guard, observes absence and prepares a populated stage. Frozen Relay ignores the guard and can win `mkdir` at `relay-automation/relay-drive.sh:156–166`, then pause before its PID write and entry at lines 179–195. Frozen Marathon has the same split at `relay-automation/marathon-drive.sh:198–209,229–245`, as does older Python Jog at `utils/py/jog_run.py:1739–1742,1792–1798`. Plain directory rename can replace the legacy writer's empty directory. The candidate can then enter, and the resumed legacy writer can overwrite its PID and enter too. This schedule requires neither a stale marker nor expiry.

Affected scope: Top-level mixed-runtime writers targeting the same marker, including the common lock across linked worktrees. A legacy contender arriving after a live PID is published still refuses. The frozen twins can remain unchanged if the plan excludes all overlapping top-level mixed writers in the same lock domain, including simultaneous startup, and applies that boundary to rollout and rollback. If it promises mixed first acquisition, require no-replace publication and an explicit policy for a pre-existing empty legacy marker.

Falsifier: In the ordered startup below, legacy wins `mkdir` while new Python is paused after its absence check. Exactly one enters and the marker retains that winner's PID. The primitive probe measures plain rename. Replay the schedule at the candidate's actual publication seam if the plan retains the mixed-startup promise.

Clone probe: Run from the disposable full macOS clone. Exit 1 with `entrants=2` reproduces the proposed plain-rename failure. Unexpected errors or missing observations leave the probe open.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PYPROBE'
import errno
import fcntl
import os
from pathlib import Path
import subprocess
import sys
import tempfile

legacy = """
import os
from pathlib import Path
import sys
marker = Path(sys.argv[1])
marker.mkdir()
print("mkdir won", flush=True)
assert input() == "resume"
(marker / "pid").write_text(str(os.getpid()) + "\\n")
print("entered", flush=True)
"""
with tempfile.TemporaryDirectory(prefix="gh1671-mixed-", dir=".") as d:
    root = Path(d)
    marker, stage = root / "relay-driver.lock", root / "stage"
    with (root / "guard").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        assert not marker.exists()
        stage.mkdir()
        (stage / "pid").write_text(f"{os.getpid()}\n")
        with subprocess.Popen(
            [sys.executable, "-c", legacy, str(marker)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
        ) as old:
            assert old.stdout.readline().strip() == "mkdir won"
            assert marker.is_dir() and not list(marker.iterdir())
            try:
                os.rename(stage, marker)
                assert (marker / "pid").read_text().strip() == str(os.getpid())
                new_entered = True
            except OSError as exc:
                if exc.errno not in (errno.EEXIST, errno.ENOTEMPTY):
                    raise
                new_entered = False
            out, _ = old.communicate("resume\n", timeout=5)
            assert old.returncode == 0 and out.strip() == "entered"
            winner = (marker / "pid").read_text().strip()
            assert winner == str(old.pid)
            print(f"entrants={1 + new_entered} new_entered={new_entered} "
                  f"legacy_exit={old.returncode} marker_pid={winner}")
            sys.exit(int(new_entered))
PYPROBE
```

[Should] Form 1 — account for the persistent sibling on tracked vendors.

Observed input: The plan preserves the existing path and calls for a never-unlinked sibling (lines 64–66, 79–83). The vendored path resolves to `<root>/.relay-driver.lock` (`utils/py/rtl.py:1240–1242,1257`). `relay-automation/xyz-vendor.sh:245–255,355–370` ignores only listed runtime paths on targets with tracked `.xyz/`. The marker is listed and a separate sibling is outside that rule. The swap at lines 556–566 preserves the listed paths by copy, which replaces their inode identities.

Affected scope: Standalone Python drivers in a tracked vendored harness can leave a persistent untracked file. A guard inode's stability depends on quiescing vendored writers before refresh. Normal clones and linked worktrees keep the guard under Git's metadata. Quiescing all writers before refresh is consistent with the plan's rollback principle.

Falsifier: Identify a guard path covered by an existing runtime ignore rule, or specify the narrow runtime-path change and cite its scope. In a tracked-vendor fixture, show that acquisition and release leave the checkout clean and that offline refresh permits reacquisition. Keep the marker and PID at the existing observer path.

The supported Python-only model is sound if all three writers use the same guard and re-read the marker inside it. A paused initializer then excludes contenders without an expiry deadline, and process death releases the guard. Keep errors reading or staging the PID separate from a positive stale-owner decision, and fail closed on publication errors before setting `RELAY_DRIVER_LOCKED`. Finish release under the guard with ownership verification. The busy-acquire rule must not silently drop release when a contender briefly holds the guard. Preserve conservative unknown-owner refusal, unsupervised recovery, dead numeric PID handling and EPERM as live. Name all three affected writers in the scope sentence at plan line 44, where adding a writer currently sends the plan back to review.

Verification fit. `test/gh280-jog-marathon-adapter.sh:1679–1695` covers Jog refusal and release. `test/gh376-relay-drive-lock-parity.sh:130–157,240–257,293–322` covers linked and vendored marker compatibility and nested bypass. Its old-resolver mutation and literal checks at lines 165–185 and 269–286 need to remain truthful if call-site text changes. `test/gh448-driver-lock-resolver.sh` is registered alongside it at `validate.sh:233–234`. The paused-owner replay must keep the winner alive through the losing attempt, and the simultaneous reclaim replay must record both exit codes and the marker before winner release. Retain both receipts with the candidate revision and provenance. Revert after all writers sharing the lock domain have quiesced.

Evidence checked. `cat TESTS-RESULTS/2026-11-29+GH-1671/conveyor/1671-red.log` exited 0 and shows the retained baseline's two entries (`resume entered=True exit=0; wake entered=True exit=0`) followed by `AssertionError`. The plan and relay seed report the separate two-reclaimer baseline at exit 1, which this turn treats as supplied evidence. No candidate or phase gate was executed here. The nearest graph generation (2026-11-29T05:15:28Z) returned no scoped symbol matches, so the source and suite ranges above were checked directly.

VERDICT: FAIL
Basis: Mixed ordinary startup exceeds the stated compatibility boundary, and the new sibling needs explicit tracked-vendor treatment.
