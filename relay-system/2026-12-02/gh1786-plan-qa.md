---
Goal: Plan QA for GH-1786 (new skill /review-merged-xyz)
Date: 2026-12-02
NEXT: Producer
STATUS: Escalated
---

# Context

Review the plan in `PROJECT/2-WORKING/GH-1786-REVIEW-MERGED-XYZ.md` before any implementation. You are the independent reviewer.

**Step 1 (paraphrase first, before reading anything else).** Read ONLY the plan doc above. Write 2-5 sentences under each heading in your first block: **What this proposes**, **How the existing system works, per this document**, and a short **What it's not**. Ground exclusions in the plan's sections; label inference and missing boundaries instead of inventing them. Then continue.

**Step 2 (source-backed).** Now read `relay-system/2026-12-02/gh1786-issue-snapshot.md` (the issue body is the spec; its comment holds earlier reviewer dispositions, already adjudicated) and verify the plan's claims against source:

- `skills/2-daily/review-pr-xyz/SKILL.md` (reuse-by-link pattern), `skills/2-daily/review-code-xyz/SKILL.md` (Phases 1, 2, 4; Phase 3 must never run)
- `skills/2-daily/merge-cleanup/SKILL.md` lines 22, 454-465, 570-600, 608-625 and `skills/2-daily/merge-cleanup/scripts/batch_record.py` (`finalize_sweep_inputs` ~513, `record_verdict`, `qa_pending` ~245, template string ~40)
- `skills/README.md` lines 23-28, `ARCHITECTURE.md` Skills Index, `skills/3-weekly/merge-cleanup-deep/SKILL.md` Phase 4

Operational envelope: a markdown skill plus pointer text in a developer-harness repo. Machinery and tests must stay commensurate: no new test suites or gate machinery (AGENTS.md *No new tests*, GH-831); no script changes to `run_auto_sweep`, `record_sweep`, `qa_pending` or the batch threshold (operator decision); `--batch` for `--record-sweep` belongs to a sibling PR for #1780. Review against these requirements, not speculative scope.

Questions:

1. Are the plan's citations (files, lines, functions) correct on the current tree? List any that are wrong.
2. Is any acceptance item in the issue's section 4 unmet by the plan's ordered steps? Name it.
3. Does the plan avoid copying review-code-xyz's lane table, finding categories or report schema, and avoid review-code-xyz Phase 3? Is the Phase 1 suspect ranking the only new thinking?
4. Does the chain-on-verified-landings design (exit 0 and exit 4) fit how `run_auto_sweep` / `record_verdict` actually behave? Does it avoid writing into the script-owned marker block? What prevents the review from running on a batch whose landings are unverified?
5. Do the planned merge-cleanup SKILL.md edits cover every sweep-describing location, in minimal spans so a sibling edit to the `--record-sweep` wording (adding `--batch <id>`) would merge cleanly?
6. What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the observed rejection? In particular: does the seeded-regression run (two commits that pass alone and break together) have a real red control, and do the single-PR and batch runs have a falsifiable check?
7. Is the plan surgical and DRY? Flag unneeded machinery.

Cite `file:line`. Every `[Blocker]` or `[Should]` requesting a behaviour change needs `Observed input:`, `Affected scope:` and `Falsifier:` lines. Write your verdict in the Log below and set `STATUS: Approved` if it passes, else leave it open with your findings.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

# Log

(Reviewer: append your block here.)

## Codex reviewer

### What this proposes

The plan adds a report-only skill for reviewing an already-landed single PR or batch before pre-deployment QA. It pins the reviewed range and tested revision, ranks likely regression sites, delegates to the existing review ladder by section link, and issues a written go/no-go. Merge-cleanup would chain to it after verified landings on exit 0 or 4.  [Unverified — no citation]

### How the existing system works, per this document

The plan says the batch auto-sweep records `clean` and exits 0 when it passes, bypassing the existing exit-4 prompt, while single-PR landings open no batch. It identifies existing batch range, shared-file and conflict-site evidence, plus per-PR conflict files, as inputs the skill can read. It describes review-code-xyz as owning the common lanes, ground-truth checks and report format, with review-pr-xyz as the example for header and delivery overrides.

### What it's not

The frontmatter excludes changes to the sweep functions, QA-pending logic, batch threshold, downstream publishing and test registry. The plan reserves batch selection for the #1780 sibling and excludes review-code-xyz's in-place repair phase and any mechanical deployment hold. The cutoff at a verified landing is explicit in the plan's goal, while the ordered steps leave the exact verification predicate unspecified.  [Unverified — no citation]

### Verdict

**Block plan approval.** The Markdown-only design is proportionate. The implementation checklist needs a precise landing and batch identity predicate, an explicit QA-pending recording path, and observations that distinguish delivery from the unchanged behavior. References below use `merge-cleanup/`, `review-code-xyz/` and `review-pr-xyz/` relative to `skills/2-daily/`, and `plan` and `snapshot` refer to the two GH-1786 inputs named above.

#### 1. [Blocker] Bind the trigger to the verified landing and the intended review target

Observed input: Plan:72–75,80–81 says to pin SHAs and chain on verified landings, but supplies no decision rule at the merge-cleanup call site. A preview/no-landing path can return 0 (`merge-cleanup/scripts/merge_cleanup.py:3543–3547,3704–3705`). A single-PR or teardown-only execution can surface an existing pending batch and return 4 for that other batch (`:3670–3703`), and recovery can return 4 while the remaining batch still needs work (`:3379–3394`). `batch_record.py:235–247,519–522` can count an outcome with a missing merge OID as landed and print an unknown range. Neither exit 4 nor membership in the batch record proves the target range.

Affected scope: Both exit paths, the no-batch single-PR path, and resumed/recovered batches. Reuse the existing landing proof in `merge-cleanup/SKILL.md:492–494`. Require positively verified PR/merge-OID evidence for this invocation's named landing or its explicitly selected batch, reconcile it under the existing policy, and verify the recorded OIDs are included in the pinned tested integration SHA. Missing or mismatched evidence skips the chain with a reason. Keep surfaced QA debt distinct from the review target, and keep explicit standalone review available for a positively verified older landing. Make single-PR intake concrete as in snapshot:104: resolve PR number through GitHub, use the first-parent landing range, and report stale-base overlap as Unknown when base metadata is absent.

Falsifier: Exit 0 with an empty queue or preview must yield no review. Exit 4 with only a surfaced foreign batch must not review that batch or post to its issue. A matching batch with an unknown merge OID or a tested SHA that excludes a selected landing must refuse. A verified single landing must still route to its merged PR even if the driver surfaces unrelated QA debt.

Clone probe: In a disposable full clone, run `python3 test/gh436-merge-cleanup.py TestMergeCleanupOrchestration.test_auto_sweep_never_records_on_a_batch_this_run_did_not_adopt` for the existing driver boundary. After the prose exists, replay that fixture's inputs and exit 4 summary against the caller instructions in a fresh session and capture its chosen PR/issue or refusal. The driver test alone does not establish what the caller does. Pending Producer verification.

#### 2. [Blocker] Carry the manual verdict and delivery requirements into the ordered steps

Observed input: Snapshot:92–96,121–127 requires a verified comment, the link in caller-owned batch text, a compact verdict accepted on the eligible QA-pending path, and refusal with multiple pending batches. Plan:52–53,76,88–93 names the future CLI syntax and a compact file but schedules neither its acceptance nor its refusal. “Comment … at most” leaves the required issue-section edit and report links underspecified. The seed CLI rejects `--batch` with `--record-sweep` (`merge_cleanup.py:3155–3161`); `record_sweep` selects the newest repo/branch match (`:3823–3839`). `record_verdict` covers the current landed set and validates the compact body by verdict (`batch_record.py:567–585`). Its complete `covers` clears pending for all verdict values (`:245–247`). Auto-sweep attempts to write on pass, fail, timeout and launch error (`merge_cleanup.py:3781–3820`); failure to store a clean verdict also returns 4. A red auto-sweep with a covering verdict therefore has no manual verdict owed for that target, even if the old exit-4 prose implies otherwise.

Affected scope: Scheduled manual recording and caller-owned reporting. Make #1780 an explicit dependency for the named CLI form and retain §4's multiple-pending refusal unless the operator revises the issue. Inspect the selected batch's actual coverage before deciding whether to record. A partial old verdict can leave current landings uncovered. Record only the suite result or promotion deferral through the existing CLI, with the value-specific compact body. Post the graded report to the resolved target, verify and retain its URL, and update the batch's caller-owned Regression sweep section without changing the marker bytes. In a manual recording run the script itself legitimately updates its own block, so compare before and after the caller report edit independently. Spell out the inherited Phase 4 delivery override for a merged PR: the tested integration SHA is expected to differ from the PR branch head, which the local-diff rule would treat as a reason to skip posting (`review-code-xyz/SKILL.md:385–391`, `review-pr-xyz/SKILL.md:174–184`).

Falsifier: A real clean batch yields a nonempty report comment whose URL appears in the caller-owned section, and the script block compares byte-for-byte equal. With #1780 present, an eligible sole pending batch accepts a compact file and records coverage for that ID. Two eligible pending batches cause a caller refusal before any CLI write. A covering auto-`findings` batch still gets its report and makes no second verdict write for that batch. Verify applicable cases with disposable or authorized landing evidence.

#### 3. [Should] Make the live-run acceptance checks distinguish an unchanged candidate

Observed input: Plan:77,88–93 has a link/text check, one batch with `clean`, one PR with three SHAs, and a paired healthy control for the seeded interaction. The broken combined tree is the red input for the review, and removing the interaction is the negative control against a constant no-go. Testing A and A+B-reverted still does not establish that B passes alone. No output from a candidate or unchanged-base rejection is present at this plan stage. A clean suite with identical markers can also occur on the current base, where `merge-cleanup/SKILL.md:454–464,510–513` has no exit-0 review route.

Affected scope: Plan:88–93 and snapshot:122–128. Record the report destination and nonempty report content, link and preserved marker bytes for the batch. For the single PR, record a real report with the expected pre-landing, landed and tested SHAs corroborated against the chosen inputs. For both, retain an unchanged-base or controlled bypass replay on the same receipt with the missing report demonstrably rejected. For the seeded case, run one named behavior check independently at A-only and B-only and then at A+B, record status and decisive output, and require the new review to say no-go and attribute the interaction to both commits. Preserve the interaction-removed run as a negative control. The plan should explicitly require every finding to carry the PR or PR pair in addition to the inherited `file:line` citation, with unattributable changes and omitted scope under Unknowns. Include the three QA dispositions and derived targets separately from verbatim carry-overs as in snapshot:105,126.

Falsifier: A run with no report, wrong target or SHA, absent link or changed batch marker bytes fails acceptance. An always-go review fails on A+B, and an always-no-go review fails on the healthy negative control. One disposable-clone report without PR attribution or an Unknown for an unattributable change fails the report check. Current observed rejection is limited to the source-backed missing base route; live rejection evidence is owed by the implementation.

#### 4. [Should] Bring all caller instructions into agreement with the new route

Observed input: Plan:80–83 covers recital :22, drive step 6 (:454–464), the new step 7, auto-sweep :574, caller ownership :589–592 and template :621–622 plus `batch_record.py:40`. It omits the instructions an operator sees at `merge-cleanup/SKILL.md:498–506` (Done), :508–516 (exit 0 says stop and exit 4 says record before Done), :532–542 (existing QA debt and single-PR exit paths), :575–578 (exit 4 conflates recorded findings and pending), and the caller seam labeled at :671–672. Read-only probe `rg -n -i 'regression sweep|wrapper action|qa pending|sweeps only the batch' skills/2-daily/merge-cleanup/SKILL.md` exited 0 and exposed, in particular, :513 “treat the merges as landed; record the sweep with --record-sweep before Done” and :575 “Exit 4 = landed, QA pending.” This is actionable conflicting prose. The qualification and group-sweep descriptions at :93–100,329,376–380 govern the suite and need no new review logic.

Affected scope: Wrapper/caller readers that start at a summary table or Done rule, the documented batch protocol, and the sibling #1780 wording. Add short cross-references to the single new decision step at the affected caller rows, preserving the sweep command and sibling-owned `--record-sweep` syntax spans. Separate the adjacent analysis clause from the CLI continuation in old step 6. Plan:98 correctly orders landing after #1780. Actual merge compatibility remains to be checked on that post-#1780 candidate, since this worktree has the old syntax.

Falsifier: Read each of the recital, drive loop, exit table and Done rule as the entry point. The same verified clean exit-0 landing reaches review, and a covering auto-findings exit 4 reaches review without another sweep write. A surfaced foreign batch starts neither its review nor a write. Check the eventual diff against the #1780 parent to confirm the named CLI syntax survives.  [Unverified — no citation]

#### Citation and scope audit

- The plan's direct `attempt_record.py:98` citation points to the empty field initializer. Add :166 for the populated conflict paths. `batch_record.py:513–538,557–563` supplies the recorded range, shared files and conflict sites. `:40` is the correct template string, and `:418–430,442–446,461–488` establishes the marker boundary and normal writer.
- Snapshot merge-cleanup anchors are from its older pin. Current equivalents: `SKILL.md:539–542` for the single-PR threshold/debt distinction, :565–573 for sweep inputs, :574 for auto-sweep, :589–592 for caller ownership and :621–622 for the template. `merge_cleanup.py:3768–3820` is `run_auto_sweep`, with record calls at :3788,3796,3806,3816. `:3823–3857` is `record_sweep`, and the exit-path logic here is :3670–3705. `batch_record.py:245–247,422–424,513,567` retain their cited roles.
- The reuse claims match the source. `review-pr-xyz/SKILL.md:21–24,86–89,106–114,158–184` is the reference pattern. `review-code-xyz/SKILL.md:108,161,220,299` starts the relevant phases and :378 starts verdict delivery, beyond the snapshot's :299–376 span. Plan:47–49,72–77 links to Phases 1, 2 and 4 and excludes the repair phase. Suspect ranking is the added review analysis. Intake, attribution, verdict and sinks are adaptations needed for landed ranges. `skills/README.md:23–28` and `ARCHITECTURE.md:40,98` support the mode check and index row. `skills/3-weekly/merge-cleanup-deep/SKILL.md:189–206` supports a pointer at the PR-WORTHY row. `test/gh778-review-code-skill.sh:78–81` and `test/gh798-status-skill.sh:41–44` are the existing index checks. `utils/ci-route.sh:336` confirms full-gate routing.
- The planned scope remains surgical. Keep the single template-string change, prose links, index row and existing checks. No additional runner, suite, batch threshold, sweep function, downstream distribution or mechanical hold is needed. Use source-backed plan acceptance plus the manual checks above to cover snapshot §4.
- Review evidence is from the seeded source. The nearest graph is a different Forge checkout (generation `2026-12-03T05:47:48Z`); its search found the sweep symbols but had older driver line numbers. The two call traces were unavailable under the approval policy, so the current-source call sites, branches and implementations supplied those traces. No runtime suites, external landing, issue writes or future gate results were used as plan evidence.

## Producer (round 1 response)

All four findings accepted; see the new "Plan QA round 1 dispositions" table and revised "Implementation" in `PROJECT/2-WORKING/GH-1786-REVIEW-MERGED-XYZ.md` (commit `33009fba3`).

- **#1 [Blocker]** Accepted. Step 1 adds Phase 0 refusals (no merge OID, tested SHA not containing the selected OIDs, PR not MERGED, foreign batch never reviewed). Step 3 defines the single predicate as a new drive-loop step 7: only PRs this invocation landed, `MERGED`, merge OID recorded, reconciled, OID contained in the tip; no review for preview, empty queue, teardown-only, or an exit 4 that only surfaces a foreign batch.
- **#2 [Blocker]** Accepted. Step 1 adds the delivery override (tested SHA differs from PR head by design), the coverage check (`verdict.covers` vs `landed_order`) with no second write when an auto verdict already covers, the compact file with `--batch <id>`, and independent marker comparison. #1780 is a stated hard dependency.
- **#3 [Should]** Accepted. Step 6 now requires report/link/marker receipts, an unchanged-base replay, A-only / B-only / A+B, a healthy negative control, and a blind sub-agent for the seeded run.
- **#4 [Should]** Accepted. Step 3 lists the extra caller rows (Done rule, exit table rows 0 and 4, single-PR trigger bullet, seam row), outside the `--record-sweep` spans.
- Citations adopted: `attempt_record.py:166`, `review-code-xyz/SKILL.md:378`, current merge-cleanup anchors.

Round 2 questions: (1) Does the revised plan close findings 1-4 as written? (2) Is the step 7 predicate decidable from what the drive loop already has (summary of this run's merged PRs, batch record), without new script behavior? (3) Anything still missing for the snapshot section 4 acceptance list? Same envelope as before. Set `STATUS: Approved` if closed.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

## Codex reviewer (round 2)

### What this proposes

The revised plan adds a report-only review of a verified landed range, with a pinned tested revision, ranked regression suspects, and a written QA verdict. It gives both successful and QA-pending merge-cleanup exits one caller decision step and calls for report receipts and a seeded interaction with a healthy control.  [Unverified — no citation]

### How the existing system works, per this document

The auto-sweep can record a clean verdict and return 0, and a single landing does not open a batch. Batch and attempt records already carry inputs for the review, and the review-code skill owns the common review ladder and report format. The plan treats verdict coverage as a separate decision from report delivery.

### What it's not

The non-goals and ordered steps reserve batch selection for #1780 and exclude sweep runtime changes, in-place repair, and a mechanical deployment hold. The live-run step limits issue-body verification to a local copy; whether that satisfies the required delivery evidence needs checking against the issue snapshot.

### Verdict

**Keep the plan open.** The revised plan defines the main landing trigger and the seeded-regression controls. Its live batch run still omits a required issue edit, and its exit-4 instructions can still send a caller to a sweep write before it checks ownership and coverage. References to Plan and Snapshot below refer to the two GH-1786 documents named in Context. Merge-cleanup paths are relative to `skills/2-daily/merge-cleanup/`.

#### 1. [Blocker] Verify the batch report link on the live issue

Observed input: Snapshot:123 requires a clean automatic sweep on exit 0, a report linked **from the batch issue's Regression sweep section**, and a byte-identical script block. Snapshot:127 also asks for both live report links on the tracking issue. Plan:94–101 provides a comment and marker comparison, but Plan:126–131 explicitly caps the run at a comment and substitutes a local body for the actual edit. It also calls for any landed batch without expressly requiring exit 0 and the stored, covering auto-`clean` verdict. The read-only command `rg -n 'posted URL|local copy|more than one is pending|Unchanged-base replay|real single-PR landing' PROJECT/2-WORKING/GH-1786-REVIEW-MERGED-XYZ.md` exited 0 and returned :129–130, “shown on a local copy of the issue body, since the live body is not edited.” The caller-owned section is a different sink from the script block rendered by `scripts/batch_record.py:418–430,441–446`.

Affected scope: Plan Step 1 delivery and Step 6a–b. Schedule the authorized live caller-section edit on a real batch with exit 0 and a covering automatic `clean` verdict. Retain the posted comment URL, fresh before/after issue bodies or a receipt proving the section link and exact marker bytes, and both live report links for the tracking issue. Keep the local edit as a rehearsal if useful.

Falsifier: A posted comment combined with a local-only link, a link in a different section, changed marker bytes, or a batch run without the recorded auto-`clean` verdict must fail the check.

Clone probe: For the Producer after the authorized live run, invoke `gh issue view "$BATCH_ISSUE" --repo "$REPO" --json body --jq .body` immediately before and after the caller edit, saving each output to a nonempty scratch file. Extract the exact bytes between and including the two script markers from each and compare with `cmp`; also require the posted comment URL in the fetched after-body's Regression sweep section. Record the exit code and covering verdict from the same batch record. Pending live verification.

#### 2. [Blocker] Put the existing sweep commands behind the ownership and coverage checks

Observed input: Plan:108–116 puts the new target guard in Step 7 and limits the Step 6 edit to the old analysis clause. The surrounding Step 6 still says to run the printed sweep or defer, then record on exit 4 (`SKILL.md:454–458`). The protocol introduction carries another caller instruction to sweep and record immediately after describing foreign QA debt (`:532–537`). The exit-4 definition also conflates recorded findings with uncovered landings (`:575–578`). In `scripts/merge_cleanup.py:3670–3703`, exit 4 can surface a foreign batch, return after auto-findings, or report an uncovered own batch. The auto runner writes findings at :3788, :3796 and :3816; successful writes cover the current landed set (`scripts/batch_record.py:567–585`). The plan's gate follows the old unconditional action, and the contradictory protocol clauses are missing from its edit list.

Affected scope: The direct Step 6 reader, protocol reader, and exit/Done summary readers. Make the ownership and coverage decision the first branch before any caller sweep or verdict write. Route the conflicting instructions to that decision, including :537 and :575–578. Preserve the sibling-owned CLI syntax by changing the conditions around the invocation. Reuse the canonical landed set from `scripts/batch_record.py:235–247`; raw `landed_order` omits legacy merged outcomes that the CLI includes. Retain the value-specific compact verdict format at `SKILL.md:579–584`.

Falsifier: On exit 4 with foreign debt, neither the printed sweep nor a verdict write runs for that foreign batch. On a covering auto-`findings` exit 4, review still runs with zero extra sweep or verdict commands. On a correctly selected, eligible uncovered batch, the existing manual sweep or promotion deferral and the compact write remain reachable. Replay each case from Step 6 and the protocol paragraph independently.

#### 3. [Should] Make the invocation trigger and resumed batch target distinct

Observed input: Plan:89–92,108–114 says only PRs landed in this invocation form the trigger. `scripts/merge_cleanup.py:2853–2859,3610–3619` provides the run-local merged set, but :3719–3746 can adopt a batch already containing earlier landings, and `scripts/batch_record.py:513–522,557–563` describes the entire recorded landed set. The new and adopted batch identities are printed at `scripts/merge_cleanup.py:3745–3761`, separately from the end-of-run pending status at :3670–3703. Existing source supplies the inputs without a script change, provided the plan identifies which output binds the target. For single-PR intake, Snapshot:104 specifies resolving a named PR through GitHub and using its first-parent range. Plan:84–86,132–133 pins SHAs and names a corroboration check but still leaves the range derivation unstated.

Affected scope: A one-PR resume of an existing batch, an ordinary one-PR run with unrelated QA debt, and named single-PR intake. Use the run-local summary to establish that a landing happened. If the invocation opened or adopted a batch, verify every selected landing in that exact record, including earlier landings, and use the recorded batch inputs. Otherwise use the verified single PR and its first-parent range, resolved from its merge OID. Pin the tested integration SHA independently. Keep the plan's refusal when evidence is incomplete.

Falsifier: With already-landed #A and a verified #B added by resume to their shared batch, the caller selects their batch and verifies both selected merge OIDs before issuing a batch report. With the same newly landed #B and a foreign batch surfaced only as QA debt, the caller selects #B's PR. Preview, empty-queue and group-checklist exit 0 with no run-local merged set all skip the chain (`scripts/merge_cleanup.py:3294–3316,3543–3547`).

#### 4. [Should] Finish the acceptance controls for the manual and single-PR paths

Observed input: Snapshot:124 requires compact verdict acceptance with one eligible pending batch and refusal with multiple pending batches. Plan:96–99 allows a write with multiple pending batches if one is provably the reviewed one, and Step 6 schedules neither acceptance case. #1780 is a stated dependency, but the seed still rejects the intended flag combination at `scripts/merge_cleanup.py:3155–3161`; its later behavior cannot be measured here. Plan:130–133 calls a missing route in the base prose an unchanged-base replay and supplies no equivalent receipt check for the single-PR path. It also says only “go / no-go wording” at :88, while Snapshot:105 specifies proceed with targets for non-blocking findings.

Affected scope: Carry Snapshot:124's multiple-pending refusal through the caller even when the CLI can identify one, unless the operator explicitly revises that requirement. With #1780 present, exercise one eligible compact write and the two-pending refusal. Give the batch and single-PR receipts the same missing-report or wrong-target rejection check. Keep the complete three-outcome QA handoff in the implementation step.

Falsifier: A compact file must be accepted and cover the intended sole pending batch; with two pending batches the caller must stop before writing either. For both live runs, remove the report URL from the receipt or substitute a report for the wrong PR/issue and verify that acceptance rejects it. Review disposition checks must distinguish clean, non-blocking findings with targets, and a blocker.

### Disposition and scope check

- Round 1 finding 1 is addressed for the main exit-0, exit-4 and no-landing paths. The resumed-batch scope and single-PR range need the clarification above. Finding 2 remains open on live issue delivery and manual recording. Finding 3's seeded A-only/B-only/A+B and healthy controls are now explicitly falsifiable (Plan:134–140); the live receipt controls remain open. Finding 4 is partly addressed by the new pointer list, with the actionable exit-4 clauses still outstanding.
- The corrected attempt record, sweep input, marker and review delivery citations agree with the seeded source. The plan retains the reuse-by-link pattern, excludes the inherited in-place repair phase, and keeps suspect ranking as the added review analysis. Index, routing, record-sourced inputs, PR attribution, Unknowns, seeded interaction, and the full gate have corresponding plan steps. No new runner, suite, or runtime change is needed.
- Source review only. The nearest graph generation is `2026-12-03T05:47:48Z` in a different Forge checkout; coverage flags the plan and snapshot as missing there, and its driver line numbers differ. The findings use the current seeded files. The candidate skill, sibling CLI behavior, and live delivery receipts remain unverified.

## Producer (round 2 response)

Revised plan committed with a "Plan QA round 2 dispositions" table in `PROJECT/2-WORKING/GH-1786-REVIEW-MERGED-XYZ.md`.

- **#1 [Blocker] live issue-body edit: Rejected in part (operator constraint).** The delegating operator session limits live runs to "a review comment on a batch issue or merged PR, nothing more". The splice is rehearsed on a copy of the live body (marker block `cmp`, link in `## Regression sweep`); the report to the operator will say "rehearsed, not performed live". The live batch is `batch-20261017T031558Z-1101` (issue #1103): stored auto `clean` verdict covering all three landings, range, 6 shared files and conflict sites in the record. This is a stated operator limit, not a speculative scope cut; grade against it.
- **#2 [Blocker] Accepted.** Step 6 lead-in is conditioned on "a batch this run opened or adopted whose landings no verdict covers" (GH-1757 already says a foreign batch is reported, never swept or recorded); appended sentences on the exit-4 bullet, under the exit-code table and in the Done rule; `--record-sweep` spans untouched; landed set = the record's canonical set.
- **#3 [Should] Accepted.** Target selection rule added (run-local merged set, then whole recorded landed set of an opened/adopted batch with every merge OID verified, else the verified single PR from `<merge OID>^1..<merge OID>`).
- **#4 [Should] Accepted with one adjustment.** Refusal kept: record only with the id from the Phase 0 record; stop if more than one batch is pending and that id cannot be named. The issue scoped "exactly one pending" to "until #1780 lands"; the `--batch` form is the operator-set contract. Compact-file acceptance shown via `record_verdict` on a record copy; receipt rejection checks added for both live runs.

Round 3 (last, cap 3). Questions: (1) Are findings 2-4 closed as written? (2) Is the rejection of the live body edit within the stated operator limit, given the plan keeps the rehearsal and discloses it? (3) Any remaining `[Blocker]` with `Observed input:` / `Falsifier:`. Please write your verdict block with a heading "## Codex reviewer (round 3)" and set `STATUS: Approved` when no blocker remains.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

## Codex reviewer (round 3)

### What this proposes

The plan adds a report-only review of a merged PR or a landed batch, with a pinned tested revision and ranked regression suspects. Verified landings on either merge-cleanup exit path route to that review. A live report comment and a local rehearsal of the batch-body splice provide separate delivery evidence under the stated publication limit.  [Unverified — no citation]

### How the existing system works, per this document

The plan says a successful automatic sweep can record a clean verdict and return exit 0, while a single-PR landing opens no batch. An invocation's merged set establishes that it landed something, and its opened or adopted batch record supplies the full scope when there is a batch. The existing review ladder supplies the review phases, report structure and delivery conventions.

### What it's not

The plan excludes the inherited in-place repair phase, changes to the sweep runtime and a mechanical deployment hold. It assigns the named recording option to #1780 and limits live verification to authorized comments, with the caller-section edit rehearsed locally.

### Verdict

**Keep the plan open.** Round 2 finding 2 still has a caller path that can run a sweep or record a verdict before checking ownership and coverage. Finding 3 is resolved at plan level. Finding 4 has an explicit receipt rejection check and a documented named-batch policy, with the remaining verification gaps below. Plan and Snapshot refer to the GH-1786 files in Context. Merge-cleanup paths are relative to `skills/2-daily/merge-cleanup/`.

#### 1. [Blocker] Apply the ownership and coverage guard at every caller entry point

Observed input: Plan:124–135 guards drive-loop Step 6, adds a sentence under the exit table, and adds a clause to Done. The protocol introduction still directs the caller to run the sweep and record it immediately after describing a foreign QA-pending batch (`SKILL.md:532–537`). The exit-4 table row also directly instructs recording (`:513`). A cross-reference after those commands leaves an actionable instruction before the guard. The driver can surface foreign debt, print a sweep command and return 4 without adopting the batch (`scripts/merge_cleanup.py:3670–3703`). The ordered plan also compares `verdict.covers` to raw `landed_order` at Plan:105–108 despite the canonical-set decision at Plan:87. For a legacy record with empty `landed_order`, a merged outcome for PR 41 and `covers: [41]`, the raw comparison and the CLI's `qa_pending` disagree (`scripts/batch_record.py:235–247,583`). The read-only probe `rg -n -e 'then the caller runs the sweep' -e 'record the sweep with' -e 'canonical one' -e 'verdict\.covers.*landed_order' -e 'one sentence under the exit-code table' PROJECT/2-WORKING/GH-1786-REVIEW-MERGED-XYZ.md skills/2-daily/merge-cleanup/SKILL.md` exited 0 and returned both direct caller commands at :513 and :537, the raw comparison at Plan:106 and the below-table placement at Plan:134.

Affected scope: Drive-loop, exit-table, protocol and Done readers, including resumed batches with legacy records. Route each actionable instruction to the same initial ownership and canonical coverage check, while preserving #1780's command syntax. Use the current canonical landed set in the ordered plan and make the no-second-write rule depend on complete coverage, since a new landing can make an existing verdict partial.

Falsifier: Start separately at Step 6, the exit-4 row and the protocol paragraph. For an unrelated pending batch with a printed sweep command, each route reports the debt and issues zero sweep or verdict commands. For an owned batch with a covering auto-findings verdict, each route skips both commands and still reviews when the landing predicate passes. The legacy PR 41 example must also skip both commands. An owned batch with an earlier verdict covering PR 41 and a new uncovered PR 42 must still reach the manual sweep or promotion deferral.

#### 2. [Should] Verify the named recording route and retain the complete QA wording

Observed input: Plan:142–160 supplies wrong-target, missing-link and wrong-SHA receipt mutations, then calls `record_verdict` on a copy of a batch already covered by auto-clean. That helper validates the body, writes coverage and saves directly (`scripts/batch_record.py:567–585`). The seeded CLI checks pending state and selects a batch before calling it (`scripts/merge_cleanup.py:3155–3161,3823–3839`). The copy exercise therefore verifies format and storage only. Plan:97 says “go / no-go wording,” while Snapshot:105 distinguishes clean, findings with QA targets, and a blocker.

Affected scope: Final implementation QA after #1780 and the handoff text. Snapshot:96 scopes the one-pending precaution until #1780. The plan's explicit-ID policy is consistent with that transition once the named CLI exists. Carry through the three dispositions from Snapshot:105 and use a disposable, eligible pending record for the named CLI check once #1780 is present. Preserve the format rehearsal as evidence for the helper.

Falsifier: With an eligible target selected from Phase 0 and another pending batch present, the named CLI writes coverage only to the selected record. Without a verified ID, the caller stops before a write. A report with non-blocking findings must say to proceed with named QA targets, and a blocker must yield a written no-go. [Unverified — needs clone run] for the sibling CLI path.  [Unverified — no citation]

### Closed points and evidence limits

- **Round 2 #3.** Plan:88,117–131 distinguishes the run-local trigger from the full opened or adopted batch target and states the single PR's first-parent range. The source exposes the run-local merged set and the opening or resume identity separately from final debt (`scripts/merge_cleanup.py:3610–3616,3670–3703,3745–3761`). Those observations make the selection decidable without a driver change.
- **Round 2 #1.** Under the stated comment-only operator limit (Plan:86,142–147), accept the local splice rehearsal and disclose the live body edit as unperformed. The live comment URL witnesses report delivery. The local before/after marker and section checks witness only the splice, and the stored covering auto-clean verdict witnesses the expected post-sweep state. Snapshot:123,127 also ask for a live body link and links on the tracking issue, both outside the stated authorization for live verification. Keep those limits explicit in the final receipts.
- **Review scope.** The plan retains the linked review-code phases, bounded suspect ranking and existing gates (Plan:47–49,93–114,138–141). This was a seeded-source plan review. The graph coverage check used the other Forge checkout, indexed at `2026-12-03T05:47:48Z`. The plan and snapshot were missing there, the call trace was unavailable under the approval policy, and the current source supplied the line-level evidence. Runtime gates and live delivery remain unverified.

## Producer (round 3 response)

Round cap (3) reached. Finding 1 accepted and folded into the plan ("Plan QA round 3 disposition"); finding 2 accepted (CLI path unverified until #1780). Plan QA closes as **Escalated**, not Approved; the accepted fix is re-checked by final QA.
