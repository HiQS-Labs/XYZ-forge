# Manual checks for GH-1714

Run in the task clone on 2026-11-29, with the shell sandbox off because `gh` and git history are read. No new suite (GH-831). Scripts: `gh1714_evidence.py` (A1 and A2 as run; its later part is superseded), `gh1714_evidence_a3.py` (A3, A4, A6), `gh1714-build-patch.py` (the change as applied).

| # | Check | Command | Observed |
|---|---|---|---|
| A1 | Nothing else moved | `gh1714_evidence.py`: base router from `b82a45bd5` and candidate, same inputs and arguments | `cmp` identical, 88 lines |
| A2 | Capture replays, unscoped | `build_queue.py --out <queue> --save-inputs <empty folder>`, then the command in `replay.json` | four files; replay identical |
| A2 | Capture replays, scoped | the same with `--daily-goals 1695` | six files; lookup log of two; replay identical; `git status`, `FETCH_HEAD` and refs unchanged |
| A3 | Which IDs move | `gh1714_evidence_a3.py`, live capture and a synthetic bundle | the nine records, nothing else |
| A4 | Work titles | six rows added to the frozen inputs | all six parked `unclassified` |
| A4 | Hold beats the record rule | the same ledger title with and without a `HELD:` body | parked `held (body HELD: marker)`; filed Not queued |
| A4 | Mutation | one record title replaced by a work title | eight move; that one stays parked |
| A4 | Refusals | replay flag; non-empty folder; `--out` is the folder; `--out` inside it; `--lookups-json` in a live run | each exits non-zero and writes nothing |
| A4 | Completeness | one entry removed from a scoped capture's log | replay exits: lookup log out of step |
| A4 | Mixed lookups | scripted live run, stubbed reads: a failed lookup, then a success for the same target | two pull requests parked live; replay identical; differs with one row per number |
| A4 | Changed state | scripted live run: selection sees CLOSED, safety sees OPEN and held | replay identical; differs with one row per number |
| A6 | Smoke | version-1 record from the captured queue, `run_record.py validate` | exit 0; resume line unchanged |
| A5 | Existing suite | `bash test/gh280-jog-marathon-adapter.sh` in a disposable clone | see `suites-and-gate.log` |

Not exercised: a live run in which a lookup fails or an issue changes state between two lookups. Those are rare, and cannot be produced on demand against GitHub, so they are the two scripted fixtures.
