# GH-1383: two landing blockers on PR #1989 (2026-12-22)

Fix commit: `9863fb12bedf1c77e2111c50bfa8afac487f687e` over `967539aee`. Report: PR #1989 comment 7964879550.

Red before the fix (new tests in `test/gh534_phase_b_tests.py`, unfixed driver):

- `test_review_required_during_the_suite_vetoes_the_push`: exit 4, want 2.
- `test_review_required_at_selection_stops_before_the_suite`: exit 4, want 2.
- `test_a_competing_local_landing_is_refused_and_the_receipt_survives`: (exit 3, 1 clone), want (2, 0).

Green after:

| Suite | Result |
|---|---|
| `test/gh534_phase_b_tests.py` | 117 OK |
| `test/gh436-merge-cleanup.py` | 331 OK |
| `test/gh534_phase_c_tests.py` | 129 OK |
| `test/gh534_phase_a_tests.py` | 46 OK |

Delta review (Codex `gpt-6.3-astra`): `relay-system/2026-12-22/gh1383-blockers-delta-qa.md`, VERDICT PASS, attested.

Smoke: no separate run. The three tests drive both changed paths through the CLI entry point; the adjacent resume path is covered by the existing `test_a5_*` cases.
