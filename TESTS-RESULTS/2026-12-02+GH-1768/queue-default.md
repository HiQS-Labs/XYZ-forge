<!-- build_queue.py (GH-1527) as of 2026-12-02; window 14 days; inputs: pr_minder.py --json, gh pr list, gh issue list -->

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
- Status: NOT YET GRANTED. The parent records the operator's grant here before dispatch.

## Queue (execution order)
1. #1765 feat(kickstart): launch-ready gate for the Authority block (#1764): CLEAN. Wait for review, then merge.
2. #1767 fix(GH-1757): merge-cleanup adopts and sweeps only this run's merge batch (closes #1757): CLEAN. Wait for review, then merge.
3. #1748 docs(GH-1746): start-task Step 9 writes Closes #N when a PR fully delivers its issue (closes #1746): CONFLICTING or failing. Merge development in, gate, merge.
4. Draft #1613 docs(GH-1612): deploy-day run sheet in /yesterday-today (DRAFT: final QA escalated) (closes #1612): finish or close, with evidence.
5. #1623 test/skills-army-hq.sh passes without running anything when python3 cannot import pytest: small bug fix through start-task or jog.
6. #1631 ci-local.sh runs python3 -m pytest directly, without the gate's toolchain probe or the GH-1627 venv selection: small bug fix through start-task or jog.
7. #1664 jog: refuse dispatch of a prepared packet whose cited evidence changed since preparation (OL-10 stale-evidence admission gate): small bug fix through start-task or jog.
8. #1701 Four defects (triage umbrella): Antigravity tailer skips prompts, no T3 capture or attribution in CLIO, claude-turn telemetry row dropped, headless Claude builder sandbox limits: small bug fix through start-task or jog.
9. #1723 wave_reconcile: metadata-only newer owner PR can still leave a missing issue in reconciled_issues: small bug fix through start-task or jog.
10. #1732 Other validate.sh suites still leave rtl-wt.* / claude-turn-shadow.* / marathon-adjudicated.* in the system temp dir: small bug fix through start-task or jog.
11. #1754 Kickstart §6 Step 2: build_queue.py --repo-root . fails in a vendored target (pr_minder.py path): small bug fix through start-task or jog.
12. #1760 Harness papercuts from Day 7 Phase 0a: consult.sh --out needs an absolute path; build_queue.py order does not follow ledger order: small bug fix through start-task or jog.
13. #1536 kickstart: codify the 2026-11-19 long-run lessons into the runbook and scripts: operator decision recorded — execute via start-task or jog.
14. #1580 swarm_preflight misreports gaps: line anchors ignored, only a gate's first command checked, acceptance check misses real headings: operator decision recorded — execute via start-task or jog.
15. #1661 skills: merge-cleanup cannot land a PR outside the harness overlay; ci-optimize is portable: docs fix through express.
16. Stale merge-batch and inventory issues #1523, #1538, #1540, #1598, #1640, #1645, #1655, #1711, #1717, #1740, #1749, #1759: close each once it is verified complete.
17. Final QA pass on development: tier 1, plus the full gate in a disposable clone.

## Needs the operator (the run parks these and keeps going)
- PR #1024 feat(weekly): held intake and preserved rollover with tracked review limits (GH-1022): held (Review authority limit / unresolved escalation)
- #1528 connect-the-dots: tighten evidence discipline and dry-run safety: unclassified; operator picks scope
- #1583 marathon planner and frozen twins read a gone path_present probe as blocked, not landed (parity with swarm_preflight, GH-1580): unclassified; operator picks scope
- #1590 build_queue --daily-goals: a backticked foreign lead (`owner/repo#N`) on a checklist line lets a later #N become the item: unclassified; operator picks scope
- #1591 GH-1576 push guard and pre-push hook can disagree on the push URL (git remote get-url --push vs the hook's second argument): unclassified; operator picks scope
- #1592 Daily goals 2026-11-24: Kickstart run 3 (#1541 trial): held (after #1580)
- #1604 relay-xyz: prevent cross-repository transcripts from being committed on harness integration: unclassified; operator picks scope
- #1630 Follow-up to PR #1628: recheck the supervised deadline after the hold lookups, plus two small CodeRabbit fixes: unclassified; operator picks scope
- #1665 swarm_preflight: deviation declaration splits on the first '— reason:', so a criterion containing that text cannot be declared: unclassified; operator picks scope
- #1686 Marathon closeout PR body omits target-repo PR requirements (e.g. LTVera new-test listing): unclassified; operator picks scope
- #1687 Conveyor publish-before-readiness cannot be met in a target repo where the run has no merge authority: unclassified; operator picks scope
- #1691 merge-cleanup: revisit GitHub stacked pull requests (gh-stack) for batch landing once it is GA with an API: unclassified; operator picks scope
- #1697 Jog checkpoint: a rewritten development publishes without an earlier-published queue row: unclassified; operator picks scope
- #1700 Spike: score a decision model against confirmed labels on the morning work queue, rules first, before changing any routing: operator decision
- #1704 Explore a standalone horizontal coding-history app, reusing Flightdeck where suitable: unclassified; operator picks scope
- #1751 Flywheel arc — Day 8 — OL-15 resume-without-polling on the LTVera Dec 3 ledger: unclassified; operator picks scope
- #1752 Flywheel arc — Day 9 — Run F on the LTVera Dec 4 ledger: OL-04 and OL-11: unclassified; operator picks scope
- #1756 Merge all open PRs locally: reviews, remediation, end-of-sequence ledger reconciliation and full regression QA — 2026-12-01: held (after #1748)
- #1761 Hosted wave-reconcile lane needs attention: unclassified; operator picks scope
- #1762 wave-reconcile hosted run red: roadmap raw-text validator refuses a title containing '*' (GH-1726 / PR #1731): unclassified; operator picks scope
- #1763 Kickstart §6 Step 2: require one consolidated pre-launch ask (decisions + push authority + live prerequisite checks): unclassified; operator picks scope
- #1764 Review R8 and the Flywheel anti-stall approach: make the up-front ask a validated gate, collapse the ladder, tighten the data-loss exception: unclassified; operator picks scope
- #1766 Daily 8 AM merge plan automation on the Mac Studio: implementation and rules: unclassified; operator picks scope
- #1768 Decision: Flywheel scope ends at a viable-PR handoff; merge sequencing belongs to the merge-sequence system: operator decision
- #1769 workhorse: Codex reads but bypasses the durable run-checklist and continuation contract: unclassified; operator picks scope

## Not queued (arcs, plans, research, spikes, umbrellas, radar, daily goals)
- #1541, #1568, #1609, #1610, #1611, #1616, #1634, #1657, #1658, #1659, #1695, #1698
