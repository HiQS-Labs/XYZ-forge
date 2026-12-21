# RELAY · GH-1383 --landing-plan local final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-21.
-->

NEXT: Producer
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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
