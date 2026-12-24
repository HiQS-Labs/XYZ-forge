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
| Reconcile | `run_local_wave_reconcile` widened to take several PRs (`wave_reconcile.py --pr N1 N2 ...`, one invocation, as the 2026-12-21 hand batch ran it), `releases_app.py check`, `pdda.sh issue-doc-sync` once, `commit_and_push_phase5_writes` once |
| Batch record | `batch_record.new/set_landing_plan/set_allowlist/create/set_outcome`, `_sync_batch` |

**Plan QA:** `relay-system/2026-12-21/gh1383-local-plan-qa.md`, Codex (`gpt-6.3-astra`), 3 rounds plus
the final verification allowance, ended Escalated with two [Should] findings, both addressed below.
Orchestrator override at cap (operator rule), 2026-12-21: implement on this revision; final Codex QA
reviews the code.

### Behavior (`--landing-plan local`)

1. **Select.** Refuse (exit 2, nothing cloned) unless: `--execute`; 2+ PRs in `--prs` (inline
   `N@sha` or dry-run pins, as `--build`); `--closes` given; `--landing-reason` non-empty and
   without a closing keyword; the project's own strategy is `merge` (policy
   `preserve_commit_history: true`; a squash or rebase project is refused even with `--strategy
   merge`, with the reason); the primary's origin is `HiQS-Labs/XYZ-forge` (`github_slug_from_origin`,
   SSH or HTTPS, case-insensitive; a fork or downstream child is refused); the integration branch is `development` (a local push never lands on `main`, which
   only promotion moves); `MERGE_CLEANUP_USE_HOSTED` is not `1` (no hosted reconcile during a
   local landing, #1756); the primary carries the Forge gate files listed in step 2; not combined with `--build`, `--resume`, `--batch`, `--reconcile-pr`,
   `--record-sweep`, `--scan-only`, `--prs-only`, `--teardown-only`, `--retire-published-pr`,
   `--check-closers`, `--show-merge-policy`, `--standalone`, `--allow-unready-primary`,
   `--marker`, `--group-name` or `--slow-path-receipt`. Every member: open, pinned head unmoved,
   not a draft, no hold, same repository, based on the integration branch, no standing
   CHANGES_REQUESTED, required (and policy `wait_for_checks`) checks green, every in-repo hard
   prerequisite in the selection. Order is the existing toposort + hard order. For the whole run
   `XYZ_SKIP_PREPUSH`, `XYZ_ATTEMPT_CONTEXT` and `MERGE_CLEANUP_RECORD` are removed from the
   process environment (restored on return), so `validate.sh`, both pushes and the reconcile
   writers all run with the hook enforcing and the administrative-branch admission applying.
   Nothing is cloned before these checks pass.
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
4. **Conflicts.** A clean merge runs `ledger_semantic_check` and stops when it errors or reports
   `changed_both` with `classification.disjoint` false. A conflicted merge first reads the
   unmerged paths (`git diff --name-only --diff-filter=U`): any path outside the ledger set
   (`ledger_repair_paths(clone)` minus `CHANGELOG.md`, i.e. `releases.db`, `releases.sql` and
   the generated ledger views) stops before B1 runs, because the spec allows the resolver for
   ledger conflicts only and B1 would otherwise union a CHANGELOG conflict. Only then
   `resolve_ledger_conflict(clone, execute=True)` commits a disjoint resolution through the
   writer path; a handoff or failure aborts the merge and the run stops with nothing pushed,
   naming the PR, the conflicted files and the reason. Clone kept and printed. `direct` and
   `group` keep B1's current path set.
5. **Light check after each merge.** `releases_app.py check`; `canary_command` too if the
   policy sets one (300s bound, in the landing clone). No per-PR push or reconcile. After the last
   merge the Jog refusal of step 2 is repeated on the candidate (`jog_open_issues(clone)` at the
   folded ledger ∩ every member's issues), so a member that itself adds an open Jog row for a
   member issue stops before the push; an unreadable Jog read stops too.
6. **Full suite once, on the candidate.** After the closing-keyword range check
   (`run_check_closers base..cand`), run `./validate.sh --parallel 4` (full, tier 3, no
   subsystem; the spec's command) in the landing clone with local `<integration>` at the
   candidate, then require HEAD still equal to the candidate, a clean `git status --porcelain`,
   and `gate_receipt.py check --sha <cand> --require-full-gate` (a skipped suite or environment
   fault writes no `scope full`, so it fails here). Red, missing receipt, dirty tree or timeout
   stops with nothing pushed.
7. **Push once.** Immediately before: `ls-remote` must still show the base, and a fresh open-PR
   read must show every member at its pin with the same order and no new problem; otherwise
   stop, nothing pushed, "re-run to start again". Write the landing receipt (state `pushing`).
   Re-check the hook wiring (`gate_unwired_reason`), then push `refs/heads/<integration>` with
   `--force-with-lease=refs/heads/<integration>:<base>` through the hook. The lease protects the
   base only: a PR head that moves after the final read is not in the push, so that PR never
   reads MERGED at its pin and step 8 stops with exit 3 (the merges of the others are already
   published; the moved PR is named). A nonzero push
   reads `origin/<integration>` back: contains the candidate → published; does not → refused,
   exit 2; unreadable → exit 3, never a blind second push.
8. **Confirm.** Poll (existing `MERGEABLE_POLL_*` budget) until every member reads MERGED at its
   pin, base `<integration>`, `mergeCommit` equal to its own fold merge. Otherwise exit 3: the
   merges are on `development`; re-running resumes at this step.
9. **Reconcile once.** Create the batch record (`landing_plan` decision `local`) and write its
   path into the landing receipt before opening its issue, so a resume reuses the same batch
   (and opens the issue only if the record has none); mark each member merged with its merge
   commit (rung `local-landing`). In the landing clone, put local `<integration>` at
   `origin/<integration>`. Then run the writer **once** for all members
   (`wave_reconcile.py --pr a b ... --base development`; it refuses a dirty tree, so per-member
   calls would stop on the second), refusing when the writer is missing; then
   `releases_app.py check`, `pdda.sh issue-doc-sync` once, and `commit_and_push_phase5_writes`
   once with that message (its push goes through the hook; the sanitized environment applies).
   Any failure: exit 3, resumable. **Publication is recorded, not re-derived.** After the writer,
   the check and the sync, the run commits locally itself and writes that commit's SHA into the
   receipt (`reconcile`, state `reconciling`) **before** calling `commit_and_push_phase5_writes`,
   which then sees a clean tree and only pushes HEAD (`merge_cleanup.py:2319-2347`; the shared
   helper is not changed). A writer run that changes nothing records origin's tip as `reconcile`
   and skips the push. On resume, a recorded `reconcile` already contained in
   `origin/<integration>` skips the writer and the push and goes to step 10, so a lost
   acknowledgement never replays the writer against changed GitHub state (the writer is not
   idempotent under `--pr`: `wave_reconcile.py:2865,2980-3016`); a recorded `reconcile` not on
   origin means push two never landed, and the writer runs again from origin's tip. **Batch issue.** Before calling `batch_record.create`, the receipt records `issue_intent`. On
   resume, a batch with no saved issue and a recorded intent does not guess: it exits 3 naming the
   batch file and the expected issue title, and the operator records the issue number in the batch
   file (or clears `issue_intent` in the receipt when no issue exists) before re-running. No
   title lookup, so no truncated list or suffix collision can pick the wrong issue. The shared
   writer is unchanged.
10. **Sweep.** Mark reconcile ok, recompute sweep inputs against the landing clone (which holds
    the landed and reconciled `origin/<integration>`, unlike the operator's primary) with
    `batch_record.finalize_sweep_inputs(batch, clone, ...)`, update the batch issue, and end as
    the direct path does for a QA-pending batch: exit 4 with the `--record-sweep <file> --batch
    <id>` line, the sweep command, and the hand-off to the separate post-merge regression review
    (SKILL.md drive loop step 7) over `base..<reconcile commit>`. When that sweep command is a
    local one, the landing clone is kept (the command clones it); otherwise the workdir is
    removed. Exit 0 only when the policy owes no sweep.

**Resume.** The landing receipt is one JSON file per integration branch beside the existing
attempt records (`.tick/merge-cleanup/<owner>-<repo>/local-<integration>.json`): base,
candidate, order, pins, per-PR merge commits, state (`pushing` → `pushed` → `reconciling` → `reconciled`), the reconcile SHA, the issue intent and the
batch path. A run whose `--prs` numbers match an unfinished receipt resumes: fresh clone of
origin; candidate on `origin/<integration>` → steps 8-10 with no merge; candidate absent and
state `pushing` → the push never landed, so the receipt is dropped and the run starts fresh;
candidate absent in any later state → exit 3 (history changed; investigate). The receipt is
consulted before any open-PR selection, and an inline `N@sha` that differs from the receipt's
pin refuses. An unfinished receipt for a different set refuses (exit 2) and names it. A same-set
re-run after `reconciled` reloads the recorded batch without cloning or pushing: QA still pending
→ exit 4 with the same `--record-sweep <file> --batch <id>` line, sweep command and review hand-off;
a verdict covers every member → "already landed and reconciled", exit 0; the batch file missing or
unreadable → exit 3 naming it. A different set replaces a `reconciled` receipt.

**Exit codes** (as `--build`): 0 done with no sweep owed; 4 landed and reconciled, QA pending;
2 refused with nothing pushed; 3 needs attention after or around the push (prints the recovery:
the same command, which resumes).

**Changes from final QA round 1** (`relay-system/2026-12-21/gh1383-local-final-qa.md`):

- After the suite and before the push, the per-member approval and check vetoes run again, and so
  does the closing-keyword consent on each member's live title and body (they can change during the
  suite).
- A finished receipt counts only when its batch record holds this landing: the same members at their
  recorded merge commits, reconciled, an issue, and sweep inputs. Otherwise the run stops with 3.
- A failed issue create or update stops with 3. The receipt's `reconciled` state is written last,
  after the sweep inputs and the issue update, and a failed write stops with 3, so every earlier stop
  resumes through the same steps without replaying the writer.
- The landing clone is cloned with `-b development` and put at origin's tip before any
  branch-dependent read (Jog rows, policy, sweep), including when a published reconcile commit is
  reused.
- The project default (`default_landing_plan: local`) refuses the same options as the explicit flag.
- A failed `git status` is a stop, never "clean". The reconcile commit must leave a clean tree at a
  readable HEAD before its SHA is saved.
- Local mode requires the clone's own `utils/py/wave_reconcile.py` and `utils/pdda/pdda.sh`; the
  primary's copies are never used.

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
   keeps the hook as the enforcing gate. On the merge push the hook either reuses that receipt
   (full route) or runs its own narrower docs/tier-2 gate, so the full suite runs once there. The
   reconcile push is a new SHA with no receipt: its paths (ledger + `PROJECT/` docs) classify
   `docs` with `utils/ci-route.sh`, so the hook runs the documentation gate; if the classifier
   fails or the writer touches a code path, the hook falls back to the full gate, and that is the
   hook's decision, never bypassed. The smoke counts the actual gate invocations on both pushes.

### Smallest affected surface

- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`: `local` in the `--landing-plan`
  choices; parser validation; `default_landing_plan` in `resolve_merge_policy`; one dispatch line
  beside `--build`; new `run_local_landing` (+ two small private helpers for the receipt and the
  full gate); `run_local_wave_reconcile` accepts a list of PR numbers (an int keeps today's
  argv). `land_via_local_merge`, the direct loop and `run_group_build` are not edited.
- `skills/2-daily/merge-cleanup/SKILL.md`: the landing-decision bullets, the policy key paragraph,
  one CLI example. The capability-table option list is unchanged (no new flag).
- `test/gh534_phase_b_tests.py`: one new test class on the existing `LedgerFixture`.
- `TESTS-RESULTS/2026-12-21+GH-1383/`: smoke receipt.

### Acceptance (red control for each in the existing phase-b suite, GH-831: no new suite)

| # | Check | Observed artifact |
|---|---|---|
| A1 | Two PRs that each park a new roadmap row (ledger-only conflict) land with exactly one merge push and one reconcile push | origin `development` first-parent chain = base → merge #1 → merge #2 → reconcile; each merge's `^2` is its pin; both PRs MERGED with `mergeCommit` = their merge; a fresh clone of origin lists both rows; the reconcile writer called once with both PRs while GitHub reads both MERGED; pushes to `development` observed through `_net_git` = 2 and origin's ref moved exactly twice; the stub suite ran once, on the candidate; exit 4 |
| A2 | A non-ledger conflict (a) in a code file and (b) in `CHANGELOG.md` alone stops with nothing pushed | origin `development` unchanged; message names the PR and the file; B1 not called for (b); exit 2 |
| A3 | (a) `development` and (b) a PR head moving after the fold and before the push stop with nothing pushed | (a) origin tip is the other writer's commit, "frozen base" diagnostic; (b) "head moved" diagnostic, origin unchanged; PRs still OPEN; exit 2 |
| A4 | A failing full suite stops with nothing pushed | the stub suite ran (its log shows the candidate) and exited 1; "full suite failed" diagnostic; origin unchanged; exit 2 |
| A5 | Interrupt after the merge push (confirmation withheld → exit 3), then re-run: reconcile finishes without a second merge; later runs report the pending QA, then done | run 2 makes no merge commit and no merge push, one reconcile push, one batch record and one batch issue across both runs; run 3 exits 4 with the same batch id, no clone, no push; after `--record-sweep` covers it, run 4 exits 0 "already landed". Variant (lost acknowledgement): the receipt is set back to `reconciling` after push two and the stub issue state changed, then the run repeated: the writer recorder is not called, no third push, origin moved twice in total, QA still pending. Variant (issue intent): intent recorded, the stub issue created, the batch saved without it: the resume exits 3 naming the batch file, with no `gh issue create` or `gh issue edit`. Variant (SHA persisted before push): the `_net_git` wrapper asserts at push two's entry that the receipt already holds `reconciling` and HEAD's SHA, so moving the save after the push turns it red; an injected push failure leaves `reconciling` with an unpublished SHA, and the re-run runs the writer again from origin's tip and publishes once. Variant (no change): a recorder that writes nothing yields no reconcile commit and no push two |
| A6 | `direct` and `group` unchanged | regression coverage, not a red control: the whole existing gh436 + gh534 phase A/B/C suites pass |
| A7 | Policy key: `default_landing_plan` accepted (`direct`/`local`), other values and non-strings refused; default `local` routes a plain 2-PR execute to local; explicit `--landing-plan direct` wins | resolver checks on a temp policy file; one fixture run with the policy file written into the primary (local: merge commits with `^2` = pins and no `gh pr merge`); with `direct`: `gh pr merge` calls |
| A9 | Folded Jog check | a member that adds an open Jog row for a member issue stops before publication ("Jog rows"); an unreadable Jog read stops too; origin unchanged; exit 2 |
| A8 | A squash project (also with `--strategy merge`), `--integration-branch main`, `MERGE_CLEANUP_USE_HOSTED=1`, a primary missing one Forge gate file, and an origin slug other than `HiQS-Labs/XYZ-forge` (a fork with all three files) are refused before any clone | the specific diagnostic each; zero `git clone` calls through `_net_git`; origin unchanged; exit 2. The slug check accepts the canonical SSH and HTTPS URL forms |

Red controls: A1-A5 and A7-A8 fail on the base commit, which has no `local` choice and no policy
key. The A2-A4 and A8 checks assert the specific diagnostic and the stage reached (a clone count,
a suite-log entry), not just exit 2 and an unchanged origin, so argparse's own exit 2 on the base
does not satisfy them. For the local cases the fixture seeds origin, before the primary is cloned,
with `.merge-cleanup.json` `{"preserve_commit_history": true}`, `.xyz/` in `.gitignore` and stubs of the three Forge gate files: `validate.sh` (logs the SHA it
ran on and whether `XYZ_SKIP_PREPUSH` was set; writes the exact-commit receipt; exits 1, or writes
no receipt, when the test asks), `githooks/install.sh`, and `utils/py/gate_receipt.py check`; A8
deletes one from the primary. The test patches the origin-slug lookup to `HiQS-Labs/XYZ-forge`
(the fixture's origin is a bare path) and A8 patches it to a fork. PR heads are fetched by
`pull/N/head` with the existing branch-name fallback, which is what a bare fixture origin serves;
the stub GitHub runs with `infer_merged` so a member reads MERGED once its pin is on origin.
Named controls: a suite run that writes no receipt stops before push one ("no full-gate
receipt"); a run started with `XYZ_SKIP_PREPUSH=1` records, through the `_net_git` wrapper, that
the variable is absent from `os.environ` at both pushes (including push two on a resume) and
present again after return, so restoring it early turns the check red. The smoke applies the
same slug substitution to its bare origin.
Steps 6-7 run for real. The real
hook stays stubbed in this fixture as in every phase-b test, and the real `wave_reconcile.py` is
not in the fixture: the tests replace `run_local_wave_reconcile` with a recorder that writes one
file, and the smoke exercises the real writer and the real hook.

### Verification

Focused: `python3 test/gh534_phase_b_tests.py`, `python3 test/gh436-merge-cleanup.py`,
`python3 test/gh534_phase_a_tests.py`, `python3 test/gh534_phase_c_tests.py`. Final: the classified
gate on the approved commit from a disposable push clone (full `validate.sh` via the hook).
Smoke (GH-1088), recorded under `TESTS-RESULTS/2026-12-21+GH-1383/`: main path = a disposable bare
"origin" made from this branch's Forge tree with two ledger-conflicting PR branches, run end to
end against the phase-b stub GitHub with the real installed pre-push hook and the real
`wave_reconcile.py`, recording push count, which gate the hook ran on each push, and elapsed time
per phase; adjacent path = re-run of the same command after completion (and after an interrupted
confirmation) shows resume without a second merge. If the real writer cannot run against the stub
GitHub, the smoke says so and records what it did instead; it is not counted as covering the
writer. The first real Forge batch (the spec's rubric run, push count and time per phase) is the
operator's, after merge.

### Risks

- GitHub reporting `mergeCommit` differently for a batch push → exit 3 after a real push; the
  re-run re-confirms, and the record shows which PR. Observed behavior on 2026-12-21 matches.
- The reconcile push is a second hook run; its ledger + docs diff routes `docs`. A writer change that touches code would make the hook run the full gate there; that is the hook's call (decision 2).
- PR #1960 / #1968 rebase: edits avoid their hunks (#1968 touches the argparse lines around
  `--record-sweep`/`--publish` and `record_sweep`); the only shared neighborhood is the
  `--landing-plan` argument line, separated from #1968's insertion by one unchanged line.

### Rating

Row `rmi-01M6YJHCF8FA1XNSHKYX6J1KC8` keeps `rated 80/65/85/80`. This slice is the umbrella's
unmet coalescing criterion; no new evidence changes severity or priority, appeal is a prior
recorded value, and no operator override exists.

## Merge evidence

- PR #1989 merged 2026-12-24 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
