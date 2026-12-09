• I’ll compare the four accepted findings against the patched skill, then verify each added claim against the implementation.

• The four edits are present. I’m checking the root-selection and write-path claims, plus the surrounding mode-routing and report text for contradictions.

• ## Finding status

  - **Blocker — generic reuse route:** **Resolved.** `skills/3-weekly/10days/SKILL.md:346` now restricts Steps 5–6 and the `has_contract` freshness route to executing modes; `remediate` copies the reusable document into scratch and runs only Step 3.5’s dry-run. The write claims match `utils/marathon-plan.sh:1195-1203` and `utils/py/swarm_preflight.py:2031-2036,2060-2072,2227-2228`.
  - **Should — provisional ratings versus pickup:** **Resolved.** `skills/3-weekly/10days/SKILL.md:269,387` now scopes parent rating writes and post-pickup display fields to executing modes, while `remediate` uses Step 3’s provisional assessment with `ratings_provisional: true`. This agrees with the no-pickup rule at `SKILL.md:319,455` and the actual ledger writers at `utils/py/releases_app.py:3808-3822,3946-3975`.
  - **Should — second root-selection explanation:** **Resolved.** `skills/3-weekly/10days/SKILL.md:328-329` now gives the correct precedence: `--target-root`, then `SWARM_PREFLIGHT_ROOT`, then the tool’s own clone. That matches `utils/py/swarm_preflight.py:1432-1444`; ref resolution and probe evaluation in that selected tree are confirmed at `utils/py/swarm_preflight.py:1590-1614`.
  - **Should — execution-only Step 8 reporting:** **Resolved.** `skills/3-weekly/10days/SKILL.md:631-635` replaces ledger read-back and the Execution Ledger for `remediate` with provisional ratings, draft-comment URLs, dry-run exit codes and evaluated commits, and `not executed`; the Execution Ledger is explicitly scoped to executing modes. Dry-run JSON exposes `freshness.evaluated_ref_commit` at `utils/py/swarm_preflight.py:385-395,1990-1992`, and dry-run exits without packet writes at `utils/py/swarm_preflight.py:2060-2066`. No contradiction with the mode definitions at `SKILL.md:319-324` or reporting requirements at `SKILL.md:630`.

  ## New defects introduced by the patch

  None.

  ## Verdict

  Approved

