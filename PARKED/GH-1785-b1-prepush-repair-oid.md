# PARKED: bind the B1 pre-push closing-keyword check to the repair commit (GH-1785)

- **Finding (Codex final QA round 1, Should):** on a successful B1 repair, `merge_cleanup.py` scans the original PR head
  before `push_resolved_head` pushes the repair commit to the PR branch; the repaired head is scanned only at the final
  eligibility step, after that push. A closer that appears solely in the repair commit is caught before integration
  publication but not before the PR-branch push.
- **Evidence:** `relay-system/2026-12-04/gh1785-final-qa.md` (Reviewer, Round 1, third Should).
- **Why parked:** moderate change to the B1 path, not needed for the #1785 guarantee (no unintended closure reaches the
  integration branch); the scan before integration publication still runs on the repaired head.
- **Next check or decision:** decide whether the guarantee should cover the PR-branch push; if yes, scan `b1["commit"]`
  before `push_resolved_head` and add a case to the existing B1 fixture in `test/gh534_phase_b_tests.py`.
- Refs #1785, PR #1809.
