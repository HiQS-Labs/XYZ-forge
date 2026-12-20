## Answer

**Merge PR #1970 without any `WORKTREE-SAFETY.md` or `merge-cleanup` driver change — fix only its text review comments (and one small wording inaccuracy in the route table), do nothing for Case (a) (bare pushed branch), and leave Case (b) (merged PR, remote branch gone) unbuilt until a repo with `delete_branch_on_merge: true` actually needs it.**

---

## Graded Findings (covering Q1–Q4)

### Q1. Sequencing — keep the driver/policy change out of PR #1970
- **[Blocker]** Do **not** bundle any `WORKTREE-SAFETY.md`, `skills/2-daily/merge-cleanup/SKILL.md`, or `merge_cleanup.py`/`scan_clones.py` change into PR #1970.
- **Single deciding factor:** **Gate-tier and review-scope escalation.** PR #1970 is currently a docs-only PR (already approved at `55d87d80c`; head `8e2b95d1d` only touched `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md`) eligible for `utils/pdda/pdda.sh run`. Touching `WORKTREE-SAFETY.md`, `skills/2-daily/merge-cleanup/SKILL.md`, or any script moves it off the docs gate onto the classified full gate (`skills/1-hourly/start-task/SKILL.md:332-343`), invalidates the approved review, widens blast radius onto `start-task` / `merge-cleanup` containment paths, and triggers GH-831 manual verification (`AGENTS.md:181-188`) plus Skills Army HQ physical-copy rollout timing (`skills/2-daily/merge-cleanup/SKILL.md:128-131`).

### Q2. Case (b): landed on integration branch, remote branch gone — do nothing now
- **[Pass]** **No change is warranted today.** On `HiQS-Labs/XYZ-forge`, `delete_branch_on_merge` is `false` and all 8 most recent merged PRs against `development` (`#1964`, `#1959`, `#1958`, `#1948`, `#1946`, `#1944`, `#1942`, `#1941`) still have their exact `headRefOid` on `origin` (verified live via `gh api repos/HiQS-Labs/XYZ-forge --jq '{delete_branch_on_merge}'` and `gh pr list` + `git ls-remote --heads origin`). They already match row 1 of the route table.
- **[Should]** **If a repo with `delete_branch_on_merge: true` later hits this repeatedly**, the smallest safe change belongs in a **separate follow-up PR**: in `classify_local_refs` / `published_pr_head` (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:636-696`), when `pr.get("state") == "MERGED"` and the remote branch is absent, fall through to the existing landing proof (Rule 1 `origin/<integration>` ancestry or Rule 2 `merged_pr_index` + `_raw_diff` equality, `scan_clones.py:746-799`) instead of returning `ok=False` early. Keep unlanded refs fail-closed.
  - **`WORKTREE-SAFETY.md` §7 does NOT need to change** for that follow-up: `WORKTREE-SAFETY.md:302-303` already allows *"every local ref/HEAD recoverable from that head **or an already verified landing**"* and `:310-311` keeps *"the existing merged-only history proof."*
  - **`skills/2-daily/merge-cleanup/SKILL.md:873-874` WOULD need to change** (it currently says *"Missing/deleted remote branches... preserve the checkout"*), which is a protected file and therefore confirms Q1.
  - Caveat on Rule 2: `merged_pr_index` queries `--limit 500` (`scan_clones.py:568,592,775-777`), so squash-merged PRs older than the latest 500 remain preserved as `incomplete`.

### Q3. Case (a): branch on origin, no PR — do NOT relax §7
- **[Blocker]** Keep `WORKTREE-SAFETY.md:300-301` (*"do not turn an arbitrary pushed branch or cached tracking ref into proof"*).
- **What a PR adds over a bare pushed branch:**
  - **Recoverability if the branch is deleted** *(inferred from standard GitHub behavior, not empirically GC-tested here)*: a PR retains its server-side PR ref/history after branch deletion or force-push, whereas deleting a bare branch leaves commits eligible for GC.
  - **Discoverability ("who can tell the work exists"):** a PR appears in open-PR queues, `merge-cleanup` Phase 4 discovery / `toposort_prs`, `merge-prepare`, and linked issues. A bare pushed branch is invisible to those workflows and looks like debris or someone else's scratch branch.
  - **Explicit readiness & identity binding:** `published_pr_head` (`scan_clones.py:648-655`) proves live, same-origin (`isCrossRepository is False`), non-draft (`isDraft is False`), integration-targeted (`baseRefName == integration_branch`) publication. A bare branch proves none of those.
- **What breaks if a bare branch counts as proof:** WIP/backup/transfer branches pushed for safekeeping become eligible for retirement; subsequent branch deletion or force-push orphans commits with no PR ref; and local checkouts only coincidentally matching an abandoned remote branch bypass the explicit closeout act.
- **Narrower alternative:** none needed in the driver. The existing route-table instruction (*"open a non-draft PR, then the first route applies"*) is already the lightest safe alternative.

### Q4. Ground-truth verification of facts 1–9
- **[Pass]** Facts **1** (`WORKTREE-SAFETY.md:298-311`), **2** (`scan_clones.py:636-676`), **5** (`merge_cleanup.py:3435-3437`, `:4447-4455`), **6** (live `gh` + `git ls-remote` verified `delete_branch_on_merge: false` and 8/8 exact `headRefOid` matches), **7** (`AGENTS.md:181-188`), and **8** (`skills/1-hourly/start-task/SKILL.md:332-343`) match the repo and live state.
- **[Should]** **Fact 4 is inaccurate about `--teardown-only` running reconciliation — and omits other real side effects.**
  - **What the code does today:**
    - `prune_dangling_skill_symlinks(dry_run=dry_run)` **does** run unconditionally at `merge_cleanup.py:4996` (including under `--teardown-only --prefix <x>`) with no checkout filter (`merge_cleanup.py:2505-2526`).
    - `--teardown-only` does **NOT** run reconciliation: `land_prs` (which calls `run_post_merge_reconcile` and `commit_and_push_phase5_writes`) is skipped (`merge_cleanup.py:4937`), `select_batch` returns `None` (`:5055`), and `REBASE_HEAD` pruning is skipped (`:3422`). The quote in `skills/2-daily/merge-cleanup/SKILL.md:163` (*"normal reconciliation and dangling skill-symlink pruning still run"*) sits under `### Landing without unrelated checkout teardown` (`:157`), which describes `--prefix` during a **landing** run, not `--teardown-only`.
    - What `--teardown-only --prefix <x> --execute` **does** do beyond retiring matching checkouts: refuses on an unready primary (GH-595, `:4922`), fetches open PRs (`:4766`), surfaces unrelated QA-pending batches read-only and exits 4 (`:5002-5035`; `mine` is `False` so `run_auto_sweep` does not run), and treats `--prefix` as a **case-insensitive substring match** on directory name (`scan_clones.py:1326`), not an exact path.
  - **Sub-question answer:** **No — no current driver path retires one named checkout whose work landed with its remote branch gone without the symlink prune.** There are only two `teardown_checkout(` call sites in `skills/2-daily/merge-cleanup/scripts/`:
    1. `retire_published_checkouts` (`merge_cleanup.py:3495`): skips symlink prune, Phase 0, scan, and reconciliation, **but** `classify_local_refs` calls `published_pr_head` first (`scan_clones.py:692-696`) and returns `ok=False` when the remote branch is gone before Rule 1/2 ever run.
    2. Ordinary Phase 6 (`merge_cleanup.py:4991`): skips reconciliation, **but** unconditionally runs `prune_dangling_skill_symlinks` (`:4996`), requires a ready primary (`:4922`), and uses substring `--prefix` matching (`scan_clones.py:1326`).
  - **PR #1970 text note:** `end-session-xyz/SKILL.md:168` at `8e2b95d1d` repeats the *"and reconciles"* phrasing; worth tightening to say *"which also prunes dangling skill links globally, requires a ready primary, and matches `--prefix` as a substring"* while editing the other text comments.
- **[Nit]** **Fact 3** cites `scan_clones.py:677-690` (the docstring); the Rule 1/2 implementation is `:746-799`, plus origin tag checks at `:729-744` and the 500-PR `merged_pr_index` cap at `:568,592,775-777`.
- **[Nit]** **Fact 7** omits that `test/` and `validate.sh` have **no existing tests** covering `retire_published_checkouts`, `published_pr_head`, or GH-1059 (`grep` returned no matches). Only `prune_dangling_skill_symlinks` and `teardown_only` primary-readiness refusal are covered (`test/gh436-merge-cleanup.py:61,762,1660-1684`). Any future driver change will need recorded manual verification under `TESTS-RESULTS/`.
- **[Nit]** **Fact 9** is substantively verified at `8e2b95d1d` (`end-session-xyz/SKILL.md:57` omits `"preview first"`; `:119` omits `--repo OWNER/REPO`, and its parenthetical `gh pr edit` omits `--repo` and `N`), with a minor line-number shift: in `8e2b95d1d:skills/1-hourly/current-session/SKILL.md`, `"preview first"` is at **`:8` and `:34`** (PR #1970 inserted 3 lines at `:28-30`).

---

## Recommendation

Fix the two Major text comments (lines 57 and 119) plus the inaccurate `--teardown-only` wording (line 168) directly on PR #1970, merge it on the docs gate, leave Case (a) refused under `WORKTREE-SAFETY.md` §7, and only add Case (b)'s `MERGED`-PR fallback to `scan_clones.py:636-696` in a separate PR if a `delete_branch_on_merge: true` repo actually starts hitting it.
