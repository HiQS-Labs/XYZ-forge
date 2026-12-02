# GH-1757 verification (no new suites, GH-831)

Regression cases added to the existing `test/gh436-merge-cleanup.py` (`TestMergeCleanupOrchestration`):
`test_auto_sweep_never_records_on_a_batch_this_run_did_not_adopt` (defect 2),
`test_resume_refuses_a_batch_planning_none_of_the_queue` and
`test_resume_with_an_empty_queue_refuses_unless_the_batch_is_named` (defect 1),
`test_batch_is_refused_where_it_would_be_ignored` and `test_batch_is_refused_with_a_restored_group_plan` (review rounds 1-3).
The two GH-1383 auto-sweep tests pinned the defect (a one-PR queue swept an unrelated batch); they now adopt the batch with `--resume --batch`.

- `red-control-unfixed-78d3a3dec.txt`: the three defect cases against the unfixed script -> 3 FAIL (rc 0 instead of 4: foreign batch swept; rc 4 instead of 2: foreign batch adopted on resume; no refusal).
- `red-control-r2-ce3fa28fb.txt`: the restored-group-plan case before 9c25e20e6 -> FAIL (group path wrote a batch, `--batch` ignored).
- `gh436-merge-cleanup-346973a33.txt`: registered suite after the main fix -> 247 OK. `gh436-merge-cleanup-2a0cafa1e.txt`: at the final fix commit -> 249 OK.
- `test/gh534_phase_c_tests.py` (unregistered, exercises `--resume`) at 346973a33 -> 111 passed.
- Independent review: Codex rounds 1-3 Changes Requested (all accepted or adjudicated), round 4 Approved (`relay-system/2026-12-02/gh1757-final-qa.codex.md`).
- Suites ran unsandboxed: two process-group tests need `ps`, which the agent sandbox blocks.
