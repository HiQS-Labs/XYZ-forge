---
gh_issue: 1671
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1671
title: "Preserve exclusive Jog supervisor lock ownership"
status: "In progress"
created: 2026-11-29
updated: 2026-11-30
owner: Jog-supervisor-owner
doc_type: bugfix
effort: 2
complexity: 3
risk: 4
phases: 1
goal: "Preserve exclusive Jog entry through a prolonged initialization pause and recover a genuinely abandoned lock."
---

# GH-1671 · Preserve exclusive Jog supervisor lock ownership

## Status

| What was just completed | What's next |
|---|---|
| Expanded GH-1671 after reproducing both races on development. | Review the shared ownership transition, implement and qualify. |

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

## Triangulation and implementation

Crossing and costly. The released Python and frozen Bash drivers, linked worktrees
and read-only observers share the marker. Wait for active drivers before upgrading
or reverting. Keep the marker and path, with no ledger or protocol schema rewrite.

Ground: Jog, Python Marathon and Python Relay each read a PID and then remove or
recreate the same lock outside an ownership transaction. Read-only recovery and
status commands consume the existing directory and PID. Nested drivers rely on
RELAY_DRIVER_LOCKED. The graph did not resolve the queried symbols on the stale
primary, so direct reads on development e71aacd0d are the evidence.

Falsify: the retained GH-1653 11-second extended wake and GH-1696 two-reclaimer
probes each exited 1 on e71aacd0d. Both contenders entered in each case. A grace
increase or atomic publication alone cannot close stale-PID reclaim. GH-1579
is the original short initialization race, not a third independent mechanism.

1. Use the existing rtl.py lock resolver, Python fcntl flock pattern, and shared
   directory/PID marker. Serialize inspect/reclaim/publish/release among Jog,
   Python Marathon and Python Relay with a flock on the existing marker parent directory inode. A
   contender finding the short transition busy fails closed. The parent must remain stable. Release waits for the transition and checks ownership.
   Only remove an owned marker on release. Preserve positive live and unknown
   owner handling, exit contracts, Relay stop receipts, Marathon stale telemetry,
   nested bypass, and existing marker locations. Treat EPERM as a live holder.
2. Publish a fully populated PID directory by same-filesystem rename from private staging under Git metadata or the vendored ignored .tick path to avoid an
   observable ownerless initialization window. Reclaim only on the established
   recovery paths. Existing Bash and older versions cannot participate in the
   serialization, so overlapping old/new top-level writers on the same clone or worktree family
   are outside the supported rollout, including simultaneous first acquisition.
   Quiesce all writers before switching versions, runtime modes or refreshing a vendor. Keep frozen Bash twins intact. A live marker remains visible
   to legacy readers and prevents ordinary acquisition by those writers.
   No timeout tuning, new service, additional lock API, or checkpoint changes.
3. Replay the two original red cases against the actual acquisition seams in
   the candidate and require one protected entrant and a stable winner marker.
   Also verify abandoned and dead-owner recovery, sharing between the three
   Python entry points, marker release, linked worktree resolution, and existing
   nested-driver behavior through registered Jog and lock-parity coverage.
   Retain the manual receipts and provenance. No new suite or registry entry.

Unknowns: mixed-version startup and reclamation are outside the guarded Python path. Expansion to a frozen Bash writer or a vendored layout change requires
explicit justification in plan review, with evidence from the corresponding
path. Checkpoint reservation and forced-rewrite hardening remain tracked in
GH-1673 and GH-1697 respectively.

The existing rating 91/86/50/70 covers the verified coordination impact and
operator priority. Retain it. GH-1671 is the single implementation tracker.
Private checkout manifest is keyed by GH-1671.

## Plan review dispositions

The mixed-startup primitive replay entered twice because plain rename replaced
a legacy writer's empty marker. Quiesce legacy top-level writers even during
first admission. Frozen Bash remains unchanged. Nested children inherit the
outer owner's marker. Scope also includes Python Relay and Marathon standalone.

A macOS probe with distinct descriptors verified flock on a directory inode.
This creates no persistent runtime file. Stage under Git metadata for full
clones/worktrees and under the existing ignored .tick path for tracked vendors.
Verify parity and a tracked-vendor clean release. Read errors must fail closed.
