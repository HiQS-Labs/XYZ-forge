# GH-1726 smoke (Step 7, GH-1088)

Entry point changed: `merge_cleanup.py` scratch pruning (landing finally, `--reconcile-pr`) and the exit-3 release.

- Main path: `--reconcile-pr 7 --execute` through the real `main()` against a retained holder whose child is the merged PR's landing clone: child removed, emptied holder removed (`wiring/reconcile-pr-execute-prunes-merged-child`); a clean landing run hands `{7}` to the pruner (`wiring/landing-loop-passes-reconciled-prs`).
- Adjacent paths an operator will hit: the same invocation as a dry run prunes nothing (`wiring/reconcile-pr-dry-run-prunes-nothing`); a failed reconcile prunes nothing (`wiring/failed-reconcile-prunes-nothing`); a rerun with the holder occupied by a live process leaves holder and child (`fast/occupied-holder-replay`); an already-published idle holder is still pruned by the old rule (`keep/fully-published-holder-still-pruned`).
- gh388: the suite run with a dedicated empty outer `TMPDIR` exits 0 and leaves it empty (`gh388-leak-base-red-candidate-green.log`).
Verdict: all pass on the candidate; see `fixture-candidate-green.log`.
