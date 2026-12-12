# Marathon Phase gh-1685-jog-retry-ordering
STATUS: Approved
NEXT: agy (Reviewer)

<!-- marathon-drive: task=MARATHON-GH-1685-JOG-RETRY-ORDERING-TURN builder=codex reviewer=agy round-cap=9 -->

## Phase Brief

# Marathon preflight packet — gh-1685-jog-retry-ordering

- Generated: 2026-11-29T06:34:02Z
- Mode: gh-bundle
- Sources: /Users/noelsaw/flywheel-runC-exec/PROJECT/2-WORKING/GH-1685-JOG-RETRY-ORDERING.md 
- Target root: /Users/noelsaw/flywheel-runC-exec (development @ 0d76afc80)
- Suggested branch: `marathon/gh-1685-jog-retry-ordering-2026-11-29` (branch_ready=false — carve-out: risk=1/independent zone, proceed on the current branch without asking)
- Verdict: ready
- Source issue state: OPEN.
- Gate: `bash test/jog-queue.sh`

- Artifacts: utils/py/releases_app.py,test/jog-queue.sh,test/gh103-timeline-exporter.sh,test/gh105-vendor-releases-addon.sh,test/gh168-wave-reconcile-scope.sh,test/gh197-vendor-tier-split.sh,test/gh202-wave-reconcile-issue-state.sh,test/gh232-wave-reconcile-multiphase.sh,test/gh238-hq-releases-mode.sh,test/gh239-hq-status-releases-mode.sh,test/gh257-roadmap-ledger-fixes.sh,test/gh267-express-skill.sh,test/gh269-roadmap-retired.sh,test/gh280-jog-marathon-adapter.sh,test/gh290-ate-variation-grid.sh,test/gh32-release-target-advisory.sh,test/gh32-releases-app.sh,test/gh32-releases-artifacts.sh,test/gh349-releases-roadmap-vendored.sh,test/gh351-manifest-unship.sh,test/gh358-wave-reconcile-vendored-paths.sh,test/gh360-dump-multiline-values.sh,test/gh360-scoped-receipt-chain-rebuild.sh,test/gh39-releases-project-sync.sh,test/gh429-wave-reconcile-vendored-observe.sh,test/gh496-phase2-reconciliation-views.sh,test/gh525-unshipped-version-tokens.sh,test/gh527-issue-url-repair.sh,test/gh53-releases-merge-resolve.sh,test/gh54-merged-dump-refusals.sh,test/gh549-work-events.sh,test/gh567-roadmap-dashboard-retired.sh,test/gh568-releases-md-retired.sh,test/gh57-live-merge-resolve.sh,test/gh57-releases-fuzz.sh,test/gh642-consumer-fruit.sh,test/gh69-roadmap-shadow.sh,test/gh703-raw-text-asterisk.sh,test/gh75-dashboard.sh,test/hq-park-synthesis.sh,test/wave-reconcile.sh,test/xyz-vendor.sh,test/_setup.sh,test/lib/fixture-guard.sh
- Suggested turn budget: `turn_timeout_s: 1800` in this phase's MARATHON.yaml entry (≈ 7447 LOC across 44 artifact(s) — over the 900s default, so it needs headroom). marathon.sh reads that field and applies it to the phase; the value is a starting point, not a measurement.
- Auto-included covering tests/helpers: test/gh103-timeline-exporter.sh,test/gh105-vendor-releases-addon.sh,test/gh168-wave-reconcile-scope.sh,test/gh197-vendor-tier-split.sh,test/gh202-wave-reconcile-issue-state.sh,test/gh232-wave-reconcile-multiphase.sh,test/gh238-hq-releases-mode.sh,test/gh239-hq-status-releases-mode.sh,test/gh257-roadmap-ledger-fixes.sh,test/gh267-express-skill.sh,test/gh269-roadmap-retired.sh,test/gh280-jog-marathon-adapter.sh,test/gh290-ate-variation-grid.sh,test/gh32-release-target-advisory.sh,test/gh32-releases-app.sh,test/gh32-releases-artifacts.sh,test/gh349-releases-roadmap-vendored.sh,test/gh351-manifest-unship.sh,test/gh358-wave-reconcile-vendored-paths.sh,test/gh360-dump-multiline-values.sh,test/gh360-scoped-receipt-chain-rebuild.sh,test/gh39-releases-project-sync.sh,test/gh429-wave-reconcile-vendored-observe.sh,test/gh496-phase2-reconciliation-views.sh,test/gh525-unshipped-version-tokens.sh,test/gh527-issue-url-repair.sh,test/gh53-releases-merge-resolve.sh,test/gh54-merged-dump-refusals.sh,test/gh549-work-events.sh,test/gh567-roadmap-dashboard-retired.sh,test/gh568-releases-md-retired.sh,test/gh57-live-merge-resolve.sh,test/gh57-releases-fuzz.sh,test/gh642-consumer-fruit.sh,test/gh69-roadmap-shadow.sh,test/gh703-raw-text-asterisk.sh,test/gh75-dashboard.sh,test/hq-park-synthesis.sh,test/wave-reconcile.sh,test/xyz-vendor.sh,test/_setup.sh,test/lib/fixture-guard.sh

This packet is the producer's output. The orchestrator launches the run; the planner does not
(GUIDING-PRINCIPLES.md §8).

## Acceptance criteria — the build is DONE when these hold
*Inlined verbatim from `/Users/noelsaw/flywheel-runC-exec/PROJECT/2-WORKING/GH-1685-JOG-RETRY-ORDERING.md` (its `## Acceptance` section, 3 criterion(a)). Continuation lines included; if a
criterion here reads as a fragment, that is the source text, not a truncation.*
*Verified against [issue #1685](https://github.com/HiQS-Labs/XYZ-forge/issues/1685) — 3/3 criteria copied verbatim from issue #1685.*  [Unverified — no citation]
- [ ] Retrying a row that sits before a hold row keeps it before the hold.
- [ ] The attempt count is unchanged by the retry, as today.
- [ ] The proof is in the existing Jog suite.

## Scope lock — builder, do exactly this and nothing else
- Edit ONLY: `utils/py/releases_app.py,test/jog-queue.sh,test/gh103-timeline-exporter.sh,test/gh105-vendor-releases-addon.sh,test/gh168-wave-reconcile-scope.sh,test/gh197-vendor-tier-split.sh,test/gh202-wave-reconcile-issue-state.sh,test/gh232-wave-reconcile-multiphase.sh,test/gh238-hq-releases-mode.sh,test/gh239-hq-status-releases-mode.sh,test/gh257-roadmap-ledger-fixes.sh,test/gh267-express-skill.sh,test/gh269-roadmap-retired.sh,test/gh280-jog-marathon-adapter.sh,test/gh290-ate-variation-grid.sh,test/gh32-release-target-advisory.sh,test/gh32-releases-app.sh,test/gh32-releases-artifacts.sh,test/gh349-releases-roadmap-vendored.sh,test/gh351-manifest-unship.sh,test/gh358-wave-reconcile-vendored-paths.sh,test/gh360-dump-multiline-values.sh,test/gh360-scoped-receipt-chain-rebuild.sh,test/gh39-releases-project-sync.sh,test/gh429-wave-reconcile-vendored-observe.sh,test/gh496-phase2-reconciliation-views.sh,test/gh525-unshipped-version-tokens.sh,test/gh527-issue-url-repair.sh,test/gh53-releases-merge-resolve.sh,test/gh54-merged-dump-refusals.sh,test/gh549-work-events.sh,test/gh567-roadmap-dashboard-retired.sh,test/gh568-releases-md-retired.sh,test/gh57-live-merge-resolve.sh,test/gh57-releases-fuzz.sh,test/gh642-consumer-fruit.sh,test/gh69-roadmap-shadow.sh,test/gh703-raw-text-asterisk.sh,test/gh75-dashboard.sh,test/hq-park-synthesis.sh,test/wave-reconcile.sh,test/xyz-vendor.sh,test/_setup.sh,test/lib/fixture-guard.sh` (plus the relay file). Any other edit is reverted and FAILS the turn.
- Do NOT run ANY test or gate yourself — not `bash test/jog-queue.sh`, and NOT `test/jog-queue.sh,test/gh103-timeline-exporter.sh,test/gh105-vendor-releases-addon.sh,test/gh168-wave-reconcile-scope.sh,test/gh197-vendor-tier-split.sh,test/gh202-wave-reconcile-issue-state.sh,test/gh232-wave-reconcile-multiphase.sh,test/gh238-hq-releases-mode.sh,test/gh239-hq-status-releases-mode.sh,test/gh257-roadmap-ledger-fixes.sh,test/gh267-express-skill.sh,test/gh269-roadmap-retired.sh,test/gh280-jog-marathon-adapter.sh,test/gh290-ate-variation-grid.sh,test/gh32-release-target-advisory.sh,test/gh32-releases-app.sh,test/gh32-releases-artifacts.sh,test/gh349-releases-roadmap-vendored.sh,test/gh351-manifest-unship.sh,test/gh358-wave-reconcile-vendored-paths.sh,test/gh360-dump-multiline-values.sh,test/gh360-scoped-receipt-chain-rebuild.sh,test/gh39-releases-project-sync.sh,test/gh429-wave-reconcile-vendored-observe.sh,test/gh496-phase2-reconciliation-views.sh,test/gh525-unshipped-version-tokens.sh,test/gh527-issue-url-repair.sh,test/gh53-releases-merge-resolve.sh,test/gh54-merged-dump-refusals.sh,test/gh549-work-events.sh,test/gh567-roadmap-dashboard-retired.sh,test/gh568-releases-md-retired.sh,test/gh57-live-merge-resolve.sh,test/gh57-releases-fuzz.sh,test/gh642-consumer-fruit.sh,test/gh69-roadmap-shadow.sh,test/gh703-raw-text-asterisk.sh,test/gh75-dashboard.sh,test/hq-park-synthesis.sh,test/wave-reconcile.sh,test/xyz-vendor.sh,test/_setup.sh,test/lib/fixture-guard.sh` either. Those tests create temporary git fixtures/files inside your isolated worktree, which containment treats as off-lane edits and can discard your whole turn. Read them as specs instead; the harness runs the real gate after your turn, outside the worktree.
- Do NOT analyze the roadmap, file issues, or refactor adjacent code. Implement the acceptance criteria above — nothing more.

## Suggested marathon-drive.sh invocation

```bash
XYZ_HARNESS_CONTEXT=swarm XYZ_SESSION_ID=gh-1685-jog-retry-ordering RELAY_WORKTREE_ISOLATION=1 relay-automation/marathon-drive.sh \
  --phase-brief <packet>/packet.md \
  --reviewer agy \
  --builder codex \
  --artifact utils/py/releases_app.py,test/jog-queue.sh,test/gh103-timeline-exporter.sh,test/gh105-vendor-releases-addon.sh,test/gh168-wave-reconcile-scope.sh,test/gh197-vendor-tier-split.sh,test/gh202-wave-reconcile-issue-state.sh,test/gh232-wave-reconcile-multiphase.sh,test/gh238-hq-releases-mode.sh,test/gh239-hq-status-releases-mode.sh,test/gh257-roadmap-ledger-fixes.sh,test/gh267-express-skill.sh,test/gh269-roadmap-retired.sh,test/gh280-jog-marathon-adapter.sh,test/gh290-ate-variation-grid.sh,test/gh32-release-target-advisory.sh,test/gh32-releases-app.sh,test/gh32-releases-artifacts.sh,test/gh349-releases-roadmap-vendored.sh,test/gh351-manifest-unship.sh,test/gh358-wave-reconcile-vendored-paths.sh,test/gh360-dump-multiline-values.sh,test/gh360-scoped-receipt-chain-rebuild.sh,test/gh39-releases-project-sync.sh,test/gh429-wave-reconcile-vendored-observe.sh,test/gh496-phase2-reconciliation-views.sh,test/gh525-unshipped-version-tokens.sh,test/gh527-issue-url-repair.sh,test/gh53-releases-merge-resolve.sh,test/gh54-merged-dump-refusals.sh,test/gh549-work-events.sh,test/gh567-roadmap-dashboard-retired.sh,test/gh568-releases-md-retired.sh,test/gh57-live-merge-resolve.sh,test/gh57-releases-fuzz.sh,test/gh642-consumer-fruit.sh,test/gh69-roadmap-shadow.sh,test/gh703-raw-text-asterisk.sh,test/gh75-dashboard.sh,test/hq-park-synthesis.sh,test/wave-reconcile.sh,test/xyz-vendor.sh,test/_setup.sh,test/lib/fixture-guard.sh \
  --pre-advance-cmd 'bash test/jog-queue.sh' \
  --require-clean
```

## Files in this packet
- `run-candidate.json` — normalized run candidate (provenance + contract + checks)
- `freshness.json` — branch state + fix-still-required probes
- `readiness.json` — remediation readiness verdict
- `lane-plan.json` — Codex / agy / orchestrator lane assignment
- `marathon-invocation.txt` — the invocation hint above
- `marathon-invocation.json` — the same invocation as structured data (`swarm-preflight/marathon-invocation@1`, GH-280); supervisors consume this, never the shell text


---

▶ TAKE YOUR TURN (codex — BUILDER role)

You are the BUILDER for this phase. Read the phase brief above and implement it.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Implement the brief by creating/editing the artifact file(s): utils/py/releases_app.py,test/jog-queue.sh,test/gh103-timeline-exporter.sh,test/gh105-vendor-releases-addon.sh,test/gh168-wave-reconcile-scope.sh,test/gh197-vendor-tier-split.sh,test/gh202-wave-reconcile-issue-state.sh,test/gh232-wave-reconcile-multiphase.sh,test/gh238-hq-releases-mode.sh,test/gh239-hq-status-releases-mode.sh,test/gh257-roadmap-ledger-fixes.sh,test/gh267-express-skill.sh,test/gh269-roadmap-retired.sh,test/gh280-jog-marathon-adapter.sh,test/gh290-ate-variation-grid.sh,test/gh32-release-target-advisory.sh,test/gh32-releases-app.sh,test/gh32-releases-artifacts.sh,test/gh349-releases-roadmap-vendored.sh,test/gh351-manifest-unship.sh,test/gh358-wave-reconcile-vendored-paths.sh,test/gh360-dump-multiline-values.sh,test/gh360-scoped-receipt-chain-rebuild.sh,test/gh39-releases-project-sync.sh,test/gh429-wave-reconcile-vendored-observe.sh,test/gh496-phase2-reconciliation-views.sh,test/gh525-unshipped-version-tokens.sh,test/gh527-issue-url-repair.sh,test/gh53-releases-merge-resolve.sh,test/gh54-merged-dump-refusals.sh,test/gh549-work-events.sh,test/gh567-roadmap-dashboard-retired.sh,test/gh568-releases-md-retired.sh,test/gh57-live-merge-resolve.sh,test/gh57-releases-fuzz.sh,test/gh642-consumer-fruit.sh,test/gh69-roadmap-shadow.sh,test/gh703-raw-text-asterisk.sh,test/gh75-dashboard.sh,test/hq-park-synthesis.sh,test/wave-reconcile.sh,test/xyz-vendor.sh,test/_setup.sh,test/lib/fixture-guard.sh
2. Append a build block to this relay file: `### Round N · Builder · codex` summarizing what you did (files touched, key decisions).
   If a verification the brief asks for could not run (e.g. your sandbox denied a local service), put it on its own line: `unverified: <what> — <why>` (GH-1428).
3. Use this exact tick binary (run it from any directory): /Users/noelsaw/flywheel-runC-exec/bin/tick
   - /Users/noelsaw/flywheel-runC-exec/bin/tick claim MARATHON-GH-1685-JOG-RETRY-ORDERING-TURN --agent codex --paths "marathon-system/gh-1685-jog-retry-ordering/RELAY.md,utils/py/releases_app.py,test/jog-queue.sh,test/gh103-timeline-exporter.sh,test/gh105-vendor-releases-addon.sh,test/gh168-wave-reconcile-scope.sh,test/gh197-vendor-tier-split.sh,test/gh202-wave-reconcile-issue-state.sh,test/gh232-wave-reconcile-multiphase.sh,test/gh238-hq-releases-mode.sh,test/gh239-hq-status-releases-mode.sh,test/gh257-roadmap-ledger-fixes.sh,test/gh267-express-skill.sh,test/gh269-roadmap-retired.sh,test/gh280-jog-marathon-adapter.sh,test/gh290-ate-variation-grid.sh,test/gh32-release-target-advisory.sh,test/gh32-releases-app.sh,test/gh32-releases-artifacts.sh,test/gh349-releases-roadmap-vendored.sh,test/gh351-manifest-unship.sh,test/gh358-wave-reconcile-vendored-paths.sh,test/gh360-dump-multiline-values.sh,test/gh360-scoped-receipt-chain-rebuild.sh,test/gh39-releases-project-sync.sh,test/gh429-wave-reconcile-vendored-observe.sh,test/gh496-phase2-reconciliation-views.sh,test/gh525-unshipped-version-tokens.sh,test/gh527-issue-url-repair.sh,test/gh53-releases-merge-resolve.sh,test/gh54-merged-dump-refusals.sh,test/gh549-work-events.sh,test/gh567-roadmap-dashboard-retired.sh,test/gh568-releases-md-retired.sh,test/gh57-live-merge-resolve.sh,test/gh57-releases-fuzz.sh,test/gh642-consumer-fruit.sh,test/gh69-roadmap-shadow.sh,test/gh703-raw-text-asterisk.sh,test/gh75-dashboard.sh,test/hq-park-synthesis.sh,test/wave-reconcile.sh,test/xyz-vendor.sh,test/_setup.sh,test/lib/fixture-guard.sh"
   - /Users/noelsaw/flywheel-runC-exec/bin/tick ping MARATHON-GH-1685-JOG-RETRY-ORDERING-TURN --agent codex
   - /Users/noelsaw/flywheel-runC-exec/bin/tick release MARATHON-GH-1685-JOG-RETRY-ORDERING-TURN --agent codex --to agy
4. Edit ONLY these paths: marathon-system/gh-1685-jog-retry-ordering/RELAY.md and utils/py/releases_app.py,test/jog-queue.sh,test/gh103-timeline-exporter.sh,test/gh105-vendor-releases-addon.sh,test/gh168-wave-reconcile-scope.sh,test/gh197-vendor-tier-split.sh,test/gh202-wave-reconcile-issue-state.sh,test/gh232-wave-reconcile-multiphase.sh,test/gh238-hq-releases-mode.sh,test/gh239-hq-status-releases-mode.sh,test/gh257-roadmap-ledger-fixes.sh,test/gh267-express-skill.sh,test/gh269-roadmap-retired.sh,test/gh280-jog-marathon-adapter.sh,test/gh290-ate-variation-grid.sh,test/gh32-release-target-advisory.sh,test/gh32-releases-app.sh,test/gh32-releases-artifacts.sh,test/gh349-releases-roadmap-vendored.sh,test/gh351-manifest-unship.sh,test/gh358-wave-reconcile-vendored-paths.sh,test/gh360-dump-multiline-values.sh,test/gh360-scoped-receipt-chain-rebuild.sh,test/gh39-releases-project-sync.sh,test/gh429-wave-reconcile-vendored-observe.sh,test/gh496-phase2-reconciliation-views.sh,test/gh525-unshipped-version-tokens.sh,test/gh527-issue-url-repair.sh,test/gh53-releases-merge-resolve.sh,test/gh54-merged-dump-refusals.sh,test/gh549-work-events.sh,test/gh567-roadmap-dashboard-retired.sh,test/gh568-releases-md-retired.sh,test/gh57-live-merge-resolve.sh,test/gh57-releases-fuzz.sh,test/gh642-consumer-fruit.sh,test/gh69-roadmap-shadow.sh,test/gh703-raw-text-asterisk.sh,test/gh75-dashboard.sh,test/hq-park-synthesis.sh,test/wave-reconcile.sh,test/xyz-vendor.sh,test/_setup.sh,test/lib/fixture-guard.sh. Do NOT run git. Do NOT touch any other file — the harness commits for you.
5. HAND OFF EXPLICITLY (GH-268): after releasing the token, end your turn by naming who acts next —
   "handing off to agy — agy, take your turn." A turn that ends without that line
   leaves a human guessing whether the relay is waiting on them or has stalled. Do this EVERY round,
   not just the first. ALSO, you MUST update the `NEXT:` line at the top of this file to exactly: `NEXT: agy (Reviewer)`

---

▶ TAKE YOUR TURN (agy — REVIEWER role)

You are the REVIEWER for this phase. Read the latest builder block above AND review the artifact file(s) on disk: utils/py/releases_app.py,test/jog-queue.sh,test/gh103-timeline-exporter.sh,test/gh105-vendor-releases-addon.sh,test/gh168-wave-reconcile-scope.sh,test/gh197-vendor-tier-split.sh,test/gh202-wave-reconcile-issue-state.sh,test/gh232-wave-reconcile-multiphase.sh,test/gh238-hq-releases-mode.sh,test/gh239-hq-status-releases-mode.sh,test/gh257-roadmap-ledger-fixes.sh,test/gh267-express-skill.sh,test/gh269-roadmap-retired.sh,test/gh280-jog-marathon-adapter.sh,test/gh290-ate-variation-grid.sh,test/gh32-release-target-advisory.sh,test/gh32-releases-app.sh,test/gh32-releases-artifacts.sh,test/gh349-releases-roadmap-vendored.sh,test/gh351-manifest-unship.sh,test/gh358-wave-reconcile-vendored-paths.sh,test/gh360-dump-multiline-values.sh,test/gh360-scoped-receipt-chain-rebuild.sh,test/gh39-releases-project-sync.sh,test/gh429-wave-reconcile-vendored-observe.sh,test/gh496-phase2-reconciliation-views.sh,test/gh525-unshipped-version-tokens.sh,test/gh527-issue-url-repair.sh,test/gh53-releases-merge-resolve.sh,test/gh54-merged-dump-refusals.sh,test/gh549-work-events.sh,test/gh567-roadmap-dashboard-retired.sh,test/gh568-releases-md-retired.sh,test/gh57-live-merge-resolve.sh,test/gh57-releases-fuzz.sh,test/gh642-consumer-fruit.sh,test/gh69-roadmap-shadow.sh,test/gh703-raw-text-asterisk.sh,test/gh75-dashboard.sh,test/hq-park-synthesis.sh,test/wave-reconcile.sh,test/xyz-vendor.sh,test/_setup.sh,test/lib/fixture-guard.sh. REVIEW THE WHOLE FILE, NOT JUST THE DIFF (GH-268): a beta test had this loop reach 'Approved' in two rounds while an independent audit of the same branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN SCOPE; say so explicitly if you find none. DECLARE IT: your review block MUST contain a literal 'swept file: yes' or 'swept file: no' line — without it a reviewer that skipped the sweep is indistinguishable in the transcript from one that did it and found nothing, which is exactly how those 20 issues stayed invisible.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Append a review block: `### Round N · Reviewer · agy` followed by your assessment.
2. If changes needed: add `**Verdict:** Changes requested`, update the `NEXT:` line to exactly `NEXT: codex (Builder)`, then: /Users/noelsaw/flywheel-runC-exec/bin/tick release MARATHON-GH-1685-JOG-RETRY-ORDERING-TURN --agent agy --to codex
3. If satisfied: add `**Verdict:** Approved`, set `STATUS: Approved`, then: /Users/noelsaw/flywheel-runC-exec/bin/tick done MARATHON-GH-1685-JOG-RETRY-ORDERING-TURN --agent agy
3a. GATE EVIDENCE (GH-1428): this phase's gate (`bash test/jog-queue.sh`) is not a focused file-only command, so it runs only in the harness after your turn — do NOT run it. Declare a literal `gate run: no — harness gate` line in your review block.
4. Use this exact tick binary (run it from any directory) for all token operations: /Users/noelsaw/flywheel-runC-exec/bin/tick
   Edit ONLY marathon-system/gh-1685-jog-retry-ordering/RELAY.md (your review block + STATUS). Do NOT edit the artifact yourself — request changes instead. Do NOT run git.
4b. TO VERIFY A FINDING, WRITE PROBE FILES OUTSIDE THE REPO — under $TMPDIR, never inside the
   working tree. Creating even one scratch file in the repo is an off-lane write: containment
   reverts it and FAILS YOUR WHOLE TURN, discarding the review you just did (GH-441). Observed
   2026-08-08: a reviewer found a real latent crash, wrote two probe files in-tree to demonstrate
   it, and lost the turn for doing so — the finding survived only because RELAY.md happens to be
   on your allowlist. `cp` what you need to "$TMPDIR/probe.$$/" and work there instead. Verifying
   is wanted; verifying in-tree is what costs you the turn.
4c. A finding that asks for a behaviour change is a generalization unless you can paste the concrete
   input — a row, a value, a `file:line` — that fails under the current code (GH-681). Every
   `[Blocker]` or `[Should]` requesting a behaviour change MUST carry `Observed input:`,
   `Affected scope:` and `Falsifier:` lines. `Observed input:` accepts two strict, non-speculative forms:
   (1) Form 1 (observed failure or concrete `fileA:line` vs `fileB:line` artifact contradiction), or
   (2) Form 2 (unrunnable runtime hazard trace, permitted ONLY when verification requires an external service,
   multi-process concurrency, or browser/container runtime forbidden here: hop-by-hop `file:line` trace plus
   an exact `Clone probe:` command/script for the Builder's disposable full clone).
   Default severity for an unexecuted Form 2 hazard is `[Should]`; a `[Blocker]` must cite an observed failure
   (Form 1), and an unexecuted Form 2 hazard stays `[Should]` until a probe reproduces it. Read the probe before
   running it — refuse any probe that reaches the network, credentials, or paths outside the disposable clone
   and record the refusal as `[Unverified — clone probe failed/unavailable]` — then any Form 2 finding remains
   pending probe verification until the Builder executes safe `Clone probe:` commands (reproduced → fix +
   before/after output; falsified → `Declined — falsified by clone probe: <cmd → exit + output>`;
   errored/refused/unavailable → stays OPEN as `[Unverified — clone probe failed/unavailable]`, blocking
   `STATUS: Approved` until re-run cleanly or escalated/parked).
   A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
   This includes earlier [Nit] findings; only a newly raised [Nit] on an Approved verdict remains optional.
   The falsifier names the fixture or data and its expected result.
   The Builder may disposition a request lacking these as `Declined — unproven generalization`.
5. HAND OFF EXPLICITLY (GH-268): end your turn by naming who acts next — "handing off to codex —
   codex, take your turn" when requesting changes, or "relay closed, no further turn needed" when
   approving. The beta report singled this out: the Reviewer turn did not tell the user to go back to the
   Producer, so the relay looked stalled when it was simply waiting. Do this EVERY round.


### Round 1 · Builder · codex

- `utils/py/releases_app.py` restores a retried terminal row at its saved position, bounded by the current active queue. The active rows at or after that position shift within the same receipt-backed write. Pending and running rows retain their existing positions, and retry preserves the recorded attempt count.
- `test/jog-queue.sh` records one attempt on GH-103, parks it, and verifies that retry restores GH-103 ahead of GH-102 with one attempt. GH-102 models the pending queue row that a hold would affect at dispatch. The existing one-slot simulated run now expects GH-103 to execute first.
- Static review confirmed the old retry would append GH-103 after GH-102 and fail the new ordering assertion. The regression checks the actual queue state and the simulated dispatch order.

unverified: `bash test/jog-queue.sh` and an executed pre-fix red control — the relay reserves execution for the harness.

### Round 1 · Reviewer · agy

swept file: yes
gate run: no — harness gate

Reviewed `utils/py/releases_app.py` (full 7,226-line sweep), `test/jog-queue.sh` (full 243-line sweep), `PROJECT/2-WORKING/GH-1685-JOG-RETRY-ORDERING.md`, and cross-checked callers/consumers in `utils/py/jog_run.py` and `test/gh280-jog-marathon-adapter.sh` / `test/test_gh605_work_state.py`.

#### Acceptance check
- **Retrying a row that sits before a hold row keeps it before the hold:** `cmd_jog_retry` (`utils/py/releases_app.py:4955-4978`) selects `position`, clamps `new_pos = max(1, min(new_pos, (max_pos or 0) + 1))` for non-active rows (`status not in ('pending', 'running')`), shifts same-`repo_id` active rows at `position >= new_pos` up by 1, and updates the retried row inside `perform_write`'s single `BEGIN IMMEDIATE` transaction. Already-`pending` and `running` rows keep their current `position` without shifting peers, and `already-pending` emits no duplicate work event.
- **Attempt count unchanged:** `UPDATE jog_queue SET status = 'pending', position = ?, lease_pid = NULL, failure_reason = NULL, updated_at = ? WHERE id = ?` leaves `attempt_count` untouched.
- **Proof in the existing Jog suite:** `test/jog-queue.sh:136-164` records an attempt on head `GH-103` via `jog_acquire_lease`, parks it via `jog skip 103`, retries it via `jog retry 103`, asserts exact queue state `103|1|1` then `102|2|0`, and `test/jog-queue.sh:224-240` confirms `--simulate --max-tasks 1` dispatches and completes `GH-103` ahead of `GH-102`. Both Preflight Contract `fix_probes` pass (`SELECT id,global_id,repo_id,gh_number,status$` absent in `utils/py/releases_app.py`; `1685` present in `test/jog-queue.sh`).

#### Verification probes (non-mutating, in-memory / syntax only)
- `bash -n test/jog-queue.sh` + `ast.parse(utils/py/releases_app.py)` + Preflight Contract probe check: `bash-n: OK`, `ast-parse: OK`, `probe1_old_select_present=False probe2_1685_in_test=True`.
- In-memory SQLite probe calling `releases_app.cmd_jog_retry` across 7 edge cases (exit `0`):
  - `parked-head-before-hold`: `[(103, 1, 'pending', 1, None, None), (102, 2, 'pending', 0, None, None)]`, `events=['jog_pending']`
  - `failed-middle-before-hold`: `[(101, 1, 'pending', 0, None, None), (102, 2, 'pending', 2, None, None), (103, 3, 'pending', 0, None, None)]`, `events=['jog_pending']`
  - `clamped-above-max`: `[(101, 1, 'pending', 0, None, None), (105, 2, 'pending', 1, None, None)]`, `events=['jog_pending']`
  - `clamped-empty-queue`: `[(105, 1, 'pending', 2, None, None)]`, `events=['jog_pending']`
  - `already-pending-stable`: `[(101, 1, 'pending', 1, None, None), (102, 2, 'pending', 0, None, None)]`, `events=[]`
  - `running-row-stable`: `[(101, 1, 'pending', 1, None, None), (102, 2, 'pending', 0, None, None)]`, `events=['jog_pending']`
  - `clamped-nonpositive`: `[(102, 1, 'pending', 1, None, None), (101, 2, 'pending', 0, None, None)]`, `events=['jog_pending']`

#### Whole-file sweep findings
- No blockers or should-fix defects found in the changed code or touched files.
- `[Nit]` (pre-existing, optional): In `utils/py/releases_app.py:5189-5192`, `jog_reconcile_orphan_leases` transitions a dead-PID `running` row with `attempt_count >= 3` to `parked` without compacting `position = position - 1` on higher active rows (unlike `cmd_jog_skip`, `cmd_jog_drop`, and `jog_set_status`). Relative ordering and retry placement ahead of later rows still hold, though a subsequent retry can leave a cosmetic gap in active position numbering.

**Verdict:** Approved

relay closed, no further turn needed

### Attestation · relay-drive — 2026-11-29T06:40:31Z
task: MARATHON-GH-1685-JOG-RETRY-ORDERING-TURN
reviewer: agy
status: Approved
reviewed-head: 304ceb7749c0b781b73ed4a9ed7ec8bd5fbf5cf1
added-range: 23950+3576
added-sha256: 5e9a6a3612b50e3aea2001344d975546af29acef3e64d0d2c18184eb024f7766
config-sha256: 65116dead06ea3fc395e96c7516c1368ad81452ee692bd8ca90a1fd40a098809
gate-run: no
