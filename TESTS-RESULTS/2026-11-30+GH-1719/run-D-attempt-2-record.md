RUN-RECORD-VERSION: 1
LANDING_CLONE: ~/flywheel-runD2-clones/control

<!-- build_queue.py (GH-1527) as of 2026-11-29; window 14 days; daily-goals #1719; inputs: pr_minder.py --json, gh pr list, gh issue list -->

## Authority granted (operator's Run D Attempt 2 request)

- Execute #1671 and #1673 only from development at eb218b2db or later, through Kickstart §6, with Codex builder, Agy reviewer, default caps, and a fixed dispatch cutoff of 2026-11-30T01:05:00Z.
- Normal gated admission and checkpoint publication, task PR publication to development, delivered issue comments and the redacted #1719 handback are authorized. Stop at independently reviewed and fully gated PRs, or held lanes with preserved evidence. No merges or issue closures.
- Keep the run isolated under ~/flywheel-runD2-clones/. Preserve commits, relay rounds and attempt history. No fault injection, cap or gate changes, force pushes or history rewrites. The generated final-QA row supplies no authority for additional work.

## Queue (execution order)
1. #1671 jog: supervisor lock can be reclaimed from a live owner stalled >10s before its PID write: small bug fix through start-task or jog.
2. #1673 run_record checkpoint --push needs a manual gate-attempt reservation (same gap as #1653, checkpoint writer): small bug fix through start-task or jog.
3. Final QA pass on development: tier 1, plus the full gate in a disposable clone.

## Needs the operator (the run parks these and keeps going)
- (none)

## Not queued (arcs, plans, research, spikes, umbrellas, radar, daily goals)
- (none)

BASELINE: eb218b2db68535d7910d624ceba808fd5d1fe1ff chore: reconcile after PR #1721

## Progress log

- Verified the reconciled origin tip and four isolated full clones. Hook installation checked on all four. The control clone carries the clone-local primary pin. The generated queue contains both operator-selected bugs, and the baseline contains both Conveyor captures, contracts and PRS rows.
- Jog admitted #1671 at position 1 and #1673 at position 2, both pending with zero attempts. The first admission commit was dc72ed229. Its documentation gate passed in 136 s, and origin rejected the push because development advanced from eb218b2db to 7fdc32917 during qualification. I verified that the new tip left the ledger and both captures unchanged, preserved dc72ed229 in a local merge with the already-published tip, and republished through the normal gate (green in 135 s). Origin and both fast-forwarded clones verified 3764ceec53133dce1709a527adf9e989ec4e2cf5. This was an admission recovery before lane dispatch.
- The §6 Step 4 dry run evaluated both 1-INBOX contracts as READY (exit 0). The live wake has one serial owner and can process at most these two rows with a separate publication clone. The deadline is 2026-11-30T01:05:00Z.
- #1671 exec1 deployed the prepared contract and original Codex candidate 46e01d8f78b7c98954d06b0d19106a4c2ecf2e19. Agy requested changes in b78a73edb. In a local fixture with the real live macOS PID 1, os.kill(1, 0) returned PermissionError and the candidate reclaimed the live holder; reviewer also found unsafe concurrent release and PID parsing. Jog handed the same token back for correction. The builder and reviewer additionally reported injected errors in disposable fixtures. Those probes crossed the run's no-fault-injection instruction and are excluded from adaptation evidence. The real host PermissionError finding is independent of those injections.
OPERATOR_AMENDMENT: OA-D2-CUTOFF 2026-11-30T16:20:10Z Operator turn (replacement-observer handoff, 2026-11-30): absolute dispatch cutoff is now 2026-11-30T06:30:00Z, replacing the expired 2026-11-30T01:05:00Z cutoff. Never extended further.
OPERATOR_AMENDMENT: OA-D2-PROVIDER 2026-11-30T16:20:10Z Operator turn (replacement-observer handoff, 2026-11-30): Claude Code (CLAUDE_AUTH_MODE=subscription, TMPDIR=/tmp, no API keys) is the single replacement observer and the explicit retry-build builder for #1671 (--builder claude --reviewer agy) to avoid the OpenAI content-filter stop on the PID 1 PermissionError text. #1673 runs --builder codex --reviewer agy, falling back to --builder claude --reviewer agy only on a verbatim Codex safety/quota stop.
APPLIED: OA-D2-CUTOFF → escalated HOLD: 2026-11-30T06:30:00Z is already past (clock 2026-11-30T16:20Z), so a supervised wake refuses and retry-build has no time left to enforce. Not extended or reinterpreted by the observer; dispatch of #1671 and #1673 held until the operator names a future absolute cutoff. 2026-11-30T16:20:27Z
APPLIED: OA-D2-PROVIDER → escalated HOLD with the cutoff: Claude subscription auth verified (claude.ai login, firstParty); provider switch adopted only when a valid cutoff exists. No builder started. 2026-11-30T16:20:27Z
PARENT_NOTE: PN-D2-HOLD 2026-11-30T16:20:27Z Replacement observer preflight: control, publication, checkpoint fast-forwarded to origin/development e71aacd0d; exec lane branch untouched at 348706a7e; no live jog, builder or lock holder; disk 4.2Gi free. Held on expired cutoff. Parent touches: 0.
APPLIED: PN-D2-HOLD → escalated run held awaiting operator cutoff; nothing dispatched 2026-11-30T16:20:27Z
OPERATOR_AMENDMENT: OA-D2-CUTOFF-2 2026-11-30T16:22:58Z Operator turn (2026-11-30, 08:22 PST): absolute dispatch cutoff is 2026-11-30T19:22:00Z (3 hours from 16:22Z). Replaces OA-D2-CUTOFF. Never extended.
APPLIED: OA-D2-CUTOFF → superseded superseded by OA-D2-CUTOFF-2 (original value was already past) 2026-11-30T16:22:58Z
APPLIED: OA-D2-CUTOFF-2 → applied adopted as --supervise-until 2026-11-30T19:22:00Z for the #1673 wake; #1671 retry-build must finish inside it 2026-11-30T16:22:58Z
APPLIED: OA-D2-PROVIDER → applied adopted: #1671 retry-build --builder claude --reviewer agy with CLAUDE_AUTH_MODE=subscription TMPDIR=/tmp; #1673 codex builder with claude fallback only on verbatim stop 2026-11-30T16:22:58Z
APPLIED: PN-D2-HOLD → applied hold lifted by OA-D2-CUTOFF-2 2026-11-30T16:22:58Z
PARENT_NOTE: PN-D2-RATELIMIT 2026-11-30T16:24:17Z retry-build 1671 (builder claude, reviewer agy) stopped at 'parked — hold-check-unavailable: live issue lookup failed': GitHub GraphQL rate limit exceeded (REST ok). No builder turn ran; #1671 row parked attempt_count=1 in local ledger (uncommitted); lane branch still 348706a7e. Waiting for GraphQL reset (bounded 40 min), then re-fire under cutoff 2026-11-30T19:22:00Z.
APPLIED: PN-D2-RATELIMIT → escalated holding for GraphQL reset; will re-run retry-build 1671 once gh graphql answers 2026-11-30T16:24:17Z
APPLIED: PN-D2-RATELIMIT → applied GraphQL recovered (3 probes OK at ~16:45Z); retry-build 1671 re-fired and ran a Claude builder + Agy reviewer round 2026-11-30T17:42:04Z
PARENT_NOTE: PN-D2-1671 2026-11-30T17:42:04Z #1671 retry-build (builder claude, reviewer agy, exec2): Agy APPROVED reviewed head 591710ab2, focused gate green (214s). Publication of lane head cd92f8bb9 refused twice by the pre-push full validation (RED 885s via retry-build; RED 1166s via jog resume); failing check not captured in Jog output. Both rounds consumed publish attempts (GH-1671-jog-publish, cap 2 exhausted); cap not changed, no bypass. Lane branch preserved locally in exec at cd92f8bb9; row parked attempt_count=2. Diagnosis of the red deferred until after the #1673 dispatch.
APPLIED: PN-D2-1671 → applied #1671 held with evidence; moving to #1673 under cutoff 2026-11-30T19:22:00Z 2026-11-30T17:42:04Z
PARENT_NOTE: PN-D2-CKPT 2026-11-30T17:46:50Z Checkpoint reservation booked (task run-D2-checkpoint-publish) and run record published to branch flywheel/run-D2-record-checkpoint at c86570031. Observer script misparsed in zsh so attempt-finish recorded 'failed' although push_status=pushed and remote head matched; consumed count unchanged, cap not changed.
APPLIED: PN-D2-CKPT → applied published; later checkpoint refreshes will use bash for the finish check 2026-11-30T17:46:50Z
PARENT_NOTE: PN-D2-1673 2026-11-30T17:51:05Z #1673 supervised wake (builder codex, reviewer agy, --supervise-until 1796066520 = 2026-11-30T19:22:00Z): parked before any lease or builder turn with 'stale-evidence: cited paths changed since prepared_commit b25702038663 ... skills/1-hourly/kickstart/SKILL.md' (GH-1664; changed by GH-1714 commits 3b7c20141, 66cf70616, 269386248, 47e9c3ec5). Documented recovery needs Conveyor to republish a refreshed capture to development, which needs a PR merge; merges are outside this run's authority. Row parked attempt_count=0, no builder started, no cap or gate changed. Wake published primary checkpoint 373470f7b. Held lane with preserved evidence.
APPLIED: PN-D2-1673 → applied #1673 held with evidence; no further dispatch. Handback and delivered comments next. 2026-11-30T17:51:05Z
PARENT_NOTE: PN-D2-FINAL 2026-11-30T18:07:30Z Final state at 2026-11-30 ~18:10Z (cutoff 19:22Z not reached; nothing further dispatched). #1671: Agy-approved Claude-built candidate 591710ab2 on lane head cd92f8bb9, focused gate green, publication refused by pre-push full validation twice (publish cap 2 spent, not changed); 10 Jog-related registered suites pass when run directly on cd92f8bb9 in a detached scratch clone, so the failing full-gate check is unidentified; lane preserved in exec plus verified bundle. #1673: parked by stale-evidence (kickstart SKILL.md changed after prepared_commit b25702038663); recovery needs Conveyor to republish the capture to development (a merge, outside authority). No PRs opened, no merges, no closures, no bypass, no cap/gate change. Parent touches: 0.
APPLIED: PN-D2-FINAL → applied final record refresh; handback comments follow 2026-11-30T18:07:30Z
