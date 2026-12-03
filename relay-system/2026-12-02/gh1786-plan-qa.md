---
Goal: Plan QA for GH-1786 (new skill /review-merged-xyz)
Date: 2026-12-02
NEXT: Reviewer
STATUS: Open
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

The plan adds a report-only skill for reviewing an already-landed single PR or batch before pre-deployment QA. It pins the reviewed range and tested revision, ranks likely regression sites, delegates to the existing review ladder by section link, and issues a written go/no-go. Merge-cleanup would chain to it after verified landings on exit 0 or 4.

### How the existing system works, per this document

The plan says the batch auto-sweep records `clean` and exits 0 when it passes, bypassing the existing exit-4 prompt, while single-PR landings open no batch. It identifies existing batch range, shared-file and conflict-site evidence, plus per-PR conflict files, as inputs the skill can read. It describes review-code-xyz as owning the common lanes, ground-truth checks and report format, with review-pr-xyz as the example for header and delivery overrides.

### What it's not

The frontmatter excludes changes to the sweep functions, QA-pending logic, batch threshold, downstream publishing and test registry. The plan reserves batch selection for the #1780 sibling and excludes review-code-xyz's in-place repair phase and any mechanical deployment hold. The cutoff at a verified landing is explicit in the plan's goal, while the ordered steps leave the exact verification predicate unspecified.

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

Falsifier: Read each of the recital, drive loop, exit table and Done rule as the entry point. The same verified clean exit-0 landing reaches review, and a covering auto-findings exit 4 reaches review without another sweep write. A surfaced foreign batch starts neither its review nor a write. Check the eventual diff against the #1780 parent to confirm the named CLI syntax survives.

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
