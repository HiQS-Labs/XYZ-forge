# Issue #1786 (snapshot for plan QA)

New skill /review-merged-xyz: post-merge regression review, chained after merge-cleanup and before pre-deployment QA
OPEN
## 1. Context & Operator Alignment

**Problem.** After one or more PRs land, nothing in the harness runs a structured review aimed at regressions in the *combined* result. Each PR is reviewed alone before merge (`/review-pr-xyz`, `/review-code-xyz`), and `/merge-cleanup` runs a test command after a batch, but the analysis step between "the suite passed" and "this is safe to take into pre-deployment QA" is one sentence of guidance and an empty checkbox.

**What the operator asked for (2026-12-02).** A new skill that runs a post-merge sequence over one or more merged PRs and looks specifically for regressions. It must:

- chain at the tail end of the two merge skills (`/merge-cleanup`, `/merge-cleanup-deep`);
- reuse the existing ladders in the two review skills (`/review-pr-xyz`, `/review-code-xyz`) rather than restating them;
- be geared to post-merge, and sit as the step before pre-deployment QA.

**Why now.** Merge batches are landing almost daily (#1717, #1740, #1749, #1759, #1774), and the sweep step is already producing friction (#1776 timeout, #1780 wrong-batch recording). The test command answers "did an existing suite go red". It does not answer "did PR B silently undo an assumption PR A relied on", which is the regression class a pre-merge, single-PR review cannot see by construction. The review has been done by hand before (#1386, #1030); this turns that into a repeatable ladder.

**Expected vs observed.**

| | Expected | Observed |
|---|---|---|
| Batch of 2+ PRs | A graded regression review of the merged range, with evidence, attached to the batch | `merge-cleanup/SKILL.md:456-458` says "run the `/debug-mantra` cross-PR review over the recorded inputs, write the verdict file"; the issue template gives `## Regression sweep (debug-mantra)` and one empty `- [ ]`. No ladder, no lanes, no evidence standard |
| Batch whose test command passed | The review still runs | The automatic sweep records `verdict: clean` and the run exits 0, so the manual review step (exit 4) is never reached |
| Single PR | Same review, sized down | A single-PR run opens no batch (`SKILL.md:538`), exits 0, and gets no sweep inputs and no review |
| Hand-off to pre-deployment QA | A go / no-go plus named regression suspects for QA to target | Post-deployment carry-overs are transcribed verbatim from PR bodies; nothing derived from the merged code |

## 2. Recon & Code Seams

All paths under `skills/` unless they start elsewhere. Recon pinned at `4f9044852`. Citations were re-checked by two independent reviewers (see the dispositions comment).

**Merge side (the chain points).**

- `2-daily/merge-cleanup/SKILL.md:454-463` — drive-loop step 6, exit 4 "landed, QA pending".
- `2-daily/merge-cleanup/SKILL.md:560-568` — sweep inputs the script computes after the loop: the merged range `<first landing>^1..<last landing>`, files touched by two or more landed PRs, repaired conflict file paths from the attempt records, the gate and command. Code: `scripts/batch_record.py:513` `finalize_sweep_inputs`.
- `2-daily/merge-cleanup/scripts/merge_cleanup.py:3731` `run_auto_sweep` — **already writes the batch verdict on every outcome** (`:3751`, `:3759`, `:3769`, `:3779`): `clean` on pass (run exits 0), `findings` on fail, timeout or launch error (run exits 4).
- `2-daily/merge-cleanup/scripts/batch_record.py:245-247` `qa_pending` — true only while the verdict's `covers` set differs from the landed set. It ignores the verdict's value, so a recorded `findings` clears "QA pending" exactly as `clean` does.
- `2-daily/merge-cleanup/scripts/merge_cleanup.py:3786` `record_sweep` — picks the newest QA-pending batch. There is no `--batch` selector (#1780), and it refuses with exit 2 when no batch is pending, which is the state after any automatic sweep.
- `2-daily/merge-cleanup/scripts/batch_record.py:422-424` — the script block renders the whole verdict body into `## Sweep verdict`, inside the script-owned markers, and rewrites it on every update.
- Other text that describes the sweep and would drift: `merge-cleanup/SKILL.md:22` (recital item 6), `:569` (auto-sweep bullet), `:584-587` (caller-owned bullet), `:616-617` and `scripts/batch_record.py:40-41` (issue template).
- `3-weekly/merge-cleanup-deep/SKILL.md:189-206` — Phase 4 handoff table. This skill lands nothing; its PR-WORTHY rows become fresh PRs that land through `/merge-cleanup`.

**Review side (the ladders to reuse by reference).**

- `2-daily/review-code-xyz/SKILL.md:108-157` — Phase 1 recon Lanes A–E and Step N+1, with the `file:line` evidence standard and the Unknowns rule.
- `2-daily/review-code-xyz/SKILL.md:161-218` — Phase 2 ground-truth testing (mutate to red, negative controls).
- `2-daily/review-code-xyz/SKILL.md:299-376` — Phase 4 finding categories and report schema. `:220-297` is Phase 3, which fixes in place and must not run here.
- `2-daily/review-pr-xyz/SKILL.md:21-24` — the reuse-by-reference pattern to copy; `:86-89` disposable full clone rule; `:100-126` claim table; `:160-185` how it overrides the report header and delivery.

**Rules that govern adding a skill.**

- `skills/README.md:23-28` — a Skills Index row in `ARCHITECTURE.md` (`:76-109`) is part of the change, and "Mode before skill (GH-1299)": the plan must name the existing skills checked and why each could not carry the work (done in §3).
- `test/gh778-review-code-skill.sh:78-81` and `test/gh798-status-skill.sh:41-44` assert the count of `skills/2-daily/*/SKILL.md` equals the index rows.
- `test/path-integrity.sh:173-199` checks relative and canonical links in `skills/**/*.md`.
- `utils/ci-route.sh:333-336` — editing `merge-cleanup/SKILL.md` routes to the full gate, not the docs-only tier.
- `utils/py/xyz_mini_sync.py:62-98` — the downstream publisher is an explicit list; a new folder is not published unless added there.

**Blast radius.** One new skill folder; pointer edits in `merge-cleanup/SKILL.md`, `merge-cleanup-deep/SKILL.md` and the three sibling review skills' "which review skill" blurbs; one `ARCHITECTURE.md` row; a template string in `batch_record.py:40`. No change to landing, reconciliation, teardown, `run_auto_sweep`, `record_sweep` or `qa_pending`.

**Related open issues.** #1776 (auto sweep times out at 900 s), #1780 (`--record-sweep` cannot name its batch).

## 3. Proposed Sketch & Approach

Name: `/review-merged-xyz`, to sit beside `review-code-xyz`, `review-pr-xyz` and `review-xyz`.

**Shape.** A report-only review whose target is a merged range instead of a PR head or a local diff. It asks one question the pre-merge reviews cannot: *what did these changes break in each other, or in what was already there?*

```text
Phase 0: Intake            ──► batch record (2+ PRs) or explicit merged PR numbers / SHAs (1 PR);
                               pin pre-landing SHA, landed SHA(s), tested integration SHA;
                               disposable full clone at the tested SHA
Phase 1: Suspect ranking   ──► order the review by where regressions concentrate (below)
Phase 2: Blast radius      ──► review-code-xyz Phase 1, Lanes A–E + Step N+1, over the suspects
Phase 3: Ground truth      ──► review-code-xyz Phase 2, at the tested SHA, base = pre-landing SHA
Phase 4: Verdict           ──► review-code-xyz Phase 4 grading; post the report; go / no-go for QA
```

**Phase 1 is the only new thinking.** Everything else is cited. Suspects, in order:

1. Repaired conflict file paths (already recorded per attempt, for single PRs too: `attempt_record.py`).
2. Files touched by two or more landed PRs (already computed for batches).
3. Cross-PR contract edges: a symbol, flag, schema, status value or error code changed by one PR and read by code another PR added or changed. This is Lane C plus Step N+1 applied *across* PRs rather than within one.
4. Tests modified, weakened or deleted anywhere in the range (the test-invariance row of `review-pr-xyz`), checked against the combined result.
5. Each PR's own fix re-checked at the tested SHA: re-run its repro, do not re-review its code.

**Why a new skill and not a mode (GH-1299).** Skills checked:

- `review-pr-xyz`: closest fit (report-only, disposable clone, same reuse pattern). Its unit is one open PR's claims, and its novelty check (`:110`) treats "already landed" as a reason to reject, which is the normal state here. A `--merged` mode would need its own intake, its own claim rechecks and its own verdict, leaving little of the host skill in use.
- `review-code-xyz`: its Phase 3 edits the tree in place; a review of the integration branch must be report-only.
- `merge-cleanup`: 804 lines already, and the review must also run on landings that did not go through it.

This is a close call. One reviewer preferred a mode on `review-pr-xyz`; the other judged a separate skill defensible because both the trigger and the unit judged differ. The operator asked for a skill; the fallback if that is reversed is `review-pr-xyz --merged`, with the same Phase 0 and Phase 1 text.

**Where the result goes (changed after review).** The suite result and the review result are two different facts and stay in two different places:

- The **suite verdict** stays script-owned: `run_auto_sweep` and `--record-sweep` are untouched.
- The **review report** is caller-owned: posted as a comment on the batch issue (or on the merged PR for a single landing), with a short summary and link filled into the existing `## Regression sweep` section outside the markers. Nothing is pasted into the script block.
- Only when the script itself reports QA pending with no verdict (auto sweep opted out, or deferred to promotion) does the caller also record a verdict, as it must today. In that case the skill supplies a **compact** verdict file (verdict line, what ran, one `- [ ]` per finding with a link to the report), never the full report. Until #1780 lands, the skill first confirms that exactly one batch is QA-pending and stops if not.

**Implementation plan.**

1. New folder `skills/2-daily/review-merged-xyz/SKILL.md`, written the way `review-pr-xyz` is: its own Phase 0 and Phase 1, the rest by link to `review-code-xyz`. No copied lane tables. Same-tier links relative, cross-tier links canonical, so `path-integrity.sh` passes.
2. `ARCHITECTURE.md` Skills Index row; add the new skill to the "which review skill" blurbs in the three sibling review skills.
3. Chain from `merge-cleanup` on **verified landings**, not on exit 4 alone: after exit 0 with landings (including a single PR), and after exit 4. Update `SKILL.md:22`, `:454-463`, `:569`, `:584-587`, `:616-617` and `batch_record.py:40` together.
4. `merge-cleanup-deep/SKILL.md` Phase 4, PR-WORTHY row: one line saying recovered work that lands through `/merge-cleanup` gets the post-merge review like any other landing. No direct chain, because that skill never lands anything.
5. Single-PR intake takes a merged PR number (resolved through `gh`, not git alone) or explicit SHAs. Review range is `<landed>^1..<landed>` against the tested SHA. With squash or rebase landings the PR's original fork point is not recoverable from history, so stale-base overlap is checked only when the PR's base SHA is known from PR metadata, and is otherwise listed under Unknowns.
6. QA hand-off wording: `clean` = proceed to pre-deployment QA; any `[Blocker]` = do not proceed; findings without a `[Blocker]` = proceed, with the suspects listed as QA targets. Derived suspects get their own section, separate from the verbatim post-deployment carry-overs.
7. Distribution: Forge-only in this issue. Not added to `xyz_mini_sync.py`.

**Open decision for the operator.** Should a `[Blocker]` from this review *mechanically* hold the batch (today `qa_pending` ignores the verdict value, so nothing in the script would stop the next step), or is a written no-go in the report and chat enough? This issue assumes the written no-go. A mechanical hold is a script change and belongs in a follow-up.

**Trade-offs.**

- *Cost.* A five-lane review per landing is expensive. Phase 1's ranking is the budget control: lanes run on the suspects, not on every changed line; anything not reviewed is listed under Unknowns.
- *Two verdicts on one batch.* Deliberate: a green suite with a red review is the case this skill exists to surface.

**Risk and rollback.** Report-only, runs in a disposable clone, writes only comments and caller-owned issue text. Rollback is reverting the pointer edits and the index row and deleting the folder.

## 4. Acceptance & Non-Goals

- [ ] `skills/2-daily/review-merged-xyz/SKILL.md` exists and links to `review-code-xyz` Phase 1, 2 and 4; it contains no copy of the lane table, the finding categories or the report schema, and never invokes that skill's Phase 3.
- [ ] `ARCHITECTURE.md` has the Skills Index row; `test/gh778-review-code-skill.sh`, `test/gh798-status-skill.sh` and `test/path-integrity.sh` pass.
- [ ] Given a batch record, the skill reads range, shared files and conflict paths from the record and does not recompute them.
- [ ] Given a single merged PR with no batch record, the skill produces a report and names the three pinned SHAs.
- [ ] After a batch whose automatic sweep recorded `clean` (exit 0), the review still runs and its report is linked from the batch issue's `## Regression sweep` section. The script block is byte-identical before and after.
- [ ] In the QA-pending case, the compact verdict file is accepted by `--record-sweep`, and the skill refuses to record when more than one batch is pending.
- [ ] `merge-cleanup/SKILL.md` names the skill at every place listed in §3 step 3; `merge-cleanup-deep/SKILL.md` Phase 4 carries the one-line pointer; the three sibling review skills route to it.
- [ ] Every finding cites `file:line` and the PR or PR pair it is attributed to; unreviewed scope and unattributable changes are listed under Unknowns.
- [ ] Run once against a real landed batch and once against a real single-PR landing. Reports linked here, with provenance committed under `TESTS-RESULTS/<date>+GH-<n>/`.
- [ ] A seeded regression is caught: in a disposable clone, two commits that each pass alone and break together produce a no-go that names both.
- [ ] The full gate passes (the `merge-cleanup/SKILL.md` edit routes there). No new test suite is added (repo policy).

**What it's not.**

- Not a test runner. The suite command stays in `merge-cleanup`; this skill reads its result.
- Not a second pre-merge review. It does not re-review each PR's code on its own merits.
- Not pre-deployment QA and not production verification. It ends at a go / no-go and a suspect list for that step.
- Not a fixer. It never commits, reverts, pushes or opens a revert PR; a `[Blocker]` goes to the operator.
- Not a new record writer, and not a change to `run_auto_sweep`, `record_sweep`, `qa_pending` or the batch threshold.
- Not a fix for #1776 or #1780.
- Not published downstream.
- Deferred, not excluded: a mechanical hold on `[Blocker]`; automatic invocation from `merge_cleanup.py`; capturing each PR's base SHA at landing time; a multi-model panel variant through `/review-xyz`.

Recon: 4f9044852 · base: development@4f9044852 · review: consult complete (Codex + agy), dispositions in first comment


# First comment (consult dispositions)
## Consult dispositions (Codex + agy, one round, advisory)

Both reviewers read the first draft with no author context. Transcripts: `relay-system/2026-12-02/idea-post-merge-214237/` (local, untracked). The issue body above is the revised version.

**Comprehension check.** Both restated the proposal the same way: a report-only review of the landed range that reuses the existing review ladders, ranks cross-PR suspects, covers single-PR landings, and ends at a go / no-go for pre-deployment QA. Both listed the same exclusions (no test runner, no second pre-merge review, no fixes, no new record writer, no #1776/#1780 fix). No misreading to correct.

**Where they agreed (all accepted).**

| # | Finding | Severity | Resolution |
|---|---|---|---|
| 1 | Chaining on exit 4 misses the common case: a passing auto sweep records `clean` and exits 0, and a single PR exits 0 with no batch (`merge_cleanup.py:3731-3784`, `:3655-3686`) | Blocker | Chain on verified landings instead (§3 step 3). I confirmed `run_auto_sweep` calls `record_verdict` on all four outcomes |
| 2 | `--record-sweep` refuses once the auto sweep has recorded anything, because `qa_pending` compares only the `covers` set (`batch_record.py:245-247`) | Blocker | The review no longer depends on `--record-sweep`; report goes to caller-owned sinks (§3 "Where the result goes"). Confirmed in source |
| 3 | No `--batch` flag exists, so "naming the batch" was impossible as drafted (#1780) | Blocker | Removed. Skill refuses to record when more than one batch is pending |
| 4 | Acceptance item "`--resume --execute` exits 0" was wrong: it needs `--prs`, and `findings` clears pending just like `clean` | Should | Item dropped; replaced by the exit-0 and script-block-unchanged criteria |
| 5 | Single-PR range cannot come from git alone: PR number needs `gh`, and squash/rebase landings lose the fork point | Should (one rated Blocker) | §3 step 5: pin three SHAs, stale-base check only when base SHA is known, otherwise Unknown |
| 6 | Mode-before-skill rule (`skills/README.md:25-28`) was not satisfied: `review-pr-xyz` was never evaluated | Should | Added the GH-1299 section in §3 |
| 7 | Skills Index row in `ARCHITECTURE.md` and the count-parity suites were missing from the plan | Blocker / Should | Added to §2, §3 step 2 and acceptance |
| 8 | "Publisher suite applies" was wrong: the downstream publisher is an explicit list | Should | Corrected; skill is Forge-only here |

**Where they differed.**

- *New skill or a mode?* One said use a mode on an existing review skill first. The other said a separate skill is defensible because the trigger and the unit judged both differ, provided the rejection of `review-pr-xyz` is written down. **Call: separate skill**, decided on the repo rule itself (trigger and unit both differ) and on the fact that `review-pr-xyz`'s novelty check rejects already-landed work. The first reviewer's position has a specific gap: it conceded a merged-range mode "needs its own intake, claim rechecks, and verdict", which is most of a skill. Flagged in the issue as a close call with the fallback named.
- *Full report into the script block.* Only one reviewer caught that `batch_record.py:422-424` renders the whole verdict body inside the script-owned markers, so the draft would have duplicated the report and put checkboxes where they get overwritten. Accepted: compact verdict file only.
- *Other drift surfaces.* Only one reviewer listed the extra `merge-cleanup` text locations, the sibling review routers, link integrity and the full-gate routing. Accepted, all added.

**Not taken.**

- Capturing each PR's base SHA at landing time: a script change; listed as deferred.
- Making a `[Blocker]` mechanically hold the batch: raised as an open operator decision rather than decided here.

**Caveat.** One reviewer's answer was flagged by the harness for a verified-style claim without a nearby citation. Its findings that I relied on were re-checked against source by me (items 1–4).

