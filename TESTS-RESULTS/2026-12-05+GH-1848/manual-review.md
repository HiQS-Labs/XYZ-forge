# Manual instruction checks

Format validator: PASS. Independent scenario review: Approved; see
relay-system/2026-12-05/gh1848-advance.codex.md.

Negative cases distinguish continuation from blanket approval: unauthorized merge
holds, exhausted repair budget holds, completed goal stops before the requested
count, and an invalidated successor is replaced. These are instruction walkthroughs,
not observed model executions or mechanically enforced red controls. No new runtime
decision gate was added. A real /advance invocation remains unmeasured.

Private source replay: seven-day aggregate report and read-only SQLite inspection,
plus the current fork's transcript. No raw prompts were copied into this repository.

Gate setup: initial validate invocation refused before suites because no attempt
reservation was supplied. Booked the task through gate_receipt.py attempt-start
and resumed with that returned context; no bypass or attempt reset.
