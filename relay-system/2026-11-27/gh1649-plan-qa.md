---
Goal: Plan QA for GH-1649 (express skill verifier mapping; SKILL.md attestation in every lane)
Date: 2026-11-27
NEXT: codex
STATUS: Open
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
