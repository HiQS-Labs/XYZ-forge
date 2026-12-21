# RELAY · GH-1383 --landing-plan local plan QA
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
6. **Manual relay: commit only the relay file** (`relay(gh1383-local-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1383-MERGE-CLEANUP-OPTIMIZATION.md`, section "## Plan: `--landing-plan local` (2026-12-21)" only (the earlier sections are history). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1383 ; spec comment: https://github.com/HiQS-Labs/XYZ-forge/issues/1383#issuecomment-7924870100 ; operator execution model: #1756 "Execution model, fixed by the operator".
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-21
- Definition of Done: the plan is grounded in the actual code at base `9094ea219`, implements every step of the spec's "Behavior" list and acceptance list (and #1756's execution model) without a parallel writer, new module or new test suite (GH-831), keeps `direct`/`group` behavior and non-Forge repositories unchanged, does not change Forge's `.merge-cleanup.json`, settles the spec's two open decisions with reasons, and has falsifiable acceptance checks with red controls.

### Spec transcription (the source contract, for a reviewer without network)

Behavior of `--landing-plan local`: (1) Select: `--execute`, 2+ PRs pinned `N@sha`, `--closes`, `--landing-reason`; existing draft/hold/review/required-check/prerequisite checks apply. (2) Clone: fresh full clone with the pre-push gate; never the primary or a linked worktree; freeze the `development` SHA. (3) Merge in order, prerequisites first; each PR one `git merge --no-ff` commit whose second parent is the pinned head; no squash/rebase. (4) Resolve ledger conflicts with the existing resolver; any other conflict stops with nothing pushed, naming the PR and files. (5) Light check between merges: `canary_command` if configured, else only the ledger check; no per-PR push or reconcile. (6) Test once at the end: full suite and lint on the exact commit to be pushed; if the pre-push gate runs the full suite on that commit that run counts; if it picks a narrower route, run `./validate.sh --parallel 4` first. (7) Push once: re-read `development` and every PR head just before; if anything moved push nothing and start again; push through the gate with a lease on the frozen base, never bypass. (8) Confirm every PR reads MERGED at its pinned head. (9) Reconcile once: existing per-PR reconcile for each member, one commit, one push (after the merge push, because `wave_reconcile.py` accepts only MERGED PRs). (10) Sweep: record the batch and run the separate post-merge regression review, as today. Default: Forge for 2+ eligible PRs only after the first real batch; other repositories unchanged; the default is an explicit per-repo setting, not inferred; squash/rebase repos refuse `local`. Stops: before push nothing changed, keep the clone; unclear push → read `development` back, never push blindly; after push before reconcile → resume at 8 or 9 without merging again; undo = revert commits. Acceptance: two ledger-only-conflicting PRs land with one merge push + one reconcile push; non-ledger conflict stops with nothing pushed; moved head/base stops with nothing pushed; failing full suite stops with nothing pushed; interrupt after merge push + resume finishes reconcile without a second merge; `direct`/`group` unchanged; one real batch records push count/time (operator, after merge). Open decisions: name/place of the per-repo setting (older copies refuse unknown policy keys); how to tell the pre-push gate ran the full suite on the exact commit so it never runs twice. Operator constraints for this delivery: XYZ Forge only; LTVera untouched; do not change Forge's `.merge-cleanup.json` default; open PRs #1960/#1968 also change merge-cleanup, so keep the diff localized; no new suite.

### Review packet (plan QA, GH-1414 paraphrase-first)

1. **Paraphrase-first comprehension (before reading any source file):** read only the plan section named above. Write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** grounded in the plan's sections (distinguish excluded work, deferred work, unresolved choices and later authorization; label inference).
2. **Source-backed technical validation (after the paraphrase; label it source-backed).** Sources: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`resolve_merge_policy` ~583, `verify_selection` ~964, `checks_state` ~1227, `gate_unwired_reason` ~1310, `land_via_local_merge` ~1475, closing-keyword helpers ~1630-1748, `run_local_wave_reconcile` ~1924, `run_jog_post_merge_land` ~2158, `commit_and_push_phase5_writes` ~2309, `_sync_batch` ~2660, `group_eligibility_problem` ~3526, `_group_members_problems`/`run_group_build` ~3938-4300, `main` argparse/dispatch ~4355-4520, end-of-run QA pending ~5023-5066), `skills/2-daily/merge-cleanup/scripts/ledger_merge.py` (`three_way_texts` ~413, `ledger_semantic_check` ~438, `resolve_ledger_conflict` ~559), `skills/2-daily/merge-cleanup/scripts/batch_record.py`, `githooks/pre-push` (~540-610 full-receipt reuse), `validate.sh` (~1084-1090 admission, ~1625-1636 receipt write), `utils/py/gate_receipt.py` (`attempt_admission` ~91, `is_full_gate_receipt`, `check_receipt`), `utils/py/harness_paths.py` `require_primary` ~177, `test/gh534_phase_b_tests.py` (`LedgerFixture`, `TestGh1656NonLedgerConflict`), `.merge-cleanup.json`, `skills/2-daily/merge-cleanup/SKILL.md` (policy section ~82-136, GH-1066 ~326-410). Answer each:
   1. Are the plan's claims about those functions true at `9094ea219` (especially: `resolve_ledger_conflict` works with HEAD = integration candidate and MERGE_HEAD = PR pin; `validate.sh` on local `development` in the landing clone writes a `scope full` receipt that `pre-push` reuses; the admin-branch admission applies with no attempt context)?
   2. Is any spec step, acceptance item or operator constraint missing, contradicted or underspecified?
   3. Decision 1 (`default_landing_plan` key): is the key name/place sound, is shipping the parser + application now (file unchanged) correct given older copies refuse unknown keys, and is the application rule (when the default applies, what still must be passed) coherent?
   4. Decision 2 (run `validate.sh` first, hook reuses the receipt): does it guarantee exactly one full-suite run per batch and a stop before any push when red? Any input where the hook would still run the full suite a second time, or where the receipt is not written (dirty tree after the suite, `.xyz/receipts` tracked, skipped suites, environment fault)?
   5. Safety of the push/confirm/resume design: lease, readback on nonzero push, receipt states (`pushing`/`pushed`/`reconciled`), resume detection by `--prs` numbers, the "different set refuses" rule. What concrete interleaving pushes twice, merges twice, or reports done when it is not?
   6. Reconcile in the landing clone instead of the primary, with members mapped to open Jog rows refused up front (GH-1108 `require_primary`): sound, or should reconcile run elsewhere? Anything else `run_post_merge_reconcile` does that the plan drops?
   7. Does the plan avoid a parallel writer/subsystem (reuse list), and is it localized enough for #1960/#1968 to rebase?
   8. What prevents an unchanged or broken candidate from being reported delivered: can each acceptance check (A1-A8) fail on the base commit, and does A1's push count observe the real pushes?
   9. Is anything over-built for this mode, or under-specified so the implementation would have to improvise?
3. **Operational envelope:** a local operator CLI (`merge_cleanup.py`) run by one landing owner from the pinned primary against XYZ Forge. Grade against the spec, #1756's execution model, commensurate complexity and Forge's own safety rules (`AGENTS.md`, `WORKTREE-SAFETY.md`). Do not ask for new suites (GH-831), daemons, distributed locks or a second subsystem. Cite `file:line` wherever you disagree.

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
