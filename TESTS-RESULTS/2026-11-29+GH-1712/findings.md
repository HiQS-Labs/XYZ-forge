# Phase 1 findings — GH-1712

Terra medium supplied the adapter and CLI/skill in separate commits; parent integrated them and corrected recheck drift handling and raw coverage validation before final QA.

## Recorded manual checks

From repository root, `python3 -B TESTS-RESULTS/2026-11-29+GH-1272/probe.py` passed unchanged. The Phase 1 manual `probe.py` passed native-shaped normalization, complete list/read paging, ordinal gaps, forbidden reads, missing activity coverage, recheck drift, hours accounting, and CLI planner/doctor/refusal checks. `probe.py --red` exited 1 when the same CLI received a missing authoritative latest run. The retained output includes the nonempty T3 error; empty data could not satisfy the check. See phase0-regression.txt, phase1-pass.txt, phase1-red.txt and provenance.jsonl. Phase 0 artifacts were not edited.

During integration, the original `9ea60c2d` adapter's recheck raised `AdapterError` for a manual title edit rather than returning skipped: baseline equality was enforced before the fresh-proposal comparison. The shared normalizer now keeps strict preview equality, allows valid fresh title/activity drift for recheck, and skips newly excluded/busy targets. The manual probe covers both acceptance paths. This is an Easy, local correction at the native normalization seam.

## Bounded live smoke

Only the existing disposable top-level thread was used. Actual native request/response envelopes fed the CLI without hand-derived activity. It proposed `11-29 Task Sync disposable live rename check`, based on latest work activity `2026-11-29T19:13:06.810Z`, despite later metadata timestamps. A fresh complete read passed the public recheck helper. The built-in rename returned sequence 352211; separate native readback and the actual T3 Code Beta macOS sidebar accessibility row confirmed the title. A recaptured raw snapshot through the CLI returned zero rename proposals. Conditional native undo returned sequence 352241; independent readback and actual sidebar confirmed `Task Sync disposable live rename check`.

Sidebar observations (only the test row retained):

```
button Task Sync disposable live rename check, Done, HiQS-Labs/XYZ-forge
button 11-29 Task Sync disposable live rename check, Done, HiQS-Labs/XYZ-forge
button Task Sync disposable live rename check, Done, HiQS-Labs/XYZ-forge
```

The native caller used emitted domain-separated request keys. Wording was restored; metadata timestamps/generation state were not rolled back. Raw snapshots remain private ignored scratch. The minimized native receipt is live-result.json.

## What this establishes and what remains

The bounded agent-assisted native-data → local CLI planner → native rename → actual desktop sidebar → conditional wording undo path works on this installed server. It does not establish a standalone RPC client, startup service, scheduler, broad historical/client qualification, or race-free writes. Native rename has no expected-title CAS; a manual edit after recheck can still be overwritten. Phase 2 should qualify bounded multi-target operation, compatibility with the newer cursor schema, interruption/ambiguous-result recovery, and other clients if required, retaining the existing planner rather than replacing it.

## Final QA correction pass
Neon r1 identified malformed busy-page early returns, missing environment binding and cold-agent envelope instructions. The parent reproduced twelve raw-data acceptance defects before changing production code (qa-r1-before.txt), then corrected them and adjacent timestamp/item/cursor/CLI abbreviation gaps in place. qa-r2-pass.txt and qa-r2-phase0.txt pass; qa-r2-red.txt still exits 1 for missing latest-run coverage. Original outputs and live smoke remain historical evidence for 4d4b4bc8; the correction does not add any live mutations. Independent round 2 review remains pending.
