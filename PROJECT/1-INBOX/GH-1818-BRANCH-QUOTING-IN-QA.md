---
gh_issue: 1818
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1818
title: "merge-cleanup: shell-quote the integration branch in the generated QA-pending command"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: merge-cleanup skill maintainer
doc_type: bugfix
effort: 2
complexity: 1
risk: 1
phases: 1
ratings_provisional: true
goal: "Shell-quote the integration branch that merge-cleanup renders into the batch issue's QA-pending command, and relabel the GH-1780 receipts README's full-gate note as pre-squash evidence pointing to the exact-head receipt."
rating: "pri/sev/appeal/effort 45/45/50/95 · calc 235"
rating_ovr:
is_manual_override: false
---

# GH-1818 · Branch quoting in QA-pending command

## Status

| What was just completed | What's next |
|---|---|
| Verified the unquoted render at batch_record.py:439 (only site), the live nit at TESTS-RESULTS/2026-12-02+GH-1780/README.md:7, the cited Codex Sol review evidence on #1791, the existing gate coverage in test/gh436-merge-cleanup.py, and probed all three bug markers present/absent on the baseline. | Builder wraps rec['integration'] with shlex.quote at batch_record.py:439, extends the existing QA-pending rendering test with a metacharacter case, relabels the GH-1780 README line 7, and runs bash test/gh436-merge-cleanup.sh in a disposable full clone. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1818.md`.

### Current behavior and boundaries

`skills/2-daily/merge-cleanup/scripts/batch_record.py:439` renders the QA-pending command with the branch interpolated unquoted: `branch = f" --integration-branch {rec['integration']}" if rec.get("integration") not in (None, "", "development") else ""`. A branch name like `release;true` (valid per `git check-ref-format --branch`) splits at the semicolon when a shell reads the copied command: only `--integration-branch release` reaches the first command. Repo-wide grep finds this as the only `integration-branch {` render site. `import shlex` already exists at line 18 and line 554 already uses `shlex.quote(str(primary))`, so the fix is in-pattern. The nit is live at `TESTS-RESULTS/2026-12-02+GH-1780/README.md:7`: "Not run: the full gate (./validate.sh / ci-local.sh)..." while the #1791 PR description reports validate.sh exit 0 (405 suites) on `42abeb7ef`; no file under TESTS-RESULTS/ mentions that sha, so the exact-head receipt exists only as the PR-description claim. Gate coverage exists: `test/gh436-merge-cleanup.py` line ~975 (`test_qa_pending_line_names_the_batch_and_its_integration_branch`) asserts the rendered flag for `main` and still passes after quoting since `shlex.quote("main") == "main"`. Baseline probes: bug string matches line 439; `shlex.quote(...integration` count is 0; the README nit line matches once.

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] The branch is quoted with shlex.quote where the command string is rendered (issue Fix section wording).
- [ ] Rendering the same batch and running the argument-capture probe receives release;true as one branch argument followed by both sweep flags, with a single command invocation (review falsifier copied via the issue).
- [ ] TESTS-RESULTS/2026-12-02+GH-1780/README.md is labeled as pre-squash evidence and points to the exact-head receipt (issue nit wording).

## PRS

Ledger selection `rmi-01M94GVWSK45YNM8H7TSW3EP66` · rated **45/45/50/95** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash test/gh436-merge-cleanup.sh",
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "skills/2-daily/merge-cleanup/scripts/batch_record.py",
      "pattern": "--integration-branch \\{rec\\['integration'\\]\\}"
    },
    {
      "type": "grep_present",
      "path": "TESTS-RESULTS/2026-12-02+GH-1780/README.md",
      "pattern": "Not run: the full gate"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1818/render-check.txt"
    }
  ],
  "artifacts": [
    "skills/2-daily/merge-cleanup/scripts/batch_record.py",
    "test/gh436-merge-cleanup.py",
    "TESTS-RESULTS/2026-12-02+GH-1780/README.md",
    "TESTS-RESULTS/2026-12-05+GH-1818/render-check.txt"
  ],
  "remediation": {
    "source": "issue#1818",
    "criteria": "The generated QA-pending command delivers a metacharacter branch name as one shell argument with both sweep flags on one command, and the GH-1780 README is labeled pre-squash evidence pointing to the exact-head receipt."
  },
  "lanes": {
    "agy_safe": [
      "skills/2-daily/merge-cleanup/scripts/batch_record.py",
      "test/gh436-merge-cleanup.py",
      "TESTS-RESULTS/2026-12-02+GH-1780/README.md",
      "TESTS-RESULTS/2026-12-05+GH-1818/render-check.txt"
    ],
    "orchestrator_only": []
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1818/render-check.txt"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `skills/2-daily/merge-cleanup/scripts/batch_record.py` `test/gh436-merge-cleanup.py` `TESTS-RESULTS/2026-12-02+GH-1780/README.md` `TESTS-RESULTS/2026-12-05+GH-1818/render-check.txt` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | none |

## Phase 1

- [ ] Edit skills/2-daily/merge-cleanup/scripts/batch_record.py line 439 to wrap rec['integration'] with shlex.quote (shlex is already imported at line 18; quote('main') is unchanged so the existing main assertion keeps passing).
- [ ] Extend the existing test_qa_pending_line_names_the_batch_and_its_integration_branch in test/gh436-merge-cleanup.py with a metacharacter branch case (e.g. release;true renders quoted) — existing-suite edit only, no new suite (GH-831).
- [ ] Verify with the review's falsifier: render script_block for a rec with integration release;true and confirm a shell delivers release;true as one argument followed by both sweep flags in a single command.
- [ ] Edit TESTS-RESULTS/2026-12-02+GH-1780/README.md line 7: label the receipts as pre-squash evidence and point to the exact-head receipt (validate.sh pass on 42abeb7ef reported in the #1791 PR description).
- [ ] Run the gate: bash test/gh436-merge-cleanup.sh in a disposable full clone, unsandboxed (GH-564/GH-177 rails).
- [ ] Witness receipt (required): TESTS-RESULTS/2026-12-05+GH-1818/render-check.txt records the QA-pending command rendered for a branch named release;true and a shell delivering release;true as one argument followed by both sweep flags. How the branch is quoted is the builder's choice; the issue names shlex.quote. The contract keeps the two bug markers and has no wording probe. render-check.txt ends with RESULT: PASS.
