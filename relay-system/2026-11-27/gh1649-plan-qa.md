---
Goal: Plan QA for GH-1649 (express skill verifier mapping; SKILL.md attestation in every lane)
Date: 2026-11-27
NEXT: codex
STATUS: Approved
---

# Context

Review `PROJECT/2-WORKING/GH-1649-EXPRESS-SKILL-VERIFIER-MAP.md` before any code is written.
Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1649 (part of #1366).

**Operational envelope.** A single-maintainer repo whose agents act under one account. The operator asked
to stop refusing skill-documentation edits by name unless there is a critical-severity argument. A
two-model consult found none, and found that the attestation check only runs under `--docs-only`. The repo
forbids new suites, registry entries and gate machinery (`AGENTS.md` "No new tests", GH-831). Editing an
existing suite to keep it truthful when the behaviour it pins changes is allowed. Grade against R1–R4 and
commensurate complexity. Do not ask for enterprise controls.

Read the following:
- The plan doc above.
- `utils/py/express.py`: `EXECUTION_AUTHORITY_SKILLS` / `is_execution_authority_skill` (about 100–128),
  `find_valid_skill_attestation` (149–229), `is_documentation_update` (234–252), the check phase
  (about 725–760, and the `attest  :` print near 833), and `main()` suite selection (about 1670–1676).
- `utils/ci-route.sh`: stdin contract (head), 55–67, 333–345, and the output block near the end.
- `test/gh267-express-skill.sh`: fixture setup (about 100–140) and the GH-1348 section (about 420–530).
- `skills/2-daily/express/SKILL.md`: "Documentation text and images" and "Driver support for skill
  documentation (GH-1348)".

# Questions

1. **R1.** Is shelling out to `utils/ci-route.sh pull_request` with the path on stdin, and parsing
   `full_required=`, a sound single classifier? Does any non-path input it reads (base refs,
   `validate.sh` diffs) make a per-path verdict unreliable from inside express's task clone? Is "absent
   classifier → eligible; present but failing → refuse" the right fallback for vendored hosts and the
   synthetic gh267 fixture?
2. **R2.** Will the refusal message route an operator correctly (code-hotfix lane with the covering
   registered suite, or a normal PR)? Is anything lost by not adding suite selection inside
   `--docs-only`?
3. **R3.** Is moving the attestation block out of `if docs_only:` safe for every existing code-hotfix
   path? Could it refuse a legitimate landing that touches no SKILL.md, or a capture doc or paperwork that
   `core` already excludes? Check `is_doc_path` and how `core` is built.
4. **R4.** Is the express SKILL.md wording change accurate to driver behaviour, and does it keep the
   content rule?
5. **Verification.** Do the gh267 edits ((b) changed expectation, (b2) merge-cleanup via the real
   ci-route copied into the fixture, (b3) code-hotfix-lane attestation), the red control against origin's
   express.py, and the smoke runs falsify R1–R3? Do the gh267 edits stay within "keep an existing suite
   truthful", or do they amount to new tests?
6. **Scope.** Flag over-engineering, or anything missing from issue #1649.

Every `[Blocker]` or `[Should]` that asks for a behaviour change must carry `Observed input:`,
`Affected scope:` and `Falsifier:` lines, with `file:line` citations. Add exactly **one** block headed
`### Codex plan QA — round 1`. End it with exactly these two lines (the shim's validator requires both):

    VERDICT: PASS
    Basis: <one line naming what the verdict rests on>

Or use `VERDICT: FAIL` with findings. Set `STATUS: Approved` only when passing.

## Log

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->


### Codex plan QA — round 1

Ship the plan. No blocking findings against R1–R4; this approval authorizes implementation review progression, not a claim that the proposed checks have run.

- **R1:** Reusing the classifier is sound for this input domain. `utils/ci-route.sh:125` accepts PR paths on stdin; its base-ref/validate-content inspection is inside `check_validate_append_only` (`:140–257`), called only for the `validate.sh` path (`:324–328`, `:387–390`, `:420–427`). A single SKILL.md path never reaches it. Docs recognition (`:55–67`), explicit full-route overrides (`:333–342`) and final output (`:504–513`) supply the intended verdict without depending on a changed validate.sh or a usable base ref. Execute with the task root as CWD and parse an exact boolean verdict; classifier absence versus present failure is a reasonable explicit host-compatibility distinction. The synthetic fixture has no classifier today (`test/gh267-express-skill.sh:113–140`), so copying the real script for (b2) exercises the remaining full-route case without a second mapping.
- **R2:** Refusing full-route skill docs before the fixed docs suite is appropriate. The registered covering suite example plus normal-PR escape routes the operator correctly; `main()` deliberately fixes the docs suite (`utils/py/express.py:1670–1675`). Adding runtime-suite selection there would duplicate the code lane. Full-route does not itself prove that a particular focused suite covers an arbitrary file; retain the plan's covering-suite qualification.
- **R3:** Moving the existing block checks only `skill_paths` derived from `core` (`utils/py/express.py:728–748`); an empty list does not call attestation. `is_doc_path` (`:641–650`) exempts the issue capture, permitted CHANGELOG and dated relay paperwork, none of which is a `skills/**/SKILL.md`. Consequently ordinary code-only landings and exempt paperwork acquire no attestation requirement. Existing attestation validation already checks Approved status, candidate HEAD and clean skill bytes (`:149–229`).
- **R4:** The planned wording matches this bounded admission change and preserves the explicit content-based operator approval requirement (`skills/2-daily/express/SKILL.md:74–85`). Removing “critical” is consistent with the driver enforcing bounds, coverage and hard refusals rather than a severity threshold. Update both the description and GH-1348 paragraph as planned.
- **Verification and scope:** The changed (b) assertion and adjacent (b2)/(b3) cases update the existing GH-1348 contract in the existing suite (`test/gh267-express-skill.sh:420–527`); they fit the permitted truthful-suite adjustment, with no new suite, registry or gate. The pre-fix red control for (b)/(b3), real-classifier smoke and final clone gate are a proportionate verification plan. Keep failure/missing-verdict behavior observable with a recorded manual controlled classifier failure when implementing R1; no new suite is needed. Preserve nonempty outputs and command/status/decisive-output evidence plus provenance as required. These are proposed checks, not observed passing results. No suite or executable fixture was run in this reviewer worktree.

[Nit] The plan's statement that the attestation print “already handles both lanes” (`PROJECT/2-WORKING/GH-1649-EXPRESS-SKILL-VERIFIER-MAP.md:83`) is factually inaccurate: `utils/py/express.py:832` uses `if docs_only and attest_rec is not None`. Removing the `docs_only` term alongside the block move would preserve visible receipt reporting in the newly attested code lane. This is an output clarity correction, not an admission blocker.

Review method: inspected the seeded plan, classifier, driver, existing suite and skill documentation. Graph discovery was attempted but returned “MCP tool call requires approval, but approval policy is never”; direct source inspection supplied the fallback. No git commands, runtime probes, external-service calls or phase gates were executed. The change is Easy to reverse through the bounded commit described in the plan; its material scope is skill admission and review in express, with no new subsystem.

VERDICT: PASS
Basis: Static contract and call-path review supports R1–R4 and the scoped existing-suite/red-control/clone verification plan; implementation results remain pending.

### Attestation · relay-drive — 2026-11-27T16:20:42Z
task: RELAY-gh1649-plan-qa
reviewer: codex
status: Approved
reviewed-head: 115952ba7d609775f9836222e7d9c70fdb2b65ab
added-range: 3696+4352
added-sha256: adf79c5f6a559dec9ac848b0db44ed2979ae0c23c5cf68703fc4c112af8a6d66
gate-run: undeclared
