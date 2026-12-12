---
gh_issue: 1665
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1665
title: "Parse the last acceptance-deviation reason delimiter"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-11-29
updated: 2026-11-29
owner: Swarm-Preflight-owner
doc_type: bugfix
effort: 1
complexity: 1
risk: 2
phases: 1
goal: "Reconcile a criterion containing the reason marker while continuing to reject reasonless declarations."
---

# GH-1665 · Parse the last acceptance-deviation reason delimiter

## Status

| What was just completed | What's next |
|---|---|
| Grounded the capture and checked the proposed scope against the live issue. | Review and land the Conveyor preparation, then have Jog revalidate before any execution pickup. |

## Recon Map

Prepared against `origin/development` at `b257020386632a82638351bd5fa300d858219b08`. The indexed primary was at `e22fd2374b54af062cfc661f9eaa65d22aa85fba`. Its graph supplied leads, with exact source and test ranges read in the disposable clone. Selection was bounded to three open issues and one read-only research attempt, with a deadline of 21:06:39 UTC on 2026-11-29. Implementation starts with the named subsystem owner after pickup.

### Current behavior and boundaries

- `utils/py/swarm_preflight.py:670–735` collects deviation lines and tries to use the last reason marker. The end-anchored greedy suffix at lines 710–717 consumes the rest after the first marker, so the iterator never reaches the last one.
- `utils/py/swarm_preflight.py:1008–1086` parses issue and capture criteria, then reconciles declared differences. It receives a truncated criterion and leaves the actual dropped checkbox unresolved. The packet's acceptance check around lines 1773–1845 blocks preparation when the result is `diverged`. After the parser fix the same packet can be retried. No persisted format changes are needed. Reverting the parser simply restores the old refusal.
- The retained GH-1646 review reproduced it independently of plain-bullet support. `test/gh400-acceptance-fidelity.sh:201–252` already covers valid, reasonless and wrong-criterion declarations. The Preflight command calls fidelity in memory, without GitHub or file writes, and stays unfixed until the exact example matches with one deviation. Process or import errors also fail the predicate. The full suite is a separate candidate check.

Use issue criterion `Render — reason: help` and capture declaration `- [dropped] Render — reason: help — reason: follow-up`.

## Acceptance

- [ ] The declaration above reconciles as `match` with one declared deviation.
- [ ] A declaration with no `— reason:` still diverges.
- [ ] Covered by a case in the existing `test/gh400-acceptance-fidelity.sh` (no new suite, GH-831).

### Verification and scope

Check that the remaining differences and problems are empty on the candidate and retain the existing reasonless negative control. Preserve the supported em dash, double hyphen and single hyphen markers and matching rules for changed and added declarations. Keep the change in deviation parsing and the specified existing suite. Existing `[changed]` arrow reconciliation and acceptance list parsing stay within existing semantics. No unresolved design prerequisite.

### Rating rationale

Priority 68 and severity 62 reflect a deterministic false refusal for captures using this text pattern, with a narrower affected workflow than the other two items. Appeal is neutral 50. Cheapness 94 reflects a localized parser correction and an existing suite. GitHub title/body searches for acceptance fidelity in Nov 16–29 versus Nov 02–15 found a single matching delimiter incident, with #1646 and #1666 as separate parser defects, and no same-delimiter witness in the earlier results. Unindexed issue text and usage frequency remain unknown.

## Evidence identities

- `utils/py/swarm_preflight.py` · Git blob `62c170d75b7301959f49ec2456b4fea43cb28166` · SHA-256 `af2d319816d31c69c9126607fa6c819a645c0f0154ff0e6bbd97b2b9eb66ea74`
- `test/gh400-acceptance-fidelity.sh` · Git blob `ae29e31a0fbb229da7bb31fe7794d8c432715730` · SHA-256 `09e221ea8abac0ef4d78c32a67b59752955a058ea2672f48b9dec51fc6495658`
- `relay-system/2026-11-27/gh1646-final-qa.md` · Git blob `7d3440ec00435bf523d96388502b68ee5b351dde` · SHA-256 `0259c670c1dc1e2f805d75d5466b651e548aa7ac0ca3ebd21e0f680dd4516e7d`
- `TESTS-RESULTS/2026-11-27+GH-1646/provenance.jsonl` · Git blob `181e1dc6d5e44348f051c4bc8310cf6aaccb5be5` · SHA-256 `c0f9574922b0e383c6462399a20af6dafc07d33ea7ba10242d2f49735520048c`

## PRS

Ledger selection `rmi-01M8MHVDNVJ90RPJM3ZG98KAT4` · rated **68/62/50/94** · no override.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "b257020386632a82638351bd5fa300d858219b08",
  "gate": "bash test/gh400-acceptance-fidelity.sh",
  "fix_probes": [
    {
      "type": "command",
      "cmd": "env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=utils/py python3 -c 'from unittest.mock import mock_open, patch\nfrom swarm_preflight import check_acceptance_fidelity\nwith patch('\"'\"'builtins.open'\"'\"', mock_open(read_data='\"'\"'## Acceptance\\n\\n## Acceptance — deviations from the issue\\n- [dropped] Render — reason: help — reason: follow-up\\n'\"'\"')):\n    result = check_acceptance_fidelity('\"'\"'capture.md'\"'\"', 1665, '\"'\"'.'\"'\"', issue_details={'\"'\"'body'\"'\"': '\"'\"'## Acceptance\\n- [ ] Render — reason: help\\n'\"'\"'})\nraise SystemExit(0 if result['\"'\"'status'\"'\"'] == '\"'\"'match'\"'\"' and result['\"'\"'declared'\"'\"'] == 1 else 1)\n'",
      "expect_nonzero": true
    }
  ],
  "artifacts": [
    "utils/py/swarm_preflight.py",
    "test/gh400-acceptance-fidelity.sh"
  ],
  "remediation": {
    "source": "https://github.com/HiQS-Labs/XYZ-forge/issues/1665",
    "criteria": "The exact checkbox/declaration pair in issue #1665 produces match with one declared deviation and no unresolved differences. A declaration without a reason still diverges. Witness red before the fix and green in the existing acceptance-fidelity suite."
  }
}
```

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | none |
| Declared, orchestrator_only | none |
| Declared, builder lane | `utils/py/swarm_preflight.py` `test/gh400-acceptance-fidelity.sh` |
| Added by preflight, not approved | `test/gh280-jog-marathon-adapter.sh` `test/gh343-gate-program-target-root.sh` `test/gh386-turn-budget-honesty.sh` `test/gh399-packet-acceptance-continuation.sh` `test/gh400-source-url.sh` `test/gh418-issue-state-frozen.sh` `test/gh422-backfill-source-url.sh` `test/gh425-source-url-slug.sh` `test/gh557-unknown-blocks-manifest.sh` `test/gh642-consumer-fruit.sh` `test/test_python_layer.py` `test/_setup.sh` |


## Merge evidence

- PR #1721 merged 2026-11-29 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1860 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
