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
