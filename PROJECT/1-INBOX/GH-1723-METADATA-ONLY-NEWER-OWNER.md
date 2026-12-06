---
gh_issue: 1723
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1723
title: "wave_reconcile: metadata-only newer owner PR leaves a missing issue in reconciled_issues"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: reconciler/release-system maintainer (utils/py/wave_reconcile.py owner)
doc_type: bugfix
effort: 2
complexity: 3
risk: 3
phases: 1
ratings_provisional: true
goal: "Ensure an issue enters reconciled_issues only when the current run owns or processes it, so a metadata-only newer owner PR cannot leave a confirmed-missing issue there and trip marathon-plan exit 6."
rating: "pri/sev/appeal/effort 55/60/50/65 · calc 230"
rating_ovr:
is_manual_override: false
---

# GH-1723 · metadata-only newer owner

## Status

| What was just completed | What's next |
|---|---|
| Read-only research at 85b517e965002bab422dd7e95579fedb06564024: confirmed wave_reconcile.py:2963 adds all linked issues to reconciled_issues before the per-issue ownership guard (2974-2977) which continue-skips the issue-state lookup (2979) for issues owned by a newer PR that is in metadata but not in the work list (unreconciled_prs:1580-1582 receipted PRs, GH-740 --only-receipted deferral at 2940-2949); confirmed handle_marathon_plan_result (1965-1973) then attributes planner drift naming that issue to this run and dies with exit 6; confirmed the existing gh421 suite (test_older_catch_up_closer_cannot_restore_confirmed_missing_issue, line 479) covers only the newer-owner-as-explicit-landing case; both baseline fix probes fired bug-present. | Parent authors the capture; a builder ownership-gates the reconciled_issues.update at wave_reconcile.py:2963 (identical behavior when issue_owners is empty) and adds a metadata-only-newer-owner regression to the existing test/gh421-auto-wave-reconcile.sh with a witnessed red control. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1723.md`.

### Current behavior and boundaries

**Defect confirmed at `85b517e` (SWEEP).** `utils/py/wave_reconcile.py:2963` — `reconciled_issues.update(set(linked_issues) - confirmed_missing_issues)` — adds every linked issue of the landing **before** the per-issue ownership guard at `:2974-2977`, which `continue`s for any issue whose `issue_owners` entry names a different landing, skipping `:2979` `fetch_issue_state` — so the NOT_FOUND branch at `:2980-2981` never adds the issue to `confirmed_missing_issues` or discards it from `reconciled_issues`. `issue_owners` (`:2920-2928`, built only under `--catch-up --qualify`) is constructed from **all** of `metadata`, and metadata deliberately holds PRs absent from the work list: `unreconciled_prs:1580-1582` records every merged development PR but returns only unreceipted ones as landings, the GH-740 `--only-receipted` block (`:2940-2949`) drops deferred landings while keeping metadata, and `catch_up_prs:1693-1694` records every timeline candidate. Result: for an older batch PR closing a missing issue plus an active one, the missing issue stays in `reconciled_issues`, `handle_marathon_plan_result` (`:1965-1973`) intersects planner findings with that set and `die(..., code=6)` on overlap — the run rolls back. Exposure window is `--catch-up --qualify` runs only. Existing coverage: `test/gh421-auto-wave-reconcile.sh` `test_older_catch_up_closer_cannot_restore_confirmed_missing_issue` (`:479`) covers the newer owner present as an explicit `--pr` landing; the metadata-only variant is uncovered. Baseline probes: grep_present fires at `wave_reconcile.py:2963`; regression marker `[Mm]etadata[-_ ]only|GH-1723` absent from the gh421 suite (0 matches). Issue reports live repros on `0d1385078793` and `721e4d2cfc9` (PR #1720).

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] Only add an issue to reconciled_issues when the current run actually owns / processes it (issue Expected wording)
- [ ] A metadata-only newer owner cannot leave a skipped issue in reconciled_issues (issue Expected wording)
- [ ] A GH-421 regression covering a metadata-only newer owner exists in the existing test/gh421-auto-wave-reconcile.sh (issue Expected wording)
- [ ] marathon-plan can no longer attribute the confirmed-missing issue to the current run, so no exit-6 rollback of the active issue's lifecycle write is caused by it (issue Observed wording)

## PRS

Ledger selection `rmi-01M94J38QN1JKPB7TGMQ8RNYVP` · rated **55/60/50/65** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash test/gh421-auto-wave-reconcile.sh",
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "utils/py/wave_reconcile.py",
      "pattern": "reconciled_issues\\.update\\(set\\(linked_issues\\) - confirmed_missing_issues\\)"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1723/provenance.jsonl"
    }
  ],
  "artifacts": [
    "utils/py/wave_reconcile.py",
    "test/gh421-auto-wave-reconcile.sh",
    "CHANGELOG.md",
    "TESTS-RESULTS/2026-12-05+GH-1723/provenance.jsonl"
  ],
  "remediation": {
    "source": "issue#1723",
    "criteria": "An issue is added to reconciled_issues only when the current run owns/processes it; a metadata-only newer owner cannot leave a skipped missing issue in reconciled_issues; a GH-421 regression covers a metadata-only newer owner (existing suite only, GH-831)."
  },
  "lanes": {
    "agy_safe": [
      "utils/py/wave_reconcile.py",
      "test/gh421-auto-wave-reconcile.sh"
    ],
    "orchestrator_only": [
      "CHANGELOG.md",
      "TESTS-RESULTS/2026-12-05+GH-1723/provenance.jsonl"
    ]
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1723/provenance.jsonl"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `utils/py/wave_reconcile.py` `test/gh421-auto-wave-reconcile.sh` |
| Declared, orchestrator_only | `CHANGELOG.md` `TESTS-RESULTS/2026-12-05+GH-1723/provenance.jsonl` |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/gh168-wave-reconcile-scope.sh` `test/gh202-wave-reconcile-issue-state.sh` `test/gh232-wave-reconcile-multiphase.sh` `test/gh267-express-skill.sh` `test/gh280-jog-marathon-adapter.sh` `test/gh358-wave-reconcile-vendored-paths.sh` `test/gh429-wave-reconcile-vendored-observe.sh` `test/gh496-phase2-reconciliation-views.sh` `test/gh567-roadmap-dashboard-retired.sh` `test/gh568-releases-md-retired.sh` `test/gh693-lessons-learned-advisory.sh` `test/marathon-plan.sh` `test/meter-release.sh` `test/pdda-changelog.sh` `test/wave-reconcile.sh` `test/baselines/gh678-pulse2/baseline-gh425.log` `test/_setup.sh` `test/lib/fixture-guard.sh` |

## Phase 1

- [ ] In utils/py/wave_reconcile.py, gate the reconciled_issues.update at line 2963 on ownership: exclude issues whose issue_owners entry names a landing other than the one being processed, so only issues the current run owns or processes enter reconciled_issues; behavior must be byte-identical when issue_owners is empty (plain --pr runs)
- [ ] Keep the owner guard's 'retaining this landing's qualification' log, single-lookup count, and confirmed_missing behavior for owned landings unchanged — test_older_catch_up_closer_cannot_restore_confirmed_missing_issue (test/gh421-auto-wave-reconcile.sh:479) must stay green
- [ ] Add a regression to the EXISTING test/gh421-auto-wave-reconcile.sh (not a new file, GH-831), modeled on the line-479 test but with the newer owner PR metadata-only: discover returns ['4002'] only, argv without --pr 4004, planner finding names #3003; expect the planner reconciled set to exclude #3003, reconciliation kept, no rollback
- [ ] Witness a red control for the new regression against the pre-fix wave_reconcile.py (exit 6 with #3003 attributed) and retain it as TESTS-RESULTS/2026-12-05+GH-1723/provenance.jsonl (orchestrator-owned; it records a suite run)
- [ ] Keep test/gh168-wave-reconcile-scope.sh green: planner drift attributable to this run stays fatal (exit 6), pre-existing unrelated drift stays non-fatal (negative control, lines 134-139)
- [ ] Verify the --force-promote mention path (action_issues, wave_reconcile.py:2966-2971) is not silently narrowed by the fix
- [ ] No new test files or gates (GH-831); wave_reconcile.py is not a frozen twin (no trailer needed); run gates only in a disposable full clone (GH-564), never sandboxed
- [ ] Record the bet in CHANGELOG.md per PROJECT/PDDA.md: catch-up reconciliation exit-6 attribution behavior changes
- [ ] The wording probe that asked for the words metadata-only is gone: a case named for the regression could satisfy it without exercising the defect. The gate test/gh421-auto-wave-reconcile.sh and the retained red control are the proof. Plan QA and the final QA judge the case names the doc and test carry.
