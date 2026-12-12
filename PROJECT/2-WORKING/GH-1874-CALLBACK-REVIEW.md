---
title: "GH-1874 — Callback lifetime review and evidence scope"
status: in-progress
created: 2026-12-07
updated: 2026-12-07
owner: Noel
gh_issue: 1874
goal: "Make delayed callback context replacement and modeled-race evidence scope explicit in the shared review skills."
---

# GH-1874 — Callback lifetime review and evidence scope

## Status

| What was just completed | What's next |
|---|---|
| Operator-authorized Fable 5.2/Astra 6.2 consult complete; requirements covered and parent remediations applied. Prior refused relay preserved. | Qualify/push the remediated head, then local on-disk merge and reconciliation under policy. |

## Outcome and scope

Operator requested start-task to improve review-code-xyz and review-pr-xyz with (1) delayed callback / replacement-context checks, including matching business identifiers, and (2) truthful limits when reproductions model lock release rather than establish browser reachability. Source incident: [LTVera PR #1358 human review](https://github.com/BinoidCBD/LTVera-Pandas/pull/1358#issuecomment-7497011509) and [modeled reproduction qualification](https://github.com/BinoidCBD/LTVera-Pandas/pull/1358#issuecomment-7498910075).

## Recon and bet

Base: origin/development at 20bbce53d. Canonical owner is skills/2-daily/review-code-xyz/SKILL.md: Phase 1 Lane B already asks for TOCTOU probes; Phase 2 owns tests and real-seam body audit. review-pr-xyz/SKILL.md reuses that ladder in Phase 3 and adds claim validation/reporting. Consumer path: PR intake → shared recon/testing → graded report. These are instruction documents, not runtime dispatch code. No callbacks exist in these skills to execute. Initial prior_art_recon returned PASS with no matching PR/issue/roadmap entry; a second issue search found no duplicate beyond this intake.

Triangulate routing: known documentation consumer path with no authority/state change; reuse recon + SWE, no full runtime audit. Reversible, crossing two instruction consumers. Falsified the claim that current generic TOCTOU text explicitly specifies delayed callback plus replacement context: it does not. Existing prose can carry both requirements; no new framework is needed.

Smallest bet: one surface-triggered probe in the shared owner, and a short PR-review reporting pointer. Existing interleaving language alone was insufficiently specific in the source incident; copying the whole procedure into both skills would add drift. Preserve all existing requirements, isolation limits, test policy, evidence grades and report-only boundaries. Revert the two instruction edits to roll back.

Rating rationale (2026-12-07): proposed rated 55/45/50/85. Priority reflects operator-requested follow-through; severity is an instruction coverage gap with one confirmed downstream handler-race example, not a newly established Forge runtime defect. Appeal neutral. Text-only scope is cheap. Recurrence window Nov 24–Dec 7 versus Nov 10–23: bounded searches/known comments establish one source incident, not growth; wider trend unknown. Repeated comments are not distinct incidents.

## Ordered implementation and verification

1. Obtain Codex plan QA on this document before editing the skills; paraphrase-first comprehension followed by source-backed validation. Expect unchanged scoped requirements, no new enforcement machinery.
2. Extend shared Phase 2 ground-truth testing with a conditional callback-lifetime probe: capture dispatch context, delay completion, replace its owner, then deliver the original callback; assert replacement state unchanged even with reused business IDs. Inspect generated/registered callback capture and delivery when relevant, not just a direct handler call. Retain valid same-owner completion coverage.
3. Add evidence-scope guidance beside that probe: record which steps ran through actual entry points/runtime versus modeled state edits; disclose modeled lock release/bypassed guards; distinguish a handler defect from browser/user reachability and keep reachability unknown unless independently demonstrated. It neither dismisses handler defects nor weakens findings.
4. In review-pr-xyz Phase 3/report handoff, point to the shared probe and require its evidence scope in Surface Checks Triggered/Unknowns when relevant. Do not duplicate its procedure.
5. Manually walk both review entry points through one delayed-callback example and an adjacent lock-blocked/model-only example. Retain command, source spans, observations and provenance under TESTS-RESULTS/2026-12-07+GH-1874/. Compare against base to establish that the missing explicit instruction is now present; do not claim improved reviewer recall or a browser run from a textual walkthrough.
6. Final Codex QA on the committed diff/evidence, classify final changed paths, run the required documentation gate on the approved revision in a disposable full clone, verify hooks, push and open a PR into development. Close issue only upon eventual merge; audit checkouts at handoff.

## Acceptance

- [x] Shared instructions explicitly probe delayed completion after owner replacement, with matching business identifiers and unchanged replacement state.
- [x] Actual callback capture/delivery is checked when relevant; direct handler invocation alone is not mislabeled end-to-end proof.
- [x] Modeled/bypassed busy-lock transitions are disclosed; handler defect and browser reachability claims are separated without weakening valid findings.
- [x] PR review inherits the procedure once and preserves evidence scope in its report.
- [x] Documentation walkthroughs, relevant existing gates and operator-authorized consult QA recorded; no new tests, runtime code, suites, workflow, dependencies or deployed-skill updates.

## Test non-scope and dependencies

No new suite, registry entry, synthetic runner, fuzzing campaign, browser harness or automatic classification gate. Verification is documentation consumer walkthroughs and existing PDDA checks. No skill deployment: authored source only. No merge or deployment authorization. No dependency on LTVera #1358 landing.

Checkout manifest task ID: GH-1874-start-task. Absolute checkout paths and transient accounting context live in private handoff state outside the checkouts; never in public evidence.

## Verification evidence

Documentation-level main/adjacent walkthroughs and base comparison: TESTS-RESULTS/2026-12-07+GH-1874/README.md and provenance.jsonl. They establish instruction coverage and inheritance, not runtime or reviewer-effectiveness outcomes.

## Final QA stop

Codex final round 1 returned a substantive PASS, but moved earlier producer content within the relay file. Driver exit 4, reason `review-body-rewritten`, refused attestation. The transcript is retained in relay-system/2026-12-07/gh1874-final.md; original producer content remains in the prior commit. The stop receipt is retained under TESTS-RESULTS/2026-12-07+GH-1874/final-qa-stop.json. This is not accepted final approval and not a defect finding against the proposed skill text. Start-task's failure stop applies: no new token, retry loop or substitute reviewer. Only a draft handoff is permissible; this issue stays open.

## Lessons Learned

No new general lesson admitted: the one failed reviewer turn establishes a protocol stop, not that the instruction improvement changes review effectiveness. NO_ENTRY for root LESSONS-LEARNED.md.

## Operator-authorized recovery — 2026-12-07

Noel explicitly requested consult QA with Fable 5.2 and Astra 6.2, parent remediation, and an on-disk local merge with policy-minimum CI. This supersedes the former draft-only handoff for this task; it does not erase its failed attempt or permit automatic review-budget resets. Both reviewers read exact head `a89ad4791851dad9fefbfb652cfebd5ebc9c94f1` and found both requested requirements covered. Fable: SHIP WITH CONDITIONS (truthful recovery records and final-head docs gate). Astra: SHIP (snapshot whitespace nit).

The old final relay's STATUS: Approved header is **unattested and refused**, not accepted QA. Do not edit the historical transcript. The operator-chosen cross-family consult and dispositions in `TESTS-RESULTS/2026-12-07+GH-1874/consult-recovery/` supply the new independent review evidence. Parent corrections are record updates, Phase 2 formatting, snapshot whitespace, and explicit coverage of owner-lifecycle-only changes. No new runtime or review framework.

Prior walkthrough source hashes are historical: reconstruct their files at the reviewed head `a89ad479` (the same skill bytes as implementation `a6b90b5e9`). The new revision-qualified recovery record below covers the edited instruction; do not compare historical hashes against future working bytes. The prior exact-head pre-push log is now retained as consult-recovery/prior-push.log. Final docs/ledger checks and the push hook will run on the remediated candidate; no full suite is required until promotion under .merge-cleanup.json.

## Merge evidence

- PR #1875 merged 2026-12-08 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
