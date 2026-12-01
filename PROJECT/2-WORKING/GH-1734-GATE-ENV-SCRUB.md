---
gh_issue: 1734
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1734
title: "Pre-push full gate inherits builder env (CLAUDE_AUTH_MODE, LANE_MAX_ATTEMPTS)"
status: "Active (2-WORKING)"
created: 2026-11-30
updated: 2026-11-30
owner: start-task
doc_type: bugfix
effort: 1
complexity: 1
risk: 2
phases: 1
goal: "Make the gate's verdict independent of the caller's builder-auth and attempt-cap environment."
---

# GH-1734 · Gate must not inherit builder env

## Status

| What was just completed | What's next |
|---|---|
| Plan QA (Agy) PASS, two names added in `gate_env.py` and `marathon_drive.py`, before/after recorded (9 red to 10 green), final QA (Agy) PASS. | Full gate via the installed hook from a disposable clone, then the ready PR. |

## Rating (2026-11-30, existing `rated` vocabulary)

`pri 60 / sev 55 / appeal 50 / effort 90`. Consequence: a red full gate that does not describe the candidate burns one of two publish attempts (~20 min each) and parks the lane; seen once in Run D (three reds, #1719/#1671). Recurrence: one incident in the last 14 days, none found in the preceding 14, trend unknown (coverage: issues #1719, #1671, #1673, #1727 only). No data loss. Appeal is the neutral 50 (no operator preference given).

## Observed problem

`validate.sh` sources `relay-automation/gate-env.sh` (line 48), which unsets every name `utils/py/gate_env.py` classifies `SCRUB` (GH-441 Phase 2). `CLAUDE_AUTH_MODE` and `LANE_MAX_ATTEMPTS` are not in that registry, so they reach the suites:

- `CLAUDE_AUTH_MODE=subscription` makes `relay-automation/claude-turn.sh:24` exit 5 for the 8 suites that run the Bash shim.
- `LANE_MAX_ATTEMPTS=3` makes `utils/py/marathon_drive.py:388` record `attempt.max` 3, failing `test/gh280-jog-marathon-adapter.sh:342` (`max==2`).

Issue evidence: leaked env gave 9 red and 1 green on ten suites; clean env gave 10 green.

## Recon (what was traced)

- Entry: `githooks/pre-push` (full gate at lines 445-459) runs `validate.sh` as a child; `validate.sh:48` sources `gate-env.sh`, which reads `python3 utils/py/gate_env.py --list-scrubbed`. One registry, one writer. `marathon_drive._gate_env()` (`utils/py/marathon_drive.py:2387`, used at 2418 for the pre-advance gate subprocess) does NOT import the registry: it pops from the literal tuple `GATE_SCRUBBED_ENV` (`marathon_drive.py:2370-2385`), which cannot import `gate_env` (loaded from bare stdin by gh322) and is pinned equal to the registry by `test/gh441-gate-env-contract.sh` C3d. Relay-QA round 1 (B1) caught that the first draft of this plan missed it; editing only the registry fails C3d.
- Cap reads: `LANE_MAX_ATTEMPTS` is read by the drivers from their own environment (`marathon_drive.py:388,1303,3249`, `relay_drive.py:435`, `marathon-drive.sh:98`, `relay-drive.sh:72`) and by `gate_receipt.manual_attempt_start` (`gate_receipt.py:193`), which is called from `jog_run._jog_publish_under_attempt` BEFORE the push runs. None of these run inside the gate's scrub: the scrub happens in the `validate.sh` child (and the pre-advance gate subprocess), after the booking. An operator-granted override (AGENTS.md:344) therefore still books its reservation. `validate.sh:1086` `gate_receipt.py admit` verifies an existing reservation and does not read the cap.
- Default Python path: `claude-turn.sh:9-18` execs `utils/py/claude-turn.py` first, which fails through `claude_cli.py:34-57` with the same exit 5. `CLAUDE_AUTH_MODE` is read by the `XYZ_PYTHON=0` guard at `claude-turn.sh:24`, by `consult.sh:24`, and by `utils/py/claude_cli.py:34`. `validate.sh` itself has no use for it.
- Guard rails: `test/gh441-gate-env-contract.sh` C1 diffs driver exports against the registry; adding entries cannot make it fail. C3 asserts the shell and Python lists agree (they are generated from one registry).

## Plan (smallest bet)

1. Add two `SCRUB` entries to `HARNESS_ENV` in `utils/py/gate_env.py`: `CLAUDE_AUTH_MODE` and `LANE_MAX_ATTEMPTS`, each with a MEASURED reason string that states why the booking path is unaffected, and add the same two names to the `GATE_SCRUBBED_ENV` literal in `utils/py/marathon_drive.py` (lockstep copy required by C3d). `validate.sh` and `ci-local.sh` (both source `gate-env.sh`) pick up the registry with no further edit. Also correct the stale docstring claim at `gate_env.py:166-167` ("delegates here") to say the driver keeps a pinned literal.
2. Verification, no new tests (AGENTS.md "No new tests", GH-831). The ten issue suites are `claude-turn, gh308-turn-shim-parity, gh432-failed-turn-persist, gh409-claim-leak, archive-commit, relay-artifact-file, relay-turn-timeout, worktree-isolation, gh280-jog-marathon-adapter, jog-queue`. Direct `bash test/<suite>.sh` bypasses `gate-env.sh` (`test/_setup.sh` does not scrub), so run them THROUGH the gate boundary: `env CLAUDE_AUTH_MODE=subscription LANE_MAX_ATTEMPTS=3 bash -c '. relay-automation/gate-env.sh && bash test/<suite>.sh'`, on unfixed `origin/development` (control, expect the 9 reds) and on the fix (expect green). Also run `gh441-gate-env-contract` (C3d), `gh307-gate-env-scrub`, `gh217-gate-env-plan-outside`, `lane-attempt-cap`, and probe `marathon_drive._gate_env()` for both names. Record commands, output and a `provenance.jsonl` under `TESTS-RESULTS/2026-11-30+GH-1734/` (AGENTS.md:123,170).
3. Smoke: (main) the full gate in step 4 plus the gh280 suite through the boundary under the leaked env (gh280 is in no Tier-2 subsystem, so `--subsystem small` would not exercise `LANE_MAX_ATTEMPTS`); (adjacent) `gate_receipt.py attempt-start` with `LANE_MAX_ATTEMPTS=3` still books against cap 3 (override still reaches booking).
4. Full gate from a disposable clone via the installed hook, run with the leaked variables absent from the command environment (our own run must not depend on the fix).

## Non-goals and deviations from the issue text

- Issue items 2 (Jog refusal naming failing suites) and 3 (gh280 reading the cap from a helper) are not done here. The operator scoped this change to scrubbing the caller environment; item 1 is the issue's own "smallest fix". Items 2 and 3 are a separate follow-up (listed for the operator, not built).
- The issue suggests scrubbing `CLAUDE_MODEL` "and other builder knobs". Only variables measured to change a gate verdict are added. `CLAUDE_MODEL` and `ANTHROPIC_API_KEY` are probed in step 2; they are added only if the probe shows a flip.
- The issue proposes the scrub in `githooks/pre-push` or `validate.sh`. The registry is that same code path (sourced by `validate.sh`), so this extends it instead of adding a second list, which is exactly what GH-441 forbids.
- Not touched: `RELAY_DRIVER_LOCKED`, GH-1736 / PR #1741 scope.

## Alternatives rejected

- `env -u ...` in `githooks/pre-push`: a second list that drifts from the registry (GH-441), and it would miss direct `validate.sh`, `ci-local.sh` and `marathon_drive` callers.
- Unsetting inside `jog_run._jog_publish_under_attempt`: would defeat the operator's cap override at booking.

## Rollback

Delete the two names from `gate_env.py` and `marathon_drive.py` (and the docstring tweak); nothing else changes.

## Acceptance

- Leaked env (`CLAUDE_AUTH_MODE=subscription LANE_MAX_ATTEMPTS=3`) on the ten issue suites: all green after the fix; the same command on unfixed `origin/development` shows the red (control).
- `attempt-start` under `LANE_MAX_ATTEMPTS=3` books against cap 3 after the fix.
- Existing registry suites green.
