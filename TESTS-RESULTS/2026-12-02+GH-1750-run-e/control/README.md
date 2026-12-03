> **Provenance (committed for #1750 / #1400, OL-12 credit).** Labelled control, NOT live evidence, never OL-04/OL-11 evidence. State was hand-seeded per the test/gh280 C8 convention (lane attempt file, 2 rows). The control ran twice: first built by a helper (`evidence-subagent-run.txt`, same transcript as `evidence.txt`), then re-run by the Run E owner (`evidence-owner-run.txt`). Both: 18/18 `EVIDENCE` checks PASS, exit 0 (`control-exit=0`). Handback: https://github.com/HiQS-Labs/XYZ-forge/issues/1750#issuecomment-7356691522
>
> **Redactions:** personal absolute paths replaced with `<SCRATCH>` (original session scratchpad) and `<PRIMARY-CHECKOUT>`; the script's `PRIMARY` default now requires `OL12_PRIMARY` instead of a hard-coded home path. No secrets or customer data found; gh/codex/agy are synthetic stubs. **Not re-run at commit time:** the script refuses to run outside a `.../scratchpad/p0a/control` directory and clones the primary checkout, so it needs the original layout (`OL12_ALLOW_ANYWHERE=1` plus `OL12_PRIMARY`); the committed transcripts are the evidence.

# OL-12 labelled control

CONTROL — NOT LIVE EVIDENCE. Disposable clone, synthetic workers. Never counted as OL-04/OL-11 adaptation evidence.

Run: `bash control-ol12.sh > evidence.txt` (about 1 minute; rebuilds `./work` from scratch each time; exits 0 only if all 18 evidence checks pass).
`evidence.txt` is the transcript of one full successful run.

Pinned base: `78d3a3dec81e6737e4857078f3e1e363351f83a8`, cloned `--local` from the primary (read-only) into `work/forge-pinned`, detached, `origin` removed. The harness is installed into a fixture repo at its root, as `test/gh280-jog-marathon-adapter.sh` does.

## What is synthetic

- stub `codex` (builder) and stub `agy` (reviewer): deterministic scripts adapted from gh280 section G. The builder edits `src/feature.js` and the reviewer sets `STATUS: Approved`. Each logs one line per turn to `work/agent-calls.log`.
- stub `gh`: answers `issue view` per issue number and returns a canned PR 42 only for the lane branch `marathon/ol12-control-lane` (row B's). Row A's head `development` gets `[]`. Nothing touches the network. All calls are logged in `work/gh-stub-calls.log`.
- stub `git` wrapper: sends fetch/push/ls-remote to a local bare repo (`work/remote.git`). The clone has no route to the real remote.
- synthetic issues 901 (A), 902 (B), 903 (C), with capture docs and queue rows (`releases jog add`, in that order).
- issue 903's body is `Blocked by #902`, served by the stub. #902 stays OPEN, so the hold is a dependency hold.
- hand-seeded state (the only one): row A's Marathon lane attempt history, `printf 'fire\nfire\n' > <execution clone>/.tick/attempts/gh-901-fixture-lane`. That is 2 rows against `LANE_MAX_ATTEMPTS=2`, the same technique as gh280 test C8. No receipt, ledger or queue row is edited by hand.
- environment, not code: `AGY_PTY=0` (the shim's documented pipe-mode fallback, because the sandbox gives no pty), `PYTHONUNBUFFERED=1` (log ordering), `env -u MARATHON_ALLOW_TRUNK_COMMIT` (as gh280 G4), `GIT_CONFIG_GLOBAL/SYSTEM=/dev/null`.
- a pre-push admission hook in the execution clone, copied from gh280 G4, so the receipt publication runs through the real `gate_receipt.py admit`.

## What is real

- `releases_app.py ... jog run --target-root <exec> --builder codex --reviewer agy --max-tasks 3 --supervise-until <epoch>` is the wake command, run twice verbatim with the same absolute deadline (now+3600 s). It uses the default Marathon executor.
- `jog_run.py` (queue selection, lease, hold refusal, `_jog_lane_exhausted`, continuation, supervised alignment, receipt publication), real Swarm Preflight, real `marathon-drive` (lane attempt gate, exit 8, result receipts), real `relay-drive`, real `agy-turn`/`codex-turn` shims with worktree isolation, real `tick`, and the real gate-receipt admission.
- Rows are never edited. A's park, B's approval and C's hold are all produced by the code path above.

## Clause to evidence mapping (line labels in `evidence.txt`)

1. A exhausted, parked, history untouched:
   - `EVIDENCE 1a`: A ends `parked`.
   - `EVIDENCE 1b`: the line `jog: GH-901 lane exhausted (lane parked at the attempt cap, attempts 2/2 ...); retained parked without retry; continuing independent pending work.`
   - `EVIDENCE 1c`: A's receipt is `parked`, reason `lane parked at the attempt cap`, exit 8, attempt 2/2, gate not run, no PR.
   - `EVIDENCE 1d`: the lane attempt file is the same 2 rows and cksum before and after.
   - `EVIDENCE 1e`: no worker turn was ever dispatched for A.
2. The same wake dispatches exactly one independent ready successor B:
   - `EVIDENCE 2a`: one ledger execution, `projected-parked/approved`.
   - `EVIDENCE 2b`: B is `parked`, `awaiting-landing (PR #42 ...)`.
   - `EVIDENCE 2c`: exactly one builder turn and one reviewer turn, both for `gh-902-fixture-lane`.
   - `EVIDENCE 2d`: `processing GH-902 (attempt 1)`, then `GH-902 published awaiting approval; continuing independent pending work.`
   - `EVIDENCE 2e`: B's receipt is approved, exit 0, gate green, PR 42.
3. Never selected again:
   - `EVIDENCE 3a/3b`: wake 2 prints `jog: no pending tasks; held outcomes remain below.` and no `processing GH-<n>`.
   - `EVIDENCE 3c`: A's row, ledger-execution count (1 to 1) and lane-history cksum are identical across wake 2.
   - `EVIDENCE 3d`: B was not re-dispatched. Its row and execution count (1 to 1) are unchanged, and builder turns (1 to 1) and reviewer turns (1 to 1) are unchanged.
4. Held row C not dispatched and untouched:
   - `EVIDENCE 4a`: C is held with `hold: issue blocked by #902`.
   - `EVIDENCE 4b`: C has 0 executions, jog `attempt_count` 0, no lane file, no worker turn.
   - `EVIDENCE 4c`: the line `jog: GH-903 not started: hold: issue blocked by #902; parking item.`
   - `EVIDENCE 4d`: C is unchanged across wake 2 and its blocker is still open.

## Caveats (not hidden)

- C ends `parked` with a hold reason, not `pending`. In the real code path (`jog_run.py`, hold branch) a hold row is parked before any lease, attempt or execution is recorded, and it consumes one of the `--max-tasks 3` slots. The control shows "not dispatched, no attempt, no ledger, hold preserved". It does not show a row that stays `pending`.
- Wake 2 finds no pending rows. "A is never selected again" is therefore shown as A being `parked` (not `pending`) with no state change, as the real wake would see it. A would still be selectable by an explicit `retry-build`; the control does not exercise that.
- The Jog row's own `attempt_count` for A goes 0 to 1 because the lease was taken. The "history untouched" claim is about Marathon's native lane attempt file (2 rows, byte-identical).
- B's PR 42 is a stub answer. B's lane commits and receipt bundle are pushed only to the local bare remote.
- `--checkpoint-root` is deliberately not used, because the hold row would end the wake under it.
