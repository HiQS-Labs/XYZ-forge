---
title: "express: replace the execution-authority skill list with verifier mapping; attest SKILL.md in every lane"
status: Complete
created: 2026-11-27
updated: 2026-11-28
owner: noel
gh_issue: 1649
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1649
doc_type: feature
complexity: 2
risk: 2
effort: 2
phases: 1
ratings_provisional: false
non_goals:
  - Admitting WORKTREE-SAFETY.md to express (the safety contract stays in the normal PR lane)
  - New suites, registry entries or gate machinery (AGENTS.md "No new tests", GH-831)
  - A new suite-selection layer inside --docs-only (the code-hotfix lane already runs one named suite)
  - Changing the hard refusals, bounds, frozen-twin or kernel rules
related:
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1366
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1348
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1648
fix_probes:
  - bash test/gh267-express-skill.sh
goal: >
  Stop refusing ordinary skill-documentation edits by name. Let the repo's own route classifier decide
  which SKILL.md files need a runtime suite, and require independent review of any SKILL.md change in
  every express lane, not only --docs-only.
---

# GH-1649 — express: verifier mapping instead of an authority name list

## Status

| What was just completed | What's next |
|---|---|
| Plan QA PASS round 1 (attested a5aee3dee); task admitted; express.py and express SKILL.md changed. | Edit gh267 (b)/(b2)/(b3), red control, smoke, full gate, final QA. |

## Problem (recon, 2026-11-27, base `3cc3bffe1`)

- `utils/py/express.py:100-111` (`EXECUTION_AUTHORITY_SKILLS`) is applied only by `is_documentation_update`
  (`:234-252`), so under `--docs-only` the SKILL.md files of ten named skills are refused regardless of content.
- The SKILL.md attestation check (`find_valid_skill_attestation`, `:149-229`) runs only inside
  `if docs_only:` (`:731-748`). A refused authority-skill edit can still land through the code-hotfix lane
  with a registered suite, and that lane requires **no** attestation. This was observed on #1648: the
  merge-cleanup SKILL.md edit passed `express check` in the code-hotfix lane without any review receipt.
- The name list disagrees with the repo's own classifier, `utils/ci-route.sh`. Probing it per path:
  - `start-task/SKILL.md` and `express/SKILL.md`: `full_required=false`;
  - `merge-cleanup/SKILL.md`: `full_required=true`, because gh436's parity guard reads it (`:333-336`);
  - `relay-xyz/SKILL.md`: `full_required=true`, as is every file under `relay-xyz/` and `relay-automation/` (`:342`).
- Consequence of the current rule: friction on ordinary skill wording, and review pushed into the lane
  that lacks it. Consequence of removing it naively: a merge-cleanup parity break checked only by the docs
  suite turns `development` red at the next full gate. That is recoverable, with no data-loss path.
- Prior art: #1348 / PR #1349 introduced the list as a precaution. No incident motivated it.

## Requirements

- **R1** A `skills/**/SKILL.md` is docs-eligible unless `utils/ci-route.sh` (fed that path) reports
  `full_required=true`. If `utils/ci-route.sh` is absent (a vendored host or a synthetic fixture), there is
  no full-route classification and the file is eligible. If it is present but fails or prints no verdict,
  refuse (fail closed). This removes `EXECUTION_AUTHORITY_SKILLS`.
- **R2** A full-route SKILL.md under `--docs-only` refuses with `rule=docs-only`. The message names the
  route and the way forward: the code-hotfix lane with the registered suite that covers the file (for
  example `--suite test/gh436-merge-cleanup.sh` for merge-cleanup), or the normal PR lane.
- **R3** Any core `skills/**/SKILL.md` requires a valid Approved relay attestation for `HEAD` in **every**
  express lane (`rule=skill-unattested`), not only `--docs-only`.
- **R4** `skills/2-daily/express/SKILL.md`:
  - rewrite the GH-1348 paragraph to the new rule;
  - describe the code-hotfix lane as a "risk-bounded change with an existing covering registered suite",
    not "critical";
  - keep the content rule explicit: wording that widens what an agent may merge, delete or bypass needs
    explicit operator approval in any lane.

## Design (extends express.py; no new file, script or suite)

1. Replace `EXECUTION_AUTHORITY_SKILLS` / `is_execution_authority_skill` with `skill_full_route(root, path)`.
   It runs `bash <root>/utils/ci-route.sh pull_request` with the path on stdin and parses `full_required=`.
   It returns `None` when the classifier is absent, `True`/`False` on a verdict, and raises a refusal on any
   failure. `is_documentation_update` uses it for skill paths.
2. Under `--docs-only`, the existing `docs-only` refusal loop gives full-route skill paths the R2 message.
3. Move the `skill_paths` / `find_valid_skill_attestation` block out of `if docs_only:` and make its
   message lane-neutral, and drop the `docs_only` term from the `attest  :` print (`:832`) so the code
   lane shows its receipt too (plan QA nit).
4. Keep the existing suite truthful (`test/gh267-express-skill.sh`, GH-1348 section):
   - case (b) currently expects `express/SKILL.md` to refuse `docs-only`; under R1 it is eligible, so
     unattested it now refuses `skill-unattested`;
   - add case (b2), the remaining refusal: copy the real `utils/ci-route.sh` into the fixture, and
     `merge-cleanup/SKILL.md` under `--docs-only` refuses `docs-only`;
   - add case (b3), R3: an unattested SKILL.md in the code-hotfix lane (`--suite test/gh999-demo.sh`)
     refuses `skill-unattested`.
   These pin changed behaviour in an existing registered suite; there is no new suite or registry entry.

## Risks and rollback

- **Risk:** an attested but wrong instruction edit to an authority skill lands faster. Review (R3) and the
  content rule (R4) are the controls, and both now apply in more lanes than before.
- **Risk:** classifier drift between ci-route and express is removed by construction (one classifier).
- **Risk:** the code-hotfix lane now refuses unattested SKILL.md edits, which it used to accept. That is a
  tightening, and it is intended.
- **Rollback:** revert the single express.py / SKILL.md / gh267 commit.

## Verification (no new tests; GH-831)

- Focused: `bash test/gh267-express-skill.sh` green.
- Red control (manual, `TESTS-RESULTS/2026-11-27+GH-1649/`): the edited gh267 run against the
  `origin/development` `express.py` must fail cases (b) and (b3), and pass at the branch head.
- Smoke (real repo, disposable clone, `express check --dry-run`):
  - main path: an unattested `start-task/SKILL.md` edit under `--docs-only` refuses `skill-unattested`
    (now eligible), not `docs-only`;
  - adjacent: `merge-cleanup/SKILL.md` under `--docs-only` refuses `docs-only` with the gh436 pointer, and
    the same edit in the code-hotfix lane refuses `skill-unattested`.
- Final gate: one full run in a disposable clone (ci-route: `utils/py/*` is full).

## Implementation order

1. Change express.py (R1–R3) and run gh267.
2. Update express SKILL.md (R4).
3. Edit gh267 cases (b), (b2), (b3); run them, plus the red control against origin's express.py.
4. Smoke; full gate; final relay QA; PR.

## Rating (2026-11-27)

`rated 40/20/65/75`. Severity 20: process friction, plus a review gap in the code-hotfix lane, with no
incident on record (unknown trend). Priority 40: the operator asked for it, and it unblocks proportionate
skill fixes under #1366. Appeal 65: interpreted from the operator's "I lean towards revising"; not a number
they gave. Effort 75: one driver function, one block move, a docs paragraph, three suite cases.
