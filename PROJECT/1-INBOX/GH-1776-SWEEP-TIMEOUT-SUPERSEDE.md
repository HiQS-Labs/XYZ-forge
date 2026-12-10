---
gh_issue: 1776
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1776
title: "merge-cleanup: auto sweep timeout survives the Small suite; timeout verdicts replaceable by --record-sweep"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: merge-cleanup skill maintainer
doc_type: bugfix
effort: 2
complexity: 2
risk: 3
phases: 1
ratings_provisional: true
goal: "Make the post-merge auto sweep timeout cover the sequential Small suite, label a timed-out sweep as timeout instead of findings, and let --record-sweep supersede a findings verdict covering the same landings while keeping the prior verdict in the record."
rating: "pri/sev/appeal/effort 65/60/50/80 · calc 255"
rating_ovr:
is_manual_override: false
---

# GH-1776 · sweep timeout + supersede

## Status

| What was just completed | What's next |
|---|---|
| Research verified both defects at the prepared commit: DEFAULT_SWEEP_TIMEOUT_S = 900 with timeouts recorded as verdict: findings (merge_cleanup.py 3803/3819-3825), and record_sweep exiting 2 on any verdict-covered batch with no supersede branch (3879-3882); probes, gate, and doc pins identified. | Builder implements the two-part fix in merge_cleanup.py and batch_record.py, keeps test/gh436-merge-cleanup.py and SKILL.md truthful for the changed behavior, and runs bash test/gh436-merge-cleanup.sh unsandboxed. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1776.md`.

### Current behavior and boundaries

`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3803` pins `DEFAULT_SWEEP_TIMEOUT_S = 900`; `run_auto_sweep` (3806-3807) defaults to it and the only call site (3725) passes no timeout, so the sequential Small suite (~904s in batch #1774) always times out. On `subprocess.TimeoutExpired` (3819-3825) the verdict is built as `verdict: findings` with a `- [ ] Post-merge regression sweep timed out after {timeout}s` item — a timeout is labeled findings, not timeout. `batch_record.py:245-247` (`qa_pending`) returns false once a verdict's `covers` set equals the landed set, so that timeout verdict permanently blocks re-recording: `record_sweep` (merge_cleanup.py:3861) exits 2 at 3879-3882 with `REFUSING to record: merge batch '<id>' is not QA pending (nothing landed in it lacks a recorded verdict)`, and no supersede path exists (`supersede`: 0 matches in both scripts). A `verdict: timeout` label additionally requires extending `VERDICTS = ("clean", "findings", "deferred")` (batch_record.py:30) since line 583 rejects other values. The issue's `--batch ID` alternative is already satisfied by landed GH-1780 (commit 42abeb7ef, enforced at merge_cleanup.py:3868-3872), so part 2 reduces to the supersede path. SKILL.md pins the current behavior at lines 22, 100, 493-502, 571 and must change in the same PR.

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution. Scope: for part 2 the issue allows two routes, superseding a verdict that covers the same landings, or an explicit --batch ID target. This contract carries the supersession route only. If the operator chooses the batch target, the contract is refreshed first.

- [ ] The auto-sweep timeout covers the sequential Small suite (take it from the policy or the gate tier, or raise the default with margin).
- [ ] A timeout is labeled as `timeout`, not as `findings`.
- [ ] --record-sweep can supersede a `findings` verdict that covers the same landings, keeping the history in the record.
- [ ] A fake sweep that exceeds the cap leaves a re-recordable state; --record-sweep then records `clean` on that batch only.

## PRS

Ledger selection `rmi-01M94H0KNN2775N7DNRCY1RNR3` · rated **65/60/50/80** · no override.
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
      "path": "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py",
      "pattern": "verdict: findings.*timed out after"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1776/timeout-verdict.txt"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1776/supersede-replay.txt"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1776/provenance.jsonl"
    }
  ],
  "artifacts": [
    "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py",
    "skills/2-daily/merge-cleanup/scripts/batch_record.py",
    "skills/2-daily/merge-cleanup/SKILL.md",
    "test/gh436-merge-cleanup.py",
    "TESTS-RESULTS/2026-12-05+GH-1776/timeout-verdict.txt",
    "TESTS-RESULTS/2026-12-05+GH-1776/supersede-replay.txt",
    "TESTS-RESULTS/2026-12-05+GH-1776/provenance.jsonl"
  ],
  "remediation": {
    "source": "issue#1776",
    "criteria": "A sweep exceeding the cap is labeled timeout, not findings, and --record-sweep supersedes a findings verdict covering the same landings with history kept; a fake over-cap sweep leaves a re-recordable state that records clean on that batch only. This contract carries the supersession route; the issue's batch-target route needs a refreshed contract. The gate pins shapes; the two witness receipts are the proof."
  },
  "lanes": {
    "agy_safe": [
      "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py",
      "skills/2-daily/merge-cleanup/scripts/batch_record.py",
      "skills/2-daily/merge-cleanup/SKILL.md",
      "test/gh436-merge-cleanup.py",
      "TESTS-RESULTS/2026-12-05+GH-1776/timeout-verdict.txt",
      "TESTS-RESULTS/2026-12-05+GH-1776/supersede-replay.txt",
      "TESTS-RESULTS/2026-12-05+GH-1776/provenance.jsonl"
    ],
    "orchestrator_only": []
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1776/timeout-verdict.txt",
    "TESTS-RESULTS/2026-12-05+GH-1776/supersede-replay.txt",
    "TESTS-RESULTS/2026-12-05+GH-1776/provenance.jsonl"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` `skills/2-daily/merge-cleanup/scripts/batch_record.py` `skills/2-daily/merge-cleanup/SKILL.md` `test/gh436-merge-cleanup.py` `TESTS-RESULTS/2026-12-05+GH-1776/timeout-verdict.txt` `TESTS-RESULTS/2026-12-05+GH-1776/supersede-replay.txt` `TESTS-RESULTS/2026-12-05+GH-1776/provenance.jsonl` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/gh267-express-skill.sh` `test/gh549-work-events.sh` |

## Phase 1

- [ ] Re-read issue #1776 and the receipt; confirm the bug-marker probe reads 'bug present' at the prepared commit and that neither witness receipt exists yet.
- [ ] Part 1a: make the auto-sweep timeout cover the sequential Small suite in merge_cleanup.py — derive it from policy or the gate tier, or raise DEFAULT_SWEEP_TIMEOUT_S with margin (issue's own examples); the call site at 3725 passes no explicit timeout.
- [ ] Part 1b: record a timed-out sweep as verdict timeout, not findings — extend VERDICTS and the record_verdict grammar in batch_record.py and build the timeout verdict with its evidence tail in run_auto_sweep (3819-3830).
- [ ] Part 2: in record_sweep (merge_cleanup.py:3861) allow superseding a findings verdict that covers the same landings, keeping the prior verdict as history in the batch record; keep the exit-2 refusal for cases outside that scope.
- [ ] Keep test/gh436-merge-cleanup.py truthful for the changed pins (timeout label, supersede path, narrowed QA-pending refusal, issue's regression scenario); no new suite (GH-831).
- [ ] Update SKILL.md lines 22, 100, 493-502, 571, 577 in the same PR; coordinate with open PR #1824 which also edits SKILL.md.
- [ ] Run the gate unsandboxed in a disposable full clone: bash test/gh436-merge-cleanup.sh -> expect pass.
- [ ] test/gh436-merge-cleanup.py is in the artifact list and belongs to the builder lane; it pins the old timeout behavior near line 1083.
- [ ] Witness receipts (required): TESTS-RESULTS/2026-12-05+GH-1776/timeout-verdict.txt records that the auto-sweep timeout now exceeds the sequential Small suite's duration (the constant raised, or the timeout taken from the policy or the gate tier), a sweep driven past its cap, and the verdict the batch record then holds (timeout, with its evidence tail). supersede-replay.txt records the issue's regression test: a fake sweep that exceeds the cap leaves a re-recordable state and --record-sweep then records clean on that batch only, with the earlier verdict kept as history. The gate bash test/gh436-merge-cleanup.sh pins shapes; it does not by itself show the supersede path on the same batch, provenance.jsonl cites the commands (GH-430). Done means the gate passes and both text receipts exist, each ending with RESULT: PASS.

## Merge evidence

- PR #1791 merged 2026-12-05 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1860 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
