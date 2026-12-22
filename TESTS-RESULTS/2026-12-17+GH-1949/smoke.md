# GH-1949 verification on macOS

Disposable full clone at efc4db3cb. HEAD, bare state, remotes and local email were unchanged around focused checks. The process under test is the shipping scanner. Results cover bounded refusal, not successful handle enumeration on a healthy filesystem.

## Actual stalled host

Under an independent 16-second parent deadline, imported scan_clones and merge_cleanup from the skill's scripts directory. Called inspect_open_handles on an empty absolute local directory then _scratch_keep_reason on the same path three times. Default system lsof, no overrides.

```text
verified=False active=False holders=[] details=lsof timed out after 10s (10.01s)
in use or unverifiable (lsof timed out earlier in this run) × 3
total 10.01s, exit 0
```

The old default probe was still blocked after 32 seconds (baseline.md). An unreaped OS child can survive the cutoff. A fresh process retries.

## Controlled still-unreaped child

Set MERGE_CLEANUP_LSOF_BIN to an executable that records one launch, emits a partial holder then sleeps 30 seconds. Set LSOF_TIMEOUT_S to 0.5. Keep real Popen and pipes. For this executable alone, while returncode is unset, replace Popen.wait with the following guard and restore it afterward.

```python
if timeout is None:
    raise Unbounded("wait without timeout")
raise subprocess.TimeoutExpired(self.args, timeout)
```

At 3670d35d6 the guard raised Unbounded from subprocess.run and its context manager (exit 1). At efc4db3cb the same check returned verified=False, active=False, holders=[], details=lsof timed out after 0.5s. A different scratch path returned an unverifiable reason. One launch, 0.51 seconds total, exit 0.

## Existing checks

- python3 -B -m pytest -q test/gh534_phase_a_tests.py -k 'signal_killed or lsof_absent or own_process' passed 3, deselected 43. The existing signal case now also exercises a real sleeping executable, the timeout and preservation through checkout inspection. No new suite.
- python3 -B -m pytest -q test/gh534_phase_a_tests.py -k 'real_idle or held_descriptor' failed 2, deselected 44 in 10.33 seconds. Real lsof timed out on the held file. The subsequent idle probe refused verification. Neither target was deemed deletable. The full suite includes a raw unbounded lsof call at test/gh534_phase_a_tests.py:465, so retry healthy checks and the full gate on a responsive host. Root cwd detection still needs healthy lsof.
- Ruff on the changed files and configured python3 -m mypy passed. An additional direct mypy check outside configured scope reported the same nine diagnostics before and after (identical messages after removing file and line prefixes).
