# RELAY · GH-1929 plan
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-15.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 4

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
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1929-plan): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1929-ADVANCE-INTAKE.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1929-ADVANCE-INTAKE.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-15
- Definition of Done: First read only the plan, record input boundary and 2–5 sentences each under What this proposes and How the existing system works, per this document, plus What it is not. Then source-backed review against all four acceptance bullets, skills/2-daily/advance/SKILL.md, ROUTER.md and PROJECT/PDDA.md. Check rating, scope, rollback, real red control, batch and resume, commensurate instruction-only proof under GH-831. Only write relay thread. Keep concise.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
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

### Reviewer · Round 1 · codex

Input boundary: initial comprehension used only the seeded plan plus this turn's instructions, relay setup and ROUTER already read for startup. No issue threads, source skill or other project documents were used for that comprehension; this is not a context-free reader experiment.

**What this proposes**
Advance should finish directly necessary, safe research capture without another prompt, in counted and completion modes. It should group findings into a verified intake batch while retaining repository intake rules and separating capture from implementation authority.  [Unverified — no citation]

**How the existing system works**
The plan describes Advance as requiring existing authority for follow-through, with no research-specific GitHub grant or batch rule. Intake already belongs to the target repository's ROUTER/PDDA workflow; adjacent continuation and implementation efforts do not supply this capture behavior.

**What it is not**
Implementation handoff, pickup, prioritization, scheduling, a new writer, or a deployment change.

swept file: yes
VERDICT: PASS
Basis: suitable bounded instruction-change plan; approval covers the plan, not completed implementation or demonstrated runtime behavior. No pre-existing defect found in the full seeded artifact.

- [Pass] Acceptance 1 and scope: artifact lines 24, 37–38 explicitly cover local documents, planning, criteria and incidental parking while limiting implicit capture to directly necessary safe work. Extending existing Advance authority/execution guidance follows its existing workflow delegation (`skills/2-daily/advance/SKILL.md:50–65`), without introducing another engine.
- [Pass] Acceptance 2 and batch/resume: artifact lines 25, 37, 39 require grouping/deduplication, per-item issue/pointer readback, reconciliation of uncertain creation, and no partial credit or repeated posting. “No pickup” (line 38) matches ROUTER's capture/pickup split and `PROJECT/PDDA.md:290–302`; the candidate must retain Advance's prohibition on hiding a whole campaign in one step (`skills/2-daily/advance/SKILL.md:59–60`).
- [Pass] Acceptance 3 and rollback: artifact lines 26, 38, 41 preserve ownership, disclosure, decisions and budgets; read-only/uncertain disclosure/product choice stop affected writes. “Easy to revert the skill” is appropriately distinguished from persistent public posts. Existing independent budgets and checkpoints remain owned by Advance (`skills/2-daily/advance/SKILL.md`, “Authority and budgets” and “Checkpoint and terminal control”).
- [Pass] Acceptance 4 and proportionate proof: artifact lines 27, 37–39 plan baseline/candidate walkthroughs across both modes, refusal boundaries, partial outcomes and reruns. Baseline stopping on the same otherwise safe capture scenario is the planned red control; the candidate must complete capture and readback. Manual retained walkthroughs with provenance, no live example posts, final review and a classified push gate are commensurate with GH-831's instruction-only scope. These are planned checks, not passing results; no later gate is assumed here.
- [Pass] Rating rationale is explicit rather than presented as observed frequency: artifact line 33 records 48/34/50/89, neutral appeal, incomplete trend coverage and no override. Neutral appeal 50 matches `PROJECT/PDDA.md:297–299`. Historical searches and stored pickup were not independently queried in this review.

Verification: source inspection only; no suites, executable fixtures, live posts or runtime probes run. Producer should retain concrete inputs, baseline/candidate outputs and provenance when executing the planned walkthrough, including refusal and partial/resume cases.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-15T17:16:52Z
task: RELAY-gh1929-plan
reviewer: codex
status: Approved
reviewed-head: e97b66805efc3398f41392e6bc539ecc580d1437
added-range: 10075+3788
added-sha256: a5fff64bfcbc14eeac76bdb288d85a29a644daffbcfa95f7752c496e5f0b9f40
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
