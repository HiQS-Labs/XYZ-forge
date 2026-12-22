# RELAY · GH-1949 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-17.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1949-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-1949-SCAN-CLONES-LSOF-SMB-HANG.md and its named source files
- Reviewer: codex   ·   Producer: host
- Started: 2026-12-17
- Definition of Done: Read PROJECT/2-WORKING/GH-1949-SCAN-CLONES-LSOF-SMB-HANG.md first. In the relay receipt before other sources, paraphrase the plan under What this proposes and How the existing system works per this document (2–5 sentences each), and What it's not. Then mark Source-backed assessment and validate against the named sources, the captured acceptance and the evidence in TESTS-RESULTS/2026-12-17+GH-1949. Review plan only, no implementation yet. Grade for Forge's actual operational scope, risks, minimal design, ratings, rollback and a red control rejecting the unfixed behavior. Check process cleanup and timeout interleavings if relevant, real seams and unchanged historical invariants under GH-831. No new tests. Do not run suites, lsof, git status on network mounts, external writes or delegation. Write only this relay file. Give cited findings, swept file declaration and verdict. Keep concise.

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

### Reviewer · Round 1

What this proposes: Replace only the scanner's lsof subprocess lifecycle with a separate session, a ten-second macOS communication deadline and at most one second of reaping. Discard timed-out output and remember the binary's timeout for this process, so subsequent paths remain unverified without multiplying blocked children. Extend existing coverage and retained manual evidence, including the still-unreaped case, before final implementation QA.

How the existing system works per this document: The scanner currently uses subprocess.run with a 120-second timeout, whose POSIX timeout cleanup can wait indefinitely for a kernel-stuck child. Checkout and scratch consumers already preserve paths when handle enumeration is unverified. The document distinguishes this lifecycle failure from GH-1597 warning classification.

What it's not: No mount repair, deletion-policy relaxation, Git process-policy rewrite, vendored deployment or new suite.

Source-backed assessment:
- [Pass] The proposed boundary matches the source: scan_clones.py:465–470 uses subprocess.run, while :175–194 supplies a reusable process-group termination helper. Plan :96 explicitly requires zero grace, bounded reaping and no context manager; these address the wait boundary without changing Git's existing helper callers. The allowance for an unreaped kernel-stuck child is explicit (:97), rather than a promise that SIGKILL always completes.
- [Pass] Preservation remains the acceptance invariant: scan_clones.py:1244–1259 checks active and then verified; merge_cleanup.py:321–323 and :445–447 refuse scratch pruning on uncertainty. Plan :97 says “Never reuse a clean verdict,” so the timeout memory only broadens preservation. No consumer change is needed for the proposed return shape.
- [Pass] The retained baseline is appropriately limited: TESTS-RESULTS/2026-12-17+GH-1949/baseline.md records default and -S2 exceeding 32 seconds and remaining unreaped after SIGKILL, while -b returned incomplete enumeration. It explicitly does not claim an infinite measured delay or isolate a particular share. Its provenance.jsonl pins the source revision and artifact hash. This is producer evidence inspected here, not a fresh runtime reproduction.
- [Pass] Plan :98 includes the decisive old/new still-unreaped red control under an independent guard, a second checkout without another launch, scratch refusal, and healthy root-holder verification. Existing GH-534 coverage at test/gh534_phase_a_tests.py:435–491 pins idle, held, unreadable, absent and signal-exit behavior. Keeping these invariants and changing existing coverage fits GH-831; a sleeping child alone would not establish the kernel-wait fix, and the plan separately names that check.
- [Unverified — no citation] Scope, ratings and rollback are proportionate for plan approval: localized scanner/coverage changes (:85), complexity/risk/effort 2/3/2, an explicit conservative false-preservation tradeoff (:97), and an easy scanner/fixture revert (:100). No additional pre-existing plan defect found in the full document sweep.

swept file: yes
Scope: entire plan, with source-backed inspection of its named scanner lifecycle, preservation consumers and existing coverage. No implementation exists for approval in this turn.
VERDICT: PASS
Basis: The plan gives a minimal bounded lifecycle design, preserves the deletion boundary and specifies a red control for the actual unbounded-reap mechanism. Implementation behavior and final gates remain unverified and require the planned disposable-clone runs and independent final QA. No suites, lsof, git commands, executable fixtures or external queries were run here.

Relay closed (Approved), no further turn needed. Producer may proceed with implementation under the separate implementation workflow.


### Attestation · relay-drive — 2026-12-17T22:58:33Z
task: RELAY-gh1949-plan
reviewer: codex
status: Approved
reviewed-head: 891ee64f9f8f51e7887e87c992212e6e6c45ec40
added-range: 10383+3830
added-sha256: 26fcffb3aed18977f31f030822db7cdc99badf6e148832ce1fe2d45319883894
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
