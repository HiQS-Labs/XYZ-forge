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
      "type": "command",
      "cmd": "python3 -I -B -c 'import os, subprocess, sys, tempfile\n# pytest is made unavailable: every python3 on PATH exits 1, and HOME has no gate venv.\nwith tempfile.TemporaryDirectory() as d:\n    shim = os.path.join(d, \"python3\")\n    with open(shim, \"w\") as f:\n        f.write(\"#!/bin/sh\\nexit 1\\n\")\n    os.chmod(shim, 0o755)\n    env = dict(os.environ, PATH=d + os.pathsep + os.environ.get(\"PATH\", \"\"), HOME=d)\n    r = subprocess.run([\"bash\", \"test/skills-army-hq.sh\"], env=env, capture_output=True, text=True)\nout = r.stdout + r.stderr\nran = \" passed\" in out and \"SKIPPED\" not in out\n# The defect is success without pytest having run. A nonzero exit is fail-closed. A run that\n# found another healthy interpreter and passed is also acceptable.\nsys.exit(1 if (r.returncode == 0 and not ran) else 0)'",
      "expect_nonzero": true
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl"
    }
  ],
  "artifacts": [
    "test/skills-army-hq.sh",
    "TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl"
  ],
  "remediation": {
    "source": "issue#1623",
    "criteria": "test/skills-army-hq.sh must not report success when python3 cannot import pytest and test/test_deploy_skills.py never runs; fail or report an environment fault the way the pre-push hook does, using existing coverage only (GH-831)."
  },
  "lanes": {
    "agy_safe": [
      "test/skills-army-hq.sh",
      "TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl"
    ],
    "orchestrator_only": []
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `test/skills-army-hq.sh` `TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/ci-route.sh` `test/_setup.sh` |

## Phase 1

- [ ] Edit test/skills-army-hq.sh lines 10-14: when pytest is not importable, fail closed — print an environment-fault line naming the interpreter (pre-push wording: 'A gate that cannot run is not a gate that passed') and exit nonzero; optionally try the GH-1627 gate venv interpreter (~/.cache/xyz-forge-test-venv/bin/python3) first and fail only if neither interpreter can import pytest. The happy path may select a different interpreter. What must not change is that pytest runs when it is importable.
- [ ] Update the stale line-11 comment citing the GH-251 named-skip convention to state the fail-closed behavior.
- [ ] Witness receipt (required): TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl records the fail-closed check as JSON records; its last line is a JSON record whose "result" is "PASS". The contract's command probe is the same check: with every python3 on PATH unable to import pytest and a HOME with no gate venv, it fails only when the wrapper exits 0 without pytest having run. A nonzero exit is fail-closed. A wrapper that finds another healthy interpreter and passes also reads fixed. Baseline reading: the wrapper prints SKIPPED and exits 0. Done means the gate passes on the healthy interpreter and this receipt exists with a PASS record. The gate alone does not prove the change: it runs where pytest imports (GH-831: no new suite).
- [ ] Happy path: run bash test/skills-army-hq.sh on the healthy interpreter and witness the pytest suite execute and pass.
- [ ] Run bash test/gh251-validate-pytest-skip.sh to confirm the validate.sh pytest-absence contract is unchanged (its absent-pytest case exercises validate.sh's refusal, not the wrapper branch).
