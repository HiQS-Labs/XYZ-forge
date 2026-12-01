# GH-1734 manual before/after check (no new tests, GH-831)

Leaked caller env `CLAUDE_AUTH_MODE=subscription LANE_MAX_ATTEMPTS=3`, ten issue suites run through the gate boundary
(`. relay-automation/gate-env.sh && bash test/<suite>.sh`) in a disposable full clone, launched with the leak variables
absent from the parent environment.

- `before-unfixed-977cbdf55.txt`: unfixed `origin/development` -> 9 FAIL, 1 PASS (reproduces the issue).
- `after-fix-5fe457763.txt`: fix -> 10 PASS.
- `existing-suites.txt`: gh441 (C3d lockstep), gh307, gh217, lane-attempt-cap all green on the fix.
- Adjacent path (override still books): `gate_receipt.py attempt-start` with `LANE_MAX_ATTEMPTS=3` in a throwaway clone booked
  attempts 1-3 (rc 0) and refused the 4th (`budget exhausted after 3 consumed rounds`, rc 3). Probe of `gate_env.gate_env()`
  showed both names removed while the parent environment kept them; the `GATE_SCRUBBED_ENV` literal equals the registry.
- Negative probe: with leaked `CLAUDE_MODEL` and `ANTHROPIC_API_KEY` (placeholder values) the same ten suites on the fix gave 10 PASS (`probe-claude-model-api-key.txt`), so neither flips a verdict and neither is scrubbed.
