# GH-1894 manual smoke: `--propose-groups` and the opt-in `--build`

No new registered suite (GH-831). This folder is the manual check the merge-cleanup capability table
cites for `group-proposals` and `group-build`.

- `smoke.sh <harness checkout> <base commit>` runs `smoke.py`, which builds disposable fixtures under
  `$TMPDIR`. Each fixture has a bare origin cloned from the harness commit under test, so pushes run the
  real `githooks/pre-push`, `gate_receipt.py` admission and the PDDA docs gate. It also has
  `refs/pull/N/head` refs, a primary, and `gh_stub.py` standing in for `gh` through
  `MERGE_CLEANUP_GH_BIN`. The stub serves PR JSON and logs every call.
- `smoke-output.txt` is the transcript. Each case records its command, its exit code and the last
  output lines, then the observed artifacts (origin refs, trees, stub call log, receipts, hook output).
- `provenance.jsonl` has one line per check.
- `live-propose-groups.txt` is the read-only `--propose-groups` run against the live
  `HiQS-Labs/XYZ-forge` queue. The primary's `git status` was unchanged afterwards.

Cases (plan section "Verification"):

| Case | What it checks |
|---|---|
| A, A2, A3, A4 | Proposals: one clean group, a held conflict, a direct PR, a PR waiting on a draft, an incomplete forecast, and a dependency cycle that is never grouped |
| B | Proposals are read-only: refs, primary status, `.tick/` and the call log show only reads |
| C, C2, C3, C4 | `--build` refusals before any push: no opt-in, a string `"true"`, dispatch errors, an omitted or live-appearing prerequisite, a cycle |
| D, D-red | A delivered build matching an independently recomputed fold, the real gate passing; then a PDDA-red member with `XYZ_SKIP_PREPUSH=1` inherited, which the hook still refuses; then an admission control |
| E, F | A moved head at the live re-read; a conflicting fold |
| G, G2 | An existing branch with no receipt; the exact candidate SHA with no receipt |
| H, H2, H3, H3b, H3c, H4, H5 | Partial run and recovery; a reversed dependency; a rejected push leaving a matching ref; an empty `pr create` output; an unreadable ref; a member held before recovery; a reused aggregate PR whose body was edited to close an unconfirmed issue |
| J | Closing keywords: a closer in the reason refuses; the body carries exactly the confirmed set |
| K, I | Mode overlap refusals; `--show-merge-policy`, the two-PR dry run and the group checklist are unchanged against the base script |
