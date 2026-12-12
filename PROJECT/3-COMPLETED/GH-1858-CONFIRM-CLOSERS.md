---
title: "GH-1858: explicitly confirm landing closures"
status: Complete
created: 2026-12-05
updated: 2026-12-06
owner: Codex
goal: Refuse landing until the operator confirms GitHub-linked closures.
gh_issue: 1858
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1858
effort: 2
complexity: 2
risk: 3
phases: 1
---

# GH-1858 · Confirm closers

## Status

| What was just completed | What's next |
|---|---|
| Landed on development as local merge 9c35b0295 (full pre-push gate green) and reconciled in 987b0c598; issue #1858 closed with the landing record. | Nothing; complete. |

## Outcome and bet

Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1858. Slug: confirm-closers.
Task branch: fix/XYZ-forge-gh1858-confirm-closers-2026-12-05.
Checkout manifest task ID: GH-1858-start-task (private manifest outside checkouts).
Mode: implement to ready PR; no merge, server changes or primary working-tree edits.
Assumption: explicit confirmation makes accidental GitHub links visible; it cannot infer operator intent or make GitHub reads and publication atomic.
Costly: publication control and CLI contract; rollback by reverting the change before another landing. Stop on guard ambiguity or missing independent review.

## Recon map and breadcrumbs

Base: 1236155ed723850c6cb9b6b31dc1369f559f9ffc.
Graph project Users-noelsaw-Documents-GH-Repos-XYZ-forge, generation 2026-12-06T04:47:34Z; graph closer query returned no symbols; checked coverage for script, skill and existing test. Exact current source read instead (index predates current development).
Source: skills/2-daily/merge-cleanup/scripts/merge_cleanup.py.
- pr_closing_refs (1457) paginates GitHub links, normalizes repository case, filters foreign links; it is the link reader.
- commit_message_closers (1480) scans base..head raw commit text; closing_keyword_refusal (1510) rejects only commit closers outside links. Empty commit scan lets body links pass without printing them.
- land_prs initial preview/execute guard (2662), final eligibility (2993), land_via_local_merge pre-push (1404), group decision (3509), run_check_closers final candidate (1532) are the boundary consumers. Direct publication executes gh pr merge; local rung executes git push. Group fold publication is caller-owned, so the final read-only check must be run immediately before its push.
- Existing test/gh534_phase_b_tests.py stubs closingIssuesReferences, drives main and local rung, and records publication calls. No new suite.
- SKILL.md is the operator instruction consumer; it must receive attested independent review.
Failure path: GitHub links quoted/negated body prose; guard treats that as authorization; merge closes undelivered issues. #1809 events and #1859 manual workaround verified live. Root cause is missing operator confirmation; external GitHub semantics cannot be repaired here.
Current-state radius: merge-cleanup users publishing direct, B1, local-rung and grouped landings; issue state and downstream reconciliation.
Unknown: GitHub can change links after the last read; this check cannot lock PR bodies. No broader guarantee.

## Rating

PRS 88/82/50/75. Recoverable false completion, repeated class (#1756 Dec 3, #1809 Dec 6), manual intervention required. Appeal neutral; bounded extension. Window Nov 22–Dec 6: two known incidents; prior Nov 8–21 unknown, no exhaustive trend claim.

## Smallest viable change

Extend the existing guard with --closes N,M|none (also canonical owner/repo#N identities). Unqualified numbers resolve to the current canonical repository. Print full canonical linked set, including foreign/manual/body links when commits are empty. Compare exact sets, fail closed on malformed/missing confirmation or lookup. Preserve separate rejection of unauthorized commit closers; confirmation does not authorize otherwise forbidden commits.
For a multi-PR invocation confirmation is the union of the selected PR links. Re-read selected PR links at each boundary, rather than cache by head SHA; a body edit does not change the pin. Reject malformed or inconsistent repository identities. Keep per-PR commit authorization same-repository; grouped candidate keeps its member union. Carry confirmation through preview, execute (direct/B1), local rung, group decision and final --check-closers. Linked-set confirmation runs for ALL strategies, including squash/rebase, outside the existing merge-only commit scan gates. Keep commit scan merge-only. Return unfiltered links from pr_closing_refs for display/confirmation; restrict commit authorization separately to same-repository links. Printed group next-step commands and SKILL.md examples carry --closes.
Blast extension: new required flag blocks old landing commands until confirmed; no stored schema/writer changes. Printed canonical set helps operators correct body links and retry. Last safe point is before publication. Warnings, convention and post-landing reopen do not enforce intent before closure. No Markdown parsing, new subsystem, CI registry changes, model-driven intent classifier or unrelated cleanup.

## Ordered plan and acceptance

1. Run independent Claude/agy plan QA with paraphrase-first input and source-backed assessment -> expect attested Approved before production edits. Book accepted-start and attempt context only then.
2. Extend existing CLI/guard and thread confirmation through its consumers -> missing/mismatched confirmation refuses with specific confirmation diagnostic and printed canonical set (not just exit code); exact set passes; unauthorized commit closer still refuses. Re-read directly before gh merge/local push and final group check. Batch union must work without demanding each member equal the whole union.
3. Update existing gh534 coverage and skill wording -> #1809-shaped quoted/negated PR links with nonclosing commit refuse for none/missing and pass for exact confirmed set; canonical case/foreign same-number, lookup failures, multi-member union, final body-only drift, local rung and group final check observed. Squash/rebase body links refuse without matching confirmation and pass with it. Every refusal acceptance and smoke asserts specific guard text and canonical linked set; base replay must fail these assertions, never merely count argparse exit 2. Adapt prior success fixtures to explicit confirmations without weakening old rejection assertions.
4. Run focused existing suite in disposable full verify clone with pre/post HEAD, core.bare, origin and local email checks -> expect pass; replay new regression against base -> expect red. Smoke actual --check-closers against #1809 historical range: none refuses and 12,1340 succeeds without publication. Retain nonempty receipts and provenance in TESTS-RESULTS/2026-12-05+GH-1858/. No new tests/suites/runners; only extend existing file, manual evidence for additional cases as needed.
5. Final independent different-family relay QA including SKILL.md and whole #1858 coverage -> expect attested Approved; then exact-revision classification, ci-local.sh --fast and installed pre-push gate in separate disposable full push clone with attempt context -> expect pass, unchanged identity and verified remote head. Open ready PR against development, no merge; closers only under Step 9 proof; audit and retire published task/helpers, closeout issue comment. NO_ENTRY unless evidence warrants a lesson.

## Review budget

Plan and final: three full rounds each plus only the documented restricted fourth allowance. Provider errors stop at gate; no self-review fallback. At most three repair attempts across the same accounting identity. Every SKILL.md edit requires driver-attested independent approval.

## Plan QA handoff

One Claude Sonnet 4.6 review returned Approved; driver rejected attestation (review-body-rewritten, exit 4). No accepted approval; stop per start-task Step 8 nonzero-failure rule. No production edits or build reservation. Evidence: TESTS-RESULTS/2026-12-05+GH-1858/; task and verify clones preserved for unpublished plan commits. NO_ENTRY.

## Authorized retry adjudication

Opus 5.5 round 1 correctly appended below marker; review-handback exit 5, Changes requested. F1 accepted: body confirmation covers every strategy, commit scan remains merge-only. F2 accepted: assert exact diagnostic and printed canonical issues, not only status; base argparse failure is not proof. O1/O2 accepted: unfiltered links for confirmation, filtered authorization; carry flag in printed group commands. Re-review required before code.

## Implementation state

Authorized retry: Opus 5.5 plan round 2 Approved and driver-attested at reviewed head 5f9bb6e37911. Accepted-start recorded against the exact owned row; manual attempt booked under GH-1858-start-task with primary accounting root. Guard and existing suite extended; final QA/qualification still pending. The earlier unattested verdict and failed driver receipt remain historical evidence, not current approval.

## Publication blocker / resume

Final Opus 5.5 round 2 Approved and driver-attested; whole #1858 delivery and all SKILL.md edits reviewed. Qualified candidate bcd4ada8887acfbf719d881b135310ac9e034971.
`ci-local.sh --fast` exits 1 with two failing steps: shellcheck and bash syntax. Base 1236155ed and candidate bytes are identical for TESTS-RESULTS/2026-12-03+GH-1790/controls/issued-probe.sh (no shell declaration, SC2148) and TESTS-RESULTS/2026-12-05+GH-1840/walk/walk_a3_a7.sh (`S=<SCRATCH>`, syntax error / SC1073). Base copies reproduce the failures. PDDA, prerequisites, node/settings and npm dependency/extractor steps passed. Qualification clone identity unchanged. Frozen-twin staged check passed.
Required gate is not waived: no push, full push-hook run, PR, merge or hand closure. Historical evidence/gate-policy repair is outside this bounded issue; resume qualification after that baseline blocker is resolved. Do not rerun implementation or reuse a new accounting identity to reset consumed budget. Manual reservation 4dc164c321614235a9a4dfa4b3e0b5bf finished failed (one consumed episode).
Task and disposable verify/push clone both preserved for unpublished commits and failed qualification evidence; no stashes, dependent worktrees, active driver claims or processes. Live closeout on #1858 records current handoff. NO_ENTRY.

## Publication resume after #1862

Operator reports baseline fix landed; fetched origin/development a2795deb4fbc08348e9adadaf9d0179f500ce2b0 and rebased onto it. Guard, SKILL.md and gh534 bytes match the attested versions exactly (SHA256 comparison), so plan/final QA stand per operator instruction. Ledger-only conflicts resolved by existing canonical replay/writers and releases-merge-resolve.sh; owned GH-1858 row reminted to rmi-01M964WKZHYSZWGW1AJ60EQJN7 with 88/82/50/75 and in-progress admission preserved. Original IDs and failed qualification remain historical evidence. Fresh tests, smokes and qualification run from the preserved verify/push clone; final results recorded on the PR and marked closeout. No new clone or production-code change.

## Lessons Learned

- A new GitHub lookup in a guarded path must be faked in every existing fixture that drives that path; the first landing attempt failed 25 merge-cleanup tests because the fixtures never stubbed the closing-issue GraphQL call. The full gate caught it before anything reached development.
- A landing with no PR leaves the doc in 2-WORKING: `wave_reconcile --catch-up` only promotes docs whose issue was closed by a merged PR (GH-492), so this promotion was done by hand.

## Merge evidence

- Landing merge: 9c35b0295 (local on-disk merge of reviewed head dbd4e8374, fixture fix on top of 1d073960a); full pre-push gate passed in 961 s.
- Reconcile: 987b0c598 (`wave_reconcile --commit 9c35b0295 --base development`).
- Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1858 (closed with landing comment).
- Plan: https://github.com/HiQS-Labs/XYZ-forge/issues/1864
