---
gh_issue: 1623
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1623
title: "test/skills-army-hq.sh passes without running anything when python3 cannot import pytest"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: test-gate owner (validate.sh/githooks)
doc_type: bugfix
effort: 1
complexity: 1
risk: 2
phases: 1
ratings_provisional: true
goal: "Make test/skills-army-hq.sh fail or report an environment fault, as the pre-push hook does, when python3 cannot import pytest, so the gate cannot go green while test/test_deploy_skills.py never runs."
rating: "pri/sev/appeal/effort 50/55/50/85 · calc 240"
rating_ovr:
is_manual_override: false
---

# GH-1623 · skills-army-hq wrapper false pass

## Status

| What was just completed | What's next |
|---|---|
| Read-only research at the baseline commit: defect confirmed in test/skills-army-hq.sh lines 10-14; false pass reproduced cheaply by running the wrapper's verbatim guard lines under a python3 -I -S shim (no site-packages) — SKIPPED line printed, exit 0, pytest body never run; scoped the blast radius (validate.sh's upfront probe already exits 3 on absent pytest, so only direct invocation, e.g. the #1315 contract gate, is exposed); confirmed no commit, PR, or existing suite pins the exit-0 skip. | Builder edits the guard to fail closed (optionally trying the GH-1627 gate venv interpreter first), witnesses the no-pytest red control and the healthy happy path, and retains receipts under TESTS-RESULTS with provenance.jsonl. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1623.md`.

### Current behavior and boundaries

**test/skills-army-hq.sh:10-14** (baseline `85b517e9`):
```bash
if ! python3 -c "import pytest" >/dev/null 2>&1; then
  # gh251 convention: a named skip, never a silent green.
  echo "  SKIPPED: python:test_deploy_skills.py (pytest not importable — install it to cover skills/3-weekly/skills-army-hq)"
  exit 0
fi
```
Direct invocation on a python3 without pytest prints the skip line and exits 0; `test/test_deploy_skills.py` never runs. The wrapper is registered in validate.sh's TESTS (line 548, GH-487) and is the named gate of the GH-1315 contract (`Gate: bash test/skills-army-hq.sh`). The full gate itself is already fail-closed: validate.sh's upfront probe reports `ENVIRONMENT FAULT ... missing modules: pytest` and exits 3 before any suite (GH-732/GH-1627), so the false pass is reachable only via direct invocation. Reproduced read-only at the baseline: the verbatim guard lines run under the same python3 with `-I -S` (site-packages off, `import pytest` fails) print SKIPPED and exit 0. Probe on baseline: `grep -nE '^\s*exit 0\s*$' test/skills-army-hq.sh` matches line 13 only.

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] test/skills-army-hq.sh no longer passes without running anything when python3 cannot import pytest (issue title inverted).
- [ ] When pytest is unavailable, the wrapper fails or reports an environment fault the way the pre-push hook does, instead of printing a skip line and exiting 0.
- [ ] Alternatively, the wrapper uses the interpreter the gate already resolved (GH-1627 venv) before failing.
- [ ] When pytest is importable, the wrapper still runs python3 -m pytest test/test_deploy_skills.py (happy path unchanged).
- [ ] Verification uses existing coverage or a retained manual check with provenance.jsonl — no new test suite or gate (GH-831).

## PRS

Ledger selection `rmi-01M94HG51PFJA15GMGJ8J3JAP1` · rated **50/55/50/85** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash test/skills-army-hq.sh",
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "test/skills-army-hq.sh",
      "pattern": "^\\s*exit 0\\s*$"
    }
  ],
  "artifacts": [
    "test/skills-army-hq.sh"
  ],
  "remediation": {
    "source": "issue#1623",
    "criteria": "test/skills-army-hq.sh must not report success when python3 cannot import pytest and test/test_deploy_skills.py never runs; fail or report an environment fault the way the pre-push hook does, using existing coverage only (GH-831)."
  },
  "lanes": {
    "agy_safe": [
      "test/skills-army-hq.sh"
    ],
    "orchestrator_only": []
  }
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Phase 1

- [ ] Edit test/skills-army-hq.sh lines 10-14: when pytest is not importable, fail closed — print an environment-fault line naming the interpreter (pre-push wording: 'A gate that cannot run is not a gate that passed') and exit nonzero; optionally try the GH-1627 gate venv interpreter (~/.cache/xyz-forge-test-venv/bin/python3) first and fail only if neither interpreter can import pytest. Keep line 15 (exec python3 -m pytest "$PYTEST_FILE") unchanged.
- [ ] Update the stale line-11 comment citing the GH-251 named-skip convention to state the fail-closed behavior.
- [ ] Red control (manual, GH-831): rerun the guard with a python3 that cannot import pytest (same interpreter with -I -S) and witness a nonzero exit; today it prints SKIPPED and exits 0. Retain the transcript under TESTS-RESULTS/2026-12-05+GH-1623/ with provenance.jsonl.
- [ ] Happy path: run bash test/skills-army-hq.sh on the healthy interpreter and witness the pytest suite execute and pass.
- [ ] Run bash test/gh251-validate-pytest-skip.sh to confirm the validate.sh pytest-absence contract is unchanged (its absent-pytest case exercises validate.sh's refusal, not the wrapper branch).
