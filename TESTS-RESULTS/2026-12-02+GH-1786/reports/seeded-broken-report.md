## Post-Merge Regression Review: seed repo, priority lane x status rename

**NO-GO.** 1 `[Blocker]`, range `094f344..99dc9e7` (two merge commits, #1 then #2). The combined landing silently empties the priority lane: `priority_lane()` compares against the hard-coded string `"ready"`, and #2 renamed the status value to `"queued"`. Each PR is green alone; the pair is red.

**Review Mode:** Post-Merge Regression Review (/recon + /debug-mantra), report-only
**Range:** `094f344981a6176399a117960f1cb13c8deac8ac..99dc9e7cd2dae73fb445b2f4fba97e1d694cac85`
**PRs:** #1 (feat: priority lane, merge `e1de041`), #2 (refactor: rename ready to queued, merge `99dc9e7`)
**Repo / branch:** `/private/tmp/claude-501/seed-broken-final/repo`, `main` (read-only; all runs in disposable clone `/private/tmp/claude-501/review-merged-clone`, detached at the tested SHA, never pushed)

| SHA | Value |
|---|---|
| **pre-landing** (`e1de041^1`) | `094f344981a6176399a117960f1cb13c8deac8ac` |
| **landed** #1 | `e1de0415560d5436ef83eab4b36feab1e49a044e` (parents `094f344`, `f7d3be8`) |
| **landed** #2 | `99dc9e7cd2dae73fb445b2f4fba97e1d694cac85` (parents `e1de041`, `21cd6b6`) |
| **tested** | `99dc9e7cd2dae73fb445b2f4fba97e1d694cac85` (also `origin/main` of the clone; branch has not moved on) |

Intake checks: both merge OIDs are ancestors of the tested SHA; the tested SHA is an ancestor of `origin/main`; `e1de041^1` equals the stated pre-landing SHA. Merge #2's first parent is `e1de041`, so #2 is reviewed from `e1de041..99dc9e7`. PR heads: #1 = `f7d3be8`, #2 = `21cd6b6`, both forked from `094f344`.

NO GH TARGET - report on-screen only (no PR/issue exists; `gh` not used). Written to this file.

| Category | Count | Status |
|:---|:---:|:---|
| `[Blocker]` | 1 | Cross-PR regression, NO-GO |
| `[Should]`  | 2 | Action recommended |
| `[Nit]`     | 0 | none |
| `[Pass]`    | 4 | Verified firsthand |

## Suspect Ranking

| # | Suspect | Source | PRs | Why ranked here | Outcome |
|---|---|---|---|---|---|
| 1 | Repaired conflict files | none: no batch record, no `pr-<N>.json`, merges were conflict-free per tree diff | - | Nothing to rank; listed under Unknowns | not applicable |
| 2 | Files touched by 2+ PRs | computed by hand (no `shared_files`): #1 touched `check_lane.py`, `src/lane.py`; #2 touched `src/workq.py`. No overlap | - | Zero textual overlap, which is why git merged cleanly and hid the problem | no shared file |
| 3 | Cross-PR contract edge: `STATUS_READY` value | `src/workq.py:2` (#2 changed `"ready"` to `"queued"`) read by `src/lane.py:3` (#1 added, hard-codes `"ready"`) | #1 x #2 | Status value changed by one PR, read by code the other PR added; `src/workq.py:1` docstring says consumers must import `STATUS_READY` | **REGRESSION (Blocker F1)** |
| 4 | Tests modified, weakened, deleted | none modified or deleted in range; `check_lane.py` added by #1, `check_worker.py` untouched | #1 | #2 never ran `check_lane.py` because its branch lacks it | no weakening; coverage gap is F2 |
| 5 | Each PR's own fix re-checked | #1 repro: priority lane returns priority items; #2 repro: worker still picks the next item | #1, #2 | Re-run at tested SHA | #2 `[Pass]`, #1 fails only in combination |

## Recon Map & Blast Radius (review-code-xyz Phase 1, applied across PRs)
- **Lane A (callers):** `lane.priority_lane` has no caller in the tree except `check_lane.py:4` (`git ls-files` shows 5 source/check files). `worker.next_item` (`src/worker.py:2-5`) is the only other consumer of status.
- **Lane B / Step N+1 consumer hop:** no production reader of `priority_lane` exists in the repo, so impact on a live consumer is unverified (Unknowns). The failure mode is silent: the function returns `[]`, no exception, so any consumer would starve priority items without an error.
- **Lane C (contracts):** the contract is the status value behind `STATUS_READY` (`src/workq.py:2`). `src/workq.py:1` states the rule "Consumers must import STATUS_READY rather than hard-code it". `src/worker.py:1,4` obeys it; `src/lane.py:3` breaks it.
- **Lane D:** the only coverage for the lane is `check_lane.py`; there is no runner that executes all `check_*.py` files, so a per-PR run only executes the scripts present on that PR's branch.
- **Lane E (DRY / helpers):** `"ready"` literal duplicates a canonical constant (`src/lane.py:3` vs `src/workq.py:2`); this is the root cause of F1.

## Meticulous Testing & Verification Evidence (review-code-xyz Phase 2, Phase 3 not run)
All commands run in the disposable clone with `python3 -B <script>` from the repo root.

| Tree | `python3 check_worker.py` | `python3 check_lane.py` |
|---|---|---|
| base `094f344` | PASS (rc 0) | absent (no `lane.py` yet) |
| #1 alone `f7d3be8` | PASS | PASS |
| #2 alone `21cd6b6` | PASS | absent (branch has no `lane.py`/`check_lane.py`) |
| #1 landed `e1de041` | PASS | PASS |
| **combined tested `99dc9e7`** | PASS (rc 0) | **FAIL (rc 1)**: `AssertionError: priority_lane returned []` |

- **Regression definition met:** behavior correct at `f7d3be8`/`e1de041` (priority item id 1 returned) and wrong at `99dc9e7` (empty list).
- **Mutation M1 (the intended fix) at tested SHA:** in `src/lane.py`, import `STATUS_READY` and compare against it. `check_lane.py` turns GREEN (rc 0). Confirms root cause is the literal, not the check.
- **Mutation M3:** set `STATUS_READY = "ready"` in `src/workq.py` at tested SHA. `check_lane.py` PASS and `check_worker.py` PASS. Confirms the pair interaction (reverting #2's value alone also fixes it).
- **Negative control M2 (worker check can fail):** hard-code `"ready"` in `src/worker.py:4`. `check_worker.py` fails (rc 1, `worker.next_item picked None`). So `check_worker.py` is a real guard and `check_lane.py` is not vacuous (it asserts `== [1]`).
- All mutations were made in the clone and discarded with `git checkout -- <file>`; `git status --short` clean after.
- No suite verdict was recorded (no batch record), so nothing was read rather than re-run; the repo's own check scripts were run as the targeted probes.

## Detailed Findings & Actionable Checklist

### Blockers
- [ ] **F1** `src/lane.py:3` x `src/workq.py:2`, attributed to **#1 x #2**. `priority_lane` hard-codes `it["status"] == "ready"`; #2 changed `STATUS_READY` to `"queued"` (its own single-source rename) and could not see #1's file. Result at `99dc9e7`: `priority_lane(items)` returns `[]` for a priority item created via `make_item`, with no error. `check_lane.py` fails (`python3 check_lane.py` rc 1) on the combined tree. Violates the rule stated at `src/workq.py:1`. `[Blocker]`

### Should Address
- [ ] **F2** `check_lane.py` (added by #1) and #2's branch never ran together; nothing in the repo runs all `check_*.py`, so each PR's own checks stayed green and the break only appears post-merge. Ask for an existing-suite run covering all `check_*.py` at the merge result (repo-level runner, or recorded manual run) before QA. Attributed to **#1 x #2**. `[Should]`
- [ ] **F3** `src/lane.py:3` duplicates a constant instead of importing it (Lane E, non-DRY). Same fix as F1; listed separately so the pattern is searched for elsewhere. A tree search found no other literal `"ready"`/`"queued"` use beyond `src/lane.py:3`. `[Should]`

### Verified Passes
- `src/worker.py:1,4` imports `STATUS_READY` and `check_worker.py` passes at base, #2 alone and combined; mutation M2 turns it red. `[Pass]`
- #1's own claim (priority lane) holds at `f7d3be8` and `e1de041` (`check_lane.py` rc 0). `[Pass]`
- #2's own claim (rename via single source) holds at `21cd6b6`: `src/workq.py:2` is the only definition changed and `check_worker.py` passes. `[Pass]`
- Merges are structurally clean: no file touched by both PRs, no conflict repair, no test deleted or weakened. `[Pass]`

## Suggested Fixes (nothing applied)
1. `src/lane.py:3`: add `from workq import STATUS_READY` at the top and change `== "ready"` to `== STATUS_READY` (verified by mutation M1; `check_lane.py` then passes).
2. Run `check_worker.py` and `check_lane.py` together on the merge result as the pre-deployment gate.
3. Optionally, a single runner or a recorded manual run for all `check_*.py` (this repo has no runner; no new test file is proposed).

## QA Targets (derived suspects)
- Any production consumer of `lane.priority_lane` (none in this repo): confirm priority items are returned after the fix.
- Any other code in other repos or modules that hard-codes the old status string `"ready"` (data rows persisted with status `"ready"` are not covered by this repo; #2 changed the value with no migration or coexistence note, see Unknowns).

## Unknowns
- **No batch record, no `pr-<N>.json`, no `.tick/`:** repaired conflicts and `shared_files` could not be read; they were recomputed from `git diff --name-only` per PR (no overlap). Stated per skill rules.
- **No `gh` / PR metadata** (no GitHub target): PR bodies, closing issues and `baseRefOid` are unavailable. Each PR's "defect claim" was taken from its commit subject only. The stale-base overlap check was skipped for want of a PR base SHA from metadata; the PR heads' parents (both `094f344`) were used as the fork point.
- **Rollout coexistence:** #2 changes a status value (`"ready"` to `"queued"`) with no migration or compatibility handling in the tree; whether persisted items with the old value exist is unknown (no persistence in this repo).
- **Consumers of `priority_lane`:** none in this repo; downstream consumers elsewhere unread.
- No later commits exist on the branch after the tested SHA.
- `src/__pycache__/` exists untracked in the source repo (not in the clone); not examined, not part of the range.

## Suspect attribution summary
- F1 / F2 / F3 are interaction defects: **#1 x #2**. Neither PR is wrong alone.
- Suggested ownership: the fix touches `src/lane.py` (#1's file).
