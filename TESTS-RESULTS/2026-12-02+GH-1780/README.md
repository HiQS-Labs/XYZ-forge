# GH-1780 verification receipts

- `red-control-unfixed-34d478c84.txt`: the new/changed cases in `test/gh436-merge-cleanup.py` run against the UNFIXED `merge_cleanup.py` and `batch_record.py` (base 34d478c84): 3 FAIL, 2 ERROR. The bare-call case fails with `0 != 2`: the unfixed script recorded a verdict on the newest QA-pending batch and returned 0.
- `focused-green-*.txt`: the same cases on the fixed scripts: OK.
- `gh436-merge-cleanup-<sha>.txt`: the registered suite `bash test/gh436-merge-cleanup.sh` at the tested commit: Ran 253 tests, OK.
- `smoke-<sha>.txt` / `smoke_gh1780.py`: the real CLI against a throwaway primary the probe creates and removes: main path (bare call refused with ids listed; `--batch` records on the named older batch, the newest stays pending) and adjacent paths (re-record a covered batch, unknown id, id without the `batch-` prefix): SMOKE OK.
- Not run: the full gate (`./validate.sh` / `ci-local.sh`) required by the SKILL.md edit; plan QA stopped unapproved at the round cap (see the relay thread).

Run in a disposable full clone (`XYZ-forge-gh1780-record-sweep-batch-2026-12-02-gate`), unsandboxed (GH-177).
