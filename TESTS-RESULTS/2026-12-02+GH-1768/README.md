# GH-1768 verification (no new suites, GH-831)

Skills and generator edits for #1768 / #1328 R9. No suite pins the Kickstart section 6 steps, so verification is
existing coverage plus a recorded manual check.

- `manual-check.txt`: the launch-and-resume walkthrough (moved base causes zero dispatches; the withheld draft is
  untouched), the `--handoff-only` replay checks and three red controls (old script rejects the flag; drifted grant
  text fails closed; `MERGED`/`PARKED` in a progress-log line is read as a landing).
- `queue-default.md`, `queue-handoff-only.md`, `queue-diff.txt`: offline replays of one live capture of
  HiQS-Labs/XYZ-forge on 2026-12-02.
- `status-*.json`: `kickstart_status.py --skip-prs` outputs cited by the walkthrough (scratch paths redacted).
- `pdda-run.txt`: `utils/pdda/pdda.sh run` summary.
- `test/gh280-jog-marathon-adapter.sh`: 270 pass, 0 fail.
