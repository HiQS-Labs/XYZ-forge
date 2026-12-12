# GH-1915 manual check: merge-cleanup refuses Python < 3.10

No new suite (AGENTS.md *No new tests*, GH-831). The probe ran against commit `14c3f5d70639`, with the
interpreters `/usr/bin/python3` (3.9.6) and the venv `python3` (3.13). It used throwaway dirs that it
removed on exit. Raw output is in `probe-output.json`, one verdict per row in `provenance.jsonl`.

| Probe | Result |
|---|---|
| A red control: base `cd6d0df3d` script, 3.9, `--scan-only` | not refused; reached `PHASE 0` and the clone scan (stopped at 25 s) |
| B fixed, 3.9, `--scan-only` | exit 2; empty stdout; one stderr line naming the interpreter and `3.9.6` and the PATH fix |
| C fixed, 3.9, `--execute --prs 999999999` | exit 2; same single line (a malformed `--prs` fails in argparse before the guard, so a valid PR number is used) |
| D adjacent: fixed, 3.9, `--standalone --scan-only` in a plain repo | the new guard did not fire; the run continued under its own GH-1662 rules |
| E fixed, 3.9, `--help` | exit 0, usage printed |
| F fixed, 3.13, `--scan-only` | reached `PHASE 0`, no refusal (unchanged); stopped at 25 s |

The existing suite `test/gh436-merge-cleanup.sh` runs on Python >= 3.10, where the guard is inert: 286 tests
OK in a disposable `-verify` clone (see `provenance.jsonl`). The final gate result is recorded in the PR
handoff and the closeout comment.
