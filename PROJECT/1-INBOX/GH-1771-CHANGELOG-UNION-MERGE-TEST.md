---
gh_issue: 1771
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1771
title: "GH-1771: disposable-repo test of CHANGELOG.md merge=union; record the result; rule change awaits maintainer"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: merge-cleanup owner
doc_type: documentation
effort: 3
complexity: 2
risk: 2
phases: 1
ratings_provisional: true
goal: "Produce a recorded disposable-repo test result for CHANGELOG.md merge=union covering the red control, the local merge path and B1's interaction, without changing the rule. The hosted GitHub leg is not authorized by this capture."
rating: "pri/sev/appeal/effort 40/40/50/70 · calc 200"
rating_ovr:
is_manual_override: false
---

# GH-1771 · union-merge test

## Status

| What was just completed | What's next |
|---|---|
| Research only: verified .gitattributes carries no CHANGELOG merge rule (only releases.db and harnesses.db attributes), extracted the PDDA newest-first append-only contract and B1's non-empty-unmerged-set precondition, grounded union-driver semantics in gitattributes(5) (built-in driver, arbitrary added-line order), found in-repo prior art on union's silent-wrongness (GH-54 / 2026-08-19 boundary review), and scoped a contract for the recorded test only; the experiment was not run. | A lane runs the offline legs of the disposable-repo experiment (red control, local merge, B1) and commits SUMMARY.md, local-merge-trial.log and provenance.jsonl under TESTS-RESULTS/2026-12-05+GH-1771/ on its own branch in this repository, where every lane's work is committed. The hosted GitHub leg is not authorized. Nothing from the experiment goes to any remote: no push, PR or merge of the disposable repo without the operator's explicit per-run authorization naming that remote. The lane stops with the local receipts. Done only with a witnessed hosted result or the operator's recorded acceptance of the local-only result. Adoption of the .gitattributes rule waits on the LTVera maintainers' decision (the issue's second criterion, declared dropped; a person's call, excluded from this contract). |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1771.md`.

### Current behavior and boundaries

**No CHANGELOG merge rule exists.** `.gitattributes` ends with exactly two rules: `releases.db -diff linguist-generated=true` and `harnesses.db -diff linguist-generated=true`; no `CHANGELOG.md` line. Its comment block (GH-32/#53) already rejected `merge=ours` for `releases.db` after measuring that `ours` is a merge strategy, not a built-in driver, and that auto-resolving derived files is the wrong outcome ("the conflict is a feature"). **The contract the hypothesis collides with:** `PROJECT/PDDA.md` line 1063 calls `CHANGELOG.md` "the canonical, newest-first running log"; line 1075 requires "newest-first, dated sections"; lines 1084-1089 make it append-only. Enforcement is "a nudge, not a gate" (line 1101) — entry ordering is not machine-checked, so a mis-ordered union result would be silent. Under `CHANGELOG_WRITES=branch` (legacy opt-in; express uses it per GH-1530) PR branches author entries, producing exactly the Run E conflicts. **Conflict shape:** new entries prepend at the very top of `CHANGELOG.md` (newest one-line entries sit above the `# Changelog` heading), so two branches appending at the same anchor conflict on the identical anchor. **Union semantics:** gitattributes(5) documents `union` as a built-in merge driver that takes lines from both versions but warns added lines land "in random order" — unlike `ours` it needs no `.git/config`, so the hypothesis is locally plausible, but its output order is merge-direction order, not date order. **B1 interaction:** `skills/2-daily/merge-cleanup/SKILL.md` line 429 fires B1 only when the unmerged set (`git diff --diff-filter=U` + `git ls-files -u`, "required non-empty") is within `{releases.db, releases.sql, LEADERBOARD.md, RELEASES-PREVIEW.html, LEADERBOARD.html, CHANGELOG.md}`; with `union` active the conflict never materializes, `git ls-files -u` is empty, B1 never classifies, and union's hunk-order output replaces B1's deterministic per-key resolution. **Prior art:** the 2026-08-19 boundary review (`relay-system/2026-08-19/releases-merge-boundary-review.md`, lines 97-103 and 157) records that union's clean-looking merges are exactly what makes it dangerous (GH-54 burned it on `releases.sql`). **Both acceptance items open at baseline:** no recorded test result exists (`TESTS-RESULTS/` has no `2026-12-05+GH-1771/`) and the issue has no comments recording a maintainer decision.

## Acceptance

- [ ] A recorded test result (works / does not work / partially) in a disposable repo with two PRs appending different CHANGELOG entries.
- [ ] The hosted GitHub leg is not run by this lane. No push, PR or merge on any remote without the operator's explicit per-run authorization naming that remote. The lane runs the offline legs, records the hosted leg as pending, and stops. The item is done only with a witnessed hosted result or the operator's recorded acceptance of the local-only result.

## Acceptance — deviations from the issue

- [dropped] A decision on whether LTVera's maintainers want the rule in their repo (their call; this issue does not touch LTVera). — reason: This is the LTVera maintainers' decision, not something a lane can deliver. This contract prepares the recorded test only. The operator asks for the decision separately once the test result exists.
- [added]   The hosted GitHub leg is not run by this lane. No push, PR or merge on any remote without the operator's explicit per-run authorization naming that remote. The lane runs the offline legs, records the hosted leg as pending, and stops. The item is done only with a witnessed hosted result or the operator's recorded acceptance of the local-only result. — reason: the issue's test includes a hosted PR path. This capture does not authorize network access, a push, a PR or a merge, and the builder reads the acceptance list, not the Phase 1 plan.

## PRS

Ledger selection `rmi-01M94J6S70NX24K1X7J5JWA5NT` · rated **40/40/50/70** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash utils/pdda/pdda.sh run",
  "fix_probes": [
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1771/SUMMARY.md"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1771/provenance.jsonl"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1771/local-merge-trial.log"
    }
  ],
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1771/SUMMARY.md",
    "TESTS-RESULTS/2026-12-05+GH-1771/provenance.jsonl",
    "TESTS-RESULTS/2026-12-05+GH-1771/local-merge-trial.log"
  ],
  "remediation": {
    "source": "issue#1771",
    "criteria": "A recorded disposable-repo test result (works / does not work / partially) for CHANGELOG.md merge=union: the red control, the local merge and B1's interaction are run offline. The hosted GitHub leg is NOT authorized: a lane does not push, open PRs or merge on any remote without the operator's explicit per-run authorization naming that remote. The lane records the hosted leg as pending. The item is done only with a witnessed hosted result or the operator's recorded acceptance of the local-only result. The .gitattributes rule change stays decision-gated on the LTVera maintainers."
  },
  "lanes": {
    "agy_safe": [
      "TESTS-RESULTS/2026-12-05+GH-1771/SUMMARY.md",
      "TESTS-RESULTS/2026-12-05+GH-1771/provenance.jsonl",
      "TESTS-RESULTS/2026-12-05+GH-1771/local-merge-trial.log"
    ],
    "orchestrator_only": []
  },
  "artifacts": [
    "TESTS-RESULTS/2026-12-05+GH-1771/SUMMARY.md",
    "TESTS-RESULTS/2026-12-05+GH-1771/provenance.jsonl",
    "TESTS-RESULTS/2026-12-05+GH-1771/local-merge-trial.log"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `TESTS-RESULTS/2026-12-05+GH-1771/SUMMARY.md` `TESTS-RESULTS/2026-12-05+GH-1771/provenance.jsonl` `TESTS-RESULTS/2026-12-05+GH-1771/local-merge-trial.log` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | none |

## Phase 1

- [ ] Red control (offline, in an external disposable repo, never a valued clone): init a repo with a CHANGELOG.md, create two branches from one base each prepending a different dated entry at the very top, merge branch 2 into 1 with NO merge attribute -> expect a conflict (reproduces the Run E shape); record commit SHAs and raw output.
- [ ] Local leg (offline): repeat with `CHANGELOG.md merge=union` committed on the base branch (attributes are read from the checked-out tree, so the rule must be on the base before merging); record that `git merge` completes, `git ls-files -u` is empty, both entries are present, and the resulting entry ORDER vs entry dates (newest-first kept or violated).
- [ ] B1 leg (offline): in the same with-attribute setup, run B1's precondition extraction (`git diff --diff-filter=U` plus `git ls-files -u`) and record that it is empty so classification never fires; note union's order against what B1's three-way per-key resolution would produce.
- [ ] GitHub leg (hosted): NOT authorized by this capture. It needs the operator's explicit authorization, given per run, that names the disposable remote and covers four operations: network access, pushing the disposable repo to that remote, opening PRs on it, and merging on it. A builder lane does none of the four without that authorization in the run record.
- [ ] Write TESTS-RESULTS/2026-12-05+GH-1771/SUMMARY.md with a per-leg verdict (works / does not work / partially), dates, disposable-repo SHAs and the entry-order observation; write a nonempty provenance.jsonl citing the run; and commit SUMMARY.md, local-merge-trial.log and provenance.jsonl on the lane's branch (GH-831 manual-check path, GH-430).
- [ ] Guard: confirm .gitattributes still contains no CHANGELOG.md merge rule; do not edit it or CHANGELOG.md — the rule change is decision-gated on the LTVera maintainers and any XYZ-forge change is a separate maintainer call.
- [ ] Without that authorization, SUMMARY.md records the hosted leg as 'not run: pending operator authorization' with the local legs' results, and the lane stops there. The item is done only with a witnessed hosted result or the operator's recorded acceptance of the local-only result. Authorization alone is not a result.

## Merge evidence

- PR #1860 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
