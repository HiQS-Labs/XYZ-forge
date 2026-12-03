## Code Review Report: Post-Merge Regression Review of #1745 (stale-issues funnel, GH-1738)

**Verdict: GO for pre-deployment QA, with the suspects below as QA targets. 0 blockers, 2 should, 3 nits, 8 pass. Range reviewed: `0a8627a0d..93a895f58` (one merged PR).**

**Review Mode:** Post-Merge Regression Review (/recon + /debug-mantra), report-only
**Range:** `0a8627a0da003e3ffc204fb18057841a72e579cb..93a895f58d514282dc136aff70845221124266c4`
**PRs:** #1745 (single landing, no batch record)
**Diff Size:** 18 files, +1743 / -69 (landing vs pre-landing); code surface is 2 files, 243 lines (`skills/3-weekly/stale-issues/SKILL.md`, `.../scripts/stale_issues.py`)

### Pinned SHAs

| SHA | Value | How derived |
|---|---|---|
| **pre-landing** | `0a8627a0da003e3ffc204fb18057841a72e579cb` | `git log -1 --format=%P 93a895f` lists parents `0a8627a0d` and `a4d83ee0f`; the first parent is the integration tip and equals `gh pr view 1745 --json baseRefOid` and it is the integration tip just before the merge (`chore(reconcile): archive closed #1727, #1671, #1673, #1742 after batch #1747`). |
| **landed** | `93a895f58d514282dc136aff70845221124266c4` | `gh pr view 1745 --json mergeCommit`; state MERGED at 2026-12-02T00:02:41Z, base `development`. A true two-parent merge: parents `0a8627a0d` (pre-landing) and `a4d83ee0f` (PR head = `headRefOid`). |
| **tested** | `93a895f58d514282dc136aff70845221124266c4` (= landed) | Last landed commit. `git merge-base --is-ancestor 93a895f origin/development` is true. `origin/development` had moved to `608f3cb86` (126 later commits); none touch `skills/3-weekly/stale-issues` (`git log 93a895f..origin/development -- skills/3-weekly/stale-issues` is empty). Later commits are listed under Unknowns. |

Verified: `git merge-base --is-ancestor 93a895f origin/development` (true), and `0a8627a` is an ancestor of the landed commit. Review ran in a disposable full clone (`/private/tmp/claude-501/pr1745/repo`, `git checkout --detach 93a895f`); mutations were made in a second throwaway copy. Nothing was run in the operator's clones and the primary's `.tick` record was read only.

| Category | Count | Status |
|:---|:---:|:---|
| `[Blocker]` | 0 | All clear |
| `[Should]` | 2 | QA targets |
| `[Nit]` | 3 | Optional |
| `[Pass]` | 8 | Verified firsthand |

---

### Suspect Ranking

| # | Suspect | Source | PRs | Why ranked here | Outcome |
|---|---|---|---|---|---|
| 1 | `LEADERBOARD.md`, `releases.db`, `releases.sql` (repaired conflict) | `pr-1745.json` `conflict_files` (script rung B1, commit `a4d83ee`) | #1745 | Hand/tool-resolved ledger conflict is where a PR overwrites integration data. | Pass P1 (diff vs pre-landing is only the GH-1738 row, its receipts and `generation` 3233 to 3239). |
| 2 | Files touched by 2+ PRs | single landing, no `shared_files` | n/a | One PR in range, so none. Development also did not advance between the PR head's integration merge and the landing (head's merge-base with pre-landing is pre-landing itself). | None exist. |
| 3 | Cross-PR contract edges | `ARCHITECTURE.md` skills index, `skills/README.md` tier table, merge-batch issue convention (GH-1064, not in range) | #1745 x earlier work | New skill must match the registries and the repo's existing tracker issue classes. | ARCHITECTURE row present (`ARCHITECTURE.md:129`), tier `3-weekly` is in `skills/README.md:10`. Merge-batch issues are not recognised as trackers: finding S1. |
| 4 | Tests modified, weakened or deleted | `git diff 0a8627a 93a895f --name-only \| grep '^test/'` | n/a | None: 0 files under `test/`. The `TESTS-RESULTS/` scripts are recorded manual checks (repo rule: no new tests, GH-831), not wired to a runner. | None to weaken. |
| 5 | The PR's own claims and its R1-R4 fixes, re-checked at the tested SHA | PR body "Final QA findings and fixes", PR title says final QA FAILED and R3/R4 were unreviewed | #1745 | Highest-risk suspect: unreviewed code. | Pass P2 to P8; S2 (process) and Unknown U2 (R4 is prose). |

---

### Recon Map and Blast Radius

- **Entry points and callers (Lane A):** the only code entry is `skills/3-weekly/stale-issues/scripts/stale_issues.py` (`main()` at `:40`), invoked by `SKILL.md:35` and `SKILL.md:87`. No other file in the tree references `stale-issues` or `stale_issues` outside the PR's own docs, plan, ledger and ARCHITECTURE row (`git grep -l`), so nothing existing calls it.
- **State and data flow (Lane B):** the script is read-only. Its `gh` calls are `repo view` (`:50`), `issue view` (`:64`), `issue list` (`:70`), `pr list` x2 (`:71`, `:72`), plus `git rev-parse` and `git log` (`:75`, `:76`) and `git remote get-url` (`:55`). No write verb. The close, comment and issue-create writes are model steps in `SKILL.md:98-105`, not code.
- **Contracts and boundaries (Lane C):** output JSON (`repo`, `base`, `base_sha`, `issues[].bucket`, `evidence`, `content_sha`) is the contract between Tier 0 and the Tier 2 re-check (`SKILL.md:85-97`). Consumer is model prose only; no code consumer exists.
- **Failure and tests (Lane D):** every failed read dies nonzero with empty stdout (`:20-29`); open-PR cap exits 3 (`:73-74`); no timeouts on the `gh`/`git` subprocesses (not a regression: new code).
- **Centralized helpers and DRY (Lane E):** a single new standalone script using stdlib plus `gh`/`git`; no canonical helper in `utils/py/` does issue bucketing, no parallel subsystem observed.
- **Step N+1:** the consumer of a `T1`/`T2` bucket is the Tier 2 model step, which re-runs the script `--only` before any close (`SKILL.md:85-97`). The progress owner for a mis-bucketed tracker is that model step, which is the only barrier (see S1).

---

### Meticulous Testing and Verification Evidence

All runs at the tested SHA in the disposable clone, read-only `gh`/`git` only; no `validate.sh`, no test suite.

- **Ground truth, main path (live):** `python3 -I stale_issues.py --repo HiQS-Labs/XYZ-forge --repo-root . --base development --limit 40` returned rc 0, 40 rows, counts `HOLD 4 / UMBRELLA 6 / T2 8 / NONE 22`, `repo` host-qualified (`github.com/HiQS-Labs/XYZ-forge`), `truncated: [issues, merged_prs]`.
- **Negative controls (live):** wrong checkout (`--repo cli/cli` from the forge clone) rc 2, empty stdout, message names both origins; `STALE_ISSUES_OPEN_PR_LIMIT=1` rc 3, empty stdout; `--only 99999999` rc 1, empty stdout; `--base nosuch` rc 1, empty stdout; `--only 1782,1745` rc 0 with 1745 in `skipped` (merged PR is not OPEN).
- **Recorded replay re-run at the tested SHA:** `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh` (fake `gh`, offline stand-in checkout with the sample origin) reproduced all V0 to V11 outcomes as recorded (positive V0, NO CLOSE on V2/V2b/V9/V9b/V11/V10/V3/V3b/V4/V5/V6/V7/V8; V3c and V3d eligible).
- **Mutation falsification (2 bounded mutations, throwaway copy, discarded):**
  - M1 drop the PR body from `body_sha` (`stale_issues.py:86`): replay V9b flipped from NO CLOSE to would-close. RED as expected, so the R2 control can fail.
  - M2 remove body and branch from the open-PR hold text (`:94`): replay V3 and V3b flipped from HOLD to would-close. RED as expected.
  - Fix experiment for S1: change `merge[- ]sequence` to `merge[- ](?:sequence|batch)` at `:13`: `--only 1740,1774,1749` went from `T2/NONE/NONE` to `UMBRELLA` for all three.
- **R3 probe:** `probe-evidence-selector.py` ran: eleven merged PRs mentioning one issue keep all 11 PR evidence entries, an edit to the closing PR changes the evidence, every `-R` target is `github.com/o/r`.
- **Provenance:** last `script_blob` in `provenance.jsonl` is `6601ec77e281b67af1a498bd78d5a87fa9f0236f`, which equals `git hash-object` of `stale_issues.py` at the tested SHA, so the recorded smoke applies to the landed script.
- **Regex probe:** `CLOSE_RE` against sample strings (see N2).

---

### Detailed Findings and Actionable Checklist

#### Blockers
None.

#### Should Address

- [ ] **S1** `skills/3-weekly/stale-issues/scripts/stale_issues.py:13` (and `SKILL.md:49`, `PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md`) — **#1745 x existing merge-batch issue convention (GH-1064).** The report-only tracker pattern `SHAPE` matches `merge[- ]sequence` but not "Merge batch ..." titles or the `merge-batch` label, so a script-owned merge-batch issue is not `UMBRELLA` at Tier 0. Live at the tested SHA: #1740 ("Merge batch 2026-11-30 ...", label `merge-batch`, body section "1. Merge Sequence", 5 unticked boxes, kept open by design "until carry-overs are dispositioned") buckets **T2** and is sent to Tier 1 and Tier 2. #1774, #1759, #1749, #1717, #1711 have the same title shape and bucket `NONE` only because no merged PR or commit happens to reference them yet; the same landing text ("(#1740)" in `4065b33e9`) would move any of them to T2. The PR states merge-sequence and ledger issues are report-only ("No auto-close exception for trackers"). The remaining barrier is the Tier 2 model step (`SKILL.md:71-72`: unticked boxes, "body says it is a merge sequence"), which is the same barrier the Tier 0 bucket was added to avoid depending on. Severity is Should, not Blocker: no code path closes anything and the leave-open rules would catch #1740 today. `[Should]`
- [ ] **S2** PR #1745 process: the PR landed with its own title "[DRAFT: final QA FAIL, fixes unreviewed]", body "Final QA round 4: FAIL", rounds 3 and 4 never re-reviewed, and a PR comment stating "Do not merge until they pass" for the checks that had been skipped while draft. At the head (`a4d83ee`) the rollup reads: `promotion boundary` SKIPPED, `portability canary` SKIPPED, `Proof` SKIPPED, `CodeRabbit` CANCELLED, `vendored smoke gate` SUCCESS. Whether those checks ran green before the operator merged is not visible from `statusCheckRollup`. The review above is the first independent read of the R3 and R4 fixes; it found them mechanically sound (P4 to P7) with R4 being prose only (U2). `[Should]` (operator decision: accept the landing, or have a reviewer other than the authoring model read the R3/R4 fixes before the skill is used for real closes).

#### Nits

- [ ] **N1** `stale_issues.py:76` and `:79` — **#1745.** The commit window is `git log -n 3000` and is not reported in `truncated` (only `issues` and `merged_prs` are, `:79`; `SKILL.md:41` describes only those). `development` has 7565 commits and the 3000-commit window reaches back only to 2026-11-08, while the oldest of 392 open issues dates from 2026-08-16. Older issues therefore read as `NONE` ("no evidence") with no truncation flag. Fail-safe direction (no close), but the report overstates what "no evidence" proves. `[Nit]`
- [ ] **N2** `stale_issues.py:17` — **#1745.** `CLOSE_RE` counts a negated keyword: "This does not close #1738" returns `{1738}`, so a PR saying it does not close the issue buckets T1. Tier 2 leave-open rule 1 (`SKILL.md:69`) is the catch. Also "fixes #12, #13" captures only `#12` (under-count, fail-safe). `[Nit]`
- [ ] **N3** `SKILL.md:21` — **#1745.** "`gh` needs the sandbox off for TLS in this environment" is an environment note of the authoring session, not a property of the skill; and the merged PR title and merge commit keep the "[DRAFT: ...]" text permanently. `[Nit]`

#### Verified Passes

- **P1** `releases.sql`, `releases.db`, `LEADERBOARD.md` (conflict repair, #1745): `git diff 0a8627a 93a895f -- releases.sql` shows only `generation` 3233 to 3239, one `roadmap_items` row for GH-1738, six `op_receipts` and four `work_events` for 1738; `releases.db` `settings.generation` is 3239 (matches the sql header), `roadmap_items` has GH-1738 In progress rated 40/25/50/70 (593 rows in db and sql, 592 before); `LEADERBOARD.md:454` carries the GH-1738 row and the generation 3239 header. No collateral ledger rows changed. I did not run the ledger resolver or validators. `[Pass]`
- **P2** `stale_issues.py:33,50,64,70-72` — no `gh` write verb; the only `gh` verbs are `repo view`, `issue view`, `issue list`, `pr list`; the script performs no write. `[Pass]`
- **P3** `stale_issues.py:49-57` — identity and host guards: wrong checkout rc 2 with empty stdout; recorded other-host cases re-run in the replay (V10 rc 2). `[Pass]`
- **P4** `stale_issues.py:86` (R2 body_sha) — mutated to red (M1), restored. `[Pass]`
- **P5** `stale_issues.py:94-95,15` (R1/R2 HOLD by same-repo issue URL) — mutated to red (M2), restored; V3c/V3d (other-repo, other-host URL) stay eligible. `[Pass]`
- **P6** `stale_issues.py:117` (R3 every PR kept in evidence) and `:54` (selector carried): probe printed `pr_entries=11` and `-R` targets `['github.com/o/r']`. `[Pass]`
- **P7** `stale_issues.py:73-74,20-29` (cap and failed reads fail closed): rc 3 and rc 1 with empty stdout. `[Pass]`
- **P8** `ARCHITECTURE.md:129`, `skills/README.md:10`, no `test/` changes, no registry edits: consistent with GH-831 and the tier table. `[Pass]`

---

### Suggested Fixes (nothing applied)

1. `stale_issues.py:13`: widen `merge[- ]sequence` to `merge[- ](?:sequence|batch)`; mirror it in `SKILL.md:49` and the plan's bucket list. Verified in a throwaway copy: #1740, #1749 and #1774 become `UMBRELLA`. (Resolves S1.)
2. `stale_issues.py:76-79`: add `"commits"` to `truncated` when `len(log) >= 3000`, and say so in `SKILL.md:41`. (N1.)
3. `stale_issues.py:17`: optional, drop a match preceded by `not `/`n't ` within a few characters, or leave to Tier 2. (N2.)
4. For S2: have a non-authoring reviewer read `SKILL.md:85-97` (the R4 step) and the R3 selector change before the first real Tier 2 close run.

### QA Targets (derived suspects, separate from post-deployment carry-overs)

1. First live Tier 0 run on `development`: confirm no merge-batch issue (#1740 and its siblings) reaches a close (S1).
2. A dry Tier 2 pass (no `gh issue close`) on one `T1` row to confirm the `--only` re-check and the R4 "re-read acceptance at the fresh base" step are actually followed by the model (U2).
3. Hosted check results at `a4d83ee` for `promotion boundary` and `Proof` (S2).

---

### Unknowns

- **Stale-base overlap:** the base SHA is known and is an ancestor of the landed commit, and the PR head (`a4d83ee`) already contained pre-landing `0a8627a` (head's merge-base with pre-landing is `0a8627a`), so no change landed on the base between the PR's last integration merge and the landing. Nothing further to check; the PR's earlier fork point was not reviewed (the repaired merge is `a4d83ee`).
- **U1 Later commits:** 126 commits after the tested SHA (`93a895f..608f3cb86`) were not reviewed; none modify `skills/3-weekly/stale-issues`. Other-file interactions with them are unreviewed.
- **U2 R4 fix (`SKILL.md:93-97`, "re-read acceptance on any base SHA change")** is prose for a model step. The script does not compare `base_sha`; replay V11 shows only a mechanical predicate fed an invented reviewed value (`replay.sh` `decide`). Whether a Tier 2 model follows it was not testable here.
- **U3 Model tiers:** Tier 1 (Haiku) and Tier 2 (Sonnet/Opus) behaviour, the `gh issue close` and `gh issue create` steps (`SKILL.md:98-105`), and the summary issue were not run; no close was exercised (read-only review).
- **U4 Hosted checks:** why `promotion boundary`, `portability canary` and `Proof` are SKIPPED and `CodeRabbit` CANCELLED at the PR head, and whether they ran green later; not determinable from `statusCheckRollup`.
- **U5 Unreviewed scope:** `relay-system/2026-11-30/gh1738-{plan,final}-qa.md` (731 lines) and the plan doc `PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md` (298 lines) were skimmed for claims, not line reviewed; `releases.db` was checked by query, not by running the ledger validators; `LEADERBOARD.md` regenerated rows other than GH-1738 (135 changed lines, a renumbering) were not individually compared.
- **U6 Rating:** `rating_ovr` is NULL in `releases.db` for GH-1738 while `LEADERBOARD.md:454` shows 185; other rows I queried (GH-620) are also NULL, so it appears to be derived, not stored; not traced further.
- **U7 Attempt record:** `pr-1745.json` lists three conflict files and `rung B1`, `outcome resolved`; the repaired merge commit `a4d83ee` was not independently re-derived by re-running the conflict, since only the resulting state at the tested SHA was checked.

Posted by a report-only post-merge review. No file in any operator clone was written.
