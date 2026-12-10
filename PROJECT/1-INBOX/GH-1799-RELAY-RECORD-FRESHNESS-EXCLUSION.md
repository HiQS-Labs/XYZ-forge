---
gh_issue: 1799
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1799
title: "review-pr-xyz: relay-system/ exclusion hides a changed relay record the receipt read"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: review-skills owner (orchestrator tooling)
doc_type: bugfix
effort: 1
complexity: 1
risk: 2
phases: 1
ratings_provisional: true
goal: "Make step 2's freshness check treat a changed relay-system/ record the receipt read as a changed input instead of letting the transcript-only exclusion report the receipt fresh."
rating: "pri/sev/appeal/effort 50/55/50/90 · calc 245"
rating_ovr:
is_manual_override: false
---

# GH-1799 · relay-record freshness exclusion

## Status

| What was just completed | What's next |
|---|---|
| Verified the defect at the prepared commit: the blanket relay-system/ exclusion and quoted diff command stand at skills/2-daily/review-pr-xyz/SKILL.md:139-143, the suggested carve-out sentence is absent, candidate_ok() keeps the same exclusion at utils/py/relay_attest.py:514 (TRANSCRIPT_DIR line 36), both issue witness controls replay (exit 0 hidden / exit 1 named, commits reachable from development), and blame shows step 2 is GH-1787's b1bb67cf54, not GH-1587. | Builder adds the one sentence to step 2 (wording set by its own plan QA), keeps the transcript exclusion unchanged, records a manual check under TESTS-RESULTS with provenance.jsonl replaying the witness controls plus a red control, runs the pdda doc-hygiene gate, and decides in plan QA whether candidate_ok() changes. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1799.md`.

### Current behavior and boundaries

skills/2-daily/review-pr-xyz/SKILL.md:139-143: step 2 (*Freshness*) compares the whole tree between <receipt-sha> and <target-sha> 'excluding only `relay-system/`' via `git diff --quiet <receipt-sha> <target-sha> -- . ':(top,exclude)relay-system'`. The exit-1 input list (lines 144-147) names code, tests, dependencies, the plan, PROJECT/PDDA.md and the ledger but never a relay record — and an excluded path can never trigger exit 1, so a changed relay-system/ record the receipt read (e.g. a Plan-QA source like relay-system/2026-11-23/gh1587-final-qa-v2.md, named in relay-system/2026-12-02/gh1787-plan-qa.md's source list) exits 0 and the receipt scores fresh. utils/py/relay_attest.py:514 keeps the same blanket exclusion: `spec = ["--", f":(top,exclude){TRANSCRIPT_DIR}"]`, TRANSCRIPT_DIR = "relay-system" (line 36). Witness controls replayed at the prepared commit: `git diff --quiet 1b72017bd 6806fdef8 -- . ':(top,exclude)relay-system'` → exit 0; same pair naming relay-system/2026-12-03/gh1790-final-qa.md → exit 1; diff --name-only lists only that file. No-instance control: for 945f52664→8f4c65fd8 the #1587 record the GH-1787 Plan-QA read is unchanged (exit 0), so no live stale receipt among the GH-1787 witnesses. Blame: lines 139-153 are all GH-1787's b1bb67cf54 (2026-12-03); GH-1587's 4e6ac3e6d added only the claim-table row (~line 114).

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] One sentence added in step 2 of 'Does a cited receipt support its claim?' in skills/2-daily/review-pr-xyz/SKILL.md stating the relay-system/ exclusion covers transcript output only.
- [ ] When the receipt's own Setup or source list names a relay-system/ file it read, that file is compared between the receipt and target revisions as well, and a change there is treated as a changed input.
- [ ] No new claim row, verdict word, suite, gate or script (GH-831); one skill file changed.
- [ ] The existing transcript-only exclusion and its diff command remain unchanged, so the issue's two witness controls keep their git results (exit 0 excluded / exit 1 named).

## PRS

Ledger selection `rmi-01M94H3QEQ9E48BEWT4HQ3FB7V` · rated **50/55/50/90** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "utils/pdda/pdda.sh run",
  "fix_probes": [
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1799/manual-check.txt"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1799/provenance.jsonl"
    }
  ],
  "artifacts": [
    "skills/2-daily/review-pr-xyz/SKILL.md",
    "TESTS-RESULTS/2026-12-05+GH-1799/manual-check.txt",
    "TESTS-RESULTS/2026-12-05+GH-1799/provenance.jsonl"
  ],
  "remediation": {
    "source": "issue#1799",
    "criteria": "Step 2 of 'Does a cited receipt support its claim?' states the relay-system/ exclusion covers transcript output only and requires comparing any relay-system/ file the receipt's Setup or source list names it read between receipt and target revisions, treating a change there as a changed input — one skill file, no new claim row, verdict word, suite, gate or script."
  },
  "lanes": {
    "agy_safe": [
      "skills/2-daily/review-pr-xyz/SKILL.md",
      "TESTS-RESULTS/2026-12-05+GH-1799/manual-check.txt",
      "TESTS-RESULTS/2026-12-05+GH-1799/provenance.jsonl"
    ],
    "orchestrator_only": []
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1799/manual-check.txt",
    "TESTS-RESULTS/2026-12-05+GH-1799/provenance.jsonl"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `skills/2-daily/review-pr-xyz/SKILL.md` `TESTS-RESULTS/2026-12-05+GH-1799/manual-check.txt` `TESTS-RESULTS/2026-12-05+GH-1799/provenance.jsonl` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/gh778-review-code-skill.sh` `test/_setup.sh` |

## Phase 1

- [ ] Read step 2 (skills/2-daily/review-pr-xyz/SKILL.md:139-153) and the issue's Suggested change; draft the one sentence: the relay-system/ exclusion covers transcript output only; when the receipt's own Setup or source list names a relay-system/ file it read, compare that file between receipt and target revisions too and treat a change there as a changed input (wording set by plan QA).
- [ ] Edit only skills/2-daily/review-pr-xyz/SKILL.md, inserting the sentence into step 2 of 'Does a cited receipt support its claim?'; no new claim row, verdict word, suite, gate or script (GH-831).
- [ ] -> expect the new sentence inside step 2 and the exclusion command (line ~143) unchanged: transcript handling stays exactly as the GH-1787 plan QA round 1 accepted.
- [ ] In plan QA, decide whether candidate_ok() (utils/py/relay_attest.py:514-522) changes too; issue default is one skill file and no mechanical change.
- [ ] Record the manual check as TESTS-RESULTS/2026-12-05+GH-1799/manual-check.txt with provenance.jsonl: replay both witness controls (exit 0 excluded / exit 1 named) and walk the red control — a receipt whose source list names a relay-system/ record changed between revisions must now route to Invalid — stale; use 945f52664→8f4c65fd8 as the true-negative control.
- [ ] Run the doc-hygiene gate utils/pdda/pdda.sh run; -> expect pass; commit the skill edit with the retained manual check.
- [ ] The contract has no wording probe: the issue leaves the wording to its own plan QA, so a probe for chosen words contradicted it. The stale-input walkthrough above is the required proof. manual-check.txt ends with RESULT: PASS.

## Merge evidence

- PR #1798 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
