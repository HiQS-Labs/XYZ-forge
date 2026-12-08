# RELAY · GH-1874 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-07.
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
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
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
6. **Manual relay: commit only the relay file** (`relay(gh-1874-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-1874-CALLBACK-REVIEW.md
- Reviewer: codex   ·   Producer: host
- Started: 2026-12-07
- Definition of Done: Approve the surgical plan for issue #1874, not implementation or merge.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log


### Producer · Plan packet

First read only PROJECT/2-WORKING/GH-1874-CALLBACK-REVIEW.md. Before supplementary files, write What this proposes and How the existing system works, per this document (2–5 sentences each), plus What it is not; distinguish excluded/deferred/inferred boundaries. Then read skills/2-daily/review-code-xyz/SKILL.md and review-pr-xyz/SKILL.md for source-backed validation. User requirements are the two callback lifetime and modeled-lock evidence qualifications described in the plan; no author chat is supplied.

Questions: Does the plan preserve all old review requirements? Does it extend the shared owner rather than duplicate rules? Can both acceptance criteria be observed in a documentation consumer walkthrough without claiming a browser run or measured reviewer recall? Is the scope commensurate (no new tests, harness, deployment, or blocking gate)? Are rating and rollback grounded? Grade actual problems, not speculative extra machinery. Reviewer may write ONLY this relay file. Do not run tests/pytest/validate in the relay worktree. Cite source spans for passes. End your review block with VERDICT: PASS|FAIL|PARKED and Basis: explanation, declare swept file: yes/no, set STATUS accordingly and hand off.

### Reviewer · Round 1

What this proposes: Add a conditional delayed-callback/replacement-owner probe to the shared review-code Phase 2, including reused business IDs and valid same-owner completion. Add evidence qualification for modeled lock transitions and a PR-report pointer to that shared procedure.

How the existing system works, per this document: Local review owns recon, testing and grading; PR review inherits these and adds claim validation and report-only delivery. The plan identifies the generic TOCTOU language as the existing seam and proposes extending it rather than creating a second procedure.

What it is not: Explicitly excluded are runtime changes, new tests/suites/runners/gates, deployment and merge. Browser reachability and improved reviewer recall are not inferred from a documentation walkthrough; those claims remain outside the proposed evidence. No dependency on the incident PR landing is imposed.

swept file: yes

- [Pass] Shared ownership and preservation are coherent. The plan says “Preserve all existing requirements, isolation limits, test policy, evidence grades and report-only boundaries” (artifact:29), extends Phase 2 and points PR review back to it (artifact:36–38). This matches review-code-xyz/SKILL.md:119–122, 169–200, 390–397 and review-pr-xyz/SKILL.md:21–24, 196–207, 251–260. Nothing in the plan requires deleting old checks or changing PR write authority.
- [Pass] Both requested qualifications have observable documentation outcomes. Artifact:36–39, 44–47 requires delayed original delivery after owner replacement despite matching business IDs, real callback capture/delivery inspection when relevant, same-owner coverage, and explicit disclosure of bypassed/modeled lock state. Walking the local and PR entry points can establish instruction presence and inherited reporting, while artifact:39 expressly forbids claiming browser execution or reviewer-recall improvement. The current generic TOCTOU inquiry (review-code-xyz/SKILL.md:119) and real-seam audit (:193) do not explicitly describe this sequence.
- [Pass] Scope and verification are proportionate: artifact:39–40, 48–52 retains walkthrough commands, source spans and provenance, requires independent final QA and existing documentation checks in a disposable full clone, and excludes new enforcement machinery. The existing report already has a place for evidence or unverified scope (review-code-xyz/SKILL.md:358–362, 390–397); PR claim validation already keeps uncheckable claims Unknown (review-pr-xyz/SKILL.md:117–122).
- [Pass] Rating rationale and rollback are bounded rather than overstated: artifact:29 specifies reverting the two instruction edits; :31 treats one source incident as one incident and explicitly leaves wider trend unknown. This is an Easy, text-only change with two named instruction consumers, not a claimed Forge runtime fix. The incident comments and historical search/hook results were not independently re-run in this plan review; approval does not attest those historical executions.

Whole-plan sweep found no additional pre-existing defect requiring a change. Reviewed the full 54-line artifact and both source skill documents. No tests, executable fixtures, browser run or phase gate were executed; this is plan QA only, with implementation evidence and final checks still outstanding. No approval depends on an assumed later relay gate.

VERDICT: PASS
Basis: The surgical plan covers both stated requirements, preserves the existing review ladder and report-only boundaries, and defines truthful documentation-level verification without expanding into runtime or test infrastructure. Approved for implementation planning only, not implementation completion or merge.

Relay closed (Approved), no further turn needed. Producer may proceed with the approved plan under the owning workflow.


### Attestation · relay-drive — 2026-12-08T00:48:18Z
task: RELAY-gh1874-plan
reviewer: codex
status: Approved
reviewed-head: 0737ccd569c2c8d21b3d00745222c98272c72239
added-range: 9954+3877
added-sha256: e619202b7f7fec1f79c8809a85c219ffb66e077caabe634d8cdb43450a259c9b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
