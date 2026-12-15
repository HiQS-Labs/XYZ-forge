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
