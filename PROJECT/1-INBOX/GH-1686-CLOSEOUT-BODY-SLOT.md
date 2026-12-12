---
gh_issue: 1686
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1686
title: "Closeout PR body: carry target-repo PR requirements, list added test files"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: relay-automation/harness maintainer
doc_type: feature
effort: 2
complexity: 2
risk: 2
phases: 1
ratings_provisional: true
goal: "The marathon/jog closeout PR body quotes the target repo's machine-readable PR requirements (PR template or AGENTS.md section) and lists the test files the lane added, without ever inventing an approval."
rating: "pri/sev/appeal/effort 40/45/50/70 · calc 205"
rating_ovr:
is_manual_override: false
---

# GH-1686 · Closeout body slot

## Status

| What was just completed | What's next |
|---|---|
| Located the single choke point for all closeout PR bodies (marathon-closeout.sh --body passthrough at lines 119/198), the two body generators it serves (marathon_drive.py lane_pr_notes, marathon.sh closeout_notes), the Jog sharing path, and the existing suites that pin the body; confirmed no target-repo requirement machinery exists at baseline. | Builder appends a deterministic section to the closeout body in marathon-closeout.sh (dry-run print_capture + live path): quote the target repo's PR template / AGENTS.md PR section when present, list test files added between base and head, never write an approval; keep test/marathon-closeout.sh pinned assertions truthful; witness the red control manually via --dry-run. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1686.md`.

### Current behavior and boundaries

## Current behavior

Every closeout PR body flows through one choke point, and nothing in it reads the target repo or the diff:

- `relay-automation/marathon-closeout.sh` passes `--notes` verbatim as the PR body: line 119 (dry-run render) and line 198 (`gh pr create ... --body "$PR_NOTES"`). Default is the constant `PR_NOTES="Automated marathon closeout."` (line 26). The script never inspects the target repo for requirement files and never diffs base...head.
- Lane PR generator (per-lane, GH-561): `utils/py/marathon_drive.py:137` `lane_pr_notes()` builds only phase id + Closes/Refs + a consult-adjudication block; `open_lane_pr()` calls it at line 2730 and passes it as `--notes` (lines 2731-2734).
- Whole-run closeout generator: `relay-automation/marathon.sh:703-706` builds `closeout_notes` from plan name / phases approved / tick-event counts only.
- Jog shares both generators: `utils/py/jog_run.py:216` imports `marathon_drive`, so jog lane PRs go through the same `open_lane_pr()` -> `marathon-closeout.sh --notes` path.
- Grep for `pull_request_template|pr_requirements` across `relay-automation/` and `utils/py/` returns zero hits at baseline.

Fixing the choke point covers lane PRs, whole-run closeouts, and Jog without touching either body generator.

## Acceptance

- [ ] A lane that adds test files lists them in the PR body.
- [ ] No approval text is invented.
- [ ] The proof is in the existing suite.

## PRS

Ledger selection `rmi-01M94J7TF6REP1H8N86J6TVYT8` · rated **40/45/50/70** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash test/marathon-closeout.sh",
  "fix_probes": [
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1686/body-render.txt"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1686/provenance.jsonl"
    }
  ],
  "artifacts": [
    "relay-automation/marathon-closeout.sh",
    "test/marathon-closeout.sh",
    "TESTS-RESULTS/2026-12-05+GH-1686/body-render.txt",
    "TESTS-RESULTS/2026-12-05+GH-1686/provenance.jsonl"
  ],
  "remediation": {
    "source": "issue#1686",
    "criteria": "The closeout PR body quotes the target repo's machine-readable PR requirements when present and lists the test files the lane added, inventing no approval."
  },
  "lanes": {
    "agy_safe": [
      "relay-automation/marathon-closeout.sh",
      "test/marathon-closeout.sh"
    ],
    "orchestrator_only": [
      "TESTS-RESULTS/2026-12-05+GH-1686/body-render.txt",
      "TESTS-RESULTS/2026-12-05+GH-1686/provenance.jsonl"
    ]
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1686/body-render.txt",
    "TESTS-RESULTS/2026-12-05+GH-1686/provenance.jsonl"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `relay-automation/marathon-closeout.sh` `test/marathon-closeout.sh` |
| Declared, orchestrator_only | `TESTS-RESULTS/2026-12-05+GH-1686/body-render.txt` `TESTS-RESULTS/2026-12-05+GH-1686/provenance.jsonl` |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/gh544-pre-push-gate.sh` `test/synthetic/gh124-closeout-suite.sh` |

## Phase 1

- [ ] In relay-automation/marathon-closeout.sh, append a deterministic section to the PR body in BOTH paths: the dry-run render (print_capture discovery lines for the requirement-file read and the added-test-file diff, matching the existing pattern at line 118) and the live path before `gh pr create --body` (line 198).
- [ ] Requirement sources, when present in the target repo ($REPO): quote `.github/pull_request_template.md` or `.github/PULL_REQUEST_TEMPLATE.md` verbatim; additionally quote an AGENTS.md section whose heading matches PR/pull-request. Quote only — never satisfy the requirement on the target's behalf.
- [ ] Test listing: `git diff --name-only --diff-filter=A "$BASE_BRANCH"..."$HEAD_BRANCH"` filtered to test-looking paths; list the files in the body. Empty result adds no fabricated text.
- [ ] No approval claim anywhere in the appended section: the body quotes the target repo's requirement text and lists file names; it never states or implies an approval by name.
- [ ] Update test/marathon-closeout.sh pinned body assertions (line 142 and section 9) to stay truthful with the new body sections; no new test file and no new assertions (GH-831).
- [ ] Witness receipts (required, orchestrator-owned): TESTS-RESULTS/2026-12-05+GH-1686/body-render.txt holds the dry-run rendered body before the change (lacks both sections) and after (carries both), for a fixture target repo with a PR template and a branch-added tests/test_new.py. provenance.jsonl cites the commands. The gate test/marathon-closeout.sh pins the body shape; it does not by itself show the requirements section rendered for a real template, so done means the gate passes and both receipts exist, body-render.txt ending with RESULT: PASS.
- [ ] Run the gate in a disposable full clone (GH-564): bash test/marathon-closeout.sh; optionally bash test/gh280-jog-marathon-adapter.sh section D for the end-to-end lane-PR path.
