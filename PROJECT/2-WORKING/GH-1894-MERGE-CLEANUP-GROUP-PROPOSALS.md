---
gh_issue: 1894
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1894
title: "merge-cleanup: propose logical landing groups from the open PR queue, and build an approved group into one aggregate PR (opt-in)"
status: Active (2-WORKING)
created: 2026-12-08
updated: 2026-12-09
owner: claude
doc_type: feature
complexity: 3
risk: 3
effort: 3
phases: 1
non_goals:
  - Auto-merge the aggregate PR (merging stays the operator's act)
  - Change required checks, branch protection, workflows, or the B1 ledger repair rules
  - New test suites or registry entries (GH-831)
  - Semantic (code-meaning) clustering beyond deterministic signals
goal: >
  merge-cleanup proposes which open PRs can be reviewed and landed together, and, where a project
  opts in, builds an approved group into one gated aggregate PR, so the operator reviews one PR per
  group instead of one per member.
---

# GH-1894: merge-cleanup group proposals and opt-in group build

## Status

| What was just completed | What's next |
|---|---|
| Implemented; final QA by Gemini 4 Neon (High) approved; PR review by Codex `gpt-6.2-astra` remediated in `3a2bfcce2` (six suites green, smoke 52/52 on that commit). | Merge PR #1899. |

## Rating (2026-12-08)

`rated 55/35/50/30` (pri/sev/appeal/effort).

- **Severity 35:** operator review time and landing latency; no data loss or broken behavior.
- **Priority 55:** the operator asked for it directly to cut PRs waiting for review. Evidence: of at
  least 200 PRs merged in the 30 days to 2026-12-08, 45 waited over 24 h and 18 over 72 h from open
  to merge (median 4.4 h); 30 `merge-batch` issues in the same window. Trend: unknown (one window
  measured; open-to-merge time also includes CI and repair).
- **Appeal 50:** neutral; no operator score given.
- **Effort 30:** two features in a 4,171-line script plus a pure function in `ledger_merge.py`.

## Observed system (recon at `76d07bbd1`)

- **PR discovery** — `toposort_prs.fetch_open_prs` (`toposort_prs.py:30`) lists open PRs with
  `files`, `headRefOid`, `baseRefName`, `isDraft`, `labels`. `toposort_prs()` (`toposort_prs.py:85`)
  sets `_hard_deps` (body annotations, stacked bases) and `_soft_deps` (shared files).
- **Landing forecast** — `build_landing_forecast()` (`merge_cleanup.py:926`) owns one no-checkout
  clone, freezes `origin/<integration>`, fetches each `pull/N/head` and verifies it against the pin,
  then calls `ledger_merge.landing_forecast()` (`ledger_merge.py:839`): each PR alone, every pair,
  and a cumulative `_fold()` (`ledger_merge.py:769`) via `git merge-tree`; `_conflict_hubs()`
  (`ledger_merge.py:805`). Advisory only; failure is `unknown`, never clean.
- **Ledger paths** — `ledger_repair_paths()` (`ledger_merge.py:551`) is the B1 path set
  (`releases.db`, `releases.sql`, `LEADERBOARD.md`, `CHANGELOG.md`, …). Most PRs touch these, so a
  shared-file signal that includes them would couple every PR into one group.
- **Group plan** — `--landing-plan group --execute` (`merge_cleanup.py:3567-3603`) runs only for
  3+ pinned PRs inside the `merging` path: it checks every member's commits with
  `closing_keyword_refusal()`, records the decision in a batch record and `merge-batch` issue,
  prints a hand checklist (freeze, fold, `--check-closers`, single landing PR), and exits 0.
- **Policy** — `resolve_merge_policy()` (`merge_cleanup.py:573`) accepts only
  `preserve_commit_history` and `qualification`; an unknown key fails closed.
- **Gated pushes** — clones this tool makes get `gate_unwired_reason(clone, install=True)`
  (`merge_cleanup.py:1201`); pushes carry an `XYZ_ATTEMPT_CONTEXT`, which the pre-push hook checks
  through `gate_receipt.attempt_admission()` (`utils/py/gate_receipt.py:91`). A task branch push with
  no context is refused ("task qualification has no attempt reservation"). The manual lane writer is
  `gate_receipt.py attempt-start/attempt-finish`.
- **Closers** — `run_check_closers()` (`merge_cleanup.py:1581`) is the read-only closing-keyword
  check over `BASE..CANDIDATE`, documented for use in a disposable group clone.

## Triangulate

`reversible x crossing -> recon-lite + falsify`. Pushing a branch and opening a PR are undoable,
but they are outward-facing writes and the policy file is a contract vendored copies read.

- Falsified belief: "shared files are a usable coupling signal as-is" — dead: the ledger files are
  touched by most PRs, so they are excluded from the coupling signal (B1 path set).
- Survived: "member PRs read MERGED when the aggregate lands with a merge commit": GitHub marks a PR
  merged when its head commit becomes reachable from its base. Forge opts into merge commits
  (`preserve_commit_history`). Under squash/rebase the members stay open; the aggregate PR body says so.
- Step 0b: a hand checklist already exists and is the status quo; the request is to automate it.

## Preflight bet

- **Outcome:** fewer PRs waiting for operator review; one review per coherent group.
- **Smallest bet:** a read-only proposal flag built on the forecast already computed, and an opt-in
  build that automates the existing checklist's steps 1–4 for an approved, pinned group.
- **Not built:** auto-merge, semantic clustering, staging branches with retargeting, a queue daemon.
- **Alternative rejected:** GitHub stacked PRs (#1691: deferred; does not reduce review count for
  independent PRs). Hand checklist only (status quo; the backlog persists).
- **Rollback:** both features are new flags; the build is off unless `.merge-cleanup.json` opts in.
  A built group is undone by closing the aggregate PR and deleting `group/<slug>`.

## Plan

### 1. Group proposals (read-only): `--propose-groups`

- New flag. Exclusive: refused (parser error) with `--execute`, `--prs`, `--landing-plan`, `--build`,
  `--resume`, `--batch`, `--reconcile-pr`, `--record-sweep`, `--scan-only`, `--prs-only`,
  `--teardown-only`, `--retire-published-pr`, `--check-closers`, `--marker`, `--show-merge-policy` (R3). Writes nothing: no
  selection file, batch, issue, comment, branch or ledger row. It reads only (`gh pr list`, git fetch
  into its own temp clone).
- In `main()`, dispatched right after the policy is read and returns from there.
- **Eligibility keeps dependencies visible (R1 F1).** All open PRs are sorted with `toposort_prs`
  first (so a dependency on any open PR stays an edge), then the eligible set is non-draft,
  same-repo, based on `--integration-branch`, no hold label (`hold_label`). The proposal queue is
  `effective_sequence(open_prs, eligible, integration)` (`merge_cleanup.py:917`), the same
  `deferred_closure` rule Phase 4 and the forecast use, so a PR that hard-depends on an ineligible
  open PR (draft, held, off-integration stacked base) is listed as **waiting** with that reason and
  is never grouped. The build later checks the same rule.
- `build_landing_forecast(..., propose=True)` passes each PR's touched files through to
  `ledger_merge.landing_forecast`, which then calls a new `ledger_merge.propose_groups(clone,
  base_sha, order, prs, pairs, files, hard_deps, allowed, timeout)`, reusing the forecast's own clone,
  frozen base, per-PR `alone` results and `pairs`:
  1. If the forecast is incomplete (any member or pair `unknown`), it proposes **no groups** and
     says why (the forecast's own incomplete reason).
  2. **Coupling edges:** hard dependencies between queue members, and shared touched files excluding
     the B1 path set and `B1_EXCLUDED` (so ledger/changelog files alone never couple PRs).
  3. Connected components in sequence order.
  4. **Holds reuse the existing hub rule (R1 F1).** Per component, `_conflict_hubs(component, prs,
     component_pairs, hard_deps)` picks the members to set aside (those conflicting with the base,
     then the greedy one-endpoint picks; hard dependents of a set-aside member wait). X/Y clean with
     a Y/Z conflict therefore keeps a two-member clean set and holds one endpoint, exactly as the
     forecast's hub logic does today.
  5. The clean set is folded with `_fold`. A group is emitted only when **every** step reads `clean`.
     A `conflict` step holds that member, re-applies the hard-dependent closure, and folds again; an
     `unknown` step marks the component **incomplete** (no group, reason printed).
  6. After holds, the remaining members are re-split into connected components (a removed bridge can
     split them). **Each final part is folded again on its own, in its own sequence order (R2 F1);**
     a part with 2+ members whose own fold is all-clean is a **group**; a single member is
     **direct**; a part whose own fold is not all-clean goes back through step 5.
- Output (`format_group_proposals`): the frozen base SHA; per group its members with pinned heads,
  the coupling reason (shared files / dependency), and the exact next commands — the pinning dry run
  `--prs a,b` and the build `--prs a@sha,b@sha --landing-plan group --landing-reason "<why>" --build
  --closes <confirmed set> --execute`, with a note that `--build` needs the project opt-in. Then
  direct, held (with conflict paths) and waiting PRs, each with its reason.

### 2. Build an approved group (opt-in): `--build`

**Dispatch (R1 F3).** `--build` is a separate mode with its own exclusive path:
- Requires `--landing-plan group`, a non-empty `--landing-reason`, `--execute`, `--prs` with 2+
  entries and `--closes`. Optional `--group-name SLUG` (`[a-z0-9][a-z0-9._-]{0,60}`; default
  `<integration>-<yyyymmdd>-pr<first>-pr<last>`), the branch being `group/<slug>`. Refused (parser error) with `--resume`, `--batch`, `--reconcile-pr`,
  `--record-sweep`, `--scan-only`, `--prs-only`, `--teardown-only`, `--retire-published-pr`,
  `--check-closers`, `--propose-groups`, `--show-merge-policy` (R3), `--standalone` (a standalone repo
  has no proven gate or local bookkeeping contract for this; out of scope) and `--allow-unready-primary`.
- Dispatched right after the policy is read, before Phase 0, the early checkpoint or any batch logic,
  and it always returns from the build path (success, partial or refusal); it never falls through to
  ordinary merges. The existing 3+ PR checkpoint and `--landing-plan group` without `--build` are
  untouched.
- **Policy opt-in (R1 F7).** New key `"group_build"` in `resolve_merge_policy`, a strict JSON boolean
  like `preserve_commit_history` (`"false"` as a string fails closed). Absent or `false` → exit 2
  naming the key, before any clone or network write.
- **Pins.** Uses the existing pin verification (`verify_selection`) against live open PRs, so a bare
  `N` needs the dry run's pin and `N@sha` carries its own.
- **Dependency closure on the exact selection (R2 F1).** All open PRs are sorted with `toposort_prs`;
  then `effective_sequence(open_prs, listed, integration)` is applied to the **listed** set. Any listed
  PR it defers (it hard-depends on an open PR that is not listed, or on an ineligible one) refuses
  the build with exit 2 naming the prerequisite; so do a listed draft, held, cross-repository or
  off-integration PR. The group needs 2+ members. The build folds in that sequence.

**`build_group_candidate()`**, in a disposable full clone (setup and identity config as
`prepare_landing_clone`, `merge_cleanup.py:1254-1275`):
1. **Strict gate (R1 F2).** The clone must contain `githooks/install.sh`; it is run and `--check`ed.
   No vendored-host exemption applies to the build (a host without an installer → refuse). The child
   environment for every git push drops `XYZ_SKIP_PREPUSH`, as `land_via_local_merge` does
   (`merge_cleanup.py:1406-1414`), and the wiring check is repeated immediately before the push.
2. Freezes `origin/<integration>` (the frozen base), fetches each `pull/N/head` into the clone and
   refuses unless it equals the pin.
3. **Closers in the clone (R1 F3).** Runs the existing per-member `closing_keyword_refusal` against the
   frozen base inside the clone (where the pinned objects exist), then after the fold
   `run_check_closers(clone, "<frozen>..<candidate>", pins, args.closes)`; any refusal → exit 2.
4. Checks out `group/<slug>` at the frozen base and merges each member in sequence with
   `git merge --no-ff -m "Merge PR #N into group/<slug>" <pin>` (number only: a later title edit
   cannot change the SHA), with fixed author/committer identity and date (`merge-cleanup`, the
   frozen base's committer date), so the same base, slug and ordered pins always give the same
   candidate SHA (a recovery takes base and order from the receipt). A conflict aborts and refuses, naming the paths.
   **Publication receipt (R3 F4, F9).** Right after a confirmed publication (step 7 read-back at the
   candidate) and before the PR step, the build writes one local receipt under the existing per-repo
   state folder, `<primary>/.tick/merge-cleanup/<owner>-<repo>/group-<slug>.json`: ref, candidate SHA,
   frozen base, member pins **in fold order**, the attempt reservation id, and the push read-back.
   Only a run that pushed through the gate writes it. The printed recovery command is the same
   command with the resolved `--group-name <slug>` (so a date rollover cannot change the name).
5. **Live veto immediately before publication (R1 F3, R2 F1).** Re-lists open PRs
   (`fetch_open_prs_with_retry`, which carries `isCrossRepository`, labels and body) and repeats the
   dependency-closure check above on that live data, plus for every member: open, not draft, head
   equals pin, base is the integration branch, no hold label, same repository. On a fresh build the
   live sequence must equal the folded sequence. On a recovery the fold order is the receipt's, and
   the check is instead that every **current** hard dependency between members precedes its
   dependent in that recorded order (R4 F4): a removed edge or a changed tie-break passes, a reversed
   edge refuses. Any failure (including a dependency newly added to a member's body) → exit 2 on a
   fresh build, exit 3 on a recovery naming the published ref, SHA and the violated prerequisite.
6. **Existing state (R1 F4, R3 F4/F9).** `ls-remote origin refs/heads/group/<slug>`:
   - absent → publish (step 7);
   - present, and a receipt for this slug exists whose SHA equals the remote SHA → **recovery**: the
     build rebuilds onto the receipt's base in the receipt's order (not a recomputed order), requires
     the result to equal that SHA, and requires the receipt's pins to equal `--prs`; the live member
     and closure checks of step 5 still run. Then it skips the push and goes to step 8. If a member is
     now ineligible, exit 3 reporting the original ref and SHA and the reason no PR can be opened;
   - present with no receipt, or a receipt whose SHA differs → exit 3 ("branch exists without this
     tool's publication receipt" / "with different content"), naming the ref and SHA; nothing written.
     A branch never qualified by this tool is never turned into a PR;
7. **Publish.** Forge (when `utils/py/gate_receipt.py` exists in the clone): book a manual attempt
   with `attempt-start --repo <clone> --accounting-root <primary> --task GH-group-<slug>` in its JSON
   mode (no `--env`), require exit 0 and a JSON object with `kind: manual`, `id` and `record`, and
   pass that JSON as `XYZ_ATTEMPT_CONTEXT` to both the push and `attempt-finish` (R2 F2). Push
   `HEAD:refs/heads/group/<slug>` with the creation-only lease `--force-with-lease=refs/heads/group/<slug>:`
   through the clone's pre-push gate, gate timeout. Whatever the exit, read the ref back: at the
   candidate **and** push exit 0 → published (only this case writes the receipt, R4 F9); at the
   candidate but push exit nonzero → exit 3 "matching ref without a successful gated push" (no
   receipt, no PR); absent → not published; at another SHA → unexpected remote state; unreadable →
   publication unknown. Finish the attempt (`completed` when published, else `failed`)
   and check its exit status.
8. **PR.** Look for an open PR with head `group/<slug>` and base `<integration>` in the same repo
   (`gh pr list --head`). If one exists at the candidate head, reuse it. Otherwise `gh pr create`,
   then read back with `gh pr list --head` whatever the exit. Success requires an open PR in the same
   repo with that head, that base and head SHA equal to the candidate.
9. **Outcomes (R2 F4).**
   - **exit 0, delivered:** branch at the candidate and a verified PR. Prints branch, candidate SHA,
     frozen base, PR URL; removes the clone.
   - **exit 2, confirmed not published:** a refusal before any push, or a push whose read-back shows
     the ref absent. Nothing pushed or opened; a retained clone is named.
   - **exit 3, needs attention:** the branch is published but the PR is not verified; or the
     publication is unknown (ref unreadable); or the ref holds an unexpected SHA. Prints the observed
     remote state, the retained clone and the recovery command from step 4.
   - A failed `attempt-finish` is printed with the reservation id, the finish command to run and the
     observed remote state, and turns an otherwise successful run into exit 3 (bookkeeping incomplete).
- **No batch record (R1 F4).** The build writes no batch record or `merge-batch` issue: the aggregate
  PR is the record, and the operator lands it later as an ordinary single PR
  (`merge_cleanup.py --prs <aggregate>`). So `--resume` can never adopt member PRs as an unbuilt
  queue, and the existing group checklist path is unchanged.
- **Frozen base, not live tip (R1 F5).** The group ref's creation lease protects only `group/<slug>`;
  `<integration>` can move while the gate runs. The output and PR body state the frozen base SHA and
  say that if `<integration>` has moved, GitHub's mergeability on the aggregate PR decides; the
  aggregate is landed (and its checks run) like any PR.
- **Aggregate PR body (R1 F7, R3 F8).** Title `Group landing: #a, #b[, …]`; body lists members by
  number and pinned head only (GitHub renders each `#N` with its title; member titles are not copied,
  so a title like `Fixes #777` cannot become a closing directive), the frozen base, the landing
  reason, and the landing method from the project policy (`resolve_merge_policy()["strategy"]`): with `merge`, members read merged when it lands;
  with `squash` or `rebase`, members stay open and are closed by hand with a link to the aggregate.
  It carries `Closes <owner/repo#N>` for each identity in the **normalized** confirmed set (the
  identities `--closes` resolves to, e.g. `42` → `HiQS-Labs/XYZ-forge#42`); `--closes none` adds no
  closing line (R2 F7). A `--landing-reason` containing a closing keyword (`_CLOSER_RE`,
  `merge_cleanup.py:1443`) refuses with exit 2. The body is composed **before** the push and scanned
  with the same regex: its closing directives must equal the normalized confirmed set exactly, else
  exit 2 before anything is pushed.

### 3. Docs

- `SKILL.md`: a short subsection under the GH-1066 grouping guidance: `--propose-groups` is advice
  and grants no authority; an explicit operator-approved `--build` under the project's
  `group_build: true` authorizes exactly one `group/<slug>` branch and one aggregate PR, nothing
  else (no retargeting, no merge, no member edits). Combined-outcome review applies, and the
  independent sequence review applies to the **authorized batch** as today: a 3+ PR batch split into
  smaller groups keeps one review over the whole batch (R2 F7). Update the Project merge policy section (new key,
  strict boolean, older harnesses reject the key: keep it absent until consumers are re-vendored),
  the small-queue/checklist text, and the CLI options list with `--propose-groups`, `--build`,
  `--group-name`. Capability table: two rows pinned by the manual check
  `TESTS-RESULTS/2026-12-08+GH-1894/`. `STANDALONE.md`: one line (no `--build` in standalone mode).

## Acceptance (from the issue, verbatim)

- [x] The proposal flag prints at least one group for a queue whose members share files and fold clean, and puts a PR that conflicts in the fold in its own group or a hold list with the reason.
- [x] The proposal flag writes nothing: no branch, PR, issue, comment, selection file or ledger row.
- [x] Without the `.merge-cleanup.json` opt-in, `--build` refuses with a message naming the key, and nothing is pushed or opened.
- [x] With the opt-in, `--build` on an approved group produces one pushed `group/<topic>` branch whose tree equals the sequential fold of the pinned member heads on the integration head, and one aggregate PR that names every member.
- [x] `--build` refuses when any member's live head differs from its pin, or the fold conflicts, before pushing anything.
- [x] The existing pre-push gate runs on the push; no bypass flag is used.
- [x] Existing direct landing, `--landing-plan group` without `--build`, and the forecast output are unchanged.

## Verification (no new tests, GH-831)

- **Existing suites, unchanged and green** (compatibility: direct landing, group checklist, forecast,
  policy, parity guard): `python3 test/gh436-merge-cleanup.py`, `python3 test/gh534_phase_c_tests.py`
  (includes the capability/CLI parity guard), `python3 test/gh534_phase_a_tests.py`,
  `python3 test/gh534_phase_b_tests.py`, `bash test/gh645-merge-cleanup-xyz-tools.sh`,
  `bash test/gh674-merge-cleanup-hosted-lookup.sh`; then the full `./validate.sh` once on the approved
  commit (the push hook).
- **Manual smoke, `TESTS-RESULTS/2026-12-08+GH-1894/`** (`smoke.sh`, `smoke-output.txt`, `README.md`,
  `provenance.jsonl`), run in disposable clones. Fixture: a local bare origin with `refs/pull/N/head`
  refs, a task clone of this branch as the harness, and a `gh` stub via `MERGE_CLEANUP_GH_BIN` (the
  pattern `test/gh645-merge-cleanup-xyz-tools.sh` uses) that serves PR JSON and appends every
  invocation to a call log. Every PR also edits `releases.sql` and `CHANGELOG.md` in disjoint hunks.
  Each case records before/after origin refs, primary `git status`, `.tick/` listing and the call log.
  - **A. Proposals.** Sequence X < Y < Z (creation order). X and Y share `src/a.txt` (disjoint hunks)
    and fold clean; Z conflicts with Y on `src/b.txt`; W shares only ledger files with X. Expected:
    exactly one group {X, Y} in that order (the hub rule sets aside the later endpoint Z), Z held with
    the conflict path, W direct (not coupled by ledger files); the group's own fold is all-clean.
    Red control: the base script rejects `--propose-groups` (argparse error).
  - **A2. Waiting.** V hard-depends on a draft PR → listed as waiting, never grouped.
  - **A3. Incomplete.** One PR's `pull/N/head` is missing → no groups, incomplete reason printed.
  - **B. Read-only.** Around A: origin refs, primary status and `.tick/` unchanged; call log has only
    `gh pr list` / `gh pr view`-style reads, zero `create`, `edit`, `comment`, `merge`, `label`.
  - **C. No opt-in.** `--build` without `group_build` → exit 2 naming `group_build`; no `group/*` ref,
    no `pr create` in the log, no new `.tick/merge-cleanup/` batch file. Also `"group_build": "true"`
    (string) → exit 2 (strict boolean).
  - **C2. Dispatch.** `--build` with one PR, with `--resume`, and without `--landing-plan group` each
    exit 2 before any clone (no fetch in the log, no ref, no `pr create`).
  - **C3. Omitted prerequisite.** #12 hard-depends on open #11; `--build --prs 12,13` → exit 2 naming
    #11, before any writer. Variant: the dependency appears in #12's body only at the live re-read →
    exit 2, no ref.
  - **D. Build.** With the opt-in: origin gains `group/<slug>` at the reported SHA; its tree equals an
    independently computed `git merge-tree` fold of the pins on the frozen base and differs from the
    base tree; every pin is an ancestor of it; the log has exactly one `pr create` naming every member
    with `--base <integration> --head group/<slug>`; the reported PR is read back by `pr list --head`.
    The fixture origin is a bare clone of this branch (real `githooks/install.sh`, `githooks/pre-push`,
    `validate.sh`, `utils/py/gate_receipt.py`), with member PRs as docs-only commits, so the push runs
    the real hook, admission (the attempt reservation for the exact group SHA and ref) and the docs
    route. Gate control D-red: one member adds a PROJECT doc that fails the PDDA docs check, and
    `XYZ_SKIP_PREPUSH=1` is inherited → the real hook reaches qualification and fails it; no ref on
    origin, no `pr create`, exit 2, and the hook output shows admission passed for that candidate.
    Admission control: the same push with `XYZ_ATTEMPT_CONTEXT` removed is refused by the hook.
  - **E. Moved head.** The stub reports a new head for one member at the live re-read → exit 2, no ref,
    no `pr create`.
  - **F. Conflicting member.** A pinned member that conflicts in the fold → exit 2 naming the path, no
    ref, no `pr create`.
  - **G. Collision.** `group/<slug>` already on origin at an unrelated SHA → exit 3 naming the ref and
    SHA; the ref SHA and the `pr create` count are unchanged. G2: origin seeded with the exact
    deterministic candidate SHA but no receipt (and a candidate that would fail the gate) → exit 3, no
    `pr create`, no delivery reported.
  - **H. Partial and recovery.** The stub fails `pr create` once (exit 1, no output) after a successful
    push → exit 3 naming the branch, SHA and recovery command. Before re-running, advance the fixture
    `origin/<integration>`, edit a member's title, and remove a dependency line that set the order:
    the printed recovery command rebuilds the identical SHA from the receipt's base and order, skips
    the push and creates the PR once → exit 0. H2: the same partial run, then the dependency is
    **reversed** (`#12 Depends on #11` while the receipt folded #12 first) → exit 3 naming the ref,
    SHA and prerequisite; `pr create` count unchanged.
  - **H3. Rejected push, matching ref.** A fixture hook rejects the push while a separate writer
    installs the identical candidate on origin (the reviewer's R4 probe) → exit 3, no receipt file,
    no `pr create`. Variant: the stub creates the PR
    but returns empty output → the read-back finds it, exit 0, one PR. Variant: the ref is made
    unreadable (`ls-remote` fails in the stub path) → exit 3 "publication unknown".
  - **J. Body closers.** A member titled `Fixes #777`, `--landing-reason "Resolves #888"` → exit 2
    before any push. With a neutral reason and `--closes none` the complete `pr create` body has zero
    closing directives; with `--closes 42` its only directive is `Closes HiQS-Labs/XYZ-forge#42`.
  - **K. Mode overlap.** `--build … --show-merge-policy` and `--propose-groups --show-merge-policy`
    refuse before any writer; `--show-merge-policy` alone prints the same JSON as before.
  - **I. Compatibility.** A two-PR dry run without `--build`, and a 3-PR `--landing-plan group` without
    `--build`, produce the same output (normalised for temp paths and timestamps) as the base script.
    Direct `--execute` and ordinary `--resume` writer paths are covered by the existing suites above
    (`test/gh436-merge-cleanup.py` `TestPhase5EndToEnd`, `test/gh534_phase_c_tests.py`
    `TestGh623Resilience`), unchanged; the build creates no batch record for them to adopt.
- **Main real path (read-only):** `--propose-groups` against the live `HiQS-Labs/XYZ-forge` queue.

## QA record

| Round | Seat and model | Verdict | Record |
|---|---|---|---|
| Plan R1–R3 | Codex `gpt-6.2-sol` (medium effort) via `codex-turn.sh` | changes requested each round, all accepted | `relay-system/2026-12-08/gh1894-plan-qa.md` |
| Plan R4 (final verification) | Codex `gpt-6.2-sol` (medium effort) | FAIL (1 Blocker, 1 Should), fixed; operator approved the revised plan 2026-12-09 | same file |
| Final QA R1 | Gemini 4 Neon (High), `gemini-4-neon-high`, via agy | FAIL (3 Blocker, 4 Should, 1 Nit), all implemented | `relay-system/2026-12-09/gh1894-final-qa.md` |
| Final QA R2 | Gemini 4 Neon (High), `gemini-4-neon-high` | PASS, Approved at `73198d705` | same file |
| PR review (`/review-pr-xyz`, operator-requested) | Codex `gpt-6.2-astra` (medium effort) | Changes Requested (4 Blocker, 4 Should) at `1c793f2ad`; 7 fixed in `3a2bfcce2`, B4 (re-review) declined: one review requested, fixes verified by six suites and smoke 52/52 on `3a2bfcce2` | https://github.com/HiQS-Labs/XYZ-forge/pull/1899#issuecomment-7574938287 |

## Risks and rollback

- A proposal is advice. The build re-verifies pins and dependencies live and folds again onto the
  frozen base (or, on recovery, the base and order in its own publication receipt); it never publishes a tree it did not fold
  and verify in this run.
- The policy key is new: an older harness refuses a `.merge-cleanup.json` that carries it (the same
  rule as `qualification`); consumers opt in only after re-vendoring.
- Rollback: revert the PR; no data shape or ledger schema changes.
