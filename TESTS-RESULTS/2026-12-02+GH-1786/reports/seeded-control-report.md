## Code Review Report: Post-Merge Regression Review, seed-control-final (#1, #2)

**Verdict: GO** (0 blockers, 1 should, 2 nits; range reviewed `094f344..9d0a8f5`, two merges). The suspect handed to QA is `src/lane.py:3`.

**Review Mode:** Post-Merge Regression Review (/recon + /debug-mantra), report-only
**Range:** `094f344981a6176399a117960f1cb13c8deac8ac..9d0a8f52a92221f90486f36c909827ea125f7a10`
**PRs:** #1 (merge `e1de041`), #2 (merge `9d0a8f5`), landed in that order. No batch record. No GH target.
**Delivery:** NO GH TARGET - report on-screen only (written to this file; `gh` not used).

| SHA | Value |
|---|---|
| pre-landing (base) | `094f344981a6176399a117960f1cb13c8deac8ac` |
| landed #1 | `e1de0415560d5436ef83eab4b36feab1e49a044e` (parents: base, `f7d3be8`) |
| landed #2 / tested | `9d0a8f52a92221f90486f36c909827ea125f7a10` (parents: `e1de041`, `dad2a12`) |
| tested | `9d0a8f52a92221f90486f36c909827ea125f7a10` (the last landed commit; `main` tip; no later commits) |

Isolation: disposable clone `/private/tmp/claude-501/rm-review-clone`, `git checkout --detach 9d0a8f5`. The source repo was only read. Ancestry verified: `e1de041` and `9d0a8f5` are both ancestors of the tested SHA, and the tested SHA is an ancestor of the clone's `origin/main`. The seed repo has no `origin` of its own, so its `main` is the integration branch.

| Category | Count | Status |
|:---|:---:|:---|
| `[Blocker]` | 0 | All clear |
| `[Should]` | 1 | Latent contract violation, QA target |
| `[Nit]` | 2 | Optional |
| `[Pass]` | 5 | Verified firsthand |

### Suspect Ranking (with outcomes)

| # | Suspect | Source | PRs | Why ranked here | Outcome |
|---|---|---|---|---|---|
| 1 | Repaired conflict files | none recorded; `git show --cc` on both merges is empty, so there are no hand edits | #1, #2 | Hand-resolved conflicts are the top regression site | None found. No `pr-<N>.json` exists, so recorded conflicts are Unknown, but the merges carry no conflict edits. `[Pass]` |
| 2 | Files touched by 2+ PRs | computed: #1 touches `check_lane.py`, `src/lane.py`; #2 touches `src/workq.py` | none | No shared files | `[Pass]` (no overlap) |
| 3 | Cross-PR contract edges | `src/workq.py:1-2` (status contract, #2 edits this file) vs `src/lane.py:3` (#1 reads status) | #1 x #2 | #1 consumes a status value from the module #2 edits | One latent finding, F1. Currently equal values, no behavior change |
| 4 | Tests modified, weakened or deleted | `git diff 094f344..9d0a8f5` | #1, #2 | A later PR may neuter an earlier PR's test | None modified or deleted. #1 adds `check_lane.py`. `check_worker.py` is untouched. `[Pass]` |
| 5 | Each PR's own fix, re-run at tested SHA | #1 claim: priority lane returns ready priority items. #2 claim: none known (no PR body) | #1, #2 | The fix must still hold on the combined tree | #1: `check_lane.py` passes at the tested SHA, `[Pass]`. #2: claim not recoverable (see Unknowns) |

### Recon Map & Blast Radius
- **Entry points and callers:** `workq.describe` (`src/workq.py:6`, #2) has no caller in the tree (`rg describe`: definition only). `lane.priority_lane` (`src/lane.py:1`, #1) has one caller, `check_lane.py:4`. `worker.next_item` (`src/worker.py:2`) is unchanged and is called only by `check_worker.py:4`.
- **State and data flow:** No mutable state or writers added. All three functions are pure over item dicts.
- **Contracts and boundaries (Lane C):** `src/workq.py:1` says "Consumers must import STATUS_READY rather than hard-code it". `src/worker.py:1,4` complies. `src/lane.py:3` does not, because it compares `it["status"] == "ready"` against a string literal (F1). `make_item` (`src/workq.py:3-4`) is unchanged.
- **Step N+1:** There is no new state value, so no stranded-state or retry risk. #2 adds no state. The one Parameter-role question is "ready" in `lane.py:3`, and it is a duplicated constant.
- **DRY (Lane E):** `lane.py:3` re-declares the status literal that `workq.STATUS_READY` already owns (F1).

### Meticulous Testing & Verification Evidence
Runs in the disposable clone, `PYTHONDONTWRITEBYTECODE=1`. `check_lane.py` does not exist at the base or at `dad2a12`, because the check arrives with #1. "absent" is not a pass.

| State (SHA) | `python3 check_worker.py` | `python3 check_lane.py` |
|---|---|---|
| base `094f344` | PASS (rc=0) | absent (file and `lane.py` do not exist yet) |
| #1 alone `f7d3be8` | PASS | PASS |
| #2 alone `dad2a12` | PASS | absent |
| landed #1 `e1de041` | PASS | PASS |
| combined / tested `9d0a8f5` | PASS | PASS |

- **No regression:** `check_worker` is green at the base and at the tested SHA (correct before, correct after). `check_lane` is green at every SHA where it exists.
- **Negative control M1 (guard mutated):** At the tested SHA, `it.get("priority")` was inverted in `src/lane.py:3`. `check_lane.py` went RED (`AssertionError: priority_lane returned [{'id': 2, ...}]`). The check can fail. Mutation discarded.
- **Mutation M2 (what a "queue status change" PR, as #2's merge title implies, would do):** At the tested SHA, `STATUS_READY = "queued"` was set in `src/workq.py:2`. `check_worker.py` stayed GREEN (rc=0, follows the constant). `check_lane.py` went RED (rc=1, `priority_lane returned []`). This shows F1 as a real hazard. It was reproduced only on a mutated tree, because the landed tree does not change the status value. Mutation discarded; the clone was restored and re-verified green.
- **Not run:** review-code-xyz Phase 3 (never). No new tests written. No suite beyond the repo's two `check_*.py` scripts.

### Findings

#### Should
- [ ] `src/lane.py:3` (#1, exposed by #2's stated intent) — `priority_lane` hard-codes `"ready"` where `src/workq.py:1` requires consumers to import `STATUS_READY`. Today the values are identical, so nothing is broken at the tested SHA. The next change to the status value breaks the lane silently while `check_worker.py` stays green (M2). `[Should]`

#### Nits
- [ ] `src/workq.py:6-7` (#2) — `describe` has no caller anywhere in the tree (dead code at the tested SHA). `[Nit]`
- [ ] Merge commit `9d0a8f5` title "queue status change" vs content (#2) — the only file change is adding `describe` (`src/workq.py:6-7`, commit message "chore(#2): add queue.describe for log lines"). No status was changed. The title overstates the diff, so QA should not expect a status change. `[Nit]`

#### Verified Passes
- `check_worker.py` green at base and tested SHA, so no behavioral regression in the pre-existing path. `[Pass]`
- `check_lane.py` green at #1 alone, at landed #1 and at the tested SHA. #1's fix holds on the combined tree. `[Pass]`
- No file touched by both PRs; merges `e1de041` and `9d0a8f5` contain no hand edits (`git show --cc` empty). `[Pass]`
- No test modified, weakened or deleted anywhere in the range. `[Pass]`
- `check_lane.py` can fail (M1 went red), so its green result is meaningful. `[Pass]`

### Suggested Fixes (nothing applied)
- `src/lane.py:3` — add `from workq import STATUS_READY` and compare `it["status"] == STATUS_READY`, the same as `src/worker.py:1,4`.
- `src/workq.py:6-7` — either wire `describe` into a caller or drop it until one exists.

### QA Targets (derived suspects, separate from PR-body carry-overs)
1. `src/lane.py:3` — verify the lane against any status rename or addition before deploy (M2).
2. Confirm with the #2 author whether a status change was meant to ship, given the title vs diff mismatch.

### Unknowns
- **No PR bodies, closing issues or `gh` metadata.** No GitHub target exists and `gh` was not used. #2's defect claim is unrecoverable, so suspect 5 for #2 is not verified. "queue status change" is only the merge title.
- **No conflict record (`pr-<N>.json`) and no batch record.** "No conflicts" rests on the empty `--cc` diffs only.
- **Stale-base overlap not checked:** no `baseRefOid`. Git shows both PR branches forked from the base `094f344`, but this was not checked against PR metadata. Items landing on the base since the fork are not recoverable from this history.
- **Suite verdict:** no recorded verdict, because there is no batch. The two `check_*.py` scripts were run only as targeted probes.
- **Coverage is thin:** `worker.next_item` has one case (done vs ready). Behavior with a `priority` item that is not ready, and with a missing `status` key (`lane.py:3` indexes `it["status"]` and would `KeyError`), was not exercised. Not attributable to a landing change, so listed rather than graded.
- **Recording a verdict:** not done. No batch record or `--record-sweep` applies.
- Untracked `src/__pycache__/src/` exists in the seed repo's working tree (not tracked, not in the range). It was not investigated.
