---
gh_issue: 1763
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1763
title: "Kickstart §6 Step 2: require live prerequisite checks and planned-write reconcile in the one pre-launch ask"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: Kickstart skill maintainer (relay-automation)
doc_type: documentation
effort: 2
complexity: 2
risk: 2
phases: 1
ratings_provisional: true
goal: "Extend Kickstart §6 Step 2 so that before any Step 3 write the parent live-checks prerequisites, reconciles the plan's open decisions and every planned remote write against grants already given, and puts all of it in the single operator ask recorded in the Authority block."
rating: "pri/sev/appeal/effort 50/40/50/90 · calc 230"
rating_ovr:
is_manual_override: false
---

# GH-1763 · one pre-launch ask

## Status

| What was just completed | What's next |
|---|---|
| Verified the residual gap against the sweep clone: PR #1765 shipped the --decision/--require-launch-ready mechanism and one SKILL.md:640 sentence citing #1763, but the live prerequisite check and the planned-remote-write reconcile wording required by the issue are absent (both fix-probe greps return 0 matches). PR #1829 does not edit the skill file; its kickstart rider (SKILL.md:742) is deferred to the Day-10 Kickstart PR planned under #1823. Recon receipt and proposed spec written. | Parent authors the lane: extend the §6 Step 2 sentence in skills/1-hourly/kickstart/SKILL.md with the live-check and reconcile wording (no code change; issue out-of-scope excludes new tooling), run the docs gate, record a manual read-back receipt, and decide sequencing against the planned Day-10 Kickstart PR (#1823) to avoid a second reviewed skill edit. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1763.md`.

### Current behavior and boundaries

Mechanism present, wording absent. `skills/1-hourly/kickstart/SKILL.md:640` (the sentence PR #1765 added, citing #1763): "On a new run, pass each of the plan's pre-launch decisions as `--decision "<id>: <question>"`; put the lines printed by `run_record.py validate <run record> --require-launch-ready` in the single operator ask (#1328 R8, #1763), record the answers in place of `PENDING` and the grant in place of `NOT YET GRANTED`, and proceed to Step 3 only once that check exits 0." It omits the issue's two remaining requirements: live-checking prerequisites (e.g. deployed skill revision) and reconciling every planned remote write (setup, lane, checkpoint, run-record, merge) against grants already given. Code side is done and out of scope for changes: `build_queue.py:453` `--decision` (repeatable), `:409` emits `- DECISION <id> ... PENDING`; `run_record.py:825-838` `launch_blockers` refuses while the `## Authority granted (one grant, covers the whole run)` block (built at `build_queue.py:64`) has `NOT YET GRANTED` or a whole-word `PENDING`, wired at `run_record.py:848-849` and `:899-903`. PR #1765 (merged 2026-12-02) states in its body: "Interim bullet #1763 is still open; this adds the mechanism and the SKILL sentence cites #1763 / #1328 R8 rather than duplicating it." Baseline probes: `live-check|live check` on SKILL.md — 0 matches; `planned remote write|reconciles the plan` on SKILL.md — 0 matches (the file's only `reconcil*` text is merge-cleanup/wave-reconcile wording, unrelated). No suite under `test/` covers kickstart/run_record/build_queue; GH-831 forbids a new one.

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] Kickstart section 6 Step 2, before any Step 3 write, requires the parent to live-check prerequisites (e.g. deployed skill revision)
- [ ] Kickstart section 6 Step 2 requires reconciling the plan's open decisions and every planned remote write (setup, lane, checkpoint, run-record, merge) against grants already given
- [ ] All of it goes in ONE operator ask, and the answer is recorded in the Authority block
- [ ] No new tooling and no planner module are added, and /workhorse or /consult are unchanged (issue out-of-scope respected)
- [ ] The existing enforcement wiring (--decision, run_record.py validate --require-launch-ready exiting 0 before Step 3) remains intact and cited (#1328 R8, #1763)

## PRS

Ledger selection `rmi-01M94HZDKQ1WQ82TGWND749SPT` · rated **50/40/50/90** · no override.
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
      "path": "TESTS-RESULTS/2026-12-05+GH-1763/manual-check.txt"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1763/provenance.jsonl"
    }
  ],
  "artifacts": [
    "skills/1-hourly/kickstart/SKILL.md",
    "TESTS-RESULTS/2026-12-05+GH-1763/manual-check.txt",
    "TESTS-RESULTS/2026-12-05+GH-1763/provenance.jsonl"
  ],
  "remediation": {
    "source": "issue#1763",
    "criteria": "Before any Step 3 write, Kickstart section 6 Step 2 requires one consolidated operator ask that live-checks prerequisites and reconciles the plan's open decisions and every planned remote write (setup, lane, checkpoint, run-record, merge) against grants already given, with the answer recorded in the Authority block."
  },
  "lanes": {
    "agy_safe": [
      "skills/1-hourly/kickstart/SKILL.md",
      "TESTS-RESULTS/2026-12-05+GH-1763/manual-check.txt",
      "TESTS-RESULTS/2026-12-05+GH-1763/provenance.jsonl"
    ],
    "orchestrator_only": []
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1763/manual-check.txt",
    "TESTS-RESULTS/2026-12-05+GH-1763/provenance.jsonl"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `skills/1-hourly/kickstart/SKILL.md` `TESTS-RESULTS/2026-12-05+GH-1763/manual-check.txt` `TESTS-RESULTS/2026-12-05+GH-1763/provenance.jsonl` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | none |

## Phase 1

- [ ] In skills/1-hourly/kickstart/SKILL.md section 6 Step 2, extend the new-run sentence (line 640) so that before any Step 3 write the parent live-checks prerequisites (e.g. deployed skill revision), reconciles the plan's open decisions and every planned remote write (setup, lane, checkpoint, run-record, merge) against grants already given, and puts all of it in the single operator ask, recording the answer in the Authority block — copying the issue's own wording.
- [ ] Keep the existing --decision / --require-launch-ready wiring and its #1328 R8 / #1763 citations intact; text-only edit, no change to build_queue.py or run_record.py (issue out-of-scope: "New tooling, a planner module"; PR #1765 deliberately skipped scraping plan prose).
- [ ] Do not touch /workhorse or /consult (explicit issue out-of-scope) and do not touch the code scripts.
- [ ] Run bash utils/pdda/pdda.sh run (the documentation gate the pre-push hook runs for a docs-only push) -> expect exit 0; if it requires a CHANGELOG entry, add that line via the orchestrator (CHANGELOG.md is orchestrator_only).
- [ ] Manual check per GH-831 (no new suite): read section 6 Step 2 back and confirm the live-check, planned-remote-write reconcile, one-ask and Authority-block wording are present with citations retained; record the receipt as TESTS-RESULTS/2026-12-05+GH-1763/manual-check.txt with provenance.jsonl, following the precedent TESTS-RESULTS/2026-12-02+GH-1764/manual-check.txt.
- [ ] Re-run both fix-probe greps on the edited file -> expect both to match (bug gone): 'live-check|live check' and 'planned remote write|reconciles the plan'.
- [ ] Sequence with the Day-10 Kickstart PR planned under #1823 (which also carries open PR #1829's deferred SKILL.md:742 R4 rider) so the skill file is not reviewed twice; if #1829 has landed, check the new AGENTS.md/GUIDING-PRINCIPLES.md decision-authority wording for contradictions.
- [ ] The contract has no wording probe. The instruction is the deliverable and its wording is flexible, so a probe for chosen words proved little. The manual check above is the required proof: manual-check.txt ends with RESULT: PASS, and plan QA and the final QA review Step 2 itself.
