# GH-1710 Run C recovery verification

Integration baseline `b697479905a90c9850afa333314edcf06db97c3d`. Focused candidate
`7f6ac33437a4561418782c484e2c43a9402f93be`. The later development reconciliation
does not change the five implementation and fixture files covered here.

## Handbook

- Walked Kickstart §6 from the clone and hook instructions through admission, dry-run and recovery.
  The updated text names the run clone and both sync targets, and applies KS-07 and Transition 3
  to the 600-second constraint. The corresponding three instruction assertions reject the base.
- Ran the existing `build_queue.py` issue classifier with #1685 included in the goals selection.
  Its unlabelled title was `unclassified; operator picks scope`. The same input with a `bug` label
  entered bucket E. The classifier stayed unchanged.
- Created clean `development` clones for exec and publication in a temporary local Git fixture.
  Both reached the admission commit via `git pull --ff-only origin development`. The adjacent
  divergent-clone path exited 128 and retained its original HEAD. The actual task and gate clone
  hook installation checks also passed.

## Interrupted and receipt-backed Jog recovery

- Drove `releases_app.py --root <primary fixture> jog retry-build 901 --target-root <execution fixture>
  --builder codex --reviewer agy` using the existing GH-280 M fixtures and deterministic turn/PR
  shims. Started with a parked row, a missing `gh901-exec1` result, an inbox capture, a leftover
  local branch, and the original Tick token in `done`.
- On the base, preflight refused with exit 6 because the capture was missing from
  `PROJECT/2-WORKING`. Jog returned its normal parked exit 0. The smoke assertion rejected the
  absence of a new result and exited 1.
- On the candidate, seeded one consumed lane attempt in the same root. Jog aligned the target,
  retained the leftover branch, promoted the inbox contract, and launched `gh901-exec2`. The
  original done token survived. The approved result used `MARATHON-GH-901-FIXTURE-LANE-TURN-2`
  in lane `gh-901-fixture-lane` and recorded attempt 2/2. The fixture row parked awaiting PR landing.
- The first implementation failed existing GH-280 K4 by moving a receipt-backed rebuild off its
  named lane branch, which blocked receipt publication. The final implementation preserves that
  branch when its saved receipt names the same clone and branch. GH-280 J2 covers the adjacent
  lost-result resume that parks without dispatching.

## Gate environment

- Base `XYZ_ATTEMPT_CONTEXT='{"kind":"lane"}' bash test/gh280-jog-marathon-adapter.sh`
  exited 1. M0 passed through a genuine nested lane reservation. N0 made the Tick token done,
  but its standalone stub wrote no attestation because the outer input had no fixture reservation.
- Base GH-280 with valid ambient `XYZ_HARNESS` failed at C1 (Marathon exit 4, suite exit 1).
  An initial disposable run moved its HEAD and was discarded as qualification evidence. With the
  ambient harness moved into a separate sacrificial clone, the suite checkout's identity bracket
  was unchanged and the same C1 failure reproduced. The leaked write appeared in the separate
  harness clone, confirming the wrong resolution target.
- For the candidate, executed the pre-advance driver's `_gate_env` and its literal scrub list
  against both injected values, then ran the unchanged suite entry point with that resulting
  environment. The probe asserted that `XYZ_HARNESS` was absent and the admission context was still
  present before launching GH-280. N0 isolates that context at its own fixture call.

## Results

| Check | Outcome |
| --- | --- |
| `test/gh280-jog-marathon-adapter.sh` under the scrubbed outer environment | Exit 0, 262 passed. C1, J2, K4, M0 and N0 all passed. |
| `bash test/gh441-gate-env-contract.sh` | Exit 0, 18 passed. The registry and driver list match, and its dirty-environment control rejected the unsanitized case. |
| `bash test/gh308-frozen-twin-guard.sh --check --base origin/development --allow-exceptions` | Exit 0. No frozen twin or new Bash changed. |
| Fixture and candidate identity brackets | The valid before/after records matched on HEAD, core.bare, origin and local user email. |
| RELEASES rebuild and check after integration reconciliations | Exit 0, no failures. The rated GH-1710 row and upstream changes are present. |

The focused proof uses disposable full clones and local deterministic shims. It does not attest a live
Flywheel run or substitute for the classified pre-push gate.
