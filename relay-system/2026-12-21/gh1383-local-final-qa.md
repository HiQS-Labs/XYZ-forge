# RELAY · GH-1383 --landing-plan local final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-21.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1383-local-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review (the diff `9094ea219..HEAD` on this branch; read the whole changed functions, not just hunks):
  - `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`: `resolve_merge_policy` (`default_landing_plan`), `run_local_wave_reconcile` (list form), the new block before `main()` (`LOCAL_*` constants, `_origin_slug`, `_local_receipt_path`, `_write_local_receipt`, `run_local_full_gate`, `_local_qa_exit`, `run_local_landing`, `_run_local_landing`), and in `main()` the `--landing-plan` choice, the `local` parser validation and the default/dispatch lines after `if args.build:`.
  - `skills/2-daily/merge-cleanup/SKILL.md`: the `default_landing_plan` paragraph, the `--landing-plan local` bullet, CLI example 12b.
  - `test/gh534_phase_b_tests.py`: `TestGh1383LocalLanding` (new class in an existing collected module; GH-831).
  - `TESTS-RESULTS/2026-12-21+GH-1383/`: `SUMMARY.md` plus the smoke, mutation and red-control receipts.
- Plan (the requirements): `PROJECT/2-WORKING/GH-1383-MERGE-CLEANUP-OPTIMIZATION.md`, section "## Plan: `--landing-plan local` (2026-12-21)". The spec it implements: issue #1383 comment 7924870100 (the plan's "Source contract" transcribes it). Plan QA: `relay-system/2026-12-21/gh1383-local-plan-qa.md` ended Escalated after the final allowance with two [Should] items; the operator overrode at the cap and those two items are implemented with named tests (see the override block at the end of that thread).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-21
- Definition of Done: every Behavior step 1-10, the Resume paragraph, Decisions 1-2 and Acceptance A1-A9 of the plan are implemented as written; Forge's `.merge-cleanup.json` is unchanged; `direct` and `group` behaviour is unchanged; no new suite or registry entry; the diff stays out of PR #1968's hunks (the `--record-sweep`/`--publish` argparse lines and `record_sweep`).

**Operational envelope.** A local operator CLI that lands already-approved PRs on Forge's `development`. Grade against the plan, commensurate complexity and Forge's stated rules (pre-push gate never bypassed, Jog rows written only from the primary, GH-831 no new suites). Reject speculative machinery.

**Questions** (cite `file:line` for every claim):
1. For each acceptance row A1-A9, which test (or smoke receipt) observes it, and does that check fail on an unchanged base or under the recorded mutation (`mutations.txt`)? Name any row whose check would still pass if the behaviour were missing.
2. Does the code match the plan's step order: refusals before any clone, the ledger-only filter before B1, the folded Jog check before the suite, HEAD/clean-tree/receipt checks after the suite, the receipt written before push one, the reconcile SHA saved before push two, the issue intent saved before `batch_record.create`?
3. Resume: walk each receipt state (`pushing`, `pushed`, `reconciling`, `reconciled`) on a re-run, and the different-set and inline-pin refusals. Is there a path that merges twice, pushes the reconcile twice, opens a second batch issue, or reports exit 0 while QA is pending?
4. Environment: is `XYZ_SKIP_PREPUSH`/`XYZ_ATTEMPT_CONTEXT`/`MERGE_CLEANUP_RECORD` absent for the suite and both pushes, and restored on every return path, including exceptions?
5. Does anything change `direct`/`group` behaviour? Check the `run_local_wave_reconcile` signature change against its other callers, the policy-key change against `--show-merge-policy`, and the default routing condition.
6. Is the smoke evidence (`SUMMARY.md`, `smoke-main.log`, `smoke-rerun.log`) consistent with the claims: one full-suite run, the hook's docs route on push one, a single writer call, exit 4 then an instant re-run?
7. Is any of it over-built for the envelope? Is anything duplicated that an existing helper already does?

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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
