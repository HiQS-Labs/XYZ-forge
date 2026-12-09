---
gh_issue: 1894
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1894
title: "merge-cleanup: propose logical landing groups from the open PR queue, and build an approved group into one aggregate PR (opt-in)"
status: Proposed (1-INBOX — not yet active)
created: 2026-12-08
updated: 2026-12-08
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
| Issue filed, recon done, plan drafted at base `76d07bbd1`. | Plan QA (Codex relay). |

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

- New flag. Refused with `--execute`, `--prs`, `--landing-plan`, `--build` and the other modes
  (parser error). Writes nothing: no selection file, batch, issue, comment, branch or ledger row.
- In `main()`, dispatched after the policy is read: fetch open PRs (`fetch_open_prs_with_retry`),
  keep non-draft, same-repo PRs based on `--integration-branch` with no hold label (`hold_label`),
  sort with `toposort_prs`, then call `build_landing_forecast(..., propose=True)`.
- `build_landing_forecast` passes `propose=True` and each PR's touched files through to
  `ledger_merge.landing_forecast`, which then also calls a new pure-ish
  `ledger_merge.propose_groups(clone, base_sha, order, prs, pairs, files, hard_deps, allowed, timeout)`:
  1. Coupling edges: hard dependencies between queue members, and shared touched files **excluding**
     the B1 path set (`allowed`) and the forecast's excluded set.
  2. Connected components in sequence order.
  3. Within a component, a member is **held** (with its reason) when it is `unknown`, conflicts alone
     with the base, or is in a conflicting pair with another member; a member that hard-depends on a
     held member is held too ("waits for #N").
  4. The rest are folded in order with the existing `_fold`; on a fold conflict the stopping member
     is held and the fold reruns, until clean.
  5. Two or more survivors → a **group** with its reason (shared files, dependencies); one → **direct**.
- A forecast that is incomplete (any `unknown` fetch or pair) proposes no groups: it prints why.
- Output (`format_group_proposals`): per group, its members with heads, the reason, and the exact
  next commands — the pinning dry run (`--prs a,b`) and the build
  (`--prs a@sha,b@sha --landing-plan group --landing-reason "..." --build --closes <set> --execute`),
  with a note that `--build` needs the project opt-in. Then direct PRs and held PRs with reasons.

### 2. Build an approved group (opt-in): `--build`

- New flags `--build` and optional `--group-name SLUG` (`[a-z0-9][a-z0-9._-]{0,60}`; default
  `<integration>-<yyyymmdd>-pr<first>-pr<last>`). `--build` requires `--landing-plan group` and
  `--execute` (parser error otherwise).
- New policy key `"group_build": true` (JSON boolean) in `resolve_merge_policy`; absent or `false`
  → `--build` refuses with exit 2 naming the key, before any clone or write.
- The group checkpoint now also runs for a **2-PR** queue when `--build` is set (today it needs 3+).
- After the existing per-member `closing_keyword_refusal` checks and **before** the batch record is
  created, a new `build_group_candidate()`:
  1. Makes a disposable full clone under a `merge-cleanup-group-` temp folder, wires its gate with
     `gate_unwired_reason(clone, install=True)`; any wiring failure refuses (no push without a
     proven gate, including `--standalone`).
  2. Refuses if `refs/heads/group/<slug>` already exists on origin (`ls-remote`).
  3. Freezes `origin/<integration>`, checks out `group/<slug>` there.
  4. For each member in sequence: fetches `pull/N/head`, refuses unless it equals the pin, and
     `git merge --no-ff -m "Merge PR #N: <title>"`; a conflict aborts and refuses, naming the paths.
  5. Re-reads every member live (`refresh_pr`): open, not draft, head equals pin, base is the
     integration branch; otherwise refuses.
  6. Runs `run_check_closers(clone, "<frozen>..<candidate>", pins, args.closes)`; nonzero refuses.
  7. Forge only (when `utils/py/gate_receipt.py` exists in the clone): books a manual attempt with
     `attempt-start --repo <clone> --accounting-root <primary> --task GH-group-<slug> --env`,
     checks exit status and output, and passes the context to the push.
  8. Pushes `HEAD:refs/heads/group/<slug>` with a creation-only lease
     (`--force-with-lease=refs/heads/group/<slug>:`) through the clone's pre-push gate, with the
     gate timeout; never `--no-verify` or `XYZ_SKIP_PREPUSH`. Finishes the attempt
     (`completed` after a successful push, `failed` otherwise).
  9. Opens one PR (`gh pr create --base <integration> --head group/<slug>`) titled
     `Group landing: #a, #b[, …]`, whose body lists members with pinned heads and titles, says to
     land it with a merge commit so the members read merged, and carries `Closes <issue>` for each
     identity in the operator-confirmed `--closes` set.
  10. Removes the clone on success; keeps it, and names it, on any refusal after cloning.
- On success the existing batch record and `merge-batch` issue are written as today, plus the
  aggregate PR URL and branch in the record and log; exit 0. On any refusal: exit 2, nothing recorded.
- Without `--build`, `--landing-plan group` behaves exactly as today.

### 3. Docs

- `SKILL.md`: a short section under the GH-1066 grouping guidance for `--propose-groups` and
  `--build`, the opt-in key, and that the build grants only what the opt-in grants (no retargeting,
  no merge). Add both flags and the key to the CLI options list the parity guard reads, and to the
  Project merge policy section. `STANDALONE.md`: one line (build needs a proven gate hook).

## Acceptance (from the issue, verbatim)

- [ ] The proposal flag prints at least one group for a queue whose members share files and fold clean, and puts a PR that conflicts in the fold in its own group or a hold list with the reason.
- [ ] The proposal flag writes nothing: no branch, PR, issue, comment, selection file or ledger row.
- [ ] Without the `.merge-cleanup.json` opt-in, `--build` refuses with a message naming the key, and nothing is pushed or opened.
- [ ] With the opt-in, `--build` on an approved group produces one pushed `group/<topic>` branch whose tree equals the sequential fold of the pinned member heads on the integration head, and one aggregate PR that names every member.
- [ ] `--build` refuses when any member's live head differs from its pin, or the fold conflicts, before pushing anything.
- [ ] The existing pre-push gate runs on the push; no bypass flag is used.
- [ ] Existing direct landing, `--landing-plan group` without `--build`, and the forecast output are unchanged.

## Verification (no new tests, GH-831)

- **Existing suites:** `test/gh436-merge-cleanup.py`, `test/gh534_phase_c_tests.py` (parity guard),
  `test/gh645-merge-cleanup-xyz-tools.sh`, and the forecast suites that exercise
  `ledger_merge.landing_forecast` — all must stay green unchanged (proves "existing behavior unchanged").
  An existing fixture may be extended only if a suite already covers the touched function.
- **Manual smoke, `TESTS-RESULTS/2026-12-08+GH-1894/`** (script + output + provenance), in a temp dir
  with a local bare origin and the existing `MERGE_CLEANUP_GH_BIN` stub pattern:
  - A. proposals: PRs X, Y share `src/a.txt` and fold clean, Z conflicts with Y → one group {X,Y},
    Z held with its reason; all PRs also touch `releases.sql`/`CHANGELOG.md` and are not merged into
    one group by that. Red control: the old script has no `--propose-groups` (argparse error).
  - B. proposals write nothing: tree, refs, `.tick/` and the stub's call log are unchanged
    (no `gh` write verbs).
  - C. `--build` without the key → exit 2 naming `group_build`; origin has no `group/*` ref, stub
    logged no `pr create`.
  - D. with the key → origin has `group/<slug>`; its tree equals a `merge-tree` fold of the pins on
    the base; the stub received one `pr create` naming every member; the push went through the
    installed pre-push hook (hook log line present).
  - E. a member's live head moved (stub returns a new head) → refusal before push; no ref on origin.
  - F. a conflicting member → refusal naming the path; no ref on origin.
  - G. adjacent path: a re-run of D with the same slug → refused because the branch exists.
- **Main real path (read-only):** `--propose-groups` against the live `HiQS-Labs/XYZ-forge` queue.

## Risks and rollback

- A proposal is advice; the build re-verifies pins live and folds again, so a stale proposal cannot
  push a different tree.
- The policy key is new: an older harness refuses a `.merge-cleanup.json` that carries it (the same
  rule as `qualification`); consumers opt in only after re-vendoring.
- Rollback: revert the PR; no data shape or ledger schema changes.
