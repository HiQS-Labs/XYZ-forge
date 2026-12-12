# GH-1876 manual smoke (GH-831 manual check)

Invocation, from a full XYZ-forge clone:

```
bash TESTS-RESULTS/2026-12-07+GH-1876/smoke.sh 20bbce53d91a37497e960328d890b365baee6282 2afcb8ce4ec43d68b814f992eb45dec4ca4fd69a
```

- Old = `origin/development` @ `20bbce53d91a37497e960328d890b365baee6282`.
- New = candidate code @ `2afcb8ce4ec43d68b814f992eb45dec4ca4fd69a` (this receipt is committed after it).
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
| E2. mixed `--catch-up --pr 7 --base main`, synthetic preview | refused | exit 4, `target base is 'development'` | refused (catch-up keeps development base) | exit 4, same | pass |
| F. temp-dir allocation fails (`TMPDIR=/nonexistent-gh1876`) | — | — | stop before setup or cleanup | `smoke: mktemp failed`, exit 1 | pass |

Full gate at `0262653d2` (after final-QA round 1): `./validate.sh` passed 408 / 408. Focused suites,
run in disposable full clones at `dffc933d0`, `0262653d2` and again at the final candidate: `test/gh645-merge-cleanup-xyz-tools.sh` OK, `test/gh436-merge-cleanup.sh` OK,
`test/gh358-wave-reconcile-vendored-paths.sh` 8 passed 0 failed, `test/gh168-wave-reconcile-scope.sh`
7 pass 0 fail.
