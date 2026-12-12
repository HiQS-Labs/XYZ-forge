# GH-1904 manual checks — `merge_cleanup.py --plan` (Delivery 1)

No new registered suite or test file (AGENTS.md *No new tests*, GH-831). These are manual checks for the
verification table in `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md` (rows V1–V14).

## How to re-run

```bash
git clone --no-local . "$TMPDIR/gh1904-base" && git -C "$TMPDIR/gh1904-base" checkout -q ff8605c61
python3 TESTS-RESULTS/2026-12-12+GH-1904/check_gh1904.py "$PWD" "$TMPDIR/gh1904-base"
```

`check_gh1904.py` builds disposable fixtures under `$TMPDIR` (a small bare origin with `refs/pull/N/head`
refs, a primary cloned from it) and replays saved PR JSON through `gh_stub.py`, named by the existing
`MERGE_CLEANUP_GH_BIN` hook. The stub logs every call and exits 9 on anything but `pr list` and `pr view`.

## Result

`check-output.txt`: **97/97 passed** at `9e9aedb71` (58 cases before final QA, 93 after round 1, 95 after round 2, 97 after round 3). Every line of `provenance.jsonl` carries the revision it ran against, with `ff8605c61` as the base control.
`provenance.jsonl` has one line per case.

| Row | What was witnessed |
|---|---|
| V1 replay | `queue-redacted.json`: the real 23-PR queue of the private repository, saved 2026-12-12 with titles, logins, branch names, file paths and comment text replaced (commit SHAs, review states, labels and CI results kept). `queue-expected.json` holds the expected state and the **complete** reason list for each PR, written from the hand plan and the live comparison below; the check compares the lists exactly, so an added, dropped or changed reason fails that row. All 23 match. |
| V1–V8 | One replayed queue of 31 PRs; every row's state and its exact reason list asserted (READY, stale review, receipt on the head, the two ordinary-comment forms, change request beside an approval, change request then approval, approval beside a `BLOCK (1)` receipt, draft, unreadable detail, empty detail, moved head, six CI rollups, a waiting child, containment, a stacked PR whose commits carry an integration PR's head (that PR stays READY and pinned; with only the carrier's base changed to the integration branch it becomes NEEDS RULING), the Markdown table carrying full 40-character heads, a receipt that spells a lettered head SHA in capitals beside an approval (and, with the comment removed, READY and pinned), a change request on the head and on an older head, two PRs sharing one head, and a PR whose head appears only in an unusable detail). Pins asserted exactly. |
| V2, V3f, V4, V5 flips | One input changed per PR in a second run: the stale approval moved to the head, the receipt removed, the prerequisite made READY, the contained SHA removed. Each row flips to READY and is pinned; the prerequisite is pinned ahead of its dependent. |
| V4 cycle | #7↔#8 cycle, #20 sharing a file with #7, #10 → #20, #30 → #10, unrelated #40. With the shared file: pins are #40 and #20, #10 reads "waiting: the sequencer would run it before #20 (HiQS-Labs/XYZ-forge#1905)", #30 reads "waiting on #10", and `effective_sequence` over the emitted pins has no backward hard edge. Without it: pins are #20, #10, #30, #40 in the consumer's order. |
| V6 | A draft is a HOLD row beside a pinned PR; a queue with nothing READY exits 0 and prints "no READY PRs"; a queue whose only READY PR is waiting prints "no pins: every READY PR (1) is waiting" instead. |
| V9 | SHA-256 of every file in the primary (outside `.git/objects`) plus all refs is identical before and after a full run, with an ignored `.tick/…/selection-development.json` sentinel present. Red control: rewriting the sentinel under the same name changes the hash. Stub log holds only `pr list` and `pr view`. With no caller-set bytecode guard, a `--plan` run leaves no `__pycache__` under the driver's `scripts/` or `utils/py/`; red control: an unguarded run of the base driver does leave them. |
| V10 | `--plan` with `--execute`, `--prs`, `--landing-plan`, `--build`, `--propose-groups`, `--checkout`: exit 2, the `--plan` message, no `gh` call. Control: the base parser exits 2 without that message. A malformed `.merge-cleanup.json` and a Jog binding to a removed folder do not stop the plan (the second prints "coordinator repair history unavailable"). A 1,000-row list exits 2 with no output on stdout. |
| V10b | Coordinator checkout A holds a malformed `pr-201.json`; the `--primary` B has none. `--plan` and `--propose-groups` from B print the same `Incomplete, no groups proposed…` line. Control: with the record removed the group returns. With the binding pointing at a removed coordinator and a malformed record only in the passed primary, the plan exits 0, prints the note that it reads this checkout's own records, and reports that record as unreadable. |
| V11 | `--propose-groups` at `ff8605c61` and at the commit under test, same replay with a real foldable group (#201, #202) and a waiting row (#203): stdout byte-identical, 939 bytes, no `key:`. `--plan` on the same replay prints the group with `key: pr201-pr202`. |
| V12 | The replay with unreachable heads carries its incomplete-proposal reason in the JSON. After a forced transient failure of the first `pr list`, all of stdout parses as one JSON value with rows, pins, sequence and proposal; the retry notice is on stderr. |
| V13 | Live, from fresh clones made for the run. **XYZ-forge** (main path): exit 0, 0 open PRs, "no READY PRs" (`live-xyz-forge-plan.md`, empty stderr), clone left clean with no `.tick/`. **A second, private repository without the Forge overlay** (adjacent path, `--standalone`, Markdown and JSON): exit 0 in 52 s, 23 open PRs → 0 READY, 9 NEEDS RULING, 6 NOT READY, 8 HOLD, two groups proposed with keys, empty stderr. Its output is not committed here because the repository is private. |
| V13 again | Re-run at `9e9aedb71` after the final QA fixes: XYZ-forge exit 0 with 0 open PRs and a clean clone; the private repository exit 0 with 21 open PRs by then (2 READY and pinned, 8 NEEDS RULING, 5 NOT READY, 6 HOLD), two keyed groups, empty stderr. |
| V14 | Existing suites, see "Existing suites" below. |

## V1 against the hand-written plan

The private repository's hand plan for the same day listed 23 open PRs. Compared row by row with the live
`--plan` output (not committed, see V13):

- Same call, same reason: the PRs with a standing change request, the PR with no review on its head, the PR
  whose only review covers an older head, and the PR with no CI-independent review at all.
- **Caller-owned differences, as designed:** the two PRs the hand plan called READY on the strength of a
  cross-model receipt are NEEDS RULING here, each showing that receipt's first line. The two PRs the hand
  plan held as "folded into" a third are NEEDS RULING "head contained in #N", which the script found unprompted.
- **Stricter wording, same outcome:** stacked PRs (based on another PR's branch) are HOLD "is based on …",
  where the hand plan wrote NOT READY and named the stack.
- **State moved since the hand plan:** two PRs gained a `hold: slow-path` label and new heads. By the time the queue was saved for the replay, one of those labels was gone and another PR had been approved on its head; `queue-expected.json` records the saved state.

No difference was a script error.

## Existing suites

Run at `488c8f297` (before the final QA round 1 fixes; the final revision is qualified by the push gate, which runs the full suite) in a disposable full clone (`XYZ-forge-gh1904-merge-plan-mode-2026-12-12-verify`, canonical
origin). HEAD, `core.bare` and origin were identical before and after. Regression only: these prove the
other modes still work, not that the new mode is right.

| Suite | Result |
|---|---|
| `test/gh436-merge-cleanup.sh` | exit 0, OK |
| `test/gh645-merge-cleanup-xyz-tools.sh` | exit 0, OK |
| `test/gh674-merge-cleanup-hosted-lookup.sh` | exit 0 |
| `test/gh589-xyz-mini-sync.sh` | 39 passed, 0 failed |
| `test/gh620-skills-army-mini-sync.sh` | 28 passed, 0 failed |
| `test/gh534_phase_a_tests.py` | 46 tests, OK |
| `test/gh534_phase_b_tests.py` | 72 tests, OK |
| `test/gh534_phase_c_tests.py` (includes the SKILL.md parity guard) | 129 tests, OK |

An earlier attempt of this run executed nothing (its log folder did not exist) and is not evidence.
