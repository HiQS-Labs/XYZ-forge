# Batch 1931 · refreshed tracking ref between pushed branches

The #1917 hook at 470a2d03b passed the existing 121 assertions. A later pair with
a moved tracking ref could still skip development and classify against main.

Manual control in a disposable full clone, using the existing GH-544 A13 fixture.
An initial scratch copy failed to source the relative fixture guard. Its seven
failures are discarded. Clone identity was unchanged. Repeated with HERE pointing
to the original test directory and the fixture guard confirmed present.

1. Use the existing suite through A13. In its git shim, immediately before the
   real first `merge-base --all` for local R1, run
   `"$REAL_GIT" update-ref refs/remotes/origin/development refs/remotes/origin/main`
   in that fixture. Pass R1 as MOVE_ON_FIRST in place of MB_FAIL_SHA and MB_FAIL_LOCAL.
   Keep the A13 assertion requiring a single refresh and the full gate.
2. Run `bash temp/variant` and print the hook output and pass/fail counts after A13.
   At 470a2d03b the fixture printed “docs-only update” and “48 pass 1 fail”.
   Main included the tool change so the fallback hid it.
3. Refuse narrowing when the previously refreshed candidate no longer equals the
   advertised SHA. The same input printed “refreshed origin/development changed
   between refs — running the full gate” and “49 pass 0 fail”.
4. `bash test/gh544-pre-push-gate.sh` on the repaired hook gave 121 pass, 0 fail.

These are hook routing checks with stub gates. The batch qualification is separate.

## Combined candidate and post-merge verification

The first gate at 15445aa42 covered the hook correction. Independent review found
an ambiguity between #1923 and #1930. With one step left after recon, Advance could
spend it on intake for an already authorized implementation. At c186c6b42 the
Advance blob changed from 06021164e to 445836fd0. A qualifying handoff gives
Start-task that intake once. Research alone permits eligible capture subject to
the operator's limits. An agent-filed issue cannot authorize implementation on
resume. The second review approved the revision subject to verification.

- Both local macOS runs passed 408/408 with zero suite retries. The hook reused
  the exact c186c6b42 receipt from the same disposable full clone. Hosted CI
  [49612211115](https://github.com/HiQS-Labs/XYZ-forge/actions/runs/49612211115)
  also passed. These results cover development only.
- GitHub reported all four pinned heads merged at their original merge commits.
  Preview left active paths unchanged and the plan check reported them as drift.
  Applying the four moves through the local writer passed. Compared to c186c6b42,
  exactly 1910, 1922, 1927 and 1929 changed sections. All ratings matched, each
  gained one merge event, and integrity and foreign-key checks passed.
- In a fresh detached clone of published c186c6b42 the original hook suite and
  the A13 variant above passed again. Clone identity stayed stable. A local fake
  SSH command sleeping five seconds outlived the one-second fetch alarm by at
  least two seconds. Fetch returned 142. No tracking ref appeared after the
  child exited. A second mock using git-upload-pack succeeded in 0.04 seconds.
  Transport cleanup remains a minor follow-up for #1917.
- Compared Advance with both individual heads and Whack-a-Mole with the base.
  Removed one required clause at a time in memory. The presence checks failed
  for each omission (7 execution, 10 capture and limits, 6 combined boundaries,
  8 incident visibility). The individual heads each lacked the other path.
  The pre-integration Advance text lacked precedence. Whack-a-Mole matched
  #1928 exactly, retaining its singleton, evidence and early-exit rules.
  These are instruction checks. Live model adherence was outside the sweep.
