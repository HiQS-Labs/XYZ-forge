---
gh_issue: 1631
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1631
title: "ci-local.sh runs python3 -m pytest without the gate toolchain probe or GH-1627 venv selection"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: gate/toolchain maintainer (validate.sh and ci-local.sh owner)
doc_type: bugfix
effort: 2
complexity: 2
risk: 2
phases: 1
ratings_provisional: true
goal: "Give ci-local.sh the same python3 toolchain probe and GH-1627 venv selection validate.sh has, as one shared implementation, before ci-local.sh calls Python."
rating: "pri/sev/appeal/effort 45/50/50/75 · calc 220"
rating_ovr:
is_manual_override: false
---

# GH-1631 · ci-local toolchain probe

## Status

| What was just completed | What's next |
|---|---|
| Read-only research at 85b517e965002bab422dd7e95579fedb06564024: confirmed ci-local.sh:325 calls python3 -m pytest and ci-local.sh:115 calls gate_receipt.py with no probe or venv selection; confirmed validate.sh:1035-1066 holds the only copy of _xyz_python_probe + GH-1627 venv selection and no shared helper exists; identified relay-automation/gate-env.sh (sourced by both scripts before their first Python call) as the shared home; baseline fix probes fired. | Parent authors the capture; a builder moves the probe+selection into gate-env.sh, points validate.sh at it, and calls it in ci-local.sh before line 115, keeping gh251-pinned messages verbatim. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1631.md`.

### Current behavior and boundaries

**Defect confirmed at `85b517e` (SWEEP).** `ci-local.sh:325` — `if python3 -m pytest "$HERE/test/test_python_layer.py"; then` — runs PATH's python3 with no toolchain probe, inside `validate_suite()` (the qualifying-run Python lane, invoked at line 406). `ci-local.sh:115` — `python3 "$HERE/utils/py/gate_receipt.py" admit ... || exit 2` — is the first unprobed Python call in every mode. Meanwhile `validate.sh:1035-1066` defines `_xyz_python_probe()` (>= 3.10 + yaml/pytest/requests/mypy) and the GH-1627 fallback that prepends `$HOME/.cache/xyz-forge-test-venv/bin` to PATH when PATH python3 fails. grep for `_xyz_python_probe|xyz-forge-test-venv` shows the probe exists ONLY in validate.sh (plus its pinning suite test/gh251-validate-pytest-skip.sh and TESTS-RESULTS artifacts) — no shared helper to call. On a Mac whose python3 lacks the gate modules, the full ci-local run fails its Python lane where validate.sh would select the venv and pass. Precision note: the issue names `--fast`, but in `--fast` mode `validate_suite` is skipped (line 399); the pytest call runs in full (qualifying) mode. The venv-selecting `validate.sh --list` child at line 374 cannot export PATH back (ci-local.sh:69-71 says so itself). Natural fix shape: move the probe+selection into `relay-automation/gate-env.sh` (already sourced by validate.sh:48 and ci-local.sh:72 before any Python call; not a frozen twin; edits need no GH-551 exception), have validate.sh use it, and call it in ci-local.sh before line 115 — the issue's 'sharing one implementation with validate.sh'. Existing suites only (GH-831).

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] ci-local.sh runs the same probe and selection as validate.sh (python3 version >= 3.10 with yaml/pytest/requests/mypy) before it calls Python
- [ ] The probe and selection share one implementation with validate.sh (no second inline copy)
- [ ] On a Mac where python3 on PATH fails the probe, ci-local.sh selects ~/.cache/xyz-forge-test-venv when it passes the same probe, instead of failing the Python lane
- [ ] Existing suites only (GH-831): no new test suite or gate; behavior pinned by test/gh251-validate-pytest-skip.sh and test/gh365-runner-envelope.sh stays green

## PRS

Ledger selection `rmi-01M94HTTEAGT95DB7HSX117GRA` · rated **45/50/50/75** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash test/gh251-validate-pytest-skip.sh",
  "fix_probes": [
    {
      "type": "grep_absent",
      "path": "ci-local.sh",
      "pattern": "python_probe|xyz-forge-test-venv"
    },
    {
      "type": "grep_absent",
      "path": "relay-automation/gate-env.sh",
      "pattern": "python_probe|xyz-forge-test-venv"
    }
  ],
  "artifacts": [
    "ci-local.sh",
    "relay-automation/gate-env.sh",
    "validate.sh"
  ],
  "remediation": {
    "source": "issue#1631",
    "criteria": "ci-local.sh runs the same toolchain probe and GH-1627 venv selection as validate.sh, sharing one implementation, before it calls Python; existing suites only (GH-831)."
  },
  "lanes": {
    "agy_safe": [
      "ci-local.sh",
      "relay-automation/gate-env.sh"
    ],
    "orchestrator_only": [
      "validate.sh"
    ]
  }
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Phase 1

- [ ] Move _xyz_python_probe() and the GH-1627 venv-selection block out of validate.sh:1035-1066 into relay-automation/gate-env.sh, preserving the exact ENVIRONMENT FAULT message and venv rerun hint that test/gh251-validate-pytest-skip.sh pins (lines 65, 83, 85)
- [ ] Replace validate.sh's inline block with use of the shared implementation; behavior (probe, selection, exit 3) must be unchanged
- [ ] In ci-local.sh, invoke the shared probe+selection before its first Python call at line 115, so lines 115, 226 and 325 all run under the selected interpreter
- [ ] Keep the pytest lane intact: test/gh365-runner-envelope.sh B8 pins `pytest "$HERE/test/test_python_layer.py"` inside the qualifying loop
- [ ] Do not alter gate-env.sh's scrub registry behavior (test/gh441-gate-env-contract.sh, test/gh307-gate-env-scrub.sh pin it); add the probe alongside the scrub, not inside it
- [ ] No new test files or gates (GH-831); verify with the existing suites in a disposable full clone (GH-564)
- [ ] Fix probes read: ci-local.sh and relay-automation/gate-env.sh must each contain a python_probe/venv marker after the fix (grep_absent probes now clean)
