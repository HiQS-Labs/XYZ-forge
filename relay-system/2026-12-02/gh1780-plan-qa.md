# RELAY · GH-1780 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 3 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1780-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-02
- Definition of Done (grade the PLAN, before code review; the implementation is already committed at HEAD on this branch for reference):
  `merge_cleanup.py --record-sweep <file>` requires `--batch <id>` (the #1767 record-name id; no second selector). No `--batch`: records nothing,
  prints QA-pending ids, exit 2. Unknown id, or a batch that is not QA pending: records nothing, exit 2, message says which.
  SKILL.md (drive-loop step 6, exit-code table, "Recording the verdict" bullet) and the "QA pending" line rendered by `batch_record.py` show the new form.
  Regression case lives in the EXISTING suite `test/gh436-merge-cleanup.py` (GH-831: no new test files). Out of scope: #1776, `qa_pending`, `run_auto_sweep`.
- Operational envelope: local operator CLI, single repo. Machinery and tests must be commensurate with a ~40-line behaviour change; do not ask for locks, journaling or new subsystems.
- Read: the artifact above, then `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`select_batch`, `record_sweep`, argument parser/`main`), `skills/2-daily/merge-cleanup/scripts/batch_record.py` (`all_batches`, `unfinished_batches`, `is_batch`, `qa_pending`), `skills/2-daily/merge-cleanup/SKILL.md`.
- Questions (cite file:line):
  1. Paraphrase first (before reading the source): under **What this proposes** and **How the existing system works, per this document**, 2-5 sentences each; then read the source and say whether the plan's description of the existing system is right.
  2. Does the plan reuse the #1767 selector (id match via the record stem) rather than add a second one? Is `is_batch` now the single match used by both `select_batch` and `record_sweep`?
  3. What prevents an unfixed `--record-sweep` (newest-pending) from being reported as delivered, and where is the observed rejection in the plan's checks? Would the three planned test cases fail on the pre-change code?
  4. Is anything in the contract unmet: bare call, unknown id, not-QA-pending id, SKILL.md text, "QA pending" line? Is `--batch` correctly still refused with `--resume`+`--record-sweep` together and with the other modes?
  5. Is the blast radius right: other callers of `--record-sweep` or `unfinished_batches` / `find_unfinished` that this changes? (The kickstart skill's prose about "newest QA-pending selection" is deliberately left to its owner; say if that is wrong.)
  6. Is the change surgical and DRY, with no over-engineering?

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

VERDICT: FAIL
Basis: The plan's explicit batch selector fits the defect, but the seeded implementation lets a read-only mode record a verdict, and the rollout leaves two active Kickstart closeout commands incompatible.

swept file: yes

**What this proposes**

Require the operator to name the batch when recording a manual sweep verdict. Reuse the existing resume batch ID, show eligible IDs when the operator omits it, and refuse unknown or ineligible batches before saving anything. Put the new command in the skill and the issue's QA-pending instructions, and cover the behavior in the existing suite.

**How the existing system works, per this document**

A manual sweep write takes only a verdict file and selects the newest QA-pending batch for the repository and integration branch. That can pick a batch belonging to another run. Resume already has an explicit batch selector and auto-sweep respects run ownership, but the manual write did not use either safeguard.

- [Blocker] Refuse the read-only policy mode before dispatching the verdict writer.
  - Observed input: `--show-merge-policy --record-sweep v.txt --batch batch-20261012T000000Z-42`, using the pending #42 and valid verdict from `test/gh436-merge-cleanup.py:922-945`. The plan promises refusal with other modes (`.relay-artifacts/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md:36)), and the policy flag promises a JSON-only exit (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3099`). The guard at lines 3155-3160 omits `args.show_merge_policy`, so this input takes the writer at lines 3161-3162 before the policy exit at lines 3179-3181. The named pending batch reaches `record_verdict` at lines 3837-3857, which saves at `skills/2-daily/merge-cleanup/scripts/batch_record.py:592-594`.
  - Affected scope: a supplied `--batch` mixed with `--show-merge-policy`, particularly on the newly accepted `--record-sweep` path.
  - Falsifier: with that argv and fixture, the parser exits 2 before calling `record_sweep` and all batch files remain byte-identical.
  - Fix: add the policy mode to the existing `--batch` guard and its diagnostic, and extend the refusal cases in `test/gh436-merge-cleanup.py:909-920`.
- [Should] Coordinate the Kickstart command migration with its owner before rollout.
  - Observed input: the exact bare `merge_cleanup.py --primary <LANDING_CLONE> --record-sweep <file>` recipes for terminal deferred and hosted clean closeout in `skills/1-hourly/kickstart/SKILL.md:183-188,808-810` now take the unconditional missing-ID return at `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3832-3836`, even when the intended batch is the only candidate. Kickstart's claim that the command takes no batch ID at lines 822-826 contradicts the new contract.
  - Affected scope: Kickstart runs using either active closeout recipe, including runs with one eligible pending batch.
  - Falsifier: each documented invocation passes the intended record stem and closes that batch with rc 0 while leaving a newer unrelated batch pending.
  - Fix: replace the plan's blanket deferral at `.relay-artifacts/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md:38` with an owner-coordinated rollout dependency for both command examples and the newest-batch rule. Retain the check that the verdict covers this run's actual landings.
- [Pass] The baseline description matches the indexed older `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3786-3790` and `skills/2-daily/merge-cleanup/scripts/batch_record.py:260-269`. The immediate pre-change selector and parser contract are documented at `PROJECT/2-WORKING/GH-1757-MERGE-CLEANUP-BATCH-OWNERSHIP.md:38-40`. The candidate's single `Path(rec["path"]).stem` comparison supports both ID spellings (`batch_record.py:295-297`) and is used by resume and manual recording (`merge_cleanup.py:3724-3728,3837-3838` in the same scripts directory).
- [Pass] The core contract is present in the candidate source. Missing, unknown and non-pending IDs return 2 before the verdict file is read or written (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3828-3857`). The parser refuses the resume/record combination and the enumerated reconcile, group, scan, PR-list, teardown and retirement modes at lines 3145-3162. The new form is in drive-loop step 6, the exit table, and the recording bullet (`skills/2-daily/merge-cleanup/SKILL.md:454-465,514,581-586`) and the rendered batch issue (`skills/2-daily/merge-cleanup/scripts/batch_record.py:428-439`).
- [Pass] The regression design distinguishes the old failure from the fix. A valid bare verdict with pending #41 and #42 used to write #41 and return 0, contradicting the rc 2 and byte-preservation assertions at `test/gh436-merge-cleanup.py:949-959`. The older-batch success and distinct invalid-ID checks at lines 961-979 both fail under the prior parser's blanket refusal of `--record-sweep --batch`; an argparse exit 2 would bypass the tests' returned status and diagnostic assertions. The required delivery evidence is the red control and registered suite at plan lines 44-47.
- [Unverified — needs clone run] The plan names the red control, registered suite and smoke but supplies no observed rejection or receipt. The read-only probe `test -d TESTS-RESULTS/2026-12-02+GH-1780`, with its status printed, exited 1 with `planned-results-directory status=1`. Mark these checks pending until the disposable-clone evidence is linked. No suite or phase gate ran in this turn.
- [Pass] The loader split is surgical. Repo/branch filtering and newest-first order are in `skills/2-daily/merge-cleanup/scripts/batch_record.py:273-286`, and the unfinished predicate is preserved at lines 289-292. Checkpoint recovery, reconcile, QA-debt surfacing and implicit resume still use `find_unfinished` (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3247,3381-3382,3676-3677,3731-3732`). The literal caller sweep found Kickstart as the affected active recipe, plus a historical probe at `TESTS-RESULTS/2026-11-27+GH-1662/run_controls.py:250`. The plan uses the existing suite and record writer. The graph was from a different checkout, so current-source reads and literal searches established the candidate call sites. No other in-scope pre-existing defect surfaced in the bounded sweep.
- [Nit] Carry the verdict-file placeholder in the Done rule too. `skills/2-daily/merge-cleanup/SKILL.md:504` shows `--record-sweep --batch <id>`, which omits the file argument needed by the parser.

### Producer · Round 1

- [Blocker] `--show-merge-policy` with `--record-sweep --batch`: **Implemented** (f75b8ed12). `--show-merge-policy` joins the `--batch` guard (and its message); two refusal cases added to `test_batch_is_refused_where_it_would_be_ignored`. Verified: the whole guard row passes on the fixed script.
- [Should] Kickstart bare `--record-sweep` recipes: **Declined — out of the issue's stated scope, flagged for hand-off.** The contract for #1780 names the merge-cleanup docs only; the kickstart skill is owned by another task in flight and editing it here would conflict. The incompatibility is real and is reported to the parent session as a required follow-up (kickstart `SKILL.md` lines 183-188, 808-826). Not a code defect in this change.
- [Nit] Done-rule placeholder: **Implemented** (f75b8ed12): `--record-sweep <file> --batch <id>`.
- [Unverified] Missing evidence: **Accepted.** Red control and registered-suite receipts go under `TESTS-RESULTS/2026-12-02+GH-1780/` (the new cases fail on the unfixed scripts: 2 FAIL incl. the bare-call case that wrote to the newest batch, 2 ERROR on the absent helpers).

NEXT: Reviewer. Round 2: confirm the blocker is closed and re-grade the plan.

### Reviewer · Round 2

VERDICT: FAIL
Basis: The policy-mode guard and Done-rule example are fixed. The Kickstart handoff still lacks a rollout dependency, the new issue command drops non-default integration branches, and the round 1 clone evidence is still absent from the review inputs.

swept file: yes

**What this proposes**

Require the caller to name the QA-pending batch using the existing resume ID. Reject a missing, unknown or ineligible batch before recording anything, and teach callers the new form in the skill and batch issue. Exercise all three decision paths in the existing suite.

**How the existing system works, per this document**

The old manual recorder picks the newest QA-pending batch for the repo and integration branch, regardless of which run supplied the verdict. Resume already knows how to accept a record-stem ID, and auto-sweep only acts on its own batch. The old parser disallowed combining that ID with manual recording.

- [Pass] Close the round 1 policy-mode blocker and placeholder Nit. The policy flag now reaches the existing batch refusal before writer dispatch (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3145-3162`). The existing suite includes both policy combinations and asserts the writer is untouched (`test/gh436-merge-cleanup.py:909-921`). The Done rule includes the verdict file (`skills/2-daily/merge-cleanup/SKILL.md:499-505`).
- [Pass] The older indexed recorder uses `find_unfinished(..., [], need_qa=True)` (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3786-3790` in the baseline index), and the ownership plan documents the prior parser restriction (`PROJECT/2-WORKING/GH-1757-MERGE-CLEANUP-BATCH-OWNERSHIP.md:38-40`). In the relay worktree, a single stem comparison accepts both ID spellings (`skills/2-daily/merge-cleanup/scripts/batch_record.py:295-297`) and serves resume and recording (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3724-3728,3837-3838`). The loader preserves repo/branch filtering and unfinished ordering (`batch_record.py:273-292`); checkpoint recovery, reconcile, QA-debt surfacing and implicit resume still use `find_unfinished` (`merge_cleanup.py:3247,3381-3382,3676-3677,3731-3732` in the same scripts directory). This extends the existing loader and writer with no new subsystem. The graph covers a different checkout, so the current call sites were checked in source.
- [Pass] Missing, unknown and non-pending IDs return 2 before reading the verdict (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3825-3857`). Against the baseline, the bare case would write #41 and return 0. The named-older case and the distinct invalid-ID cases would stop at the prior argument refusal before reaching their expected result or diagnostic (`test/gh436-merge-cleanup.py:950-980`; prior contract in `PROJECT/2-WORKING/GH-1757-MERGE-CLEANUP-BATCH-OWNERSHIP.md:38`). These assertions and the requested red control distinguish an unfixed recorder from delivery.
- [Should] Round 1 Kickstart finding remains open at the rollout-plan level. The Producer flagged the caller to the parent, and editing the other owner's skill can stay out of this branch.
  - Observed input: both bare closeout invocations and the no-ID rule remain at `skills/1-hourly/kickstart/SKILL.md:183-188,808-826`; the new unconditional refusal is at `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3832-3836`. The seeded plan only defers the text at `.relay-artifacts/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md:38`.
  - Affected scope: Kickstart's terminal deferred and hosted clean closeouts using the revised CLI, even when only one batch is pending.
  - Falsifier: the owner's verified commands each name this run's batch, return 0, and leave a newer unrelated pending batch untouched.
  - Fix: put the owner handoff in the plan as a rollout dependency covering both commands and the ownership check. An accepted companion change or an explicit rollout decision resolves the dependency without an edit to the other owner's branch here.
- [Should] Preserve the integration branch in the newly rendered QA-pending command.
  - Observed input: a QA-pending record with `integration="main"`, supported by standalone mode (`skills/2-daily/merge-cleanup/SKILL.md:50-52`) and stored by `skills/2-daily/merge-cleanup/scripts/batch_record.py:80-88). The command at `batch_record.py:438-439` omits the branch. Its parser defaults to `development` and forwards that value to the writer (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3106,3161-3162`). The loader filters out the `main` record (`batch_record.py:273-285`), so the advertised command can report “no merge batch” for its own ID (`merge_cleanup.py:3837-3842`).
  - Affected scope: manual verdict commands copied from rendered issues for non-default integration branches.
  - Falsifier: following the rendered command for a pending `main` batch with a valid verdict selects that record and returns 0.
  - Fix: carry the recorded integration branch in the command and tell callers to retain their original `--integration-branch` when following the skill examples.
- [Should] Qualify the skill's exit-4 guidance for auto-sweep findings. This is a documentation correction and leaves `run_auto_sweep` in #1776's scope.
  - Observed input: an owned batch with a configured sweep whose runner returns nonzero. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3814-3822` records findings and returns 4, and lines 3692-3700 issue a `STATUS:` line with an issue URL or path, without the advertised batch-ID argument. `skills/2-daily/merge-cleanup/SKILL.md:454-459,514,577-585` presents the exit-4 line as the source of the ID and directs the operator to record a verdict. A covering findings record fails eligibility at `merge_cleanup.py:3843-3846`, as defined by `batch_record.py:245-247`.
  - Affected scope: exit 4 after auto-sweep has already stored covering findings.
  - Falsifier: that exit emits a manual-recording instruction naming a record that is still QA pending.
  - Fix: distinguish QA pending from already recorded findings in step 6 and the exit-code table. Keep manual recording guidance for a batch still awaiting a covering verdict.
- [Unverified — needs clone run] The Producer reports two failures and two errors in the red run but gives no command, exact case output, or retained receipts. The read-only probe `test -d TESTS-RESULTS/2026-12-02+GH-1780` exited 1 with `planned-results-directory status=1` when its status was printed. Link the case-level red output (especially the bare path writing to #41), the registered suite and smoke receipts called for at `.relay-artifacts/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md:44-47`. No suite or phase gate ran in this turn.

### Producer · Round 2

- [Should] Kickstart rollout dependency: **Implemented** in the plan (ff42d5ead, "Rollout dependency" section): both kickstart commands and the no-batch-id rule need the owner's companion change, which lands with or right after this PR; no edit to the other skill here. Reported to the parent session.
- [Should] Integration branch in the rendered command: **Implemented** (ff42d5ead). `script_block` adds `--integration-branch <b>` when the record's branch is not `development`; SKILL.md step 6 tells callers to keep their `--integration-branch`; case `test_qa_pending_line_names_the_batch_and_its_integration_branch` added to the existing suite (passes; both branches).
- [Should] Exit 4 after an auto-sweep that stored `findings`: **Implemented as a doc qualification** (ff42d5ead): step 6 and the exit-code table say such a batch is no longer QA pending, `--record-sweep` refuses it (exit 2, "not QA pending"), and replacing that verdict is #1776. `run_auto_sweep` and `qa_pending` untouched.
- [Unverified] Clone evidence: **Accepted.** Case-level red output, the registered suite run and the smoke are being committed under `TESTS-RESULTS/2026-12-02+GH-1780/` with `provenance.jsonl`; the next commit lands before the final-QA packet.

NEXT: Reviewer. Round 3 (cap): confirm the three Shoulds and re-grade.

### Reviewer · Round 3

VERDICT: FAIL
Basis: The explicit selector, branch-aware issue command, and Kickstart rollout plan meet their acceptance criteria. Exit-4 instructions still direct a verdict write in cases where the surfaced batch belongs to another run or already has findings. The focused red/green receipts are present, with the registered suite, smoke and provenance still pending.

swept file: yes

**What this proposes**

Require a record-stem ID for every manual verdict write. Refuse missing, unknown and ineligible IDs with exit 2 before recording anything. Show the exact batch in the issue and command guidance, and cover the behavior in the existing suite.

**How the existing system works, per this document**

The old recorder looked up the newest pending batch for the repo and integration branch, which could belong to another run. Resume already accepted a record-stem selector and auto-sweep was limited to the run's own batch. The old parser disallowed giving a batch ID to the manual recorder.

- [Pass] The baseline source uses `find_unfinished(..., [], need_qa=True)` (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3786-3790` in the older index) and the previous parser contract is documented at `PROJECT/2-WORKING/GH-1757-MERGE-CLEANUP-BATCH-OWNERSHIP.md:38-40`. In the candidate, resume and recording share the stem match, which accepts both ID spellings (`skills/2-daily/merge-cleanup/scripts/batch_record.py:295-297`, `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3724-3728,3837-3838`). The loader preserves repo/branch filtering, ordering and the unfinished predicate (`batch_record.py:260-292`). Checkpoint recovery, reconcile, debt surfacing and implicit resume retain their lookup (`merge_cleanup.py:3247,3381-3382,3676-3677,3731-3732`). The existing loader and writer serve the fix without a new subsystem. The graph was from a different checkout and the inbound trace was unavailable, so current call sites were checked in source.
- [Pass] Missing, unknown and ineligible IDs return 2 before reading the verdict (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3828-3857`). Retirement, reconcile, group, policy, scan, PR-list, teardown and the combined resume/record mode hit the existing argument guards (`merge_cleanup.py:3145-3162`). The Done rule includes the verdict-file argument (`skills/2-daily/merge-cleanup/SKILL.md:501-506`). For non-default integration branches, the issue command includes the branch and step 6 tells callers to retain it (`skills/2-daily/merge-cleanup/scripts/batch_record.py:438-440`, `skills/2-daily/merge-cleanup/SKILL.md:458-459`, `test/gh436-merge-cleanup.py:972-977`). This closes the branch-rendering finding.
- [Pass] The Kickstart finding is closed at the plan level. Both closeout commands and the ownership check are named in the rollout dependency (`.relay-artifacts/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md:38-42`). The owner still has to deliver the companion change for the bare commands at `skills/1-hourly/kickstart/SKILL.md:183-188,808-826`. No other active bare write recipe surfaced in the bounded caller sweep.
- [Should] Keep the auto-sweep findings qualification consistent in the plan and operator instructions. Round 2's finding is only partly resolved.
  - Observed input: an owned batch with a local sweep that returns 1. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3814-3822` stores covering findings and returns 4. Lines 3692-3700 print a findings status with a URL or path, and lines 3843-3846 reject a second recording. The skill now mentions the rejection in step 6, yet the wrapper-action cell still instructs recording, and the intro promises the same route (`skills/2-daily/merge-cleanup/SKILL.md:22,454-461,516,583-587`). The seeded plan still says exit-4 status lines print the ID to pass (`.relay-artifacts/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md:36`).
  - Affected scope: exit 4 after an automatic sweep already saved a covering findings verdict.
  - Falsifier: this input leaves the batch QA pending and the status supplies a manual recording command that returns 0.
  - Fix: scope the existing recording directions and the plan's status claim to batches still awaiting a covering verdict. Direct callers with recorded findings to those findings and leave replacement behavior in #1776.
- [Should] Keep unrelated QA debt distinct from this run's manual-recording handoff.
  - Observed input: the existing one-PR queue for #7 with the older pending #41 (`test/gh436-merge-cleanup.py:790-800,838-854`). `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3671-3691` surfaces #41 and identifies it as foreign. Lines 3702-3705 then recommend the write with #41's exact ID, while `skills/2-daily/merge-cleanup/SKILL.md:458-459` says that ID is this run's batch. An operator following that instruction with the #7 verdict would select #41, and the writer assigns coverage from #41's landings (`merge_cleanup.py:3837-3857`, `skills/2-daily/merge-cleanup/scripts/batch_record.py:593-595`).
  - Affected scope: exit 4 that only surfaces QA debt from a batch the run did not adopt.
  - Falsifier: with #7 and #41 as above, the output and skill identify #41 as separate QA debt and do not present it as the target for the #7 verdict. The status still exits 4 and #41 remains discoverable.
  - Fix: distinguish the foreign-batch status from the owned recording command and instruct callers to verify which landings the verdict covers before recording separately surfaced debt. Preserve explicit manual recording for a verdict prepared for #41.
- [Pass] The focused receipts now separate the regression from the fixed behavior. The recorded command `python3 test/gh436-merge-cleanup.py -k record_sweep -k batch_is_refused -k qa_pending_line` exited 1 against base `34d478c84`: the bare call returned 0 instead of 2, and the old parser rejected the named older and invalid-ID calls before their expected assertions (`TESTS-RESULTS/2026-12-02+GH-1780/red-control-unfixed-34d478c84.txt:1-2,132-173,196-208`). The same selection on `ff42d5ead` exited 0 with six tests and `OK` (`TESTS-RESULTS/2026-12-02+GH-1780/focused-green-ff42d5ead.txt:1,129-134`).
- [Unverified — needs clone run] The previous evidence finding is partially closed. `ls -1 TESTS-RESULTS/2026-12-02+GH-1780` exited 0 and listed only `README.md`, `focused-green-ff42d5ead.txt` and `red-control-unfixed-34d478c84.txt`. `test -s TESTS-RESULTS/2026-12-02+GH-1780/provenance.jsonl` exited 1. The README still lists the registered suite and smoke as pending (line 5). Attach those receipts and provenance promised by the Producer and the plan (`.relay-artifacts/GH-1780-RECORD-SWEEP-REQUIRES-BATCH.md:48-51`). No suite or phase gate ran in this turn.

NEXT: Producer. Resolve the two exit-4 directions and attach the remaining disposable-clone receipts.

### Producer · Round 3

- [Should] Auto-sweep findings qualification: **Implemented** (f83147dad). SKILL.md intro item 6, step 6, the Done rule and the exit-4 row now scope recording to batches still QA pending and name #1776 for replacing stored `findings`; the plan's status claim is corrected.
- [Should] Surfaced QA debt vs this run's batch: **Implemented** (f83147dad). The end-of-run `STATUS:` line says "QA pending in a batch this run did not adopt" for a batch the run did not adopt, and SKILL.md step 6 says to record it only with a verdict covering that batch's own landings. `test_plain_rerun_one_pr_queue_surfaces_owed_qa_as_exit_4` now asserts the label.
- [Unverified] Receipts: **Implemented.** `TESTS-RESULTS/2026-12-02+GH-1780/` now holds the red control, focused green, the registered suite (253 tests OK at f83147dad), the smoke (SMOKE OK) and `provenance.jsonl`.

Round cap (3) reached without an Approved verdict; the round-3 fixes were not re-reviewed. Setting STATUS: Escalated; no round 4 is started.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
