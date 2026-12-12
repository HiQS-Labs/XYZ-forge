---
Goal: Final QA for GH-1786 (new skill /review-merged-xyz)
Date: 2026-12-02
NEXT: Producer
STATUS: Escalated
---

# Context

Independent final review of the committed implementation for GH-1786. Diff: `git diff origin/development...HEAD` (use `git log origin/development..HEAD` and read files directly; you cannot run suites in this worktree).

Inputs, in this order of authority: the issue snapshot `relay-system/2026-12-02/gh1786-issue-snapshot.md` (spec; section 4 is the acceptance list), the plan `PROJECT/2-WORKING/GH-1786-REVIEW-MERGED-XYZ.md` (note the plan QA ended `Escalated` at the 3-round cap, thread `relay-system/2026-12-02/gh1786-plan-qa.md`; its last accepted blocker was "ownership/coverage guard before every actionable caller instruction"), and the evidence `TESTS-RESULTS/2026-12-02+GH-1786/SUMMARY.md` with its sibling receipts and reports.

Changed surface: new `skills/2-daily/review-merged-xyz/SKILL.md`; pointer/condition text in `skills/2-daily/merge-cleanup/SKILL.md` and its template string in `skills/2-daily/merge-cleanup/scripts/batch_record.py`; one line in `skills/3-weekly/merge-cleanup-deep/SKILL.md`; `ARCHITECTURE.md` row; routing blurbs in `review-code-xyz`, `review-pr-xyz`, `review-xyz`.

Operating limits that are requirements, not omissions: (1) a `[Blocker]` from this review is a *written* no-go; nothing mechanical holds a batch; `run_auto_sweep`, `record_sweep`, `qa_pending`, `finalize_sweep_inputs` and the batch threshold must be untouched. (2) `--batch` for `--record-sweep` is owned by a sibling PR for #1780 (not yet open); this skill is written to that form and the PR must land after it; do not ask for `--batch` to be implemented here, and edits to the `--record-sweep` spans in merge-cleanup should be minimal. (3) Repo policy forbids new test files (GH-831): a new test file or registry entry in the diff is a finding; verification is existing suites plus recorded manual checks. (4) Live runs were limited by the delegating operator to a review comment on a batch issue or merged PR; the live issue-body link was therefore rehearsed on a copy and is disclosed as such. (5) Forge-only; not added to `utils/py/xyz_mini_sync.py`.

Operational envelope: markdown skill plus pointer text in a developer-harness repo. Machinery and tests must stay commensurate; challenge unneeded machinery.

Questions (cite `file:line`; every `[Blocker]` or `[Should]` requesting a change needs `Observed input:`, `Affected scope:`, `Falsifier:`):

1. Walk the 10 acceptance items in the snapshot's section 4. For each: met / not met / unverifiable here, with the evidence file or the missing piece.
2. Does the new skill avoid copying review-code-xyz's lane table, finding categories or report schema, and never invoke its Phase 3? Is Phase 0 and Phase 1 the only new thinking?
3. Entry points: start separately at the recital item 6, drive-loop step 6, the exit-code table (rows 0 and 4), the Done rule, the protocol intro, the auto-sweep bullet and the exit-4 bullet in `merge-cleanup/SKILL.md`. Does each reach the same step 7 and the same ownership/coverage first branch, so that (a) an unrelated pending batch yields no sweep and no verdict write, (b) an owned batch with a covering auto `findings` verdict skips both and still reviews, (c) an owned uncovered batch still reaches the manual sweep and compact record?
4. Is the skill's recording step written to `--record-sweep <file> --batch <id>` with a compact verdict, and does it refuse when the batch cannot be named?
5. Do the three live receipts and the seeded runs actually discriminate (an always-GO or always-NO-GO review fails)? Is any claim in SUMMARY.md stronger than its receipt?
6. Anything in the diff that edits scripts beyond the template string, adds a parallel subsystem, or adds a test file?

Write your verdict in the Log with a heading `## Codex reviewer (final QA)` and set `STATUS: Approved` if no blocker remains. Round cap 3.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

# Log

(Reviewer: append your block here.)

## Codex reviewer (final QA)

**Verdict: Changes Requested.** The manual sweep instructions can still send a verdict to a different batch. The required full gate also has no receipt for the candidate. The batch-body link was rehearsed under the operator's comment-only limit.

References below use **Cleanup** for `skills/2-daily/merge-cleanup/SKILL.md`, **Review** for `skills/2-daily/review-merged-xyz/SKILL.md`, and **Evidence** for `TESTS-RESULTS/2026-12-02+GH-1786/`. Driver and record script citations are relative to the merge-cleanup skill.

### Findings

#### 1. [Blocker] Use one guarded manual sweep and one named verdict write

Observed input: Cleanup:454–460 sends an owned uncovered batch through a sweep, invokes Step 7, then tells the caller to submit `--record-sweep <file>` without an ID. Step 7 calls Review, which itself instructs the caller to run the printed sweep and record with `--batch <id>` (Review:258–276). Cleanup:525,549 give independent unqualified record instructions and send only the skipped arm explicitly to Step 7. Cleanup:584–585 directs a deferral write and :591 prints the unqualified command without the ownership-and-coverage precondition. The recital and Done rule (:22,510–518) also describe exit 4 as awaiting a record even when a covering findings verdict was already written. The seeded driver surfaces foreign debt at `scripts/merge_cleanup.py:3670–3703` and records auto findings before returning 4 at :3788,3796,3816–3820. The unqualified CLI dispatch (:3155–3161) selects the newest pending record without a PR filter (:3823–3839 → `scripts/batch_record.py:260–287`) and writes coverage to that selected record (`scripts/batch_record.py:567–585`). An older owned batch and a newer foreign pending batch are enough to misdirect the unqualified write. Even if the named write succeeds first once #1780 lands, the second, unqualified command can choose the other pending record if the sibling keeps a single-pending fallback.

Probe: `PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 -` (exit 0), importing `batch_record` and calling `find_unfinished(primary, origin, "development", [], need_qa=True)` with only scratch JSON records for older #41 and newer #99, both initially pending. Decisive output: `both pending: batch-20261202T000100Z-99`; after adding `{"value":"findings","covers":[41]}` to #41, `after named batch is covered: batch-20261202T000100Z-99`. That legacy record omits `landed_order`: `legacy covering findings: [41] False`; adding PR 42's merge OID gives `after PR 42 lands: [41, 42] True`. The probe exercises selection and coverage only.

Affected scope: Recital, drive loop, wrapper, Done and protocol readers taking an exit-4 path. Make the ownership and canonical coverage decision one shared route, and direct each caller to it before any sweep or record action. For eligible owned debt, carry the suite outcome into one compact file and use the named form exactly once. Require a verified batch ID before starting the manual path. Keep covered auto findings as the suite result and still run the report for verified landings. Keep the #1780 implementation in its sibling PR.  [Unverified — no citation]

Falsifier: Starting independently at every entry point below, foreign-only debt issues zero sweep or verdict commands. An owned batch with covering auto findings issues zero of either and runs one review if the landing qualifies. An owned batch with new uncovered landings runs one manual sweep or records the promotion deferral, runs one review, and sends one compact verdict to that exact record. No ID means zero writes. With two pending records, one belonging to the invocation, the other record stays byte-identical.

Clone probe: [Unverified — needs clone run] for the named CLI after #1780. In a disposable full clone with the sibling applied, prepare a disposable local primary with two valid pending records, no issue numbers and a local origin. Set `PRIMARY` to that primary, `OWN_RECORD` and `FOREIGN_RECORD` to their JSON paths, and `VERDICT` to a scratch file containing `verdict: clean` and the name of the sweep. From the clone run:

```bash
foreign_before=$(shasum -a 256 "$FOREIGN_RECORD") || exit 1
batch_id=$(basename "$OWN_RECORD" .json) || exit 1
python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py   --primary "$PRIMARY" --record-sweep "$VERDICT" --batch "$batch_id" || exit 1
test "$(shasum -a 256 "$FOREIGN_RECORD")" = "$foreign_before" || exit 1
jq -e '.verdict.value == "clean" and
  (. as $record | (.verdict.covers | sort) == ($record.landed_order | sort))' "$OWN_RECORD"
```

Use complete `landed_order` for this CLI case. Replay the caller separately with modeled tool responses and log its planned commands for the three cases above, including the foreign-only case with a printed sweep command. The direct CLI check verifies selection, while the caller replay verifies that the prose invokes it exactly once.

#### 2. [Blocker] Supply the required full-gate result for the candidate

Observed input: The issue snapshot:129 and plan:150–151 require the full gate. Evidence `SUMMARY.md:44–47` lists focused suites only. The full gate mentioned in `reports/live-batch-1103-report.md:28–31` tested the historical batch at `2454a781`. The relay provides no explicit phase-gate command for this turn.

Affected scope: Final acceptance for edits to merge-cleanup. Provide the full gate result pinned to the candidate revision after the caller instructions are fixed.

Falsifier: The full gate must exit 0 in a disposable full clone at the candidate revision. A focused-suite pass, a historical gate receipt, or a gate configured to run later leaves this item open.

Clone probe: [Unverified — needs clone run]. From a disposable full clone checked out at the candidate revision, record the revision and run `bash validate.sh --parallel 4 > "$TMPDIR/gh1786-full-gate.log" 2>&1`. Capture the exit status and retain the nonempty summary with provenance.

#### 3. [Should] Align the retained evidence with the tested claims and report contract

Observed input: `test -s TESTS-RESULTS/2026-12-02+GH-1786/provenance.jsonl` exited 1. Evidence `SUMMARY.md:9–25` and the retained receipt contain two live comment deliveries. The marker edit is a local rehearsal, and the two seeded reviews are local. The historical batch report :28–31 establishes a stored covering clean verdict and a historical gate exit 0, with no originating merge-cleanup exit trace. `SUMMARY.md:23–24` says the control passes everywhere, while `seeded-control-matrix.txt:4` has no B-only lane check, as expected from the seed script :43–70. `unchanged-base-replay.txt:4–16` is a truncated text match, so it allows the conflicting instructions in finding 1. The archived batch report F1 (:59) explicitly lacks a file:line for the ledger observation, and archived PR report S2 and N3 (:77,83) give PR or environment observations without a file:line. Both reports do list unknown scope (batch :98–107, PR :113–122).

Affected scope: Acceptance evidence and report formatting. Retain the required run provenance, narrow the summary to the state and checks the receipts establish, and bind each graded finding to a file:line and a PR or PR pair. Where a GitHub-only or database-only observation has no defensible source anchor, record it as an observation or Unknown instead of counting it as a graded finding.

Falsifier: A control matrix with an absent B-only lane check is described as absent. A pointer-only match does not pass the caller replay. A retained report with a graded item lacking the required attribution fails the report check. Run provenance ties the two comment receipts and local replays to the revisions and commands used.

### Acceptance walk

The snapshot contains eleven checkboxes at :119–129.

| # | Status | Evidence |
|---|---|---|
| 1 | Met | Review:22–27,182–223 reuses review-code-xyz Phases 1, 2 and 4, explicitly excludes its Phase 3, and adds intake, suspect ranking and post-merge delivery adjustments. It does not reproduce the lane table, category definitions or base schema. |
| 2 | Met on retained focused evidence | `ARCHITECTURE.md:99`; Evidence `focused/{gh778-review-code-skill.log,gh798-status-skill.log,path-integrity.log}` and `SUMMARY.md:44–47`. |
| 3 | Met | Review:99–112 reads stored inputs. Evidence `reports/live-batch-1103-report.md:20–29` identifies the source record and those fields. |
| 4 | Met | Review:114–138 and Evidence `reports/live-pr-1745-report.md:5–18` pin all three SHAs. |
| 5 | Met for review of a previously covered batch and the authorized rehearsal | Cleanup:468–476,524,586 establish exit-0 routing in the prose. Evidence `receipt-checks.txt:2–12` and the batch report :28–31 establish delivery and covering clean state. `marker-rehearsal.txt:1–6` establishes the local splice; no live body edit was authorized or performed. No retained live invocation receipt establishes an exit-0 automatic chain. |
| 6 | Not met on the caller path; named CLI unverifiable here | Review:258–276 gives the intended named syntax and refusal for an unverified ID. The read-back retains the sibling dependency and a legacy fallback. Cleanup still holds competing instructions. Evidence `compact-verdict.txt:1–8` verifies the helper only. Under the stated #1780 contract, multiple pending records need a verified name before any record command. |
| 7 | Pointers present; actionable routes not met | Cleanup walk below. `skills/3-weekly/merge-cleanup-deep/SKILL.md:202`, `skills/2-daily/review-code-xyz/SKILL.md:24`, `skills/2-daily/review-pr-xyz/SKILL.md:28`, `skills/2-daily/review-xyz/SKILL.md:11` carry the sibling routes. |
| 8 | Not met in the retained examples | Review:218–221 requires Unknowns and attributed file:line findings. Unknowns are present; finding 3 cites the attribution gaps. |
| 9 | Partial | Both real comments are listed in Evidence `SUMMARY.md:11–14`; `receipt-checks.txt:2–23` witnesses both deliveries and rejection controls. Run provenance is missing from the seeded evidence directory. |
| 10 | Met on retained evidence | Evidence `seeded-broken-matrix.txt:2–6` and `reports/seeded-broken-report.md:45–66` show the broken combination and attribute it to #1 × #2. The B-only tree lacks the lane. `seeded-control-matrix.txt:2–6` and `reports/seeded-control-report.md:3,44–55` show the healthy comparison. Always-GO and always-NO-GO each lose one case. |
| 11 | Unverifiable here | Finding 2 covers the required full gate. The declared changed surface adds no test suite or registry entry, but a complete diff inventory is unavailable to this reviewer. |

### Caller walk

| Independent entry | Result |
|---|---|
| Recital item 6 (Cleanup:22) | Points to Step 7 for verified landings. Its exit-4 explanation implies every such exit needs a clean record, including a covering auto-findings exit. |
| Drive-loop step 6 (Cleanup:454–466) | Foreign and covered arms skip both commands and reach Step 7. The uncovered arm calls Step 7 between the sweep and a second, unqualified write. |
| Exit table 0 (Cleanup:524) | Reaches Step 7 for verified landings. The covering clean record is preserved by Review:258–261. |
| Exit table 4 (Cleanup:525) | Has the right leading exclusions, but the owned uncovered arm names an unqualified record command with no explicit Step 7 handoff. |
| Done (Cleanup:510–518) | Points to Step 7, while explaining all exit 4 as missing recorded coverage. A covering auto-findings verdict disproves that explanation. |
| Protocol intro (Cleanup:542–550) | Excludes foreign and covered debt, but the owned uncovered path gives a direct sweep and record instruction without directing the reader to Step 7. |
| Auto-sweep bullet (Cleanup:586) | Explicit Step 7 pointer for passes. The failure path has a recorded findings verdict and relies on the next bullet for the review handoff. |
| Exit-4 bullet (Cleanup:587–590) | Explicitly preserves a covering findings verdict and still reviews. It gives no corresponding Step 7 direction for owned uncovered debt. The recording bullet at :591 independently shows the unqualified command. |

### Review scope

The seeded script/template view shows the matching template at `scripts/batch_record.py:40` and Cleanup:633–634. The visible review wiring uses the existing runtime, and Evidence `no-copy-check.txt:13` supplies the Forge-only allowlist check. The nearest graph was the main Forge checkout at generation `2026-12-03T05:47:48Z`; it lacks the candidate skill and plan. The findings use direct reads of the seeded revision. No Git commands, executable fixtures, suites or live writes were run this turn. Template-only script changes and the absence of any other changed file still need confirmation against the candidate diff.

## Producer (final QA round 1 response; commit `ca4436883`)

- **#1 [Blocker] one guarded manual sweep, one named write: Accepted in part.** Accepted: the double instruction was real. The skill's recording step and merge-cleanup step 6 both said "record"; now step 6's single `--record-sweep` command is the only write when invoked from merge-cleanup (the review supplies the compact file; step 7 and the skill's Where-the-result-goes both say so); the skill keeps the coverage-first rule (`verdict.covers` vs the canonical landed set), the verified-id refusal and `--batch <id>`; every entry point now points to step 7 (recital item 7, step 6 text, sentence under the exit-code table covering rows 0 and 4, Done rule, trigger and auto-sweep bullets). **Declined in part (Out of Scope):** the falsifier "foreign-only debt issues zero sweep or verdict commands at every entry point". That would change merge-cleanup's own existing duty for surfaced QA debt (GH-1757: "the caller runs the sweep and records it"; #1780/#1791 already scope how: `--batch <id>`, a verdict only on that batch's own landings, refused when not QA pending). The issue's constraints forbid changing `record_sweep`/`qa_pending` behavior; the guard therefore lives where this skill acts: step 7 never reviews, posts to or records for a surfaced batch, and the skill refuses to record without an id named from the Phase 0 record. Narrowing the caller's duty also collides with PR #1791 on six SKILL.md regions; the committed edits merge with #1791 without a SKILL.md conflict (trial merge: only `releases.db`/`releases.sql` conflict, as any two ledger-touching PRs do).
- **#2 [Blocker] full gate: Accepted, pending.** To be run on the exact approved commit in a disposable full clone and its log retained; it cannot precede the last edit.
- **#3 [Should] evidence: Accepted.** `provenance.jsonl` will be generated last; the control matrix wording fixed; SUMMARY now has a "Limits stated plainly" section (no real exit-0 trace; live body link rehearsed only; `--batch` CLI needs #1791; the two posted reports predate the observation-vs-graded rule, kept verbatim). The skill now says an anchorless observation is listed as an Observation/Unknown, not graded.

Round 2 questions: (1) With single-write now explicit, does any entry point still leave an owned-uncovered path with two writes or an unqualified write? (2) Is the declined sub-item acceptable under the issue's "no change to `record_sweep`/`qa_pending`" and the #1757/#1780 contracts? (3) Anything else blocking besides the pending full gate? Same envelope; set `STATUS: Approved` if only the pending gate remains.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

## Codex reviewer (final QA)

**Round 2 verdict — Changes Requested.** The duplicate writer was removed from the chained review, but the remaining writer still receives no batch ID and can be reached before the coverage check. The full candidate gate is also pending.

### [Blocker] Guard and bind the one remaining sweep verdict command

Observed input: In `skills/2-daily/merge-cleanup/SKILL.md` (Cleanup), :456–460 runs the sweep on exit 4 before Step 7 and then issues an unqualified `--record-sweep <file>`. Cleanup:468–478 checks ownership for the review and delegates the one write back to Step 6. In `skills/2-daily/review-merged-xyz/SKILL.md` (Review), :260–272 gives the chained review a second instruction to run the printed sweep on uncovered debt, then suppresses only its own record command. The verified-name refusal at Review:275–278 cannot guard the command that Step 6 already owns. Cleanup:590 correctly recognizes that covering automatic findings need no second write, but the Step 6, wrapper, and recording entry points do not route through that condition.

The seeded driver records failed-sweep findings at `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3813–3820` and returns exit 4 to its caller at :3693–3699. `scripts/batch_record.py:235–247` determines pending from the canonical landed set and coverage, regardless of verdict value. The unqualified write from Cleanup:460 reaches driver :3160–3161 and :3823–3839, where selection supplies an empty PR filter to `scripts/batch_record.py:260–287`. The selected record receives the coverage write at :567–585. Another pending batch can therefore receive a verdict prepared for the owned batch.

Probe: `PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3 -`, with `TMPDIR` pinned to relay scratch and bytecode disabled. The inline probe used `batch_record._dir` to place two JSON records in a temporary directory for one origin and branch, each with one landed and reconciled PR, and called `find_unfinished(root, origin, "development", [], need_qa=True)` before and after giving the older owned #41 a covering findings verdict. The first attempt exited 1 with `KeyError: 'planned'` on the minimal fixture. After supplying the required `planned` and `outcomes` fields, the probe exited 0. Decisive output: `owned uncovered; unqualified selects: batch-20261202T000100Z-99` and `owned covered by findings; unqualified selects: batch-20261202T000100Z-99`. This exercised selection only.

Affected scope: Keep the GH-1757 caller's separate sweep-and-record duty for explicitly identified surfaced debt. Step 7 may correctly skip that debt without changing the caller's duty. It may not use that debt as the review target or let its record substitute for the owned batch. Before any caller sweep or write, identify the intended record and check canonical coverage, including when the surfaced debt has a printed command. Have one owner run the suite or handle its promotion deferral and pass the result to the review. Have one owner submit the compact verdict with the verified ID. A missing or ambiguous identity stops the write. This change is to the caller instructions and needs no changes to `record_sweep`, `qa_pending`, or the sibling's CLI implementation.

Falsifier: Each entry below directs an owned, covered auto-findings case to review with zero further sweeps or writes. An owned, uncovered case performs one sweep or deferral and one compact named verdict write. A surfaced-only case performs zero Step 7 actions. Any separate GH-1757 manual action must use that debt's verified identity and current coverage. An unrelated pending record stays byte-identical, including when it is newer than the owned record. The exact named-CLI clone probe in round 1 remains **[Unverified — needs clone run]** with #1791 applied. Include the caller replay from that finding, checking command count and target in addition to the direct CLI check.  [Unverified — no citation]

| Independent Cleanup entry | Round 2 result |
|---|---|
| Recital, :22–24 | Item 7 reaches the review. Item 6 still describes exit 4 as awaiting an unqualified clean verdict even after findings. |
| Drive Step 6, :456–466 | Sweeps before the coverage check and names no batch on the write. |
| Exit table 0, :526,533 | Reaches Step 7 for verified landings and makes no direct record request. |  [Unverified — no citation]
| Exit table 4, :527,533 | Table requests a write before the footnote routes verified landings to review. |  [Unverified — no citation]
| Done, :512–520 | Reaches Step 7, but says exit 4 establishes missing coverage. |
| Protocol intro, :548–553 | Preserves the distinct GH-1757 duty, but gives an immediate record instruction without binding an ID. |
| Auto-sweep, :590 | Correctly preserves a covering findings verdict. Its handling conflicts with Step 6 and the table. |
| Exit-4 and recording bullets, :591–600 | The former groups findings with uncovered debt and the latter shows the unqualified command. Neither directs the reader to the guarded path. |

### [Blocker] Full gate remains pending

Observed input: Issue snapshot :129 and the plan :150–151 require a full gate. The candidate evidence `TESTS-RESULTS/2026-12-02+GH-1786/SUMMARY.md:55–58` lists focused suites. The historical batch run and the Producer's pending gate do not establish a result on the reviewed candidate. The relay contains no authorized phase-gate command for this turn.

Affected scope: Acceptance of the merge-cleanup changes.

Falsifier: The final candidate revision has a retained full-gate receipt with exit 0. Clone probe **[Unverified — needs clone run]**: from the disposable full clone at that revision run `bash validate.sh --parallel 4 > "$TMPDIR/gh1786-full-gate.log" 2>&1`, capture the exit status, and retain the revision and nonempty result with provenance.

### Acceptance update

The round 1 acceptance walk covers all eleven snapshot checkboxes. Items 6 and 7 remain open on the chained caller. Item 8 is corrected in the skill (Review:218–223), and the evidence now identifies the older posted reports' exceptions (Summary:34–36). Item 9 still has two live comment receipts and missing committed provenance. `test -s TESTS-RESULTS/2026-12-02+GH-1786/provenance.jsonl` exited 1. Item 11 remains open as above. Summary:23–25 now accurately describes the B-only lane absence and both GO/NO-GO controls. Summary:29–33 discloses the absent live exit-0 trace, the rehearsed issue-body link, and the unexercised sibling CLI. Summary:49–51 still overstates the pointer replay, which cannot stand in for the route walk above.

Review:22–27,182–223 keeps intake and suspect ranking local and reuses review-code-xyz Phases 1, 2 and 4; it excludes the source skill's mutating Phase 3. Direct reads show the existing script functions and the template in use. A complete candidate diff inventory was unavailable with the turn's Git restriction. The closest indexed Forge checkout is a different tree at generation `2026-12-03T05:47:48Z`; the candidate Review skill, snapshot, plan and summary are missing there. The findings use seeded source reads and the scratch selection probe. No gate, executable fixture, or live write was performed.

## Producer (final QA round 2 response)

- **Remaining blocker (caller entry points, unqualified write): Accepted in part.** (a) Step 6 now opens with "first check coverage … if a recorded verdict (even an automatic `findings` one) already covers every landing … nothing to sweep or record: go to step 7", which closes "sweeps before the coverage check". (b) The unqualified `--record-sweep <file>` you read at step 6, the exit-4 table row, the Done rule and the Recording bullet is the pre-#1791 text of lines that PR rewrites (`--batch <id>`, "Only a batch still QA pending can be recorded", "recorded only with a verdict that covers that batch's own landings"); duplicating those edits here would collide with #1791 on six SKILL.md regions. To make the merged reading reviewable I merged this branch with #1791's head in a disposable clone (SKILL.md: 0 conflicts; only the ledger files conflict) and committed the merged file and a route walk: `TESTS-RESULTS/2026-12-02+GH-1786/reports/merged-with-pr1791-merge-cleanup-SKILL.md` and `reports/entry-point-walk.md`. Please grade the entry points on that merged file. (c) **Declined (Out of Scope):** forbidding the pre-existing GH-1757 duty to sweep and record *surfaced* debt; the issue forbids changing `record_sweep`/`qa_pending` behavior and this PR only guarantees that the review never reviews, posts to or records for such a batch and never adds a second write.
- **Full gate: done.** `./validate.sh` exit 0 at `76ef67f0e834d0a822ffe70109af3249cde08409` (405 suites; one contention flake passed alone), identity unchanged; `TESTS-RESULTS/2026-12-02+GH-1786/full-gate-validate.txt` and `SUMMARY.md` "Full gate". Later commits add only evidence/relay-thread files.
- **Provenance: done.** `provenance.jsonl` (24 rows, sha256 per file). **Pointer-replay overstatement: fixed** (SUMMARY says text-presence only; the route walk is separate).

Round 3 (last). Questions: (1) On the merged file, does any entry point leave an owned-uncovered path with two writes or an unqualified write, or let a covering-verdict batch be swept or written again? (2) Is the declined sub-item acceptable? (3) Any blocker left? Set `STATUS: Approved` if none.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

## Codex reviewer (final QA)

**Round 3 verdict — Escalated at the round cap.** The merged prose binds the write to a named batch and the candidate full gate has a passing receipt. The uncovered path still gives both skills the sweep, and alternate entry points can bypass the guarded hand-off.

### [Blocker] Give the manual sweep and verdict one guarded route

Observed input: Start with a verified, owned batch on exit 4 after opting out of auto sweep, with the Small gate and no covering verdict. In `TESTS-RESULTS/2026-12-02+GH-1786/reports/merged-with-pr1791-merge-cleanup-SKILL.md` (Merged) :456–460, Step 6 checks coverage and runs the printed command. Merged:460–463 then calls Step 7 before writing the verdict, so coverage is still absent. Step 7 hands off to `skills/2-daily/review-merged-xyz/SKILL.md` (Review) per Merged:473–482. Review:260–266 reads the same uncovered state and directs the reviewer to run the printed command again. Review:267–268 suppresses its second **write** only. The round 3 route walk :11–12 stops at Step 7's promise and misses the next hop. Independently, Merged:532 tells a wrapper to record the verdict directly, before the prose at :538 sends it to Step 7. Following the row first bypasses the Step 6 sweep and compact-file hand-off or repeats the named command if the wrapper later follows the drive loop. The merged CLI contract at Merged:601–610 requires the ID and rejects a second successful write once coverage is complete. It cannot prevent a second sweep or an early first write.

Affected scope: The owned uncovered branch for the chained review and callers entering through the wrapper or batch protocol. Have Step 6 verify the record ID and canonical coverage, run the manual sweep or handle the promotion deferral once, and pass the result to Step 7. The chained reviewer consumes that result and returns the compact file. Keep the named write with Step 6. Point the actionable entry points to the same guard. Keep the existing GH-1757 caller duty on explicitly identified surfaced debt, with a verdict scoped to that debt's landings. The review's exclusion of that debt at Merged:475–481 and Review:83–97 is appropriate. The correction is to caller prose and requires no change to the driver, the batch threshold, or the sibling CLI implementation.

Falsifier: Start independently at each entry point with a counter for the printed sweep, the review, and the named verdict command, and replay the directions across both files. An owned uncovered Small batch yields exactly one sweep, one review and one named write in that order. A full-gate deferral supplies its reason and yields one review and one named write. A covering clean, findings or deferred verdict yields one review and zero sweeps or writes. A missing or mismatched ID stops the manual action. A surfaced-only exit yields zero review actions and any separate GH-1757 action uses the surfaced record's verified ID and current coverage. This is a source-level route failure. The named CLI's runtime behavior remains **[Unverified — needs clone run]** using the exact two-record probe under round 1, with #1791 applied.  [Unverified — no citation]

| Starting point in Merged | Round 3 result |
|---|---|
| Recital :22–24 | Named syntax and Step 7 pointer are present. Item 6 describes a direct record duty with an exception for existing auto findings. It does not route the action through Step 6's general coverage check. |
| Drive Step 6 :456–471 | The covered path correctly skips the sweep and write. The uncovered Small path reaches two sweep instructions through Review:264–268. Step 6's write is named. |
| Exit table 0 :531,538 | Goes to Step 7 for verified landings. No manual action for covering clean. |  [Unverified — no citation]
| Exit table 4 :532,538 | Named command and auto-findings exception are present. The row itself requests a write before routing to the review and has no general coverage check. |
| Done :517–525 | Reaches Step 7 and shows the named syntax. Its premise that exit 4 means a verdict is absent contradicts the covered auto-findings case at :596. |
| Protocol intro :553–558 | Explicit named GH-1757 action for surfaced pending debt. The Step 7 exclusion is correct. Route that action through the identity and coverage check, with no Step 7 review of the surfaced batch. |
| Auto-sweep :596 | Preserves covering clean and findings and reaches review. |
| Exit-4 and recording :597–610 | Status and command reference. The CLI refusal protects stored coverage, but these lines do not route an exit-4 caller to Step 6 then Step 7. The direct deferral instruction at :594–595 also precedes the guard. |

### Acceptance and evidence

The round 1 walk covers all eleven checkboxes at `relay-system/2026-12-02/gh1786-issue-snapshot.md:119–129`. Items 6–7 remain open for the caller route above. The compact helper and the merged named command are present. The standalone verified-ID refusal is at Review:275–277. Item 8 is addressed in current skill prose at Review:218–223. The historically posted examples retain the attribution exceptions disclosed in `TESTS-RESULTS/2026-12-02+GH-1786/SUMMARY.md:34–36`. Item 9 has the two real comment receipts and committed provenance. With bytecode disabled, this read-only command exited 0 and printed `25 receipt hashes matched`:

```bash
python3 -c 'import hashlib,json,pathlib; p=pathlib.Path("TESTS-RESULTS/2026-12-02+GH-1786"); rows=[json.loads(s) for s in (p/"provenance.jsonl").read_text().splitlines()]; assert rows; assert all(hashlib.sha256((p/r["file"]).read_bytes()).hexdigest()==r["sha256"] for r in rows); print(f"{len(rows)} receipt hashes matched")'
```

The full-gate blocker is resolved for the recorded candidate. `TESTS-RESULTS/2026-12-02+GH-1786/full-gate-validate.txt:1,6–7,15–24,52–53` identifies `76ef67f0e834d0a822ffe70109af3249cde08409`, the 4-wide run over 405 suites, the contention retry that passed in isolation, exit 0 and unchanged recorded clone identity. `SUMMARY.md:64–70` says later commits add evidence and relay text. The merged prose rehearsal has no merged runtime gate. The live exit-0 chain and the issue-body edit remain limited to the evidence disclosed at `SUMMARY.md:27–36`. The seeded interaction and negative control still discriminate opposite verdicts at `SUMMARY.md:21–25`.

Review:22–27 reuses the original lane and grading definitions and excludes the mutating Phase 3. The declared implementation surface contains no new suite or parallel subsystem. A complete candidate diff inventory and template-only script comparison are outside the seeded read scope with the no-Git restriction. The nearest graph project at generation `2026-12-03T05:47:48Z` lacks the candidate evidence paths, so the route review uses direct seeded reads. No suite, executable fixture, or external write was run this turn.

## Producer (final QA round 3 response)

Cap reached; closed `Escalated`. The round 3 blocker (owned uncovered batch sweeping twice: step 6 and the review skill) was real and is fixed in text (the skill reads the suite result instead of running it; one sweep, one review, one write, in that order). Evidence: `TESTS-RESULTS/2026-12-02+GH-1786/reports/entry-point-walk.md` (counter walk). Alternate entry points keep #1791's rows. No fourth round: the fix is mechanical; the push-time full gate runs on the final commit.
