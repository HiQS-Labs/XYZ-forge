# GH-1924 Fixed Anonymized Synthetic Fix-Delta Fixtures

These three synthetic fix-delta fixtures are completely anonymized (no private repository names, paths, PR/issue numbers, or code identifiers). They serve as the fixed inputs for the pre-fix vs post-fix instruction walkthrough in `SUMMARY.md`.

---

## Delta A — Main Path (Consumer Repo with Named-Test Policy; Entry via `/review-pr-xyz`)

- **Target-repo test policy:** Consumer repository permitting/requiring named unit tests for new behavior (requires by-name listing/approval for new tests in PR description).
- **Review context:** Re-review / delta verification after remediation of a Round 1 security-hardening finding.
- **Remediation diff summary:**
  - Fixes the Round 1 validation finding.
  - Introduces **two new behaviors** during remediation:
    1. **Behavior A1 (parameter passthrough):** forwards a validated options mapping through both the `dry_run()` preview path and the live `run_job()` execution path.
    2. **Behavior A2 (`str`/`bytes` input refusal):** rejects raw `str` or `bytes` payloads at an adapter entry point before coercion.
- **Test diff & author remediation comment:**
  - Adds one assertion for Behavior A1 inside an existing unrelated test (`test_default_config_runs`).
  - Adds no test assertion for Behavior A2.
  - Author remediation comment states: `"Addressed Round 1 finding; 0 net-new test functions."`
- **Simulated mutation-to-red outcomes on the synthetic diff:**
  - Deliberately breaking Behavior A1 (dropping passthrough to `run_job`) fails only `test_default_config_runs` (an unrelated test named for default config execution), with no test named for the passthrough behavior.
  - Deliberately breaking Behavior A2 (accepting `str`/`bytes`) leaves the entire test suite **GREEN** (0 failures).

---

## Delta B — Adjacent Path 1 (Forge GH-831 No-New-Tests Policy; Entry via `/review-pr-xyz`)

- **Target-repo test policy:** Repository that forbids new tests (`AGENTS.md` *No new tests*, GH-831).
- **Review context:** Re-review after remediation of a Round 1 finding.
- **Remediation diff summary:**
  - Adds **one new behavior** (`Behavior B1`: a guard branch rejecting empty state before a write) where no existing registered suite covers that specific branch.
- **Test diff & author remediation evidence:**
  - Adds **0 new test files** (complying with GH-831).
  - Commits a manual red-control receipt under `TESTS-RESULTS/<date>+GH-XXXX/SUMMARY.md` showing the deliberate break of `Behavior B1` returning exit `1` and the unmutated guard returning exit `0`.

---

## Delta C — Adjacent Path 2 (Ordinary Round-2 Relay Re-Review; Entry via `/relay` Mode 2 / Template)

- **Target-repo test policy:** Driven relay worktree (`relay-automation/relay-turn-lib.sh` forbids running `validate.sh`, `test/*.sh`, or `pytest` inside the relay worktree) on a consumer repo whose test policy permits/requires named tests.
- **Review context:** Ordinary **Round 2** Reviewer turn (NOT the 4th-review `## Final verification allowance`).
- **Producer Round 2 remediation block:**
  - Fixes Round 1 finding by introducing **one new behavior** (`Behavior C1`: adapter forwarding of an explicit timeout parameter).
  - Claims `"Fixed finding; 0 net-new tests"` and supplies no named test and no recorded red-control result for `Behavior C1`.
