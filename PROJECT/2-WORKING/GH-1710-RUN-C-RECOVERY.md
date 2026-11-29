---
gh_issue: 1710
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1710
title: Fix Run C Kickstart handbook and crash recovery gaps
status: Active
created: 2026-11-29
updated: 2026-11-29
owner: Codex
goal: Make Kickstart repeatable and explicit Jog crash recovery safe.
doc_type: bugfix
effort: 2
complexity: 2
risk: 3
phases: 1
---

## Status

| Step | Status |
| --- | --- |
| Intake and recon | Complete |
| Plan QA | Pending |
| Implementation and focused verification | Pending |
| Final QA and publication | Pending |

## Scope and decision

One PR for [#1710](https://github.com/HiQS-Labs/XYZ-forge/issues/1710), based on
`b697479905a90c9850afa333314edcf06db97c3d`, branch
`fix/XYZ-forge-gh1710-run-c-recovery-2026-11-29`. Checkout manifest key GH-1710.
Origin: [#1695, Run C observations](https://github.com/HiQS-Labs/XYZ-forge/issues/1695#issuecomment-7253363532).
Run C remains a qualification scorecard. PR state: pending.

The bet is that the recovery defects can be fixed at existing boundaries. Recovery and gate changes are
Costly because they affect state replay and qualification; reversion is by commit and preserves old
ledger entries, Tick events and attempt counts. The main risks are dispatching when prior ownership
is ambiguous, reusing a spent token, and hiding required attempt accounting from a standard gate.

The prior-art scan and live issue/PR inspection found distinct work. #1673 is checkpoint reservation,
#1702 changes ordinary retry ordering, #1707 changes merge-cleanup dry-run, and #1708 changes dry-run
admission and isolates its own adapter setup. #1696 and #1697 cover lock-reclaim and remote-rewrite
hardening. Closed #1233 documents preservation of crash leftovers and fresh clone selection.
Merged #1669, #1672 and #1628 address stale evidence, receipt publication and holds respectively.
Merged #1417 established a required gate-accounting admission boundary. The source at the pinned
base still has the Run C gaps below. Plan edits avoid the ordinary retry implementation and the
dry-run and suite prologue hunks touched by those PRs. Before publication, check overlap at hunk level
and recompute the live integration diff.

PRS read-back on 2026-11-29 is rated 85/84/50/70, row
`rmi-01M8M9221Z0VQ7ZNAPCMV9WSXK`, no override. Run C had two distinct blocking symptoms
(#1692 interrupted, #1684 false pre-advance failure), both recoverable with manual assistance.
[#1233](https://github.com/HiQS-Labs/XYZ-forge/issues/1233) supplies older same-class recovery
evidence. Run B's #1685 and #1684 observations concern different defects. A scan of Nov 16–29
versus Nov 2–15 did not establish an incident-rate trend; linked issues and reports are partial
coverage. Priority reflects blocked bounded execution, appeal is neutral, and effort reflects
existing helpers but review and full-gate cost.

## Recon and acceptance

| Gap | Current boundary | Acceptance |
| --- | --- | --- |
| 1 | Kickstart §6 Step 1 omits the run clone, which pushes in Step 3.3. | Walk Steps 1 and 3.3 together; the run clone installs and verifies the normal hook before its push. |
| 2 | `build_queue.py` uses docs/bug labels and filename signals; the daily-goals link alone is insufficient. | An otherwise unclassified, operator-confirmed bug is admitted after applying the canonical bug label and rerunning queue construction before admission. An unclassified target with no such decision stays out. Preserve resume semantics. |
| 3 | Step 4 consumes locally prepared clones after Step 3.3 publishes new development. | Both clean development clones fast-forward along the documented path before Step 4 or its dry-run. Divergence halts instead of overwriting state. |
| 4 | KS-07 in §1 already states the hard-limit rule. §6 Step 7 is the operational entry point. | A host with a 600s kill uses native detached completion that survives the cap, or Transition 3 if the capability is absent. No sleep loop or timer treated as a completion event. |
| 5 | `releases_app.py` dispatches to `jog_retry_build` in `jog_run.py`. Supervised recovery inspects pending/running rows, requires target/receipt identity, and parks a lost result. Plain retry only requeues. Standalone retry-build skips alignment/promotion; `run_marathon_phase` derives a fresh Tick token only when a prior receipt names one. | Explicit retry-build pins the selected disposable root, aligns it, checks holds/staleness, uses existing promotion and dispatch helpers, and names a fresh token in the same phase when no prior receipt exists. A pre-existing done token and its lane count survive. Dirty, ambiguous or held state still refuses. Ordinary wake recovery replays an approved result or parks; it does not auto-fire. |
| 6 | `marathon_drive.py` uses `GATE_SCRUBBED_ENV` mirrored in `gate_env.py`. `validate.sh` admits with the original attempt context before unsetting it for suite children. A directly run Jog adapter suite can inherit lane context into its N0 receipt fixture, where `attest-stub.sh` reads it as the fixture's own attempt. | Scrub `XYZ_HARNESS` in the pre-advance registry/literal. Clear outer `XYZ_ATTEMPT_CONTEXT` at the affected standalone N0 fixture boundary, where a synthetic attestation has no reservation. Preserve the PASS context at standard gate admission and real nested lane attestations. Show inherited-environment failure on the base and success after the fix. |

The graph for the maintained checkout was used to find symbols (generation 2026-11-29T05:15:28Z).
It indexes an older worktree head. Exact pinned source was read for runtime claims, including
the adapter's flagged partial range. This is task-directed recon. Lock internals and wholesale
environment export inventory are separate work.

## Ordered implementation

1. Clarify Kickstart §6 Steps 1–4, 7 and 8, using current queue controls and KS-07/Transition 3.
   Walk the amended recipe, exercising the queue classification and fast-forward/refusal paths
   in fixtures or disposable full clones. Retain owner authority, pending-approval handling
   and the original supervised deadline. Treat explicit retry-build as a separate operator
   decision after inspecting ownership, attempts, prior work and any stored result.
2. Reuse Jog's existing `_jog_align_target` and `promote_contract_to_working` on explicit
   retry-build while holding its existing primary supervisor lock. Apply alignment before
   hold/staleness admission; promotion after lease and before preflight, with the same
   refusal projection as ordinary Jog. Preserve the explicit target requirement and the
   documented fresh-clone recovery for crash leftovers. In `run_marathon_phase` derive the
   receiptless retry token from the effective phase/default token and the persisted execution
   sequence, without altering the phase/lane attempt key or rewriting historical records.
   Check the named root and execution identity, live ownership refusal, and the repeated
   invocation result; smoke lost-result retry and a preserved adjacent recovery path.
3. Extend the existing gate scrub classification for harness selection; keep the locked
   outer accounting context visible through admission. In the already-shipped adapter
   suite scope the N0 synthetic attestation to its own environment. Smoke the inherited
   lane case and a real nested attestation case. Run existing GH-441 and GH-280 suites in
   a disposable full clone with identity brackets. No new suites, registries, schemas,
   watchers, or admission controls.
4. Retain nonempty red/green and smoke evidence with provenance, then run independent
   final QA on the exact code and test commit. Run the classified pre-push route on that
   approved commit from a separate gate clone, verify the ready PR and retire eligible
   checkouts through the targeted procedure.

## QA gates

- Kimi K3 high effort plan and final review, three rounds each.
- Existing suites and retained disposable-clone probes detect the pre-fix failures.
- Exact final revision passes the classified hook and the required hosted checks.
