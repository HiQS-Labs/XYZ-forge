# GH-1671 manual lock checks on macOS

The base was development `e71aacd0d`. The candidate lock code was `b66c17b5e`.
Run from a disposable full clone with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=utils/py`.
The scripts were manual replays, with bounded process joins and temporary paths inside the clone.

- Initialization: instrument the owner's PID write, keep it paused for 11 seconds, then start the contender. Hold entrants until both admission outcomes are recorded. The original extended-wake probe and a matched two-process replay each observed two entrants at baseline (exit 1). The candidate observed one entrant and one refusal (exit 0). Verify the PID is the winner's before release, then check that the marker disappears.
- Reclaim: start and reap a real child, write its PID to the marker, pause the first contender immediately after it observes that the owner is dead, and start the second. The original GH-1696 probe and the matched replay both found two entrants at baseline (exit 1). Candidate admits one and refuses one, keeps the winner's PID until release, and returns exit 0.
- Recovery control: create an old abandoned directory with no PID. Baseline and candidate both recover and release (exit 0).
- Release: hold the parent guard in a separate process and verify the releaser waits with the PID intact. Drop the guard, verify cleanup, and reacquire. Replace the marker with a different inode carrying the same PID and verify the releasing object leaves it alone. A liveness check returning EPERM also leaves it alone. Standalone Python ownership request while Jog holds the marker refuses.
- Tracked vendor: acquire and release the public marker with the existing runtime exclusions for `.xyz/.tick/` and `.xyz/.relay-driver.lock`. The fixture's Git status stayed byte-identical and the staging directory was empty after release.
- Rollout negative control: an old writer paused after creating an empty directory can have it replaced by a plain rename and then enter too. Observed two entrants. Quiesce top-level old and Bash writers before changing runtimes in the same clone or worktree family.
