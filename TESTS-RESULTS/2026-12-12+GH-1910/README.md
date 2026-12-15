# GH-1910 checks (2026-12-12)

Hook: `githooks/pre-push`. Suite: `test/gh544-pre-push-gate.sh` (existing; cases added, no new file).

| Check | Command (task clone root) | Result |
|---|---|---|
| Baseline, unchanged hook and suite | `bash test/gh544-pre-push-gate.sh` | `103 pass, 0 fail` |
| Changed hook, extended suite | same | `115 pass, 0 fail` |
| Red control: extended suite, hook at the parent commit | same, with `githooks/pre-push` from the parent | `104 pass, 10 fail`, the 10 GH-1910 assertions: `red-control-old-hook.txt` (measured before A2b was added; A2b is preservation on the old hook, which never fetches) |
| Race probe (plan review rounds 1–2, reviewer's script) | `bash race-probe.sh <seed copy of the suite>` | exit 0; marker `moved`; `refreshed origin/development … routing by the fresh base`; `tier 2 gate GREEN`; never docs: `race-probe-output.txt` |
| Unreadable tracking ref (round 3) | `git show-ref --verify --quiet` on a ref naming a missing object | exits 128 (absent exits 1, present 0); the hook now treats only 1 as absent; case A2b |

Probe harness changes, mechanical only: the reviewer's `source <(sed …)` became `sed … > file; source file`, because
macOS `/bin/bash` 3.2 cannot source a process substitution; and seed line 62 (`require_forge_root`) is skipped, because it
resolves the forge root from the sourced file's own location, which is the probe's temp folder.

## After the restricted fourth plan check (escalated, one [Should])

Finding: the refresh re-read the tracking ref instead of using the tip first observed, so a concurrent writer moving it
between the two reads could hide a sideways rewrite. Fix: the caller passes the first-observed tip; the refresh fails
closed if the ref has changed. Reviewer's probe (`race-probe-2.sh`, built from `race-probe.sh` as the reviewer specified):

| Hook | Result |
|---|---|
| reviewed candidate `5a62371` | exit 0, marker `moved … to …`, `refreshed origin/development …`, `tier 2 gate GREEN` (the finding reproduces) |
| fixed hook | exit 0, same marker, `origin/development changed while this push was being checked — running the full gate.`, `full gate GREEN` |

Suite after the fix: `115 pass, 0 fail`. Output: `race-probe-2-output.txt`.

## After final review round 1 (changes requested)

| Check | Result |
|---|---|
| Suite with the fixes | `119 pass, 0 fail` |
| Red control: the new cases (A10 several push URLs, A11 timeout `00`, A12 partial tier-2 path list) against the hook the reviewer saw | `116 pass, 3 fail`, exactly those three: `red-control-final-review.txt` |

## After final review round 2 (escalated at the thread's 2-round cap)

| Check | Result |
|---|---|
| Suite with the fixes | `121 pass, 0 fail` |
| Red control: A10b (several push URLs, fresh tracking) and A13 (second branch's failed base after a refresh) against the reviewed hook | `119 pass, 2 fail`, exactly those two: `red-control-final-review-2.txt` |
| Fixture allocation guard | every `X="$(mkrepo N)"` in the suite is now followed by `require_fixture "$X"` in the parent shell (18 sites) |
