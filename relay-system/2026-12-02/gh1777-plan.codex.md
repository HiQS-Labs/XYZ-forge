# RELAY · GH-1777 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh-1777-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1777-DURABLE-WORKFLOW.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1777-DURABLE-WORKFLOW.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: author
- Started: 2026-12-02
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1 · codex

Ship — plan approved for implementation, not a claim that the startup change or its verification has shipped.

swept file: yes

**What this proposes.** Replace the stale outer-loop paragraph with compact, scoped startup rules for authority, bounded repair, independent continuation and durable handoff. Offset the added bytes by compressing explanation while preserving operative safety requirements, then verify both instruction discovery and concrete startup decisions (.relay-artifacts/GH-1777-DURABLE-WORKFLOW.md:31-42).

**How the existing system works per this document.** GUIDING-PRINCIPLES owns the principles, #1328 the detailed policy, and Flywheel the operational workflow; the PRS row and operation owner preserve admission and repair accounting. The current AGENTS paragraph links a removed section and does not carry the cumulative accounting or boundary-first decision path; #1768 separately owns alignment of stale skill/generator instructions (artifact:21-27).

**What it is not.** Explicit exclusions are executable changes, new tests/gates/schema/config, host edits or deployment, merge authority, historical grants and qualification claims (artifact:31-33,42,65). I infer that the author must still demonstrate the final compact wording and preserved obligations during implementation; plan approval does not establish that compression or downstream headroom already succeeded.

- [Pass] Reviewed the complete 65-line artifact against its eight Acceptance items (44-53), used as the concrete DoD because Setup still has a scaffold placeholder. Steps 1-6 supply a delivery and verification path for each item; no pre-existing defect found in the plan requiring revision. The Easy rollback and startup-consumer blast radius at 31 are proportionate for this scoped documentation change.
- [Pass] Authority/accounting design matches the current consolidated [#1328](https://github.com/HiQS-Labs/XYZ-forge/issues/1328), fetched read-only this turn: R2 says “counted across sessions and wakes”; R8 puts the data-loss/uncertain-target exception before diagnosis and counts workhorse with embedded consult once; W1 separates tool caps. Artifact:37,40,48-49 cover these obligations without a new accounting mechanism. Existing owner reservation behavior is grounded in skills/2-daily/flywheel/SKILL.md:167-175, including holding repairs when a required reservation is unavailable.
- [Pass] The scope separation is substantive: artifact:21,33,38,50-51 require policy precedence and leave the sibling implementation separate. Current flywheel step 6 still instructs landing (skills/2-daily/flywheel/SKILL.md:272-279), while #1328 R9 now makes live-repository Flywheel handback terminal. The plan explicitly identifies this discrepancy instead of claiming the sibling is delivered. Ordinary host landing remains governed by host authorization; controlled landing tests and receivers remain separate.
- [Pass] Host freedom is supported by the distribution seams: relay-automation/xyz-vendor.sh:451,470-484 copies named harness directories (or the ledger allow-list), not root AGENTS.md; utils/pdda/pdda-install.sh:620-634 uses the separate create-only target scaffold. utils/pdda/templates/AGENTS.target.md's Installed governance section tells updates to preserve project startup documents and policies. Artifact:23,38 therefore chooses a startup scope clarification without an unnecessary vendor rewrite.
- [Pass] Baseline probe `wc -c AGENTS.md` → exit 0, decisive output `28093 AGENTS.md`. The stale pointer is present at AGENTS.md:59-62. Artifact:39-41,52 requires no net growth, preserved obligations and selected-file discovery rather than summing fallback candidates. The [official instruction documentation](https://learn.chatgpt.com/docs/agent-configuration/agents-md), opened this turn, describes one selected file per directory and a default combined 32 KiB limit; the planned effective-limit/global/nested calculation is necessary evidence, not a universal-fit claim. Final compression feasibility remains to be witnessed on the implemented diff.
- [Pass] Verification is appropriately bounded: artifact:40-42 requires behavioral walkthroughs, baseline red controls, retained provenance, disposable-full-clone gates, independent final QA and hooked publication to development without merging. No gate, suite, fixture or runtime experiment was executed in this reviewer worktree; no later gate is assumed by this verdict.

VERDICT: PASS
Basis: The full plan covers the issue's requested startup projection and host-policy boundary with existing owners, bounded scope and discriminating verification. No Blocker, Should or Nit findings remain; this approves the plan only.

Relay closed (Approved), no further turn needed. Producer may proceed with implementation under the approved plan.


### Attestation · relay-drive — 2026-12-03T01:48:05Z
task: GH1777-PLAN
reviewer: codex
status: Approved
reviewed-head: 9b9629c4684f7271dd0282441098772f73b3befd
added-range: 8008+4849
added-sha256: 391276945a5d0ff0ebc6f9363d70f7fba8cbb3fb2f8037e9665b4d6885d5caf4
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
