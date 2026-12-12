# GH-1821 manual check: attempt-cap visibility and close-at-publish

Date: 2026-12-05. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1821. Base: `ab2fc9bee` (origin/development). Candidate: see `provenance.jsonl` (`sha` column).

What was checked, against copies of live `.tick/attempts` files in a throwaway accounting root and local bare git origins (the live `.tick/attempts` was only read with `cp`; no network):

- Two `active` rows: `attempt-start` still exits 3, and now lists both rows (state, short start SHA, age, branch, kind, a local `tip=` reading labelled UNPROVEN).
- `[active, failed]`: still exits 3, nothing reset.
- Legacy timestamp rows: listed as legacy, no crash; `attempt-status` on a task with no file says so.
- `attempt-status` never writes: sha256 of the file is printed before and after each run (equal).
- Tip reading: at start, N commits past, rewound branch and sibling tip both "not a descendant", retired checkout "unavailable".
- Publish boundary against a local bare origin: accepted push then `attempt-finish completed` archives the record and the next booking is round 1; a receiver-rejected push with no finish leaves the row active, the next booking is round 2 and the third is refused (exit 3); control: finishing `completed` after the rejected push trips the no-archive assertion.
- Clone probes (reviewer-supplied, kept as `probe-*.txt`): archive-only, archive plus one rebooking, archive plus two rebookings, a booking that lands before the refusal's lock, an absent record at the preliminary read with a double replacement, and a partial (promisor) clone whose start commit is missing locally. The log runs each against the base, the two earlier candidate designs and the candidate: the base prints nothing useful or has no `attempt-status`; each earlier design fails exactly the probe it was built after (count-only guard exits 1 on the twice-rebooked probe; snapshot-before guard exits 1 on the concurrent-booking probe and still fetched into the promisor clone; the prefix guard without an anchor exits 1 on the empty-start probe); the candidate exits 0 on all six, exit code of the CLI stays 3, and a moved-on record is reported as "the attempt record changed after the refusal".

Pre-fix red controls: `manual-check-pre-fix.log` runs the same commands against `git archive origin/development utils/py`. The new behaviors fail there (`attempt-status` is an invalid choice, no rows listed, tip assertions FAIL); the existing accounting controls (refusal exit 3, finish then round 1, rejected push stays consumed) pass on both.

Regression only (not proof of the Python path): `test/lane-attempt-cap.sh` (Bash twins) and `test/gh280-jog-marathon-adapter.sh` (Jog). Publisher suites for the edited skill folders: see the PR body.

Limits: the `tip=` reading is a local-only hint and proves nothing about publication; no change to cap, counting, exit codes, Jog, or existing rows. Wrapper (issue step 3) deferred until a re-measure after two weeks.

Notes on reading the probe log: the five refusal probes (archive-only, archive+rebook, twice-rebooked, booking-before-refusal, empty-start) exercise `attempt-start` exit 3 and its stderr; the promisor probe exercises read-only `attempt-status`. For the base (`ab2fc9bee`) the empty-start and booking-before-refusal probes end as probe errors because the base prints no diagnostics at all (the first traceback lines in the log are that setup error, with local paths redacted); the red control for empty-start is the `6f09755d2` block, which prints the replacement rows and exits 1.
