# GH-1793 manual check: stale-issues recognises merge batch trackers

Manual, read-only checks (no suite, no registry entry, GH-831). `SHAPE` in
`skills/3-weekly/stale-issues/scripts/stale_issues.py:13` gains `batch` beside `sequence`; `SKILL.md` names it.
The witness is the existing `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh`, extended with V12-V16 and an
`expect` helper that fails the run (exit 1) when a bucket differs.

Verdict: **PASS** (red control fails on the unfixed script, green passes on the fixed one).

## Replay, red control and fixed (same input on both)

Command (task clone root; `LT` is a read-only local checkout of the sample repo, `RAW` a scratch dir):
`LT=<LTVera-Pandas checkout> RAW=<scratch> bash TESTS-RESULTS/2026-11-30+GH-1738/replay.sh`

Both runs use the same replay (sha256 `b55797ba...`, as committed) and differ only in the classifier:
the unfixed one is `stale_issues.py` from development base `608f3cb86` (sha256 `7ba76ad2...`), swapped
in for the run and restored; the fixed one is the committed file (sha256 `a958b67a...`). `provenance.jsonl`
holds the full digests.

| Case | Input | Unfixed script | Fixed script |
|---|---|---|---|
| V12 | title `Merge batch 2026-12-03 — ...`, no label | `T1` -> FAIL | `UMBRELLA` ok |
| V13 | label `merge-batch`, ordinary title | `T1` -> FAIL | `UMBRELLA` ok |
| V14 | `Monday Merge Sequence` (adjacent) | `UMBRELLA` ok | `UMBRELLA` ok |
| V15 | ordinary issue (adjacent) | `T1` ok | `T1` ok |
| V16 | batch title with an open PR referencing it | `HOLD` ok | `HOLD` ok |

`red-control-unfixed.txt`: `replay: 2 expectation(s) FAILED`, `exit=1`. `replay-fixed.txt`: all `ok`, `exit=0`.
`replay-fixed-inherited-ilabels.txt` runs the fixed replay with `ILABELS` exported by the caller: the output is
identical (the replay now `unset`s an inherited value; only an explicit per-call `ILABELS=` labels an issue).
The earlier V0-V11 lines are unchanged by the new `ILABELS` default (`[]`).

## Real-repo smoke (`smoke-real-batch-issues.txt`)

`stale_issues.py --repo HiQS-Labs/XYZ-forge --repo-root <task clone> --base development --only 1740,1774,1749`
(the three open batch issues named in #1793; read-only `gh` calls), base `608f3cb8`:

| Issue | Labels | Unfixed | Fixed |
|---|---|---|---|
| #1740 | `merge-batch` | `T2` | `UMBRELLA` |
| #1774 | `merge-batch` | `NONE` | `UMBRELLA` |
| #1749 | none (title only) | `NONE` | `UMBRELLA` |

Main path: the real batch issues (titles and labels as read at run time are in the receipt). Adjacent path:
the title-only batch (#1749, no label) and the replay's sequence, ordinary and held cases. The unfixed rows
(`T2`/`NONE`/`NONE`) match the signature #1793 reports; the receipt does not establish why #1774 and #1749 read
`NONE` rather than `T2`, and that does not affect the verdict (neither is a close candidate once fixed).

Known tradeoff (reviewed): the substring match also moves an ordinary title such as "Fix merge batch size validation"
to report-only `UMBRELLA`, the same looseness as `roadmap` and `checklist`.
