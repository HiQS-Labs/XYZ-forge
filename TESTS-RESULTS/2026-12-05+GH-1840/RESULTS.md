# GH-1840 acceptance walk A1-A8 (2026-12-05)

Run against PR #1855 with the cleanup driver at the candidate and `walk/smoke_compare.sh`, a direct
transcription of the edited Step 9 steps 1 and 3-7. Paths are redacted to `<WORKSPACE>`/`<HOME>`.
Fixture clones were removed to `~/.Trash` afterwards (fixture teardown).

| Check | Result | Evidence (`walk/`) |
|---|---|---|
| A1 red control | PASS. The driver preview of fixture 1 shows `PRESERVE_DIRTY`, exit 1; the unedited Step 9 has no smoke-cell path and keeps it with no receipt pointer. **Finding:** the refs column was `1 (incomplete proof)` (merged-PR search capped at 500); the rule was narrowed and the operator accepted it. | `a1-preview.txt` |
| A2 comparison and approval | PASS. Both items are `identical`. The operator's first yes **expired**: a push between presentation and recheck moved two remote-tracking refs (`a2-compare-1` vs `-2`). The refreshed comparison was re-presented; on the second yes the recheck matched (`-2` = `-3`) and the cell moved to Trash. | `a2-compare-{1,2,3}.txt`, `a2-preview-{2,3}.txt` |
| A3 missing evidence shown | PASS. An extra untracked file and an extra commit show as `not in receipt` with identities (A3a). A ghost map entry shows `missing at H` (A3b). Staged A with working B: working `identical`, and the staged blob is reported separately as `differs` (A3c). A mode-only change shows `identical + differs (mode)` (A3d). A local merge commit is BINDING (A3e). | `A3*.compare.txt` |
| A4 no answer keeps | PASS. The cell is kept as "kept: awaiting operator review". | `A4.compare.txt` |
| A5 binding results | PASS. `sleep` in the CWD gives `ACTIVE_PROCESS` (A5a). A linked worktree gives a preview of `PRESERVE_DIRTY` but the hidden-state check is BINDING (A5b). A cell-only `MERGE_CLEANUP_GH_BIN` failure gives refs `unknown`, `PRESERVE_DIRTY`, exit 1 (A5c). A private tag at base, `refs/notes/commits` and an unadvertised `refs/remotes/origin/private` are each BINDING with the ref and object named (A5d-f). | `A5*.txt` |
| A6 clean smoke cell | PASS. The preview gives `SAFE_REMOVE_CLONE`, exit 0; the cell was not executed and was kept until removed as a fixture. | `A6.preview.txt` |
| A7 changed after yes | PASS. Restoring the tracked files changes the verdict to `PRESERVE_UNPUSHED` and the labels to `differs`, so the yes expires. | `A7-*.txt` |
| A7b same labels, changed bytes | PASS. The labels stay identical while the identities differ, so the yes expires; a chmod-only change also expires it. | `A7b-*.compare.txt` |
| A7c read-only | PASS. Around a comparison pass, the index mtime, `count-objects -v` and the full ref inventory are unchanged. The driver preview itself fetches into the cell, which is unchanged driver behaviour and the reason for the A2 expiry. Textconv was verified separately in a scratch repo (plan QA record). | `a7c-compare.txt` |
| A7d private closeout | PASS. The receipts and PR text use task-relative labels; a grep for absolute paths over `TESTS-RESULTS/2026-12-05+GH-1840/` finds none. | this file |
| A7e live head moves | PASS. After a push, `H` changed from 52d0b66 to a3be3b2 with every item unchanged, so the yes expires. The first post-push run hit `gh`/`ls-remote` disagreement (API lag) and was BINDING, as designed. | `A7e-*.compare.txt` |
| A8 no regressions | PASS. Baseline vs candidate: gh609 33/0 both runs; gh616 11/0 both runs; gh615 shows the same 3 pre-existing failures on both. PDDA has no errors; the pre-push documentation gate is green on every push. | PR body |
