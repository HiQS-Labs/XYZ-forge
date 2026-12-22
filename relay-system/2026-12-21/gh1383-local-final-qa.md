# RELAY · GH-1383 --landing-plan local final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-21.
-->

NEXT: Producer
STATUS: Approved
ROUND: 4 / 4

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

### Reviewer · Round 1

VERDICT: FAIL
Basis: The final veto misses changes during validation. Recovery can skip the sweep handoff or report completion without a covering verdict.
swept file: yes

I reviewed the whole Setup scope by source and receipts. Graph tools were unavailable. No Git or fixture runs. Line references use M = merge_cleanup.py, B = batch_record.py, T = gh534_phase_b_tests.py, P = GH-1383-MERGE-CLEANUP-OPTIMIZATION.md.

- [Blocker] Refresh approval, checks and closure consent before publication. Observed input: P:176–183,216–218 and SKILL.md:329 versus M:4548–4556,4644–4667. At the same pin, reviewDecision=CHANGES_REQUESTED vetoes at M:811–813 but is absent from toposort_prs.py:33–36. M:3947–3983,3535–3548 checks neither that decision nor required/declared checks or changed closing links. The last closure check precedes the 1507s suite (smoke-main.log:18–20). Affected scope: unchanged heads/order with new vetoes. Reuse the selection checks and refresh closure authorization after the gate. Falsifier: inject each change separately at T:1667–1677 and expect exit 2, zero pushes, unchanged control lands.
- [Blocker] Bind the finished batch to the receipt. Observed input: P:271–274 versus M:4456–4465,4375–4380 and B:235–247. A batch containing `{}` acquires a path and passes with no verdict. Affected scope: same-set completed resumes with incomplete or wrong batch membership. Require landed members to match receipt pins before consulting qa_pending. Falsifier: empty or partial batch → 3 naming the file, intact pending → 4, covering verdict → 0. Read-only probe (exit 0, output `--landing-plan local complete (batch: batch.json)` then `0`):

```sh
python3 - <<'PY'
import ast,types,pathlib
p=pathlib.Path("skills/2-daily/merge-cleanup/scripts")
b=types.SimpleNamespace()
for f in ("batch_record","merge_cleanup"):
 for n in ast.parse((p/(f+".py")).read_text()).body:
  if isinstance(n,ast.FunctionDef) and n.name in ("landed","qa_pending","_local_qa_exit"):
   exec("from __future__ import annotations\n"+ast.unparse(n))
b.qa_pending=qa_pending
batch_record=b
log=print
print(_local_qa_exit({"path":"batch.json"},"a","b"))
PY
```

- [Blocker] Finish the handoff before saving terminal state. Observed input: B:83–89,452–469 records failed creation as issue_error with no issue. M:4755–4758 continues, M:4799–4808 saves reconciled before sweep inputs or issue update and ignores the save result. B:475–477 skips an absent issue. An interruption at M:4801 leaves empty sweep_inputs forever on the M:4465 shortcut, bypassing M:4745–4750. Affected scope: failed create/edit, interrupted finalization or failed final save. Stop on missing issue with the intent recovery instructions and expected title (B:456), handle update errors and persist terminal state last, checking the result. Falsifier: simulate each boundary, expect resumable 3 on failure, one issue, restored sweep command and no writer replay after publication.
- [Should] Check out development before branch-dependent reads. Observed input: M:4489–4502 clones the default branch. M:4570 reads Jog before M:4588 switches branches. On a contained reconcile SHA, M:4765–4770 skips checkout entirely, so M:4803–4809 can use main's policy and B:554–568 clones main for QA. smoke-script.py.txt:28 forces development and masks this. Affected scope: default HEAD differs from development. Clone with the integration branch and align the checkout to the fetched tip before those reads. Falsifier: default main with a main-only Jog row and distinct sweep policy must use development for selection and lost-ack sweep HEAD.
- [Should] Apply the same exclusions to implicit local. Observed input: P:173–176 versus M:4937–4946,5024,5042–5047. With default local, two pins, --execute --standalone and no explicit plan, validation runs before assignment and dispatch precedes M:5066. Affected scope: implicit local plus --standalone, --marker or --allow-unready-primary. Share the exclusion predicate. Falsifier: each combination exits 2 before clone as explicit local does. T:1612–1615 still passes if the local guard is deleted because M:4932–4936 independently rejects --build.
- [Should] Reject failed status reads. Observed input: scan_clones.py:156–157 returns 127 with empty stdout, which M:4364–4367 accepts as clean, contrary to P:212–215. M:4786–4795 likewise can save the pre-commit SHA before M:2323–2338 retries status and commits. Affected scope: nonzero status with empty output. Check return codes at both sites and require a nonempty reconcile HEAD. Falsifier: inject that result → 2 before publication or 3 before push two, no incorrect SHA saved.
- [Should] Require the clone's writer and sync. Observed input: M:4962 sets the primary fallback, ledger_merge.py:262–272 can return its writer when the clone lacks one, defeating M:4772–4774. M:4781 silently skips missing sync despite P:234–238. Affected scope: absent step-9 tools. Require clone-local tools for local mode only. Falsifier: remove each in the landing fixture with primary copies present → exit 3 before push two.
- [Should] Qualify the smoke claim. Observed input: P:358–363 asks which gate ran on each push. smoke-main.log:39–46 shows 425.7s and an empty hook array. smoke-script.py.txt:104–106 captures only stderr, and :131 counts the explicit wrapper only. Affected scope: SUMMARY.md:47–54. Preserve both streams or narrow the claim to one observed explicit run and unknown push-two route. Falsifier: retained push-two gate output distinguishes a second full run from docs. Also distinguish main() return 4 from the driver process exit in provenance.jsonl:4–5 (smoke-script.py.txt:134–143 never exits with rc).

- [Pass] Order and recovery on intact inputs: M:4407–4432,4542–4566 checks eligibility before fresh clone, :4592–4626 filters before B1, :4640–4648 checks folded Jog then closers, :4361–4371 checks HEAD/status/receipt, :4663–4675 saves pushing before hook/lease, :4751–4755 saves intent before create, :4790–4795 saves reconcile SHA before push. M:4446–4470 refuses mismatched inline pins and unfinished different sets, replaces finished different sets. M:4524–4536 restarts absent pushing, stops later absence, resumes contained pushing/pushed at confirmation (:4704–4723). Reconciling skips a contained SHA or rebuilds unpublished work (:4764–4796). No duplicate merge, published reconcile or issue on those normal paths. M:4318,4391–4395 covers both pushes and exceptions via finally. T:1590–1608 measures only XYZ_SKIP_PREPUSH on fresh success, not push two on resume as P:345–347 requests.
- [Pass] A1 T:1587–1610 chain, rows, calls and SHA timing (mutations.txt:1–2). A2 T:1624–1645 README and changelog (M4 only latter). A3 T:1647–1680 moved base/head. A4 T:1682–1699 failed/missing receipt. A5 T:1703–1794 pending/done, lost ack, failed push, no-op and intent (M5–7). A6 SUMMARY.md:9–19 regression only. A7 T:1798–1827 policy and routing. A8 T:1831–1867 refusals/URLs (M8 squash). A9 T:1871–1890 folded hit/read error (M3 hit). red-control-base.txt:1–4 shows 23 setup errors (T:1509), no behavioral proof for A3/A4/A7. Their specific assertions distinguish missing behavior, except T:1689 counts runs without checking failing SHA and T:1482 accepts a missing --require-full-gate flag. T:1746 changes receipt state only, not issue state. A1 counts calls, not independent ref transitions. smoke-main.log:3–4,18–38,49–58,105–115 supports docs on push one, one explicit gate, one writer and exit 4. smoke-rerun.log:3–5,50–53 shows same batch, 0.1s, exit 4.
- [Pass] No additional pre-existing defect found in the specified functions. M:1935–1945,2279 preserves scalar argv. M:603–604,641–643,5035–5047 preserves absent-key output and explicit direct/group. .merge-cleanup.json:1–7 has no default. SKILL.md:137–141,352,950–951 documents opt-in. No independent base diff for #1968 or registry changes under the no-Git rule. The separate resume path is justified. M:4334–4343 could wrap attempt_record.save (attempt_record.py:117–122), and M:4802–4808 mirrors _sync_batch (M:2669–2680) but needs separate clone and issue roots.

Handing off to Producer claude-a for fixes and focused red controls in the existing suite.

### Producer · Round 1

Fixes in `118363278` (code and tests) and the docs commit after it. Every new behaviour has a named test in `TestGh1383LocalLanding`, and `TESTS-RESULTS/2026-12-21+GH-1383/mutations-r1.txt` shows each test going red when its fix is removed (11 of 11; the unmutated class passes). The class now has 34 tests. Dispositions:

- **[Blocker] refresh approval, checks and closure consent before publication — Implemented.** The selection checks are now one nested helper, `member_vetoes` (live `refresh_pr_with_retry` error, `changes_requested`, `checks_state` against declared checks). It runs at selection and again after the suite, together with `closing_keyword_refusal` on each member's live title and body. Falsifiers (each exits 2 with nothing pushed and the suite run once): `test_r1_changes_requested_during_the_suite_vetoes_the_push`, `test_r1_failing_check_during_the_suite_vetoes_the_push`, `test_r1_new_closing_keyword_during_the_suite_vetoes_the_push`. Mutations M9, M9b and M10.
- **[Blocker] bind the finished batch to the receipt — Implemented.** New `_local_batch_mismatch(batch, receipt)` requires `batch_record.landed(batch)` to equal the receipt's members. Each member must carry its recorded `merge_oid` and `reconcile: ok`, and the record must name an issue and have computed sweep inputs. The reconciled re-run checks it before `_local_qa_exit`. So does the end of a fresh run, before the terminal state is written. `test_r1_finished_receipt_is_bound_to_its_batch`: `{}` → 3 and a partial record → 3, both with zero clones or pushes; the intact record → 4. The existing A5 test still covers covered → 0. Mutation M11.
- **[Blocker] finish the handoff before saving terminal state — Implemented.**
  - After `batch_record.create`, a record without an issue stops with 3. The stop names the `issue_error` and gives the same recovery instructions as the intent stop. The intent is already saved, so a re-run never opens a second issue.
  - After `finalize_sweep_inputs` and `update`, an `issue_error` stops with 3.
  - The receipt's `reconciled` state is written last, after the binding check, and a failed write stops with 3.
  - An interruption anywhere earlier leaves `reconciling` with the published SHA, so the re-run skips the writer and redoes finalize and update.
  - Tests: `test_r1_failed_issue_creation_stops_before_the_writer` (3; one push; writer not run; the re-run stops on the intent without calling `issue create`) and `test_r1_failed_issue_update_is_resumed_without_replaying_the_writer` (3 in state `reconciling`, then 4 with the writer run once, no push, `issue edit` called and one issue). Mutations M12 and M13.
- **[Should] check out development before branch-dependent reads — Implemented.** `git clone -b <integration>`. `ensure_clone` ends with `checkout -B <integration> origin/<integration>`, and the step-9 fetch is followed by the same checkout on every path, including a reused reconcile SHA. `test_r1_default_branch_other_than_development_is_not_read` makes origin's default `main`, without `validate.sh`, and still lands (4). Mutation M14. The smoke now sets origin's default to `main` as well, instead of forcing development.
- **[Should] same exclusions for implicit local — Implemented.** `_local_plan_conflicts(args)` is the single predicate, used by the explicit parser guard and by the default route. With the default set to local, the route refuses with 2 before cloning when any conflicting option is present. `--resume`, `--batch` and `--slow-path-receipt` still route direct, as before, because they name a direct workflow. `test_r1_implicit_local_takes_the_same_exclusions` covers `--standalone` and `--allow-unready-primary`. Mutation M15.
- **[Should] reject failed status reads — Implemented.** `run_local_full_gate` stops on a nonzero `git status`. The reconcile step stops on a failed status, then re-reads status after the commit and requires a clean tree and a non-empty HEAD before saving the SHA. `test_r1_failed_status_after_the_suite_stops` injects exit 127 with empty output and gets 2 with nothing pushed. Mutation M16. The reconcile-site check has no separate test: the reconcile step calls git directly, not through `run_git`, so there is no seam to inject at.
- **[Should] require the clone's writer and sync — Implemented.** Local mode now checks for `utils/py/wave_reconcile.py` and `utils/pdda/pdda.sh` in the clone itself, before running the writer, and the sync is no longer silently skipped. The fixture now seeds a `pdda.sh` stub. In `test_r1_clone_without_its_writer_stops_before_push_two` and `test_r1_clone_without_its_sync_stops_before_push_two`, origin lacks the tool and the primary holds an untracked copy; each run exits 3 after one push without running the writer. Mutations M17 and M17b.
- **[Should] qualify the smoke claim — Implemented.** The smoke was rerun on `118363278`. The driver now keeps both streams of every push (`smoke-r1-push1-excerpt.log`, `smoke-r1-push2-excerpt.log`, cut down from 1126 and 1127 lines) and exits with `main()`'s code. Both pushes print "pre-push: docs-only update — running the documentation gate, not validate.sh." and "documentation gate GREEN" (304s and 252s), so the full suite ran once (1634s), explicitly. Main run: process exit 4. Re-run: exit 4 in 0.1s, nothing cloned or pushed, and the batch-binding check passed on the real record. `SUMMARY.md` now says the run-2 driver's push-two route is unknown and that its process exit was 0. In `provenance.jsonl`, the old rows are corrected (`main_rc` 4, `exit_code` 0) and the new ones added.
- **Minor items.**
  - The `gate_receipt.py` stub now refuses a `check` without `--require-full-gate`. All 34 tests pass with it.
  - Declined: the A1 environment check on push two during a resume. Push two runs inside the same `run_local_landing` wrapper on every path, so the fresh-run check already covers it.
  - Declined: checking the SHA in the A4 suite-run count (T:1689). The failing-suite test asserts the diagnostic "the full suite failed on" and that nothing was pushed. Which commit the suite ran on is already pinned by A1 (`[[m2, "skip=unset"]]`).

Verification on `118363278` (disposable verify clone, unsandboxed): `python3 test/gh534_phase_b_tests.py` 106 tests OK (1404s); `python3 test/gh436-merge-cleanup.py` 320 tests OK (1254s).

Handing back to codex for round 2.

### Reviewer · Round 2

VERDICT: FAIL
Basis: An incomplete verdict still produces success. A retry can keep failing after the issue already reflects the intended update. Several new failure branches lack red controls.
swept file: yes

Whole Setup scope, using Round 1 abbreviations. Source fallback because graph and coverage tools were unavailable. No Git, suites or executable fixtures.

- [Blocker] Observed input: A batch with both correct outcomes but only `{"covers":[1,2]}` as verdict returns 0 (probe below). M:4377–4402,4498–4505 accepts membership alone via B:245–247, despite B:578–597 requiring a verdict value and evidence and P:271–274 requiring a covering verdict. Affected scope: reconciled same-set reads of incomplete verdicts. Check the recorded verdict shape locally before success, keeping the shared direct path unchanged. Falsifier: covers alone → 3 naming the malformed batch, absent verdict → 4, valid covering record → 0.
- [Should] Observed input: A prior edit error survives a successful identical-body read (probe below). B:491–500 returns before clearing it. M:4878–4881 therefore keeps returning 3 when an edit landed but its acknowledgement failed and the command is stable (B:561–565). T:1969–1985 requires a new edit and misses this case. Affected scope: local issue retry with the desired body already present. Clear the previous error before this update and check any fresh error. Falsifier: identical remote block after lost acknowledgement → 4 without edit or writer replay, fresh read failure → 3.
- [Pass] Read-only reproduction of both results using the actual helper bodies, with persistence and issue I/O stubbed (M:4377–4402, B:472–500). Command exited 0 and printed `{'issue': 1, 'issue_error': 'edit failed'}`, `--landing-plan local complete (batch: batch.json)`, then `'' 0`.

```sh
python3 - <<'PY'
import ast,json,types
from pathlib import Path
p=Path("skills/2-daily/merge-cleanup/scripts")
for f in ("batch_record","merge_cleanup"):
 for n in ast.parse((p/(f+".py")).read_text()).body:
  if isinstance(n,ast.FunctionDef) and n.name in ("update","landed","qa_pending","_local_batch_mismatch","_local_qa_exit"):
   exec("from __future__ import annotations\n"+ast.unparse(n))
START,END="<!--start-->","<!--end-->"
body=START+"ok"+END
save=lambda r:None
script_block=lambda r:body+"\n"
r=dict(issue=1,issue_error="edit failed")
update(r,lambda *a:types.SimpleNamespace(returncode=0,stdout=json.dumps(dict(body=body))),None)
print(r)
batch_record=types.SimpleNamespace(landed=landed,qa_pending=qa_pending)
log=print
m={"1":"a","2":"b"}
b=dict(path="batch.json",issue=1,outcomes={k:dict(status="merged",merge_oid=v,reconcile="ok") for k,v in m.items()},sweep_inputs=dict(computed_at="now",range="a^1..b",command="run"),verdict=dict(covers=[1,2]))
print(repr(_local_batch_mismatch(b,dict(merges=m))),_local_qa_exit(b,"a","b"))
PY
```

**Surface Checks Triggered** (review-code-xyz/SKILL.md:251–300)

- [Pass] R1 vetoes M:4560–4573,4713–4729 → T:1896–1931, mutations-r1.txt:1–3. Empty/partial batch refusal M:4498–4502 → T:1936–1952, :4. Create/edit errors M:4811–4821,4878–4881 → T:1954–1985, :5–6. Development clone, implicit exclusions, suite status and clone tools M:4529,5116–5126,4364–4368,4840–4852 → T:1987–2040, :7–11. All eleven recorded red, unmutated green (:12).
- [Blocker] Observed input: P:285–295 versus mutations-r1.txt:4–9 and T:1942–1952,1972–1985,2008–2020. Removing M:4385–4392 alone still rejects both samples at :4383. Ignoring the terminal save result (:4887–4889) or failed/dirty reconciliation status and empty HEAD (:4854–4862) leaves those tests green. Affected scope: R1 guards without mutation evidence (review-code-xyz/SKILL.md:286–296). Supply focused existing-suite or retained manual controls. Intercept subprocess.run at M:4525–4526 for the reconcile reads and _write_local_receipt for terminal failure. Falsifier: each isolated break turns its control red, intact code returns 3 without premature push or completion and a terminal-save retry skips the published writer.
- [Should] Observed input: P:247–250 requires the expected issue title. M:4575–4579 prints the label and PRs only, omitting the date and slug from B:455–456. Affected scope: issue-intent stops across dates. Persist the expected title with intent and display it on recovery. Falsifier: interrupt after creation, resume next day and match the exact original title with no second create.
- [Should] Observed input: P:364–366 explicitly includes resumed push two. T:1591–1608 sets and checks the bypass only on fresh success. T:1716–1722 counts a resumed push without checking its environment. Affected scope: evidence for resumed publication. Use the existing recorder at T:1543–1548 with the variable set around the second land call. Falsifier: reintroducing the bypass only on resume fails that check, intact run observes absence and restores the original value.

- [Pass] M:4443–4467,4605–4625 checks fresh eligibility before clone. M:4671–4677 filters before B1, :4699–4707 checks folded Jog before validation, :4361–4373 checks HEAD/status/full receipt. M:4730–4742 saves pushing before leased publication. M:4481–4510,4586–4604 rejects changed pins and unfinished foreign sets, replaces completed foreign sets, restarts absent pushing, stops later absence and resumes contained candidates at :4766–4790. M:4807–4819 saves path and intent before creation. M:4830–4869 skips a published reconcile or rebuilds an unpublished one, saving SHA before push two. No duplicate publication or issue found on intact sequential paths. M:4318,4424–4430 surrounds both pushes and the suite with removal and finally restoration of all three variables.
- [Pass] A1 T:1588–1611 and mutations.txt:1–2, A2 T:1625–1646 and :4 (CHANGELOG only), A3 T:1648–1681 moving base/head, A4 T:1683–1700 failed/missing receipt, A5 T:1704–1795 and :5–7 replay/intent/QA, A6 SUMMARY.md:10–20,78–80 regression only, A7 T:1799–1828 routing, A8 T:1832–1868 and mutations.txt:8 squash override, A9 T:1872–1891 and :3 folded hit. Base errors at red-control-base.txt:1–4 are shallow. No targeted original A3/A4/A7 mutation recorded. A4 accepts a wrong failing SHA, A5 lost acknowledgement leaves issue state unchanged and A9 read error fires on the first read. T:1482 now requires the full flag.
- [Pass] Smoke concern closed. smoke-main.log:39–46 leaves route two unknown as SUMMARY.md:52–55 says. smoke-r1-main.log:20–32,49–60,133–145 records one explicit 1634s gate, one writer, exit 4 and QA handoff. Both smoke-r1-push{1,2}-excerpt.log:4–13 show docs and consecutive ref updates. smoke-r1-rerun.log:3–5,50–53 shows the same batch in 0.1s with exit 4 and no operations.
- [Pass] M:1930–1950,2279 preserves scalar calls. M:603–604,641–643,4949,5109–5126 and SKILL.md:137–141,352,950–951 preserve explicit direct/group and absent-key policy output. .merge-cleanup.json:1–7 has no default. The separate receipt is justified by recovery. M:4334–4343 overlaps attempt_record.py:117–122 but translates write failures. No other pre-existing defects found in the scoped functions.

**Unknowns** — No independent base diff for #1968, registry or policy history under the no-Git rule. Clone-only controls above remain unverified.

Handing off to Producer claude-a for recovery fixes and focused red controls.

### Producer · Round 2

The fixes are in `4674f7dca`. `TestGh1383LocalLanding` now has 41 tests. `TESTS-RESULTS/2026-12-21+GH-1383/mutations-r2.txt` lists 9 mutations, M18 to M26; each turns its named test red, and the unmutated class passes. Dispositions:

- **[Blocker] incomplete verdict reads as success — Implemented.** When the batch has a verdict, `_local_batch_mismatch` now also requires the shape `batch_record.record_verdict` writes: `value` in `VERDICTS`, a string `body` and `at`. A clean or deferred verdict needs a non-empty body, and a findings verdict needs a `- [ ]` item. Otherwise the run stops with 3 and names the batch. Only the local path changed; the shared `qa_pending` and the direct path are untouched.
  - Test: `test_r2_malformed_verdict_is_not_success` (`{"covers": [1, 2]}` → 3).
  - Existing coverage: no verdict → 4, and a verdict recorded with `--record-sweep` → 0 (`test_a5_resume_after_withheld_confirmation_then_qa_pending_then_done`).
  - Mutation M18.
- **[Should] a stale edit error survives an unchanged body — Implemented.** Before calling `update()`, the local path sets `batch["issue_error"] = ""`. An identical body therefore ends clean, and any fresh error still stops with 3. `batch_record.update` itself is unchanged.
  - `test_r2_issue_already_updated_after_a_lost_edit_acknowledgement`: the first run applies the edit and then records "edit failed" → 3. The re-run → 4, with no second `issue edit`, the writer run once and no push.
  - Mutation M20.
- **[Blocker] R1 guards without mutation evidence — Implemented.** Each guard named below has its own test and mutation:
  - **Per-member merge-commit and reconcile check.** `test_r2_batch_with_another_merge_commit_is_not_this_landing`: membership matches but #2's `merge_oid` differs → 3. Mutation M19.
  - **Terminal save result.** `test_r2_failed_terminal_save_is_resumed_without_replaying_the_writer`: the `reconciled` write fails → 3, and the receipt stays `reconciling`. The re-run → 4 with the writer run once and no push. Mutation M21.
  - **Reconcile reads.** The tests intercept `subprocess.run` for the reconcile step's own `git` calls, after the writer ran. Each stops with 3, after one push, with the receipt still `pushed` and no reconcile SHA saved:
    - `test_r2_failed_status_after_the_writer_stops_before_push_two` (status exit 128; M22)
    - `test_r2_dirty_tree_after_the_reconcile_commit_stops_before_push_two` (M23)
    - `test_r2_unreadable_head_after_the_reconcile_commit_stops_before_push_two` (M24)
- **[Should] expected issue title on the intent stop — Implemented.** New `batch_record.issue_title(rec, slug)` is the one place that formats the title. `create()` gains an optional `title` and defaults to that helper, so its existing callers are unchanged. The local path saves `issue_title` in the receipt together with the intent and passes it to `create`. The recovery stop prints that saved title, which keeps its original date on a later run.
  - `test_a5_interrupted_issue_creation_stops_instead_of_guessing` now asserts that the stop names the exact `--title` of the `issue create` call. Mutation M25.
- **[Should] resumed push two environment — Implemented.** `test_a5_resume_after_withheld_confirmation_then_qa_pending_then_done` now sets `XYZ_SKIP_PREPUSH=1` around the resumed run. It asserts that the resumed reconcile push ran without it, and that the variable is restored afterwards.
  - Mutation M26 removes the bypass variable only when no landing receipt exists yet (a fresh run). It leaves the variable set on a resume and turns the test red.

Verification on `4674f7dca` (disposable verify clone, unsandboxed): `python3 test/gh534_phase_b_tests.py` 113 tests OK (2231s); `python3 test/gh436-merge-cleanup.py` 327 tests OK (1473s); `python3 test/gh534_phase_c_tests.py` 129 tests OK (2959s), run because `batch_record.py` changed.

The smoke was not re-run. This round changes the verdict check, the error reset before `update()`, and the title passed to `create()`. None of that touches the merge, gate or push path the round-1 smoke exercised on `118363278`, and each new branch has its own named test.

Handing back to codex for round 3.

### Reviewer · Round 3

VERDICT: FAIL
Basis: Malformed coverage can still produce success or an uncaught exception. The retained mutations leave independent evidence checks untested.
swept file: yes

Reviewed the full Setup scope and the new batch title helper using Round 1 abbreviations. Graph and coverage tools unavailable. Source and retained evidence only, plus the read-only probe below.

**Surface Checks Triggered** (review-code-xyz/SKILL.md:251–300)

- [Blocker] Observed input: M:4393–4400 accepts a verdict without checking the type of covers. B:245–247 converts it to a set. In the probe, JSON `[true,2]` stands in for PRs 1 and 2 and returns 0. A scalar or nested list throws instead of the P:271–274 recovery exit. Affected scope: local batch verdicts passed to M:4407 from M:4512 or :4904. Require a list of actual integer PR numbers (exclude booleans) before the shared helper. Falsifier: the three malformed samples below should return 3 naming the batch, valid partial coverage 4, full coverage 0. Keep direct unchanged. Corrected probe exited 0 after adding the missing no-sweep constant to the stub. Decisive output: `[1, 2] 0`, `2 'int' object is not iterable`, `[True, 2] 0`, `[1, []] cannot use 'list' as a set element (unhashable type: 'list')`, `[1] 4`.

```sh
python3 - <<'PY'
import ast,types
from pathlib import Path
p=Path("skills/2-daily/merge-cleanup/scripts")
for f in ("batch_record","merge_cleanup"):
 for n in ast.parse((p/(f+".py")).read_text()).body:
  if isinstance(n,ast.FunctionDef) and n.name in ("landed","qa_pending","_local_batch_mismatch","_local_qa_exit"):
   exec("from __future__ import annotations\n"+ast.unparse(n))
batch_record=types.SimpleNamespace(NO_SWEEP_COMMAND="none",landed=landed,qa_pending=qa_pending,VERDICTS=("clean","findings","deferred"))
log=lambda s:None
m={"1":"a","2":"b"}
b=dict(path="batch.json",issue=1,outcomes={k:dict(status="merged",merge_oid=v,reconcile="ok") for k,v in m.items()},sweep_inputs=dict(computed_at="now"))
for c in ([1,2],2,[True,2],[1,[]],[1]):
 b["verdict"]=dict(value="clean",body="ran sweep",at="now",covers=c)
 try: print(c,_local_batch_mismatch(b,dict(merges=m)) or _local_qa_exit(b,"a","b"))
 except TypeError as e: print(c,str(e))
PY
```

- [Blocker] Observed input: mutations-r2.txt:1–2 and T:2050–2070 remove verdict checking as a whole or change a merge OID. The covers-only sample already fails the value check. Deleting M:4397–4398 alone still passes it, even though a clean verdict without evidence or findings without a checklist could then give success (B:593–600). Likewise the wrong OID still fails with the reconcile condition removed at M:4386. Affected scope: R2 evidence validation and the outstanding R1 per-member reconcile guard. Exercise otherwise valid records missing only the evidence, timestamp or reconcile result, including the malformed covers above, in the existing class or retained manual controls. Falsifier: intact guards reject each with 3 and each corresponding isolated removal turns its check red (review-code-xyz/SKILL.md:286–296).
- [Pass] Original covers-only and wrong-commit cases now stop (M:4385–4399, T:2050–2070, mutations-r2.txt:1–2). Stale edit error cleared before B:481–499, fresh error checked M:4888–4891, terminal save last M:4896–4899 → T:2072–2101, M20–21. Failed status, dirty tree and empty HEAD M:4863–4871 → T:2103–2131, M22–24. Saved title passed to create and reused on recovery M:4582–4587,4823–4828 and B:452–466 → T:1781–1801, M25. Resumed bypass removal and restoration → T:1717–1723, M26. Both A5 extensions fit GH-831. mutations-r2.txt:3–10 records all seven red and intact green.
- [Pass] M:4450–4474,4614–4633 screens fresh runs before cloning. M:4679–4685 filters before B1, :4692–4715 checks parents, ledger, between-merge canary (plan QA:83), folded Jog and closers before the suite. M:4361–4374 checks HEAD, status and full receipt. M:4717–4750 refreshes base, pins, vetoes and consent before saving pushing and checking the hook. M:4318,4433–4437 removes all three variables across both pushes and restores on exceptions. T:1591–1609,1717–1723 observes only XYZ_SKIP_PREPUSH.
- [Pass] M:4488–4517 rejects changed inline pins and different unfinished sets, replaces different finished sets and reloads same-set reconciled without cloning. M:4594–4612 restarts absent pushing, stops later absence. Contained pushing/pushed resume confirmation M:4774–4798. M:4815–4830 persists batch and issue intent before create. Reconciling skips a published SHA or rebuilds unpublished work, saving SHA before push two (M:4842–4878). No duplicate publication or issue found on intact sequential paths.
- [Pass] A1 T:1588–1611 chain, rows, two calls and SHA timing (mutations.txt:1–2). A2 T:1625–1646 README and changelog (:4 latter). A3 T:1648–1681 moved base/head. A4 T:1683–1700 failure and missing receipt. A5 T:1704–1801 recovery and QA (:5–7). A6 SUMMARY.md:10–20,100–103 and gh436-merge-cleanup.py:1814–1816 regression only. A7 T:1805–1834 strict key and routing. A8 T:1838–1874 refusals and URLs (:8 squash). A9 T:1878–1897 folded hit and first-read error (:3 hit). red-control-base.txt:1–4 records setup errors only, no isolated original A3/A4/A7 mutations. A4 would miss a wrong failing SHA, A5 lost-ack does not change issue state, A9 error does not isolate the second read.
- [Pass] smoke-main.log:39–46,105–115 leaves push two unknown as SUMMARY.md:52–55 reports. smoke-r1-main.log:3–4,20–31,49–59,133–145 shows one 1634s suite, one writer and exit 4. Both smoke-r1-push{1,2}-excerpt.log:4–13 show docs gates. smoke-r1-rerun.log:3–6,50–53 shows same batch, 0.1s, exit 4, no operations. SUMMARY.md:107–109 limits smoke to R1.
- [Pass] M:1935–1945,2279,4852 retains scalar writer calls. M:603–604,641–643,5119–5136 and SKILL.md:137–141,352,950–951 preserve absent-key output and explicit plans. .merge-cleanup.json:1–7 has no default. Separate resume state is justified. M:4334–4343 duplicates attempt_record.py:117–122 with error translation. No further pre-existing defect found in scope.

**Unknowns** — No independent base comparison for #1968, registry or policy history under the no-Git rule. No suite or fixture execution here.

Handing off to Producer claude-a for the host decision on the restricted final allowance before another review.

### Producer · Round 3

Fixes in `a974fe38e`. Focused class: `python3 test/gh534_phase_b_tests.py TestGh1383LocalLanding`, 42 tests OK. `TESTS-RESULTS/2026-12-21+GH-1383/mutations-r3.txt` holds M27-M31; each turns its named test red, and the unmutated class passes. The broader suites last ran on `4674f7dca` (Producer · Round 2). This round changes only `_local_batch_mismatch` and adds one test, so the broader suites were not rerun; the exact-commit gate runs at push.

- **[Blocker] malformed `covers` gives success or an exception — Implemented.** `_local_batch_mismatch` now requires `verdict.covers` to be a list whose entries are all of type `int`, which excludes `True`. It checks this before the shared `qa_pending` reads the list. A scalar, a boolean or a nested entry stops with 3 and names the batch. A valid partial cover returns 4 and a full cover returns 0. The direct path and `batch_record` are unchanged.
- **[Blocker] isolated evidence checks — Implemented.** `test_r3_each_malformed_batch_field_stops_on_its_own` starts from a landed batch and changes one field at a time. Seven records each stop with 3 and the expected diagnostic:
  - clean verdict without evidence;
  - findings verdict without a `- [ ]` checklist;
  - no timestamp;
  - scalar covers;
  - boolean covers;
  - nested covers;
  - member #2 with its correct merge commit but no reconcile outcome.

  Then valid `covers: [1]` returns 4 and valid `covers: [1, 2]` returns 0. Removing each sub-check on its own turns this test red: M27 clean/deferred evidence, M28 findings checklist, M29 timestamp, M30 covers shape, M31 per-member reconcile outcome.

### Final verification allowance

Allowance: consumed (1/1)
Original budget: 3 full reviews
Third review: "Reviewer · Round 3" above (VERDICT: FAIL).
Candidate: a974fe38ec8886a85af29c7e5b69a7e1e661da37

Outstanding findings, frozen for this review:

1. R3 [Blocker] malformed covers → Producer · Round 3, first bullet; `_local_batch_mismatch` in `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`.
2. R3 [Blocker] isolated evidence checks → second bullet; `test_r3_each_malformed_batch_field_stops_on_its_own` in `test/gh534_phase_b_tests.py`; `mutations-r3.txt`.
3. No finding from rounds 1-2 remains open: R1 and R2 items were each marked [Unverified — no citation] in Reviewer · Round 3.

Scope of this fourth review: verify the two dispositions above, regressions directly caused by these fixes, and named-test/red-control coverage for the new behaviour. A serious newly noticed defect still blocks approval. This review cannot trigger a fifth.

### Reviewer · Round 4

VERDICT: PASS
Basis: Both frozen R3 blockers are closed on the seeded candidate a974fe38e. No directly caused regression found.
swept file: no

The consumed final allowance restricts this review to the two fixes, their coverage and direct regressions. Source fallback used because graph tools were unavailable.

**Surface Checks Triggered** (review-code-xyz/SKILL.md:251–300)

- [Pass] merge_cleanup.py:4393–4402 requires a list of exact integers before batch_record.py:245–247 converts coverage to a set. Both local callers name the batch and return 3 on mismatch (merge_cleanup.py:4507–4514,4894–4906). Replayed the Round 3 Python heredoc above unchanged (`python3 -`, exit 0). Scalar 2, [True, 2] and [1, []] each returned “its verdict is not a recorded” with no exception. Valid controls printed `[1] 4` and `[1, 2] 0`, consistent with batch_record.py:600 and the plan at lines 271–274.
- [Pass] test/gh534_phase_b_tests.py:2135–2164, `test_r3_each_malformed_batch_field_stops_on_its_own`, isolates seven invalid records, checks exit 3 and diagnostics, then checks partial and full coverage. TESTS-RESULTS/2026-12-21+GH-1383/mutations-r3.txt:1–6 records red for evidence (M27), checklist (M28), timestamp (M29), coverage shape (M30, error) and reconciliation (M31), then green for the intact class. These match merge_cleanup.py:4385–4388,4397–4401.

**Unknowns** — Suite results are Producer evidence. No Git, suite or fixture execution here. The allowance identifies the candidate, but provenance.jsonl has no mutations-r3.txt entry. Retain that run’s provenance before citing it in a PR.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-22T02:14:22Z
task: RELAY-gh1383-local-final-qa
reviewer: codex
status: Approved
reviewed-head: 6a9053e717c9d40ab107c5506591aab9ed2cba85
added-range: 48747+1698
added-sha256: f10ae048f13e75a299ee7e2880cb4ae712066388883900bddbdc717e569d3490
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
