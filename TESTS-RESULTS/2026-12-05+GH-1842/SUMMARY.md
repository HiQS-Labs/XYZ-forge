# GH-1842 shell-wait baseline (2026-12-05)

Evidence for [#1842](https://github.com/HiQS-Labs/XYZ-forge/issues/1842): how often agents waited with shell loops in the T3 Code transcripts, and whether a native wait existed.

- **Tool:** `transcript_wait_audit.py` (this folder). Opens `~/.t3/userdata/statev2.sqlite` read-only. Stdlib only.
- **Re-run:** `python3 -I TESTS-RESULTS/2026-12-05+GH-1842/transcript_wait_audit.py --since 2026-12-02` (add `--json` for machine output).
- **Receipts:** `baseline-2026-12-02.txt` and `baseline-2026-12-02.json`, window 2026-12-02 to 2026-12-05. Run records are in `provenance.jsonl` (GH-430).
- **Result:** 342 wait-type commands, at most about 10 command-hours. Buckets: native_existed 250, child_should_end 63, no_alternative 12, unclassified 17.
- **Not reproducible elsewhere:** the input is one operator's local T3 Code transcript store, which is not committed, so the receipts above are the evidence, not a re-runnable test.
- **Limits:** counts are text matches on recorded command input, so approximate. "native_existed" is a rule, not a per-wait check, and treats any until/while loop as replaceable by `Monitor`. Hours are an upper bound.
- **Why here, not `utils/`:** the GH-777 inventory ratchet forbids new scripts under `utils/`; this is retained evidence, not a maintained tool.
- **Re-measure:** run the same command over a comparable window after the enforcement change and compare bucket counts and hours.
