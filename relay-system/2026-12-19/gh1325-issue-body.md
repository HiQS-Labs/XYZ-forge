**ASK:** automate the two manual steps around the pre-promotion full-registry run, without changing when that run happens. (A) script the development → main promotion procedure that `AGENTS.md` ("Promotion", GH-1127) describes in five manual steps. (B) let merge-cleanup record the `deferred` sweep verdict itself when the repo's policy is `full_suite: promotion`.

## Constraint: do not dispatch `wave-reconcile.yml` after each merge batch

Decision #1131 is DECIDED: reconcile locally, no routine full-suite run on `development`, one full run on the frozen candidate at promotion. Adding a dispatch to merge-cleanup would reverse it:
- the hosted run is write-enabled and publishes receipt commits to `development`; while it is active the local reconcile refuses (exit 8), so the next landing is blocked;
- `AGENTS.md` requires a quiet window (no merges to `development`) from dispatch until the promotion PR merges;
- the promotion procedure re-verifies the receipt against the PR head and redispatches on any change, so a per-batch run is superseded by the next merge;
- it costs a macOS run of roughly 50 to 66 minutes each time (#1110).

## Evidence

Batch [#1323](https://github.com/HiQS-Labs/XYZ-forge/issues/1323) (#1320, #1321): the run ended in exit 4 ("landed, QA pending") and the `deferred` verdict file was written by hand, mostly boilerplate (policy reason, dispatch command, merged range, "no shared files"), with the caller's focused-suite results appended. Promotion today is five manual steps with deterministic checks (receipt selection by run id, gate, result, ancestry, bot-only commits).

## Checklist

### A. Scripted promotion flow
- [ ] Recon the existing seams before any design: `wave_reconcile.BOT_AUTHOR_EMAIL`, `hosted_lane_publish.declared_paths`, `gate_receipt.py`, and the receipt layout under `TESTS-RESULTS/`. Extend them; no second receipt reader.
- [ ] One command runs steps 2 and 3 of the procedure: dispatch, capture the run id, watch it, select the receipt whose `run_url` ends in that run id (not the newest), and require `gate == "validate.sh --parallel 4"`, `result == "pass"`, no `deferred` line in the run log, `tested_commit` an ancestor of `origin/development`, and only bot-authored commits with declared paths after it. Any failure prints which check failed and stops.
- [ ] Quiet window: the command records `origin/development` at dispatch and refuses to continue if it moved. Open question: whether it should also check for an in-flight merge-cleanup batch.
- [ ] Step 4: opens the development → main PR, then re-runs the receipt checks against `gh pr view --json headRefOid` immediately before the merge point and redispatches on any change.
- [ ] The command stops at "ready to merge". The merge of the promotion PR stays an explicit operator go.
- [ ] `AGENTS.md` "Promotion" points at the command instead of restating the steps.

### B. merge-cleanup records the deferred verdict
- [ ] When `qualification.full_suite == "promotion"`, merge-cleanup can write the `deferred` verdict itself from what it already knows (policy reason, `sweep_command`, merged range, shared files, repaired conflict sites, gate), and the caller appends only the focused-suite results they ran.
- [ ] Exit 4 semantics stay honest: the focused sweep is still real caller work, so the automation removes the boilerplate, not the requirement. Open question: a distinct exit or status for "deferred by policy, focused results recorded".
- [ ] Existing behaviours kept: a later landing makes an earlier verdict partial again; malformed input exits 2 and stores nothing; `--record-sweep` keeps working as is.
- [ ] `skills/2-daily/merge-cleanup/SKILL.md` and its capability table (`batch-sweep-record` row, parity guard) updated together.

## Non-goals
- No per-batch or per-merge hosted dispatch from merge-cleanup (see Constraint).
- No change to `wave-reconcile.yml` triggers, `ci.yml`, or branch protection (#1131 lists these as not decided).
- No automatic merge of the promotion PR.
- No new suites or assertions without explicit per-case approval (GH-831, #1131 item 5). Default verification is a recorded manual witness plus the existing `test/gh436-merge-cleanup.sh` suite.

## Risk and route
Part A moves `main` and part B edits `merge_cleanup.py`, an execution-authority surface, and `merge-cleanup/SKILL.md` routes to the full gate. This needs the normal plan, independent Codex plan QA and final QA, not a docs-only or hotfix lane.

## Prior art
Searched issues in all states for promotion, promote development main, wave-reconcile dispatch, record-sweep and deferred verdict, and read the overlapping hits. None scripts the promotion or auto-records the deferred verdict.
- #1131 (the decision) and #1127 (closed): set the cadence and wrote the manual procedure.
- #1155 and #1167: manual release-review and sequence records.
- #1084 and #1073: bugs in the batch record and QA gate; part B touches the same `record_sweep` path, so plan against them.
- #1160: the stale `AGENTS.md` paragraph that still says the hosted lane reconciles automatically after merge. A separate docs-only fix, not part of this umbrella.

