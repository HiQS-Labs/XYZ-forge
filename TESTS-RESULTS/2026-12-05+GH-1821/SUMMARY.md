# GH-1821 manual check: attempt-cap visibility and close-at-publish

Date: 2026-12-05. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1821. Base: `ab2fc9bee` (origin/development). Candidate: see `provenance.jsonl` (`sha` column).

What was checked, against copies of live `.tick/attempts` files in a throwaway accounting root and local bare git origins (the live `.tick/attempts` was only read with `cp`; no network):

- Two `active` rows: `attempt-start` still exits 3, and now lists both rows (state, short start SHA, age, branch, kind, a local `tip=` reading labelled UNPROVEN).
- `[active, failed]`: still exits 3, nothing reset.
- Legacy timestamp rows: listed as legacy, no crash; `attempt-status` on a task with no file says so.
- `attempt-status` never writes: sha256 of the file is printed before and after each run (equal).
- Tip reading: at start, N commits past, rewound branch and sibling tip both "not a descendant", retired checkout "unavailable".
- Publish boundary against a local bare origin: accepted push then `attempt-finish completed` archives the record and the next booking is round 1; a receiver-rejected push with no finish leaves the row active, the next booking is round 2 and the third is refused (exit 3); control: finishing `completed` after the rejected push trips the no-archive assertion.
- Clone probes (reviewer-supplied, in `probe-*.py.txt`): archive-only, archive plus one rebooking, archive plus two rebookings. Base exits 1 (nothing explains the missing or replaced record); the candidate exits 0 with "the attempt record changed after the refusal"; exit stays 3.

Pre-fix red controls: `manual-check-pre-fix.log` runs the same commands against `git archive origin/development utils/py`. The new behaviors fail there (`attempt-status` is an invalid choice, no rows listed, tip assertions FAIL); the existing accounting controls (refusal exit 3, finish then round 1, rejected push stays consumed) pass on both.

Regression only (not proof of the Python path): `test/lane-attempt-cap.sh` (Bash twins) and `test/gh280-jog-marathon-adapter.sh` (Jog). Publisher suites for the edited skill folders: see the PR body.

Limits: the `tip=` reading is a local-only hint and proves nothing about publication; no change to cap, counting, exit codes, Jog, or existing rows. Wrapper (issue step 3) deferred until a re-measure after two weeks.
