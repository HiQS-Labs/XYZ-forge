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
