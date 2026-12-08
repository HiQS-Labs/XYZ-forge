# GH-1876 manual smoke (GH-831 manual check)

Invocation, from a full XYZ-forge clone:

```
bash TESTS-RESULTS/2026-12-07+GH-1876/smoke.sh 20bbce53d91a37497e960328d890b365baee6282 15c7931d66cc02b166497fcacce22d37f8e1c1df
```

- Old = `origin/development` @ `20bbce53d91a37497e960328d890b365baee6282`.
- New = candidate code @ `15c7931d66cc02b166497fcacce22d37f8e1c1df` (this receipt is committed after it).
- Transcript: [smoke-output.txt](smoke-output.txt). The script prints each child's exit; it does not
  assert. The verdicts below were checked by reading each witness line in the transcript.
- Throwaway repositories live under a `mktemp` directory removed by the script's `EXIT` trap.

| Case | Expected old | Observed old | Expected new | Observed new | Verdict |
|---|---|---|---|---|---|
| A. caller argv via `run_post_merge_reconcile(integration_branch="main")` | no `--base` | `--root <repo> --pr 7` | `--base main` | `--root <repo> --pr 7 --base main` | pass |
| B. plain `--pr --base main`, main PR, `CHANGELOG_WRITES=landing` + cutover | no entry | exit 0, `no new entries to write` | one entry | exit 0, `would prepend 1 entry/entries` | pass |
| C. synthetic preview, `gh pr view` fails, issue OPEN | refused | exit 4, `target base is 'development', not 'main'` | accepted | exit 0, synthetic preview used | pass |
| C2. offline PR base development under `--base main` | — | — | refused | exit 4 | pass |
| D1. main checkout, `--base` omitted | — | — | exit 3 | exit 3 | pass |
| D2. development checkout, `--base` omitted | — | — | exit 0 | exit 0 | pass |
| E. mixed `--catch-up --pr --base main`, main PR | no entry | exit 0, `no new entries to write` | no entry (catch-up stays development-only) | exit 0, `no new entries to write` | pass |

Focused suites, run in a disposable full clone at code commit `dffc933d0` (before the final-QA
round-1 fix): `test/gh645-merge-cleanup-xyz-tools.sh` OK, `test/gh436-merge-cleanup.sh` OK,
`test/gh358-wave-reconcile-vendored-paths.sh` 8 passed 0 failed, `test/gh168-wave-reconcile-scope.sh`
7 pass 0 fail. Re-run at the final candidate is recorded in the final QA thread.
