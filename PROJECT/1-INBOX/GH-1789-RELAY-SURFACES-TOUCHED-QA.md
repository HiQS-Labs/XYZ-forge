---
gh_issue: 1789
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1789
title: "fix(qa): relay threads — a Surfaces-touched slot so QA threads ask surface-triggered questions"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: relay-harness owner (orchestrator role)
doc_type: feature
effort: 2
complexity: 2
risk: 2
phases: 1
ratings_provisional: true
goal: "Give relay QA threads a by-construction Surfaces-touched slot: new-relay.sh emits a surfaces line beside Definition of Done and relay-xyz's QA template concrete-questions element asks for the surface-triggered questions."
rating: "pri/sev/appeal/effort 45/40/50/75 · calc 210"
rating_ovr:
is_manual_override: false
---

# GH-1789 · Relay Surfaces-touched QA slot

## Status

| What was just completed | What's next |
|---|---|
| Read-only recon at the sweep baseline: both gaps re-verified in current files (new-relay.sh:168 emits only Definition of Done; relay-xyz QA template section at line 755 has no surface-triggered ask), probes witnessed bug-present, gates and registration pinned, consult dispositions read, no conflicting open PR; acceptance bullets copied verbatim from the issue heading '### 4. Acceptance & Non-Goals'. | Orchestrator adds the emitted Surfaces-touched line beside - Definition of Done: in new-relay.sh, repacks relay-pkg.tar.gz via skills/1-hourly/relay-automation/make-pkg.sh, sharpens relay-xyz element 3 and its example inside the existing concrete-questions element, runs the gate, records one live smoke, then measures 10 QA threads after merge (<7 filled opens a follow-up). |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1789.md`.

### Current behavior and boundaries

`relay-automation/new-relay.sh:168` emits only `- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_` in the `## Setup` heredoc; `grep -c 'surface'` on the file is 0. `skills/1-hourly/relay-xyz/SKILL.md` `## QA / Consult Template Formatting` (line 755 here; 727 at the issue base) lists four required elements; element 3 (line 762) is `A numbered list of concrete, specific questions to answer.` with no surface-triggered ask, and the `**Example format:**` example (line 769) is manual-era with no surfaces block; the file's only 'surface' hit is unrelated prose at line 581. `skills/1-hourly/relay-automation/relay-pkg.tar.gz` packages `relay-automation/new-relay.sh` (see `make-pkg.sh`), so an edit without `make-pkg.sh` fails `test/relay-pkg-freshness.sh` with `drift:`. Gates registered in `validate.sh`: `relay-pkg-freshness.sh` at line 366, `new-relay.sh` at line 545. `test/new-relay.sh` pins no Setup/DoD text today. `test/gh617-relay-xyz-commensurate-review.sh` is EXEMPT (`test/gh306-registry-bidirectional.sh:66`) and runs nowhere — not usable as verification. Frozen-twin check: `new-relay.sh` is absent from the `TWINS` array in `test/gh308-frozen-twin-guard.sh:13-30` and carries no FROZEN banner, so no `Frozen-twin-exception` trailer; it is an existing `.sh`, so GH-551's `New-bash-exception` does not apply.

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] A thread scaffolded by `new-relay.sh` carries a surfaces line beside `- Definition of Done:`.
- [ ] `relay-xyz`'s concrete-questions element asks for the surface-triggered questions, and its example shows one.
- [ ] `relay-pkg.tar.gz` is fresh, and `test/new-relay.sh` still passes.
- [ ] One live smoke is recorded: a scaffolded QA thread with the line, and a completed Reviewer turn.
- [ ] The 10-thread measurement is recorded with its count. Below 7, the receipt names the follow-up.
- [ ] No new test file, pin, `validate.sh` entry or gate machinery (GH-831); no edit to `relay-turn-lib.sh` or `relay/SKILL.md`.

## PRS

Ledger selection `rmi-01M94HTFGS3EG0QHZ827A520VV` · rated **45/40/50/75** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash test/new-relay.sh && bash test/relay-pkg-freshness.sh",
  "fix_probes": [
    {
      "type": "grep_absent",
      "path": "relay-automation/new-relay.sh",
      "pattern": "Surfaces touched"
    },
    {
      "type": "grep_absent",
      "path": "skills/1-hourly/relay-xyz/SKILL.md",
      "pattern": "(?i)surface[- ]triggered"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1789/smoke.txt"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1789/provenance.jsonl"
    }
  ],
  "artifacts": [
    "relay-automation/new-relay.sh",
    "skills/1-hourly/relay-xyz/SKILL.md",
    "skills/1-hourly/relay-automation/relay-pkg.tar.gz",
    "TESTS-RESULTS/2026-12-05+GH-1789/smoke.txt",
    "TESTS-RESULTS/2026-12-05+GH-1789/provenance.jsonl"
  ],
  "remediation": {
    "source": "issue#1789",
    "criteria": "A scaffolded thread carries a Surfaces-touched line beside - Definition of Done:; relay-xyz's concrete-questions element asks for surface-triggered questions with one in the example; relay-pkg.tar.gz fresh and test/new-relay.sh passing"
  },
  "lanes": {
    "agy_safe": [],
    "orchestrator_only": [
      "relay-automation/new-relay.sh",
      "skills/1-hourly/relay-xyz/SKILL.md",
      "skills/1-hourly/relay-automation/relay-pkg.tar.gz",
      "TESTS-RESULTS/2026-12-05+GH-1789/smoke.txt",
      "TESTS-RESULTS/2026-12-05+GH-1789/provenance.jsonl"
    ]
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1789/smoke.txt",
    "TESTS-RESULTS/2026-12-05+GH-1789/provenance.jsonl"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | none |
| Declared, orchestrator_only | `relay-automation/new-relay.sh` `skills/1-hourly/relay-xyz/SKILL.md` `skills/1-hourly/relay-automation/relay-pkg.tar.gz` `TESTS-RESULTS/2026-12-05+GH-1789/smoke.txt` `TESTS-RESULTS/2026-12-05+GH-1789/provenance.jsonl` |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/find-harness.sh` `test/gh268-relay-cue-and-target-checks.sh` `test/gh278-turn-timeout-parity.sh` `test/gh346-gateway-allowlists.sh` `test/gh505-relay-attest.sh` `test/gh617-relay-xyz-commensurate-review.sh` `test/gh681-reviewer-probe-rules.sh` `test/new-relay.sh` `test/path-integrity.sh` `test/relay-pkg-freshness.sh` `test/skill-extract.sh` `test/_setup.sh` |

## Phase 1

- [ ] Add one emitted line beside `- Definition of Done:` (line 168) in the `## Setup` heredoc of relay-automation/new-relay.sh, in the issue's sketched shape `- Surfaces touched → questions:` with a fill-in placeholder; it must be emitted text, not a comment
- [ ] Repack skills/1-hourly/relay-automation/relay-pkg.tar.gz with skills/1-hourly/relay-automation/make-pkg.sh and commit it in the same change
- [ ] Edit skills/1-hourly/relay-xyz/SKILL.md QA template: inside the EXISTING element 3 (concrete questions), ask for the surface-triggered questions per the start-task Step 6 trigger list, and add one such question to the existing example; keep the example a manual-thread example; do not add a fifth required element
- [ ] Do NOT edit relay-automation/relay-turn-lib.sh, skills/1-hourly/relay/SKILL.md, or skills/1-hourly/start-task/SKILL.md; no new test file, pin or validate.sh entry (GH-831)
- [ ] Run the gate in a disposable full clone: bash test/new-relay.sh && bash test/relay-pkg-freshness.sh -> both pass
- [ ] Live smoke: scaffold one QA thread with new-relay.sh and drive one Reviewer turn; record under TESTS-RESULTS/2026-12-05+GH-1789/ as smoke.txt with provenance.jsonl (orchestrator-run: it drives a model turn). smoke.txt ends with RESULT: PASS
- [ ] After merge, measure the next 10 QA threads and record the count; below 7 filled, open a follow-up naming the receipt (option b or the reviewer-brief sentence)
- [ ] The two wording probes name a label and a token the issue itself defines, so they stay. They show presence only, not placement: the live smoke and plan QA judge where the section sits.

## Merge evidence

- PR #1860 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
