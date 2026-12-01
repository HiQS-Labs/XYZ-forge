# GH-1736 manual checks (no new suites, GH-831)

Revision under test: `b85d23ed9a5530bd18f751207b72454067d64477` (branch `fix/XYZ-forge-gh1736-jog-queue-pipe-flake-2026-11-30`), macOS darwin.
Every suite run had `CLAUDE_AUTH_MODE`, `LANE_MAX_ATTEMPTS` and `ANTHROPIC_API_KEY` unset (#1734).

| Check | Command | Result |
|---|---|---|
| Red control | helpers edited, baseline unchanged: `bash test/gh139-pipe-grep-guard.sh` | both `shrank 1 -> 0` INFO lines, "baseline is tight" PASS absent ([log](red-control-guard-before-baseline.log)) |
| Baseline guard | `bash test/gh139-pipe-grep-guard.sh` | 3 passed, 0 failed ([log](gh139-pipe-grep-guard.log)) |
| Suite | `bash test/jog-queue.sh` | 36 passed, 0 failed (same total as the issue's 35+1) ([log](jog-queue.log)) |
| Suite | `bash test/gh57-releases-fuzz.sh` | 42 passed, 0 failed ([log](gh57-releases-fuzz.log)) |
| Smoke, main path: mechanism | `bash mechanism-witness.sh` (old vs new helper, ~709 KB payload, `set -uo pipefail`) | old failed 200/200, new 0/200; new still rejects an absent needle ([log](mechanism-witness.log)) |
| Smoke, adjacent path: load | `bash load-loop.sh <clone> <out>` (30 consecutive runs per suite, 3 CPU hogs) | jog-queue 30/30, gh57-releases-fuzz 30/30, no Broken pipe ([log](load-loop.log)) |

Verdict: the fix removes the pipe-into-quiet-grep mechanism from both helpers and changes no
assertion result. The historical gate failure is **supported, not confirmed** as this cause: the
old helper also passed 30/30 under load in the issue's own attempt, so the load loop cannot prove
the flake is fixed. In the witness the old form failed without printing "Broken pipe" (the
builtin was killed by SIGPIPE in this shell; the gate's message appears where SIGPIPE is ignored);
it fails either way.
