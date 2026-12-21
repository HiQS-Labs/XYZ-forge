---
title: merge-cleanup merge sequence optimization (canary gating, coalesced reconciliation, default automated QA sweep)
status: Active
created: 2026-11-08
updated: 2026-11-08
owner: noel
gh_issue: 1383
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1383
doc_type: feature
complexity: 2
risk: 2
effort: 2
phases: 2
ratings_provisional: false
non_goals:
  - Bypassing or disabling git safety checks (Phases 0-4, 6 remain strict and fail-closed).
  - Removing `--prs` exact-head SHA allowlist pinning (GH-1226).
  - Silently skipping post-merge regression sweeps when no qualification policy is configured.
related:
  - GH-944 (merge-batch issue tracking)
  - GH-1064 (batch sweep exit 4 contract)
  - GH-1066 (landing groups and CI-heavy planning)
  - GH-1127 (no hosted run per merge; local reconcile default)
  - GH-1159 (qualification policy in .merge-cleanup.json)
  - GH-1226 (--prs allowlist pinning)
fix_probes:
  - python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --primary . --scan-only
  - pytest test/gh436-merge-cleanup.py
goal: >
  Optimize multi-PR merge cleanup sequences by introducing intermediate canary
  gating between merges, coalescing redundant post-merge governance syncs/pushes,
  and baking in an automated post-merge QA regression sweep by default at batch
  conclusion, eliminating manual Exit 4 stalls.
---

# GH-1383 — merge-cleanup: Optimize merge sequence with intermediate canaries & default automated QA sweep

## Status

| What was just completed | What's next |
|---|---|
| Ownership transferred from MBP; five remaining controls witnessed red on476400948 and green on takeover repair. Reviewed1384 branch preservation integrated. Fresh independent static QA found no additional blocker. | Existing focused334/334 and normalfullprepushGREEN540s at58671b8d0. Publish receipt tail, land1385first without cleanup, deploy merged skill, then measure real multi-PR sequence under1386. Prior failures/caps retained. |

## Context & Problem Statement
During multi-PR merge batches (such as the 9-PR sequence in LTVera thread `90a3846f-ed6a-4104-b71e-73ef197e3182` and XYZ Forge batches #1374, #1375, #1380), `merge-cleanup` currently executes a full cycle of local reconciliation (`run_local_wave_reconcile`), RELEASES DB check (`releases_app check`), PDDA sync (`pdda.sh issue-doc-sync`), and commits/pushes to `origin/development` after **every single merged PR**.

This creates substantial overhead:
1. **Excessive remote push churn:** In repositories running full-isolation database suites or heavy suites (e.g., LTVera running `pytest-db-full` on every `development` push), each intermediate push to `development` triggers hosted CI workflows, saturating runners.
2. **Repeated governance overhead:** Re-running repository-wide GitHub queries, roadmap syncs, and issue doc syncs after each individual PR in a batch adds multiple minutes of serialized delay per PR.
3. **Manual halt for batch QA sweep (Exit 4):** When 2+ PRs land, `merge_cleanup.py` exits 4 (`STATUS: landed, QA pending`), requiring an external operator or agent to separately invoke the sweep command, generate a verdict file, and run `--record-sweep <file>` by hand.

## Implementation Architecture

### Phase 1: Baked-in Post-Merge Sequence QA Regression Sweep (On by Default)
- In `merge_cleanup.py`, when `batch_record.qa_pending(batch)` is true at the conclusion of Phase 5:
  - Inspect `batch["sweep_inputs"]["command"]`.
  - If a local sweep command is configured (e.g. `mode == "per_batch"` or local small canary suite):
    - Automatically execute the command in an isolated throwaway clone (`T=$(mktemp -d)`).
    - If returncode == 0: format a `clean` verdict (`verdict: clean\nAuto-executed post-merge sweep passed.`), call `record_verdict(batch, text)`, update the GitHub `merge-batch` issue via `batch_record.update()`, retain the independent temp clone, and exit 0.
    - If returncode != 0: format a `findings` verdict (`verdict: findings\n- [ ] Post-merge sweep failed: ...`), call `record_verdict(batch, text)`, update the issue, and exit 4 (or 1) with failure details.
  - If `--no-auto-sweep` is passed, or if the sweep command is an external hosted workflow dispatch (e.g. `gh workflow run wave-reconcile.yml --ref development`), maintain the existing deferral behavior (exit 4).

### Phase 2: Intermediate Canary Gating & Coalesced Reconciliation
- Allow `qualification.canary_command` or lightweight checks during batch merges.
- When executing a multi-PR batch with N PRs:
  - Run lightweight local canaries between intermediate merges to verify tree integrity.
  - Defer heavy syncs and intermediate git pushes to the batch conclusion when running in batch mode, avoiding N remote push events to `origin/development`.

## Verification Plan
1. Run `pytest test/gh436-merge-cleanup.py` and verify all existing tests pass.
2. Add new test cases in `test/gh436-merge-cleanup.py` covering:
   - Auto-execution of sweep command on clean run resulting in exit 0 and recorded `clean` verdict.
   - Sweep command failure resulting in recorded `findings` verdict and exit code.
   - `--no-auto-sweep` flag preserving exit 4 deferral.
   - Hosted dispatch commands remaining deferred without local execution.
3. Validate repository hygiene with `utils/pdda/pdda.sh run` and `./validate.sh`.


## Grounded finalization repair — 2026-11-08

Recon: [current seams](../../TESTS-RESULTS/2026-11-08+GH-1383/recon.md). Independent read-only plan review confirmed all five supplied failures; prior source claims do not qualify this repair. Reversibility: Costly operational orchestration (remote merge/publication), reversible code change; preserve exact-head gates, receipts, attempts and all retained clones. No new persisted state or authority.

1. Integrate exact reviewed GH-1381 runtime preservation changes from PR1384 into this PR before PR1385 lands -> live invocation and both previews omit --delete-branch; old obsolete conditional state removed. PR1385 still lands first, with provenance of the additive reviewed fix; PR1384 later carries its remaining evidence/intake changes.
2. Share isolated, bounded command execution inside the existing module between canary and automatic sweep -> create retained full clone, run there, fail closed on allocation/clone/command failure; never rewrite && into unchecked semicolons, add deletion traps, or run mutation-heavy commands in primary. Strip only the exact known batch-generated clone prefix before reusing the shared isolation path to avoid double clones. Hosted promotion remains deferred.
3. Track actual deferred issue/doc sync debt -> pending future PRs determine intermediate behavior; successful final non-intermediate sync and checked publication clear debt. If later PRs defer, footer settles any debt even after one actual merge. Footer sync failure hard-stops; reuse checked commit/push/fetch/durability helper. Hard abort retains unreconciled debt for existing recovery, never reports complete. No duplicate final sync.
4. Update only existing gh436 coverage for changed behavior -> witness pre-fix red controls for allocation failure/no cleanup, primary isolation, command failure/timeout, one landing plus successor deferral, no duplicate sync, and all final publication failures; then verify focused suites in a separate disposable full clone and obtain fresh final independent QA. No new suite/gate machinery.
5. Publish through normal full gate after host-slot confirmation, then land PR1385 through pinned reviewed PR1384 safe source with caller no-cleanup restrictions independently checked -> exact-head merge, original sequence and governance checks preserved; no unmerged code globally installed.

Budget: existing review cap3 rounds/blocker, repair cap2/PR; batch window ends2026-11-09T02:42:44Z, no new scheduler. Future deployment uses only SkillsArmyHQ scripts against the explicit existing Pulse collection and merged canonical primary, never a second mirror or ad hoc link edits. All applied warnings/refusals are reported without adoption/drift overrides.

## Merge evidence

- PR #1385 merged 2026-11-09 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1393 merged 2026-11-09 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1534 merged 2026-11-20 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1767 merged 2026-12-02 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Plan: `--landing-plan local` (2026-12-21)

Source contract: the spec comment
https://github.com/HiQS-Labs/XYZ-forge/issues/1383#issuecomment-7924870100 and the operator's
"Execution model" in #1756. Proven by hand on 2026-12-21 (merge plan #1975): #1971, #1955, #1965,
#1978 and #1951 landed as five ordered `--no-ff` merges, merge push `a73124880..4c1020ebc` (full
gate GREEN 1115s), then one reconcile push `4c1020ebc..9094ea219` (`wave_reconcile.py --pr ...`
once, one commit). GitHub reported each PR MERGED with `mergeCommit` equal to its own fold merge
(for example #1971 → `ef1bb7414`, #1951 → `b6c8bae9d`). Base for this work: `9094ea219`.

### Problem

`merge_cleanup.py` can land 2+ approved PRs only as `direct` (one merge, reconcile and push per
PR) or `group --build` (one aggregate PR that still has to be landed). The end-only protocol in
#1756 (fold in one fresh clone, one full suite, one merge push, one reconcile push) has to be run
by hand. #1756 records that the script "does not implement this operator-requested end-only
protocol".

### Bet

- **Outcome sought:** an operator lands N approved PRs with exactly two pushes to `development`
  and one full-suite run, with no hand steps, and a stop at any point is either "nothing pushed"
  or resumable by re-running the same command.
- **Smallest viable bet:** one new function, `run_local_landing`, dispatched like `--build`,
  composed from existing parts. No new module, writer, suite or policy section.
- **Not built:** automatic restart after a moved base or head (the run stops and says re-run);
  auto-sweep inside local mode (Forge's sweep is deferred to promotion; the batch is recorded QA
  pending as today); a local mode for squash/rebase or non-Forge repositories; changing Forge's
  `.merge-cleanup.json`; Jog row landing from the landing clone.
- **Alternatives rejected:** (a) extending `land_via_local_merge` to loop over PRs: it is shaped
  around one prepared per-PR clone and its parent/tree identity check, and #1960/#1968 are being
  rebased around it; (b) running `--build` and then merging the aggregate PR on GitHub: that adds
  a review/CI cycle and a third push, the cost this mode removes; (c) `direct` with coalesced
  pushes: its loop reconciles each PR in the primary and needs every merge on GitHub first.
- **Rollback / containment:** the mode is reached only by an explicit `--landing-plan local` (or
  a policy key no repository sets yet). Reverting the PR removes it. A landed batch is undone
  with revert commits only.

### Existing pieces reused (no parallel writer)

| Step | Reused code |
|---|---|
| Selection, pins, drafts, holds, base, prerequisites, cycles | `verify_selection`, `_group_members_problems` (as `--build`) |
| Review veto and required checks | `changes_requested`, `checks_state` (as the direct loop) |
| Closing keywords | `closing_keyword_refusal`, `landing_closing_refs`, `closure_confirmation_refusal`, `run_check_closers` (as `--build`) |
| Clone, gate wiring, pin fetch | the `--build` clone sequence; `gate_unwired_reason(install=True)` |
| Ledger-only conflicts | `ledger_merge.resolve_ledger_conflict` (B1), unchanged; `ledger_semantic_check` for clean merges |
| Light check between merges | `releases_app.py check`; `qualification.canary_command` via `run_command_in_session` in the landing clone |
| Leased push + readback + MERGED confirmation | the push/readback/poll pattern of `land_via_local_merge`, applied to the batch candidate |
| Reconcile | `run_local_wave_reconcile` per member, `releases_app.py check`, `pdda.sh issue-doc-sync` once, `commit_and_push_phase5_writes` once |
| Batch record | `batch_record.new/set_landing_plan/set_allowlist/create/set_outcome`, `_sync_batch` |

### Behavior (`--landing-plan local`)

1. **Select.** Refuse (exit 2, nothing cloned) unless: `--execute`; 2+ PRs in `--prs` (inline
   `N@sha` or dry-run pins, as `--build`); `--closes` given; `--landing-reason` non-empty and
   without a closing keyword; the project strategy is `merge` (squash/rebase refused with the
   reason); not combined with `--build`, `--resume`, `--batch`, `--reconcile-pr`,
   `--record-sweep`, `--scan-only`, `--prs-only`, `--teardown-only`, `--retire-published-pr`,
   `--check-closers`, `--show-merge-policy`, `--standalone`, `--allow-unready-primary`,
   `--marker`, `--group-name` or `--slow-path-receipt`. Every member: open, pinned head unmoved,
   not a draft, no hold, same repository, based on the integration branch, no standing
   CHANGES_REQUESTED, required (and policy `wait_for_checks`) checks green, every in-repo hard
   prerequisite in the selection. Order is the existing toposort + hard order.
2. **Clone.** Fresh full clone of origin in a `mkdtemp` workdir (never the primary, never a
   worktree), install and check the pre-push gate. **Forge only:** refuse when the clone lacks
   `validate.sh`, `githooks/install.sh` or `utils/py/gate_receipt.py` (the files the full gate
   and its receipt need); a consumer repository therefore keeps today's behavior. Freeze
   `origin/<integration>` as the base. Fetch each `pull/N/head` and check it equals its pin.
   Refuse any member mapped to an open Jog row (`jog_issues_for` ∩ `jog_open_issues(clone)`):
   Jog rows are written only from the pinned primary (GH-1108), so such a PR lands with `direct`.
3. **Merge in order.** On local `<integration>` at the base, each PR is `git merge --no-ff
   --no-commit -m "Merge pull request #N from <headRefName>" <pin>`; the second parent of the
   resulting commit must equal the pin. A pin already contained in the base refuses.
4. **Conflicts.** A clean merge runs `ledger_semantic_check` (a textually clean but non-disjoint
   ledger stops). A conflicted merge calls `resolve_ledger_conflict(clone, execute=True)`, which
   commits only a ledger-only, disjoint resolution through the writer path; anything else is
   aborted and the run stops with nothing pushed, naming the PR, the conflicted files and the
   resolver's reason. Clone kept and printed.
5. **Light check after each merge.** `releases_app.py check`; `canary_command` too if the
   policy sets one (300s bound, in the landing clone). No per-PR push or reconcile.
6. **Full suite once, on the candidate.** After the closing-keyword range check
   (`run_check_closers base..cand`), run `bash validate.sh` (full, tier 3, no subsystem) in the
   landing clone with local `<integration>` at the candidate, then require
   `gate_receipt.py check --sha <cand> --require-full-gate`. Red, missing receipt or timeout
   stops with nothing pushed.
7. **Push once.** Immediately before: `ls-remote` must still show the base, and a fresh open-PR
   read must show every member at its pin with the same order and no new problem; otherwise
   stop, nothing pushed, "re-run to start again". Write the landing receipt (state `pushing`).
   Push `refs/heads/<integration>` with `--force-with-lease=refs/heads/<integration>:<base>`
   through the hook (`XYZ_SKIP_PREPUSH`, `XYZ_ATTEMPT_CONTEXT`, `MERGE_CLEANUP_RECORD` dropped so
   the administrative-branch admission applies, as the local-merge rung does). A nonzero push
   reads `origin/<integration>` back: contains the candidate → published; does not → refused,
   exit 2; unreadable → exit 3, never a blind second push.
8. **Confirm.** Poll (existing `MERGEABLE_POLL_*` budget) until every member reads MERGED at its
   pin, base `<integration>`, `mergeCommit` equal to its own fold merge. Otherwise exit 3: the
   merges are on `development`; re-running resumes at this step.
9. **Reconcile once.** Create the batch record (`landing_plan` decision `local`), mark each
   member merged with its merge commit (rung `local-landing`). In the landing clone, fast-forward
   local `<integration>` to `origin/<integration>`, run `run_local_wave_reconcile` for each member,
   `releases_app.py check`, `pdda.sh issue-doc-sync` once, then `commit_and_push_phase5_writes`
   once with `chore: reconcile after PRs #a, #b, ...`. Any failure: exit 3, resumable.
10. **Sweep.** Mark reconcile ok, `_sync_batch` (sweep inputs + batch issue), remove the workdir,
    and end as the direct path does for a QA-pending batch: exit 4 with the `--record-sweep
    <file> --batch <id>` line and the sweep command (exit 0 when the policy owes no sweep).

**Resume.** The landing receipt is one JSON file per integration branch beside the existing
attempt records (`.tick/merge-cleanup/<owner>-<repo>/local-<integration>.json`): base,
candidate, order, pins, per-PR merge commits, state (`pushing` → `pushed` → `reconciled`) and the
batch path. A run whose `--prs` numbers match an unfinished receipt resumes: fresh clone of
origin; candidate on `origin/<integration>` → steps 8-10 with no merge; candidate absent and
state `pushing` → the push never landed, so the receipt is dropped and the run starts fresh;
candidate absent in any later state → exit 3 (history changed; investigate). An unfinished
receipt for a different set refuses (exit 2) and names it. `reconciled` receipts are replaced.

**Exit codes** (as `--build`): 0 done with no sweep owed; 4 landed and reconciled, QA pending;
2 refused with nothing pushed; 3 needs attention after or around the push (prints the recovery:
the same command, which resumes).

### Decisions settled here

1. **Per-repo default setting: `"default_landing_plan": "direct"|"local"` in
   `.merge-cleanup.json`.** Reason: the file is already the one per-repo merge policy that both
   cleanup skills resolve through `resolve_merge_policy` (strategy, qualification, `group_build`),
   and its strict key set is what makes a typo fail closed. An explicit key, not something
   inferred from `preserve_commit_history`, as the spec requires. This PR teaches the resolver the
   key (strict string, any other value fails closed; `--show-merge-policy` prints it only when
   set) and applies it: with `local`, a merging `--execute` run of 2+ PRs that names no
   `--landing-plan` (and no `--resume`, `--batch`, `--build` or slow-path receipt) runs local and
   still needs `--landing-reason` and `--closes`; an explicit `--landing-plan direct|group` wins.
   **Forge's file is not changed in this PR**: older installed copies refuse a file carrying an
   unknown key (the `group_build` rule), so the flip ships after one real batch and after the
   deployed copies are refreshed.
2. **No second full-suite run: run `validate.sh` explicitly before the push and let the hook reuse
   its exact-commit receipt.** Reason: the receipt contract already exists. A green tier-3 run on a
   clean tree writes `.xyz/receipts/<sha>.json` with `scope full`, and `githooks/pre-push` skips the
   suite when `gate_receipt.py check --require-full-gate` passes for every pushed SHA. Running first
   (instead of guessing the hook's route) gives a deterministic stop before any push, satisfies
   "full suite and lint on the exact commit" even when the hook would route docs or tier 2, and
   keeps the hook as the enforcing gate. The suite therefore runs once per batch; the reconcile
   push routes `docs` (ledger + `PROJECT/` only, checked with `utils/ci-route.sh`).

### Smallest affected surface

- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`: `local` in the `--landing-plan`
  choices; parser validation; `default_landing_plan` in `resolve_merge_policy`; one dispatch line
  beside `--build`; new `run_local_landing` (+ two small private helpers for the receipt and the
  full gate). `land_via_local_merge`, the direct loop and `run_group_build` are not edited.
- `skills/2-daily/merge-cleanup/SKILL.md`: the landing-decision bullets, the policy key paragraph,
  one CLI example. The capability-table option list is unchanged (no new flag).
- `test/gh534_phase_b_tests.py`: one new test class on the existing `LedgerFixture`.
- `TESTS-RESULTS/2026-12-21+GH-1383/`: smoke receipt.

### Acceptance (red control for each in the existing phase-b suite, GH-831: no new suite)

| # | Check | Observed artifact |
|---|---|---|
| A1 | Two PRs that each park a new roadmap row (ledger-only conflict) land with exactly one merge push and one reconcile push | origin `development` first-parent chain = base → merge #1 → merge #2 → reconcile; each merge's `^2` is its pin; both PRs MERGED with `mergeCommit` = their merge; a fresh clone of origin lists both rows; count of pushes to `development` observed by wrapping `_net_git` = 2; exit 4 |
| A2 | A non-ledger conflict stops with nothing pushed | origin `development` unchanged; message names the PR and the file; exit 2 |
| A3 | `development` or a PR head moving after the fold and before the push stops with nothing pushed | origin tip is the other writer's commit, PRs still OPEN; exit 2 |
| A4 | A failing full suite stops with nothing pushed | fixture `validate.sh` exits 1; origin unchanged; exit 2 |
| A5 | Interrupt after the merge push (confirmation withheld → exit 3), then re-run: reconcile finishes without a second merge | second run makes no merge commit and no merge push; one reconcile push; exit 4 |
| A6 | `direct` and `group` unchanged | the whole existing gh436 + gh534 phase A/B/C suites pass unchanged |
| A7 | Policy key: `default_landing_plan` accepted/refused; default `local` routes a plain 2-PR execute to local; explicit `direct` wins | resolver unit check + one fixture run |
| A8 | Squash strategy and a repo without the Forge gate files are refused before any clone/push | exit 2, origin unchanged |

The red control for A1-A5: each assertion fails on the base commit (no `local` choice → argparse
exit 2, PRs stay open), which the suite run on `9094ea219` with the new test file applied shows.
The fixture gives the landing clone a stub `validate.sh` that writes the exact-commit receipt
(or exits 1 when the test asks) and a stub `utils/py/gate_receipt.py check`, so steps 6-7 run
for real; the real gate stays the hook, which is stubbed in this fixture as in every phase-b test.

### Verification

Focused: `python3 test/gh534_phase_b_tests.py`, `python3 test/gh436-merge-cleanup.py`,
`python3 test/gh534_phase_a_tests.py`, `python3 test/gh534_phase_c_tests.py`. Final: the classified
gate on the approved commit from a disposable push clone (full `validate.sh` via the hook).
Smoke (GH-1088), recorded under `TESTS-RESULTS/2026-12-21+GH-1383/`: main path = a disposable bare
"origin" copy of Forge with two ledger-conflicting PR branches, run end to end against the stub
GitHub; adjacent path = re-run of the same command after completion (and after an interrupted
confirmation) shows resume without a second merge. The first real Forge batch (the spec's
rubric run) is the operator's, after merge.

### Risks

- GitHub reporting `mergeCommit` differently for a batch push → exit 3 after a real push; the
  re-run re-confirms, and the record shows which PR. Observed behavior on 2026-12-21 matches.
- The reconcile push is a second hook run; it routes `docs`, so no second full suite.
- PR #1960 / #1968 rebase: edits avoid their hunks (#1968 touches the argparse lines around
  `--record-sweep`/`--publish` and `record_sweep`); the only shared neighborhood is the
  `--landing-plan` argument line, separated from #1968's insertion by one unchanged line.

### Rating

Row `rmi-01M6YJHCF8FA1XNSHKYX6J1KC8` keeps `rated 80/65/85/80`. This slice is the umbrella's
unmet coalescing criterion; no new evidence changes severity or priority, appeal is a prior
recorded value, and no operator override exists.
