---
Goal: Final QA for GH-1786 (new skill /review-merged-xyz)
Date: 2026-12-02
NEXT: Reviewer
STATUS: Open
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
