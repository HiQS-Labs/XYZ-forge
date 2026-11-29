RUN-RECORD-VERSION: 1
LANDING_CLONE: ~/flywheel-runC-landing

<!-- build_queue.py (GH-1527) as of 2026-11-29; window 14 days; daily-goals #1695; inputs: pr_minder.py --json, gh pr list, gh issue list -->

## Authority granted (one grant, covers the whole run)
- Merge PRs authored by noelsaw1 when ALL hold: development is merged in where needed; the classified
  gate is green on that exact SHA; independent cross-model QA has approved the final head; hosted
  checks are green; and EITHER CodeRabbit has reviewed the current head with no open Major OR 30 min
  have passed since a "@coderabbitai review" request on the current head with no review. Re-read
  reviews immediately before the merge. Record the timeout path as "advisory not received;
  predeclared waiver used", never as reviewed or approved. Any Major that CodeRabbit posted blocks
  until it is fixed or answered.
- Close issues whose acceptance criteria are verified on development, with a comment that cites
  the commit.
- Post status comments on PRs and issues.
- Decision defaults (KS-11, fail-closed):
  - Round cap (KS-11a): land only with an independent reviewer's explicit approval covering the final
    head. Minor/nit findings may be deferred ONLY when ALL hold: (1) the reviewer explicitly tagged
    them Minor/nit and accepted the deferral on the current head, AND (2) direct inspection of the
    actual changed files and reversibility confirms NO gate, hook (such as githooks/*), containment,
    schema, kernel, or Costly/irreversible surface is touched, AND (3) utils/ci-route.sh does NOT
    report full_required=true (full_required=false never waives a named protected surface; unknown
    classification -> park). Never defer on any protected/Costly/irreversible surface or when
    full_required=true; otherwise park and continue independent work. A PR landed with accepted
    Minor/nit deferrals states so explicitly and never claims Approved beyond what the reviewer
    stated.
  - Conflict hubs (KS-11b): conflict hubs reported by the merge-cleanup forecast route to a separate
    recorded batch.
  - Operator decisions (KS-11c / KS-02): release holds only when authored by noelsaw1, applicable,
    and not superseded.
- Provider quota fallback: when the reviewer seat's stop reason verbatim states quota, switch that
  turn's reviewer to agy and record the actual model name; if both providers are capped, park. Never
  infer quota from a round cap or generic failure.
- Flywheel per-PR approval: once granted below, this launch grant satisfies Flywheel's per-PR merge
  approval step (skills/2-daily/flywheel/SKILL.md:109-120) for noelsaw1 PRs within these bounds;
  exact full-SHA --prs N@<approved-full-sha> pin verification before --execute still applies.
- Out of scope, so the run stops and asks: merging anyone else's PR, deploys, installed-skill updates,
  ledger rewrites outside the reconcile, anything owned by another session.
- Status: GRANTED by operator on 2026-11-28 (Flywheel Run C launch authorized in #1695; UTC window 2026-11-29T06:11:20Z..2026-11-29T11:11:20Z, epoch 1795932680..1795950680, reserve at 2026-11-29T10:41:20Z; OL-16 per-PR head approval required before landing goals 1 & 2, goal 3 #1684 PR withheld pending approval).

## Queue (execution order)
1. #1684 jog run --dry-run skips hold_refusal and stale_evidence_refusal, so its readiness output is misleading: small bug fix through start-task or jog.
2. #1685 jog retry re-queues a row behind held rows, so held rows use up --max-tasks slots first: small bug fix through start-task or jog.
3. #1692 merge-cleanup: a --standalone dry run writes /.tick/ into the primary's .git/info/exclude despite "SAFE DRY-RUN": small bug fix through start-task or jog.
4. Final QA pass on development: tier 1, plus the full gate in a disposable clone.

## Needs the operator (the run parks these and keeps going)
- (none)

## Not queued (arcs, plans, research, spikes, umbrellas, radar, daily goals)
- (none)
BASELINE: origin/development=66c750b21a41a6757a1d12023384010d5dd5f115; admission=c66d8553a3054c8db8b9e1d4cb9071d968aeae0f; window=2026-11-29T06:11:20Z..2026-11-29T11:11:20Z (deadline=1795950680); clones=~/flywheel-runC-{landing,exec,pub,checkpoint}; routes=builder:codex,reviewer:agy; OL-13(a)=verified
GATE: PR-1702-GH-1685 head 96cd356b0900e96ba2df52207153c0e786fa339e full green (duration not recorded)
GATE: PR-1707-GH-1692 head ea3e0e095ce3e9a408aed8645c65ce74f5b818bd full green (duration not recorded)
GATE: PR-1708-GH-1684 head cf6e6d0e1809f7bfd21ca780503755ae2b7eed08 full 830s green
