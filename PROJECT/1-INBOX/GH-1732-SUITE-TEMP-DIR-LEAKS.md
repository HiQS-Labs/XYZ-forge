---
gh_issue: 1732
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1732
title: "validate.sh suites still leak rtl-wt.*/claude-turn-shadow.*/marathon-adjudicated.* into system TMPDIR"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: validate.sh suite owners (relay/marathon test fixtures)
doc_type: bugfix
effort: 3
complexity: 2
risk: 2
phases: 1
ratings_provisional: true
goal: "Attribute and fixture-isolate every validate.sh suite that leaves rtl-wt.*, claude-turn-shadow.* or marathon-adjudicated.* entries in the inherited system TMPDIR, using the recorded GH-1726 leak-check method and the gh388 one-line fixture fix."
rating: "pri/sev/appeal/effort 30/30/50/60 · calc 170"
rating_ovr:
is_manual_override: false
---

# GH-1732 · Suite temp-dir leaks

## Status

| What was just completed | What's next |
|---|---|
| Reading-only attribution: all four mint sites and their kill-unsafe cleanup paths located and quoted at baseline; the recorded TESTS-RESULTS/2026-11-30+GH-1726 method and its provenance.jsonl verified; six candidate leaker suites shortlisted and verified to lack TMPDIR isolation today. No suites were run. | Builder runs the per-suite bisect (env TMPDIR=<empty dir>, gh388_leak_check.sh pattern), applies the gh388 one-line TMPDIR fixture to each actual leaker, witnesses a full validate.sh run with a dedicated empty outer TMPDIR in a disposable full clone (GH-564), and retains manual evidence with provenance.jsonl under TESTS-RESULTS/2026-12-05+GH-1732/ (GH-831: no new tests). |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1732/research/GH-1732.md`.

### Current behavior and boundaries

Mint sites at baseline: `relay-automation/relay-turn-lib.sh:789` `wt="$(mktemp -d "${wt_root}/rtl-wt.XXXXXX")"` with `wt_root="${TMPDIR:-/tmp}"` (line 779), `.seedsig` sibling at line 854; `relay-automation/claude-turn.sh:196` `mktemp -d "${TMPDIR:-/tmp}/claude-turn-shadow.XXXXXX"` (default non-empty CLAUDE_BLOCK_CMDS); `utils/py/claude-turn.py:136` `tempfile.mkdtemp(prefix="claude-turn-shadow.")`; `relay-automation/marathon.sh:585` `mktemp "${TMPDIR:-/tmp}/marathon-adjudicated.XXXXXX"`. Cleanup is kill-unsafe: claude-turn.sh rm only at 224/239, claude-turn.py at 252-253, marathon.sh rm at 680/687/710, rtl_worktree_end at relay-turn-lib.sh:1036-1042 — a hard kill between mint and cleanup leaks into the inherited TMPDIR. Only 5 suites self-isolate TMPDIR (gh251, gh358, gh388, gh415, relay-xyz-skill-guard). Candidate leakers (real turn/marathon paths + kill/abandon, no isolation): test/relay-turn-timeout.sh, test/gh369-group-kill.sh, test/gh432-failed-turn-persist.sh, test/marathon-closeout.sh, test/gh491-gate-only-refire.sh, test/xyz-harness-hooks.sh. Precedent fix: test/gh388-run-log-durability.sh:166-167 `mkdir -p "$WORK/rtl-tmp"; export TMPDIR="$WORK/rtl-tmp"` (constraint at 165: TMPDIR inside the repo makes relay-turn-lib relocate worktrees, GH-236). Recorded method with provenance: TESTS-RESULTS/2026-11-30+GH-1726/gh388_leak_check.sh. The 17-entry count and exact per-suite attribution are not re-verifiable without running the gate; the bisect is the issue's own first step.

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] A full ./validate.sh run leaves no fresh rtl-wt.* / rtl-wt.*.seedsig / claude-turn-shadow.* / marathon-adjudicated.* entries in the outer temp dir (the issue's find "$TMPDIR" -maxdepth 1 \( -name 'rtl-wt.*' -o -name 'claude-turn-shadow.*' -o -name 'marathon-adjudicated.*' \) -newer <gate start marker> finds nothing)
- [ ] Each validate.sh suite that launches real relay/marathon/claude turns is bisected by running it with env TMPDIR=<empty dir> and listing the dir afterwards, as in TESTS-RESULTS/2026-11-30+GH-1726/gh388_leak_check.sh
- [ ] Every leaker found by the bisect gets the same one-line fixture fix gh388 got
- [ ] gh388 remains not one of them: test/gh388-run-log-durability.sh still leaves a dedicated empty outer TMPDIR empty (gh388_leak_check.sh exit 0)
- [ ] No new tests (GH-831); manual evidence retained under TESTS-RESULTS/<date>+GH-1732/ with provenance.jsonl

## PRS

Ledger selection `rmi-01M94J4DQEJFMBHVQ29EK62BA4` · rated **30/30/50/60** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash validate.sh",
  "fix_probes": [
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1732/provenance.jsonl"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1732/bisect-leak.log"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1732/fullgate-leak-check.log"
    }
  ],
  "artifacts": [
    "test/relay-turn-timeout.sh",
    "test/gh369-group-kill.sh",
    "test/gh432-failed-turn-persist.sh",
    "test/marathon-closeout.sh",
    "test/gh491-gate-only-refire.sh",
    "test/xyz-harness-hooks.sh",
    "TESTS-RESULTS/2026-12-05+GH-1732/provenance.jsonl",
    "TESTS-RESULTS/2026-12-05+GH-1732/bisect-leak.log",
    "TESTS-RESULTS/2026-12-05+GH-1732/fullgate-leak-check.log"
  ],
  "remediation": {
    "source": "issue#1732",
    "criteria": "A full validate.sh run with a dedicated empty outer TMPDIR leaves no fresh rtl-wt.*/rtl-wt.*.seedsig/claude-turn-shadow.*/marathon-adjudicated.* entries (the issue's find -newer <gate start marker> returns nothing), and every leaker found by the recorded bisect carries the gh388 one-line TMPDIR fixture. The six suites are a bisect seed, not proof: a leaker found outside this list stops the lane for a contract refresh, never a wider allowlist. The gate is the full registry; the proof is the leak count after it, kept as the retained manual evidence (zero entries for the three families in a dedicated empty outer TMPDIR)."
  },
  "lanes": {
    "agy_safe": [
      "test/relay-turn-timeout.sh",
      "test/gh369-group-kill.sh",
      "test/gh432-failed-turn-persist.sh",
      "test/marathon-closeout.sh",
      "test/gh491-gate-only-refire.sh",
      "test/xyz-harness-hooks.sh",
      "TESTS-RESULTS/2026-12-05+GH-1732/provenance.jsonl",
      "TESTS-RESULTS/2026-12-05+GH-1732/bisect-leak.log",
      "TESTS-RESULTS/2026-12-05+GH-1732/fullgate-leak-check.log"
    ],
    "orchestrator_only": []
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1732/provenance.jsonl",
    "TESTS-RESULTS/2026-12-05+GH-1732/bisect-leak.log",
    "TESTS-RESULTS/2026-12-05+GH-1732/fullgate-leak-check.log"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `test/relay-turn-timeout.sh` `test/gh369-group-kill.sh` `test/gh432-failed-turn-persist.sh` `test/marathon-closeout.sh` `test/gh491-gate-only-refire.sh` `test/xyz-harness-hooks.sh` `TESTS-RESULTS/2026-12-05+GH-1732/provenance.jsonl` `TESTS-RESULTS/2026-12-05+GH-1732/bisect-leak.log` `TESTS-RESULTS/2026-12-05+GH-1732/fullgate-leak-check.log` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/_setup.sh` |

## Phase 1

- [ ] Bisect: for each suite under test/ that launches real relay/marathon/claude turns (start from the six candidates in the receipt), run the gh388_leak_check.sh pattern with a dedicated empty outer TMPDIR and list the dir afterwards -> expect each leaker to show >=1 rtl-wt.*/.seedsig/claude-turn-shadow.*/marathon-adjudicated.* entry (red control recorded); exonerated suites get no edit and are listed as exonerated in bisect-leak.log
- [ ] Fix each leaker with the gh388 one-line fixture: `mkdir -p "$WORK/rtl-tmp"; export TMPDIR="$WORK/rtl-tmp"` inside the suite's own WORK dir, removed by its shared trap -> expect the TMPDIR target under WORK, never inside the repo root (GH-236 worktree relocation)
- [ ] Re-run the per-suite leak check on each fixed suite -> expect suite green AND outer dir empty
- [ ] Witness in a disposable FULL CLONE (GH-564, never a valued clone/worktree): `OUT=$(mktemp -d); env TMPDIR="$OUT" ./validate.sh; find "$OUT" -maxdepth 1 \( -name 'rtl-wt.*' -o -name 'claude-turn-shadow.*' -o -name 'marathon-adjudicated.*' \)` -> expect no output (this also covers parallel-only leaks the serial bisect can miss)
- [ ] Retain manual evidence under TESTS-RESULTS/2026-12-05+GH-1732/ with provenance.jsonl (GH-430); no new test suite, no validate.sh TESTS entry (GH-831)
- [ ] If the bisect finds a leaker outside the six suites in this contract, stop and have the capture refreshed through Conveyor; do not edit a file outside the artifact list.
- [ ] Done rule: the gate is the full registry and passing it does not show the outer temp directory was left clean. fullgate-leak-check.log must record the find command in the full-clone step returning nothing and end with the line LEAK-CHECK: 0 entries. Without that line the item is not done.
