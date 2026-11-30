# Manual checks for GH-1714

Run in the task clone on 2026-11-29, with the shell sandbox off because `gh` and git history are read. No new suite (GH-831). One script, `gh1714_evidence.py`, produces `a1-a6.txt`, `capture-hashes.json` and the `provenance.jsonl` rows. `gh1714-build-patch.py` and `gh1714-build-patch-2.py` record the change as applied to the router and the skill.

| # | Check | How | Observed |
|---|---|---|---|
| A1 | Nothing else moved | Base router from `b82a45bd5` and the candidate, same inputs and arguments | `cmp` identical, 88 lines; same eight historical titles match "Not queued" |
| A2 | Capture replays, unscoped | `build_queue.py --out <queue> --save-inputs <folder>`, then the command recorded in `replay.json` | Four files; replay identical |
| A2 | Capture replays, scoped | The same with `--daily-goals 1695` | Six files; lookup log of two; replay identical; HEAD, status, refs and `FETCH_HEAD` unchanged |
| A3 | Which IDs move | Base against candidate on the live capture and on a synthetic bundle of the 2026-11-19 inputs plus nine record rows | The nine records, and on the live capture #1719 too; nothing else; each `unclassified` before; the rest of each output identical; no existing Not-queued ID lost |
| A3 | The checker can fail | One numbered queue line altered in a copy | The same comparison reports the outputs different |
| A4 | Work titles stay parked | Six rows added to the frozen inputs | All six parked `unclassified`; none filed "Not queued" |
| A4 | Hold beats the record rule | The same ledger title with and without a `HELD:` body | Parked `held (body HELD: marker)`; filed "Not queued" |
| A4 | Mutation | One record title replaced by a work title | Eight move; that one stays parked `unclassified` |
| A4 | Refusals | Replay flag; non-empty folder; `--out` is the folder; `--out` inside it; `--lookups-json` in a live run; a stale `.partial` folder | Each exits non-zero and writes nothing |
| A4 | Completeness | One entry removed from the scoped capture's log | Replay exits non-zero, no queue, and the message names that step and number |
| A4 | Mixed lookups | Scripted live run with stubbed reads: a failed lookup, then a success for the same target | Two pull requests parked live; replay identical; with one row per number both print CLEAN |
| A4 | Changed state | Scripted live run: selection sees CLOSED, safety sees OPEN and held | Replay identical; with one row per number the issue gains a held line |
| A4 | Reversed log | The two entries of the mixed fixture reversed | Refused, no queue |
| A4 | Step-swapped log | The two entries of the changed-state fixture swapped | Refused, no queue |
| A4 | A folder appears mid-run | Scripted live run; a file is dropped into the capture folder while the issue list is fetched | The run exits non-zero, writes no queue, and the first file is kept byte for byte and alone |
| A4 | Capture is owner-only | Modes of both live captures; scripted runs with a new destination and with an existing `0700` one, under umask 022 | Folder `0700`, every file `0600` |
| A4 | Inherited access entries | Scripted live run whose capture folder sits under a parent with an inheritable everyone-read entry | An uncleared child of that parent shows the entry; the capture folder and its file show none; modes `0700` and `0600` |
| A6 | Smoke | Version-1 record from the captured scoped queue; `run_record.py validate --require-landing-clone` | Exit 0; the documented resume line is unchanged |
| A5 | Existing suite | `bash test/gh280-jog-marathon-adapter.sh` in a disposable clone | `suites-and-gate.log` |

## Not exercised live

A live run in which a lookup fails, or an issue changes state between two lookups, or another writer takes the capture folder, or the inherited entries cannot be cleared. These are rare and cannot be produced on demand against GitHub, so they are the scripted fixtures. The scripted runs stub the router's reads in-process and then replay through the real command line.
