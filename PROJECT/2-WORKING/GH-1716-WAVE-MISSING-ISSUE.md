---
gh_issue: 1716
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1716
title: Keep wave-reconcile running for deleted or missing issues
status: In Progress
created: 2026-11-29
updated: 2026-11-29
owner: noelsaw1
goal: Reconcile other landings when GitHub confirms an issue is missing, while preserving fail-closed lookups.
doc_type: bugfix
---

# Keep wave-reconcile running for deleted or missing issues

## Status

| What was just completed | What's next |
| --- | --- |
| Agy approved the plan. The regression and live PR smoke passed. | Agy reviews the committed implementation and evidence before gated publication. |

## Evidence and scope

Origin [#1713](https://github.com/HiQS-Labs/XYZ-forge/issues/1713). At development base `b82a45bd54f3df907867ef22415719cd098b1b0c`, [run 46298900577](https://github.com/HiQS-Labs/XYZ-forge/actions/runs/46298900577) qualified 45 landings with `validate.sh --parallel 4`. Its next loop reported `PR #1586 closes [1585]; references [831]` and then exited 6 on the GitHub GraphQL issue lookup. GitHub's REST issue endpoint returned HTTP 410 and “This issue was deleted” for #1585. A never-allocated number returned 404 and the issue list returned an array for the same authenticated repo. Issue #506 (the historical transfer from [#926](https://github.com/HiQS-Labs/XYZ-forge/issues/926)) returns an issue at a different number via REST. Prior-art scans for `wave_reconcile` and `"This issue was deleted"` found the related transfer incident and the PR that introduced the reference. The current development tip still exits 6 for all issue lookup errors. The active source is canonical Git; the primary clone's code graph is on an older revision.

`.github/workflows/wave-reconcile.yml:66-68` invokes catch-up and qualification. In `utils/py/wave_reconcile.py:1652-1716`, `catch_up_prs` checks issues from manifests, owned nonterminal ledger rows and active docs, and only retrieves a timeline for CLOSED issues. Qualification can independently select a merged PR through `unreconciled_prs`. In the main landing loop at lines 2918-3036 a closer can write the doc, RELEASES/roadmap and delivery manifest through the existing journaled writers. The reference-only loop can record merge evidence. The direct Jog closeout at lines 2620-2654 requires CLOSED, and will continue requiring it. At this base #1585's doc is already archived locally, so its observed failure was in the landing loop after qualification. A tracked missing issue can also reach the earlier lookup.

Extend the existing issue-state reader. Match exit 1 and the complete observed diagnostic `GraphQL: Could not resolve to an issue or pull request with the number of {N}. (repository.issue)`, then confirm through `gh api repos/{owner}/{repo}/issues/{N}`. Both CLI commands resolve the repository from the checkout or `GH_REPO` using the CLI defaults. A failed or unresolved REST target fails closed. An error body with GitHub's status 410 and message `This issue was deleted` returns `NOT_FOUND`. For a standard 404 error body, require a successful same-repo issue-list read that reports a JSON array before returning `NOT_FOUND`. A 404 alone can conceal permissions. A successful lookup after a transfer, an unavailable confirmation, CLI error, or unexpected response preserves exit 6. Positive OPEN and CLOSED and the legacy offline absent-state behavior keep their current meaning. A missing issue continues catch-up and leaves its issue-specific artifacts untouched, even for an explicitly targeted closer or force-promotion run. Keep qualification for its landing, and use ordinary diagnostics so the reporter's separate backlog-hygiene skip signal never fires for a deleted issue.

A GraphQL-only match is shorter but would also accept transferred issues. Mapping absence to OPEN, CLOSED or the legacy offline None would grant authority to write merge evidence or terminal artifacts. Deletion-proof lookup adds REST calls only on the exact unresolved diagnostic. This is Easy to reverse with a revert. No schema or writer changes, transfer handling, live issue lifecycle changes, archived doc repair, or hosted dispatch belongs to this task.

## Implementation and verification

1. Update the issue reader and landing guards in `utils/py/wave_reconcile.py`. Confirm that catch-up only timelines CLOSED issues. In the main action loop, immediately discard a missing closer from `reconciled_issues` and continue before any issue-specific write or terminal decision, including force-promotion. In reference-only handling, the missing sentinel already makes the OPEN/evidence predicate false. Use the existing writer and rollback behavior.
2. Extend `test/gh202-wave-reconcile-issue-state.sh` using its existing live CLI stub and fixture. Keep its existing OPEN, rate-limit, GH-474, CLOSED and offline checks. In the new block after the GH-474 checks, configure fixture origin and stub only needed REST issue/list paths with an explicit failure for unexpected API calls. Exercise the active-doc catch-up scan and the explicitly supplied landing under the same flag. Assert both deleted and missing responses continue to the expected landing, keep the missing issue's doc and roadmap intact and record OPEN evidence. Include a fixture-only force-promotion case for the missing closer, a missing reference-only landing that does not write merge evidence, and absence of the reporter's `wave-reconcile: SKIPPED ` marker. Preserve exact exit 6 for network, auth, rate limit and uncertain confirmation, including a transferred-issue success response and an access-ambiguous 404.
3. Run the new assertions with the original production file in the disposable verification clone first. Expect the missing-case assertions to fail at the original exit 6. Run with the candidate and require focused GH-202, GH-421 and GH-646 assertions to pass. Smoke the production CLI in the same disposable clone on the real #1586 metadata with read-only GitHub lookups and `--dry-run`, then repeat on a nearby path such as the same landing again or the absent status under catch-up fixtures. Retain nonempty outputs and provenance in `TESTS-RESULTS/2026-11-29+GH-1716/`.
4. Submit the exact implementation and test-evidence commit to agy, then qualify the approved revision in the gated disposable clone through the actual push route. Open a ready PR against development and leave lane reporter issue #1713 to its owner.

## RELEASES rating

2026-11-29 read-back for GH-1716 is 94/88/50/84. The incident blocks hosted promotion qualification publication after a full run and repeats while qualifying that landing, but data is recoverable and unrelated local work can proceed. A title search for hosted lane incidents found four other reports and this incident in November 16–29 versus none surfaced in November 2–15. One was a publish race (#1650) and three lack terminal details (#1582, #1577, #1573). One confirmed deletion incident in the recent window and the October transfer in #926 establish the shared diagnostic, with no verified recent deletion trend. Appeal is neutral, with no override. Cheapness reflects a local seam and existing fixtures, with review and qualification still required.

Checkout manifest: GH-1716-start-task.

## Verification

The original reconciler exits 6 on PR #1586. The candidate recognizes GitHub's confirmed deletion, reaches downstream reconciliation, and exits 0. Under catch-up, a later OPEN landing still records evidence without promotion. The red control, three focused suites, and live output are recorded in [verification receipts](../../TESTS-RESULTS/2026-11-29+GH-1716/SUMMARY.md). The task branch incorporated development at `cf22c444a86b` using the canonical RELEASES writer and resolver, preserving the existing ledger rows.
