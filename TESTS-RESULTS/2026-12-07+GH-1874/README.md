# GH-1874 — documentation smoke evidence

Base: `20bbce53d`. Actor: Codex author, producer role. Mode: read both review skill entry points through their shared testing and reporting path; no app execution.

## Main path

Local review Phase 2 now explicitly directs delaying a callback, replacing its owning context, and delivering the original callback with matching business identifiers. It requires unchanged replacement state, preserves valid same-owner completion, and asks whether generated/registered wiring carries the identity. PR review Phase 3 links this shared procedure and carries its actual/modeled execution scope into Surface Checks Triggered and Unknowns.

## Adjacent path

If the busy guard prevents a new context, the reviewer records that result. A separate modeled-release probe can establish handler behavior, but must disclose the modeled transition. Without separate evidence the reviewer cannot call it an ordinary browser path, and must preserve that unknown. This qualification does not erase a reproduced handler defect. Both walkthroughs preserve the original report-only PR authority, clone isolation and target test policy.

## Negative control and limits

Read the same instruction path at `20bbce53d`: generic TOCTOU and real-seam checks exist, but the explicit callback replacement sequence and lock-model reachability qualification are absent. The changed passage is retained in `shared-instruction.txt`; per-path observations are in `walkthrough.jsonl`, with commands, scope and hashes in `provenance.jsonl`.

These are documentation-level observations, not a new automated test suite, browser reproduction, runtime regression result or measured improvement in reviewer recall. Final independent QA and classified qualification remain separate.

## Independent QA status

Plan QA was attested Approved in round 1. Final QA produced a substantive PASS but moved the earlier producer packet; the relay driver refused approval with exit 4 / review-body-rewritten. See final-qa-stop.json and the retained final relay. Accepted final QA is outstanding. No automatic retry or approval substitution was attempted.

## Deterministic qualification

The classifier selected docs-only / tier 1. On revision `45acc61345e35566abd72920e538b3fd9c0505cd`, the disposable full-clone PDDA run exited 0 with no errors and 109 warnings in existing issue/doc/governance/marathon checks. LLM doc-ready was not configured and was skipped. The full log is pdda.log; command, exact revision and hash are in provenance.jsonl. This gate does not repair the refused final QA approval.

## Operator-authorized recovery — 2026-12-07

Noel explicitly requested consult QA with Fable 5.2 and Astra 6.2, parent remediation, and an on-disk local merge with policy-minimum CI. This supersedes the former draft-only handoff for this task; it does not erase its failed attempt or permit automatic review-budget resets. Both reviewers read exact head `a89ad4791851dad9fefbfb652cfebd5ebc9c94f1` and found both requested requirements covered. Fable: SHIP WITH CONDITIONS (truthful recovery records and final-head docs gate). Astra: SHIP (snapshot whitespace nit).

The old final relay's STATUS: Approved header is **unattested and refused**, not accepted QA. Do not edit the historical transcript. The operator-chosen cross-family consult and dispositions in `TESTS-RESULTS/2026-12-07+GH-1874/consult-recovery/` supply the new independent review evidence. Parent corrections are record updates, Phase 2 formatting, snapshot whitespace, and explicit coverage of owner-lifecycle-only changes. No new runtime or review framework.

Prior walkthrough source hashes are historical: reconstruct their files at the reviewed head `a89ad479` (the same skill bytes as implementation `a6b90b5e9`). The new revision-qualified recovery record below covers the edited instruction; do not compare historical hashes against future working bytes. The prior exact-head pre-push log is now retained as consult-recovery/prior-push.log. Final docs/ledger checks and the push hook will run on the remediated candidate; no full suite is required until promotion under .merge-cleanup.json.
