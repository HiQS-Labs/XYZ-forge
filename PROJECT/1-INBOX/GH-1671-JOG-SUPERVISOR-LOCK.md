---
gh_issue: 1671
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1671
title: "Keep the Jog supervisor lock exclusive during initialization"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-11-29
updated: 2026-11-29
owner: Jog-supervisor-owner
doc_type: bugfix
effort: 2
complexity: 3
risk: 4
phases: 1
goal: "Preserve exclusive Jog entry through a prolonged initialization pause and recover a genuinely abandoned lock."
---

# GH-1671 · Keep the Jog supervisor lock exclusive during initialization

## Status

| What was just completed | What's next |
|---|---|
| Grounded the capture and checked the proposed scope against the live issue. | Review and land the Conveyor preparation, then have Jog revalidate before any execution pickup. |

## Recon Map

Prepared against `origin/development` at `b257020386632a82638351bd5fa300d858219b08`. The indexed primary was at `e22fd2374b54af062cfc661f9eaa65d22aa85fba`. Its graph supplied leads, with exact source and test ranges read in the disposable clone. Selection was bounded to three open issues and one read-only research attempt, with a deadline of 21:06:39 UTC on 2026-11-29. Implementation starts with the named subsystem owner after pickup.

### Current behavior and boundaries

- `utils/py/jog_run.py:1730–1809` owns this directory and its PID record. `acquire` creates the shared directory before publishing the PID. An unsupervised contender can reclaim an empty directory once the ten-second grace elapses. Conservative entries reject an unknown owner, and known live PIDs block acquisition. `release` removes the directory for an acquirer.
- `utils/py/jog_run.py:789,903,1123,3050,3086,3276,3353` acquires through recovery, retry, alignment, coordinator wake and target runner paths. After acquisition, Jog sets `RELAY_DRIVER_LOCKED=1`; nested Marathon and Relay honor it at `utils/py/marathon_drive.py:1403–1450` and `utils/py/relay_drive.py:669–721`. Their standalone paths use the same directory and PID record. Shared path resolution lives at `utils/py/rtl.py:1235`. An unsupervised next wake is the existing path for stale recovery.
- GH-1653's retained round-4 result used an 11-second owner pause and observed the wake enter. The prior probe instruments the old PID write. A candidate that moves that seam needs equivalent instrumentation at its real initialization boundary. The Preflight source probe recognizes the current two-step publication, while the two-process replay decides whether a proposed change actually closes the race.
- The lock is shared with existing readers and writers. #1696 records a separate stale numeric PID race. This plan includes safe takeover of the owner-less case. Compatibility during overlapping old and new processes depends on the builder's protocol choice. Keep the existing path/lifetime contract for those consumers, or surface the conflict for review before changing it. Revert a candidate only after active lock holders finish. The exact macOS publication and reclamation approach remains open.

## Acceptance

- [ ] In a disposable fixture, pause the first live owner for 11 seconds or longer immediately before it would establish visible ownership. A second unsupervised wake never enters its protected body, and the original enters once after release.
- [ ] An actually abandoned owner-less lock remains recoverable on the supported wake path. A visible live holder still excludes another entrant, and simultaneous contenders cannot both claim a recoverable lock.
- [ ] Run `bash test/gh280-jog-marathon-adapter.sh` in a disposable full clone. Retain the pre-fix red and candidate green manual interleaving with process exit codes and protected-entry counts.

### Scope and tolerances

Keep the change in the supervisor lock implementation. The existing Jog adapter suite may be adjusted only where necessary to model its actual boundary. The manual replay may adapt its synchronization seam to the candidate. Preserve existing stale-owner recovery and nested-driver coordination. This plan leaves the lock primitive and publication mechanism to implementation and review. If the fix needs another writer, a lock-path migration or a registry change, return to plan review.

### Rating rationale

Priority 91 reflects Run D's immediate dependency. Severity 86 reflects the possibility of concurrent coordination writes after loss of mutual exclusion, with a narrow and controlled reproduction and no observed production loss. Appeal is neutral 50. Cheapness 70 reflects a bounded owner path with timing and macOS coexistence checks. GitHub title/body searches for driver lock in Nov 16–29 versus Nov 02–15 found the live-owner witness and the separate stale-PID race (#1696) in the recent window and no confirmed same-seam witness in the earlier results. #1719 is a reference to the same witness. Comments, local incidents and unindexed descriptions limit trend certainty.

## Evidence identities

- `utils/py/jog_run.py` · Git blob `b8c32cf609a7c2041ae1b60e4846130870a6a2ca` · SHA-256 `d15b9316f961c0fcf34ce458eaa283931ec97cfbbb6d0def9ef169c94b8db533`
- `test/gh280-jog-marathon-adapter.sh` · Git blob `072448107431b8759ddae2067ab9949d7b9a84a6` · SHA-256 `1eee008b1d3956f6dd10ba4fcd961c3477d349c1d6459c678aa8f615d994d616`
- `TESTS-RESULTS/2026-11-27+GH-1653/final-qa-r4-probe-wake-extended.sh` · Git blob `d4d8a480277c6fa6d44f40b6c85e816f55e174fc` · SHA-256 `a4eb18537bebbdfb104921b5183cf759d8cfdf496136bd3539d92b565ccc6ac8`
- `TESTS-RESULTS/2026-11-27+GH-1653/final-qa-r4-probe-wake-extended.log` · Git blob `7aa37146a8590fe79bf37c57ac39360f5af9476c` · SHA-256 `a2131fcdc6baf5291b94e4581fbfd371f59d90d1095ccf184759820a981f55ae`
- `TESTS-RESULTS/2026-11-27+GH-1653/final-qa-r3-probe-wake.sh` · Git blob `5ad3d60c8c3abc4346a3d259cf9955c65803ae36` · SHA-256 `81d99d0036205c99c5de24b9ceab85f2e5c6e54f9374763a186025c16ab643ba`

## PRS

Ledger selection `rmi-01M8MHVD9TRCSNTCD8X7XJQHND` · rated **91/86/50/70** · no override.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "b257020386632a82638351bd5fa300d858219b08",
  "gate": "bash test/gh280-jog-marathon-adapter.sh",
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "utils/py/jog_run.py",
      "pattern": "(?ms)^class JogSupervisorLock:\\n(?:(?!^class |^def ).)*?^    def acquire\\(self\\):\\n        try:\\n            os\\.mkdir\\(self\\.lock_dir\\)\\n(?:(?!^    def ).)*?^            with open\\(os\\.path\\.join\\(self\\.lock_dir, \\\"pid\\\"\\), \\\"w\\\"\\) as f:"
    }
  ],
  "artifacts": [
    "utils/py/jog_run.py",
    "test/gh280-jog-marathon-adapter.sh"
  ],
  "remediation": {
    "source": "https://github.com/HiQS-Labs/XYZ-forge/issues/1671",
    "criteria": "In a controlled two-process check, a live owner paused for more than 10 seconds before owner information is published retains exclusive entry. Unsupervised wake refuses, owner enters once after release, and a genuinely abandoned owner-less lock remains recoverable. Existing Jog lock and recovery cases pass."
  }
}
```

## Merge evidence

- PR #1721 merged 2026-11-29 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
