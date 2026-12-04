---
title: Durable semi-autonomous startup rules
gh_issue: 1777
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1777
status: In progress
created: 2026-12-02
updated: 2026-12-02
owner: Codex
doc_type: feedback
goal: Make factory continuation predictable without burdening vendored hosts or growing startup instructions.
---

## Status

| What was just completed | What's next |
|---|---|
| Plan QA Approved 1/3, final QA Approved 3/3, post-approval integration QA Approved 1/1; manual checks pass | Final hooked publication and hosted checks; awaiting merge afterward |

## Scope and recon

Base: development@656c307588d28b1ab62498511bf9303b50b575b0. AGENTS.md is 28,093 UTF-8 bytes. Its outer-loop paragraph names removed Updated notes and omits cumulative accounting, boundary-first handling and durable handoff. GUIDING-PRINCIPLES owns the why; #1328 owns the detailed rules; flywheel owns execution. #1768 separately owns skill/generator alignment with live-repo terminal handoff. This task does not implement or block on that sibling; explicitly identify that policy precedence.

Host constraint: LTVera Pandas and other vendored targets keep their own authorization, gates, ledger choices and delivery policy. Merely vendoring XYZ must not opt a host into Forge maintainer conventions or experiment-specific restrictions. Trace relay-automation/xyz-vendor.sh and templates to verify root AGENTS distribution behavior, without modifying hosts or installing anything.

Prior art #1422/PR #1425 is size reduction already reflected here, not this missing behavior. #1081 concerns an outer-loop design, not startup text. #1763/#1764/#1768 document authority/handoff lessons; trend across 2026-11-19..12-02 versus 11-05..18 remains unknown, not an inferred increase in incidents.

PRS primary-owned row rmi-01M8WS5Z2QQYFP17MTP0RGPHK8: rated 70/45/50/80, neutral appeal/no override. Priority: active daytime use; severity: instruction drift, not a new observed loss; effort: scoped docs. Primary checkpoint 1e3faf990 retained; merged with fresh base using the supported ledger resolver, preserving all current rows and receipt history. No routine generated views belong in the PR.

## Bet and boundaries

Outcome: agents resume authorized work with explicit limits and ownership, while consumers retain their own workflow. Smallest bet: compact AGENTS replacement plus lossless compression of repetitive nearby prose. Links alone are insufficient because the current startup summary omits the important behavior; copying #1328 wholesale duplicates policy and exceeds budget. Easy rollback: revert this documentation diff. Behavioral blast radius: startup instruction consumers; no executable behavior changes or qualification claims.

No new tests, runners, guards, schema, config overrides, skill deployment, host edits, merge permission or fourth gate. Keep historical batch grants and rollout P/X/C material out. Existing safety requirements must remain intact. Do not broaden the Flywheel boundary to ordinary consumer work.

## Ordered implementation and verification

1. After plan approval, admit the owned primary PRS row and reserve existing attempt accounting. Replace the stale paragraph with a headed compact block: objective/mode/baseline/evidence/budgets; reuse authority and bundle missing grants; routine bounded repair, three rounds per unresolved blocker across resumes, separate tool caps; stop unsafe or ownership-uncertain writes before ladder; continue only eligible independent work; preserve owner-record budgets and evidence; report agent-assisted runs honestly. Link details to #1328, including workhorse/consult accounting. Expected: a cold reader can route routine recovery versus escalation without reading the entire thread.
2. Scope governance to Forge and explicitly adopted run policy. Reference #1768 only for live-repo Flywheel runs operating under it, preserving controlled tests and separate receivers. State host policy takes precedence over Forge maintainer defaults and vendoring is not adoption. Expected: an ordinary LTVera task can use its own gates and authorized landing without these new restrictions.
3. Compress duplicate explanation, not operative safety rules, until AGENTS bytes <=28,093. Record each compression's preserved obligations. Expected: unchanged Danger, promotion, containment and frozen-twin requirements. No wholesale reformat.
4. Manual startup walkthrough from ROUTER into AGENTS: normal routine failure/resume with remaining rounds; adjacent vendored-host task and opted-in Flywheel handoff; data-loss plus otherwise-independent queue work; exhausted tool cap with R2 budget remaining. Record expected decisions and source spans, not merely keyword presence. Baseline red control: removed Updated notes pointer and missing explicit host-adoption boundary; final fixes both. No new automated gate is introduced.
5. Record UTF-8 bytes, selected global/root/nested instruction paths and effective project_doc_max_bytes. Use discovery precedence, not a sum of all fallback files. Check current host and a documented populated-global budget calculation; do not claim every downstream installation fits. Official source: https://learn.chatgpt.com/docs/agent-configuration/agents-md . Manual evidence/provenance under TESTS-RESULTS/2026-12-02+GH-1777/.
6. Run existing docs/ledger checks and route final qualification from actual paths in a disposable full gate clone. Compare identity before/after. Independent final Codex relay QA, normal hooked push and PR to development; no merge. Required receipt-only review changes remain distinguished from implementation changes.

## Acceptance

- [ ] No stale Updated notes pointer; durable rules available at startup.
- [ ] Standing grants reused; no fresh authority or repeated routine approval.
- [ ] Per-blocker cumulative rounds, separate tool caps and owner records explicit.
- [ ] Data-loss/uncertain ownership escalates before writes; independent work respects locks/dependencies/queue.
- [ ] Vendoring alone does not adopt Forge-specific ledger/gates/approval or live-Flywheel experiment rules.
- [ ] #1768 precedence explicit without competing skill rewrite or host restriction.
- [ ] Final AGENTS <=28,093 bytes; instruction discovery and remaining headroom recorded.
- [ ] Manual main/adjacent walkthrough, existing gates, independent plan/final QA retained with provenance.

## Review packet

Read this plan first, without author chat. Write 2-5 sentences each: What this proposes; How the existing system works per this document; What it is not (separate explicit exclusions from inference). Then inspect AGENTS.md, GUIDING-PRINCIPLES adaptive section, flywheel skill and vendor path for source-backed validation. Check all acceptance requirements, policy precedence, host freedom, no-net-growth feasibility, immutable safety obligations, owner accounting and distinguishing unchanged baseline from delivered change. Small docs change: reject new machinery or speculative tests. Review writes only in relay thread. No tests/fixtures in review worktree. Default three QA rounds.

## Checkout manifest

Task ID GH-1777; live absolute entries kept in private handoff state. Task clone XYZ-forge-gh1777-durable-workflow-2026-12-02; gate helper XYZ-forge-gh1777-durable-workflow-2026-12-02-gate. Relay worktree rtl-wt.n4021W was created and removed by the driver. Primary protected. No installation or external scratch.

## Lessons Learned

NO_ENTRY: textual routing improved; runtime benefit remains unmeasured. Preserve unconditional duties when compressing explanatory prose.

## Integration update

Original final QA Approved round 3 on 516a3f8dd. During hooked publication, #1768 landed as development@79fa052a1. Its skill/generator reconciliation is now present; prior pending statements above describe the original recon. Merged current base and removed the superseded pending clause without changing host-policy scope. Integration-delta QA and final qualification remain.

## Merge evidence

- PR #1779 merged 2026-12-04 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
