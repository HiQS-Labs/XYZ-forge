# Entry-point route walk: merge-cleanup `SKILL.md` as it reads after this PR is merged with PR #1791 (GH-1780)

Method: merge this branch (`76ef67f0e`) into `pr1791` in a disposable clone (`git merge --no-commit --no-ff`); the only conflicts
are `releases.db` and `releases.sql` (ledger files, as for any two ledger-touching PRs). `skills/2-daily/merge-cleanup/SKILL.md`
merges with 0 conflict markers. Line numbers below are in that merged file. Each row starts at one entry point and says what a
reader does next for the three cases that matter. "Review" is `/review-merged-xyz`; "write" is `--record-sweep`.

| Entry point (merged line) | Owned batch, covering auto `findings`/`clean` verdict | Owned batch, uncovered landings (sweep opted out or deferred) | Batch only surfaced as QA debt (GH-1757) |
|---|---|---|---|
| Recital item 6 (22) and new item 7 (24) | item 7 → step 7 review; item 6 is unchanged prose | item 6 describes the sweep/record duty (unchanged); item 7 → step 7 | item 7: not this run's landing, no review |
| Step 6 (456) | "first check coverage … nothing to sweep or record: go to step 7" → no sweep, no write, review | sweep or promotion deferral, then "run the `/review-merged-xyz` (step 7) … record it with `--record-sweep <file> --batch <id>`" (#1791 binds the id and refuses a batch that is not QA pending) | step 6 as before: GH-1757 says the script never sweeps or records it; #1791 text says "recorded only with a verdict that covers that batch's own landings" |
| Step 7 (473) | review runs; "its one `--record-sweep` command is the only verdict write … no second time" | review supplies the compact file for step 6's single write | "never reviewed, posted to or recorded by this step" |
| Done rule (517, 525) | covered; "Verified landings also get the post-merge review (step 7)" | exit 4 is not Done until a verdict is recorded (unchanged) | unchanged |
| Exit table 0 (531) and 4 (532), sentence below (538) | row 4 is #1791's text (auto `findings` cannot be replaced, #1776); sentence 538 sends exit 0 and 4 to step 7 | row 4: record with `--batch <id>` | row 4 text of #1791 |
| Protocol intro (558) | #1791/GH-1757 text, unchanged by this PR | unchanged | unchanged |
| Single-PR bullet (561) | n/a (no batch) | n/a | review of a merged single PR from its merged PR (step 7) |
| Auto-sweep bullet (596) | "a passing sweep is the suite result only … review still runs … `findings` covering every landing needs no second verdict write" | n/a | n/a |
| Recording the verdict (601) | #1791 text, unchanged by this PR | #1791 text: needs `--batch <id>` | #1791 text |

Residual, stated plainly: this PR does not change merge-cleanup's own pre-existing duty for surfaced QA debt (sweep it and record
its own landings), and does not stop an operator following that duty. It guarantees only that `/review-merged-xyz` never reviews,
posts to or records for such a batch, and that the review never adds a second verdict write. The `--batch` flag itself is #1791's.

## Counter walk for the owned, uncovered Small batch (after final QA round 3)

Starting at step 6, the recital, the exit-code table or the Done rule, the actions in order are: (1) step 6 verifies coverage, runs the printed sweep
**once** (or records the promotion deferral); (2) step 7 chains `/review-merged-xyz`, which reads that suite result and, by its
"Record a verdict only when ..." bullet, does **not** run the sweep or the write when invoked from merge-cleanup; (3) step 6's single
`--record-sweep <file> --batch <id>` writes the compact file. Sweep count 1, review count 1, write count 1. A covering verdict:
step 6 skips (1) and (3), review count 1. A surfaced-only batch: step 7 count 0. The row-4 text of #1791 still says "record"; the
sentence under the table now says what that file contains and that the review does not sweep or write.
