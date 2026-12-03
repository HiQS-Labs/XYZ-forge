## Post-Merge Regression Review: merge batch #1103 (PRs #1101, #1102, #1104)

**Verdict: GO** for pre-deployment QA. 0 `[Blocker]`, 1 `[Should]`, 2 `[Nit]`, 9 `[Pass]`. Range `ccb900746^..f307213973` (three true merge commits plus bot reconcile commits) reviewed on `development`.

**Review Mode:** Post-Merge Regression Review (/recon + /debug-mantra), report-only
**Range:** `746b114843afe67ea0d3b8143e06550e0924e530^1..f307213973b18dd01f5ed82376a31a5b96b4cd8e` (from the batch record)
**PRs:** #1101 (Marathon lane gh-1087-gh1051-record-spacing), #1102 (skills(GH-942): fold SKILL.md descriptions under 1024), #1104 (fix(jog): keep Marathon dispatch rooted in selected clone, GH-1100)
**Report date:** 2026-12-02 (retrospective on the 2026-10-16/17 landings)

| Pinned SHA | Value |
|---|---|
| **pre-landing** (`<first landing>^1`) | `ccb900746c5c2d011522299246f111ce0a49db0f` |
| **landed** #1101 | `746b114843afe67ea0d3b8143e06550e0924e530` |
| **landed** #1102 | `16bb9f3f2f84a34d5d5bcfaafd8add189f28fc27` |
| **landed** #1104 | `f307213973b18dd01f5ed82376a31a5b96b4cd8e` |
| **tested** (last landed commit; review ran here) | `f307213973b18dd01f5ed82376a31a5b96b4cd8e` |

Verified in the disposable clone `/private/tmp/claude-501/batch1103/clone` (detached at tested): `git merge-base --is-ancestor` holds for all three merge OIDs against tested, and tested is an ancestor of `origin/development`. `origin/development` has since moved on by 4,948 commits (head `608f3cb86170`); the later commits are Unknowns (see below).

### Fields taken from the batch record (not recomputed)

Source: `.tick/merge-cleanup/HiQS-Labs-XYZ-forge/batch-20261017T031558Z-1101.json` (read-only; nothing written under the primary clone).

- **Landed set:** `landed_order` = [1101, 1102, 1104]; every `outcomes[<pr>]` is `status: merged` with a `merge_oid` (the three above). Taken as given.
- **`sweep_inputs.range`:** `746b114843...^1..f307213973...` (taken as given; I only used it to derive the pre-landing SHA).
- **`sweep_inputs.shared_files`:** `releases.db`, `releases.sql` (#1101, #1102, #1104); `PROJECT/1-INBOX/GH-1075-*`, `PROJECT/1-INBOX/GH-960-*`, `PROJECT/2-WORKING/GH-1075-*`, `PROJECT/2-WORKING/GH-942-*` (#1101, #1102). Taken as given.
- **`sweep_inputs.conflict_sites`:** #1102 and #1104 each repaired `releases.db` and `releases.sql`. Cross-checked only against `pr-1102.json` and `pr-1104.json` `conflict_files` (same). No `pr-1101.json` exists (no repaired conflict recorded for #1101).
- **`gate` / `command`:** `validate.sh --sequential`, tier 3.
- **`verdict`:** value `clean`, `covers` [1101, 1102, 1104], at `2026-10-17T06:19:58Z`. Body says the full gate ran at `origin/development 2454a781` (exit 0, 7352 PASS). I read this and did **not** re-run the suite. Because the verdict covers the full canonical landed set, **no verdict was recorded** by this review (nothing run via `--record-sweep`); the suite verdict stays script-owned.

Note: the suite ran at `2454a781a`, two commits after tested. `git diff --name-only f307213973 2454a781` is eight files, all reconcile output (`LEADERBOARD.md`, `releases.db`, `releases.sql`, two `PROJECT/2-WORKING` docs, `PROJECT/3-COMPLETED/GH-1100-*`, two `TESTS-RESULTS` provenance files). No code differs, so the recorded verdict applies to the tested tree.

### Summary

| Category | Count | Status |
|:---|:---:|:---|
| `[Blocker]` | 0 | All clear |
| `[Should]` | 1 | Stale Jog ledger state at tested SHA (healed later) |
| `[Nit]` | 2 | Documentation and artifact tidiness |
| `[Pass]` | 9 | Verified firsthand |

The landing is small in code terms: the only executable change in the whole range is `utils/py/jog_run.py` (#1104). #1102 is frontmatter-only edits to 12 SKILL.md files; #1101 is PDDA docs, a Marathon relay file and the ledger. No file under `test/` was added, modified or deleted.

### Suspect Ranking

| # | Suspect | Source | PRs | Why ranked here | Outcome |
|---|---|---|---|---|---|
| 1 | `releases.db`, `releases.sql` (repaired conflicts) | `conflict_sites` | #1102, #1104 (also #1101) | Hand-repaired in both #1102 (`pr-1102.json`, ponytail rung, "take development ledger") and #1104 (B1). The most likely place for one PR's rows to overwrite another's. **Generated ledger files**: reviewed for integrity and for the specific rows the repair discussed, not line-by-line. | `releases check` clean; one `[Should]` on stale `jog_queue` rows (F1) |
| 2 | `PROJECT/*/GH-942`, `GH-1075`, `GH-960` docs | `shared_files` | #1101 × #1102 | Two lanes edited the same PDDA docs. | `[Pass]`: no clobber; one `[Nit]` (F2) |
| 3 | `utils/py/jog_run.py` plus the Marathon driver contract it dispatches | cross-PR contract edge | #1104 × #1101/#1102 | #1101/#1102 are Marathon lanes dispatched by Jog; #1104 changes how Jog dispatches Marathon (argv and env). | `[Pass]` (own fix reproduced both ways); QA target Q1 |
| 4 | SKILL.md descriptions vs suites that read SKILL.md | cross-PR contract edge | #1102 | Suites (`gh609`, `gh779`, `gh400`) read workhorse, radar and 10days SKILL.md; #1102 rewrote their descriptions. | Covered by recorded verdict (read, not re-run); no test changed |
| 5 | Tests modified, weakened, deleted | `git diff --name-only` over the range | none | Test-invariance check. | `[Pass]`: no `test/` path touched anywhere in the range |
| 6 | Each PR's own fix re-checked at tested SHA | PR bodies, GH-942 doc probe, `TESTS-RESULTS/2026-10-16+GH-1100/probe-command.txt` | #1101, #1102, #1104 | Skill step 5. | `[Pass]` x3 |

### Findings

#### Should Address

- [ ] **F1. Stale `jog_queue` state in the ledger at the tested SHA** `[Should]` (#1101 × #1102). `releases.db` table `jog_queue` (generated; no file line) says GH-942 `failed` ("marathon escalated: human-escalation (exit 4)"), GH-1087 `running` (lease_pid NULL) and GH-1075 `pending`, while #1102 closed GH-942 and #1101 landed the GH-1087 lane. Same state at every commit from `746b114843` (#1101's merge) through `f307213973` (queried each: `746b1148`, `0a4f8f07`, `16bb9f3f`, `954e2938`, `b5cc6ed7`, `f3072139`). Origin: the rows travelled in from #1101's branch; #1102's repair deliberately kept the development-side snapshot (`pr-1102.json` `pre_repair.diagnosis`: "re-state via jog land after landing"). It was healed by a later commit (`f1d532ac0`, 2026-10-17 08:20 PDT); on `origin/development` GH-942 is `completed` ("landed via PR #1102 (merged 16bb9f3f)") and GH-1087 is `completed` ("landed via PR #1101 (merged 746b1148)"). Risk during the window of roughly 11 hours: Jog's start-up orphan reconcile (`utils/py/jog_run.py:1690-1697`) is the only progress owner for a `running` row; I did not test whether it treats a NULL `lease_pid` as an orphan, so a re-dispatch of already-landed GH-1087 work is plausible but unproven. Not a Blocker because the state was a ledger label (no data loss, no code regression) and has since been corrected.

#### Nits

- [ ] **F2. Committed `ESCALATION.md` contradicts the approved relay** `[Nit]` (#1102). `marathon-system/gh-942-skill-desc-1024-limit/ESCALATION.md:1-8` (reason `human-escalation`, `gate: not-run`) landed beside `RELAY.md:2` (`STATUS: Approved`) in the same directory, and it embeds operator-local absolute paths (`/Users/...`, `/private/var/folders/...`). It records a real mid-run escalation (the 13-file contract mismatch for `better-options` and `vscode-color`) that was resolved by widening the contract, so it reads as an unresolved escalation to anyone scanning `marathon-system/`.
- [ ] **F3. GH-942 doc scope counts disagree** `[Nit]` (#1102). `PROJECT/3-COMPLETED/GH-942-SKILL-DESC-1024-LIMIT.md:4` says "9 skills exceed", `:12` says 13 files, and the PR title says "fold 13". Measured with the doc's own fix probe on the pre-landing tree, **8** descriptions exceed 1024 folded characters (better-options, five, feynman, front-door, readme-audit, spike-360, timbre, vscode-color). #1102 touched 12 files: those 8 plus workhorse, 10days, dry and radar (reflowed, already under the limit); `skills/1-hourly/recon/SKILL.md`, named in the doc's goal, was not touched (already 1008 folded characters, under the limit). The edits are harmless; the counts are just inconsistent.

#### Verified Passes

- `utils/py/jog_run.py:507-509` and `:517-525`, call sites `:606` and `:809` (#1104). The defect repro (`TESTS-RESULTS/2026-10-16+GH-1100/probe-command.txt`, copied to the clone's `temp/`) **passes at the tested SHA** (explicit `--target-root` present, `XYZ_HARNESS` and `MARATHON_ROOT` pinned to the clone, resolved root equals clone, plus the three packet shapes root/vendored/explicit). `PROBE_BASE=1` (pre-landing `jog_run.py` from `ccb900746`) **fails** with `AssertionError: missing explicit --target-root`. `PROBE_TARGET_ONLY=1` (env helper neutralised) **fails** at `env['XYZ_HARNESS']==home`. So the check can fail and the regression is real before the fix, absent after it. `[Pass]`
- `utils/py/jog_run.py:591,606,805,809`: all three dispatch paths (run, retry-build, gate retry) share `_marathon_argv_from_invocation` and `_marathon_env_from_invocation`; no `invocation["env"]` consumer is left outside the helper. `[Pass]`
- The #1104 fix survives to the head: `origin/development:utils/py/jog_run.py` still carries both helpers and the `GH-1100` comments (lines 512, 525, 529). `[Pass]`
- Stale-base overlap for #1104: `git merge-base 92496b8854 b5cc6ed75` equals `b5cc6ed75` (the PR head already contained its first parent), and no commit between them touched `jog_run.py`, `swarm_preflight.py`, `marathon-drive.sh` or `relay-drive.sh`. #1104's `baseRefOid` (`b5cc6ed7`) is an ancestor of its landed commit. `[Pass]`
- #1102 fix: the PR's own fix probe in `PROJECT/3-COMPLETED/GH-942-SKILL-DESC-1024-LIMIT.md` (yaml-folded length over all `skills/*/*/SKILL.md`) exits **0 with `[]`** at tested and **exits 1 listing 8 files** at pre-landing (`git archive ccb900746 skills`). A second measure (raw text) leaves `skills/1-hourly/recon/SKILL.md` at 1036 raw characters (1008 folded); the doc defines the limit as folded, so this is not a defect. `[Pass]`
- #1102 description edits: compared quoted trigger phrases and `/command` mentions before and after for the 12 files. The apparent "lost" items were line-wrap artefacts or relocated text, except one skip-clause cue in `skills/1-hourly/better-options/SKILL.md:3-17` ("lighter than it feels", now phrased as `(take-a-step-back)`); no `/command` or trigger phrase of consequence was dropped. `[Pass]`
- #1101 fix: `PROJECT/3-COMPLETED/GH-1051-PAGES-DEVELOPMENT.md` had 3 collapsed-spacing tokens (`base0085`, `Currentmain`, `activedevelopment`) at pre-landing and has 0 at tested. `[Pass]`
- #1101 × #1102 shared PDDA docs: `PROJECT/2-WORKING/GH-1075-*` and `PROJECT/1-INBOX/GH-960-*` have identical blobs at both PR heads and at tested (`2043db84`, `6a556e44`). `GH-942` is the widened version from #1102 (`5853644d`) replacing #1101's earlier version (`16883fa9`), which is the intended supersession (#1102 only adds `better-options` and `vscode-color` to the artifact list and swaps the probe for a yaml-based one). Each GH number exists in exactly one PROJECT folder at tested (942 in 3-COMPLETED, 1075 and 1087 and 1100 and 1098 in 2-WORKING, 960 in 1-INBOX, 1051 in 3-COMPLETED). `[Pass]`
- Ledger integrity (#1102, #1104 conflict sites; **generated files**): in the disposable clone, `python3 utils/py/releases_app.py check` reports `check: clean (0 failures, 11 warning(s))` and `sqlite3 pragma integrity_check` returns `ok`; the warnings are date-drift and migration-age notices unrelated to this landing. This agrees with the record's "releases check clean after each landing". `[Pass]`

### Meticulous Testing & Verification Evidence

- **Clone:** `git clone https://github.com/HiQS-Labs/XYZ-forge.git` into `/private/tmp/claude-501/batch1103/clone`, `git checkout --detach f307213973b18dd01f5ed82376a31a5b96b4cd8e`. Nothing pushed; operator clones untouched.
- **Ran (targeted, read-only against the code):** the #1104 probe in three variants (tested / base / target-only); the #1102 fix probe at tested and pre-landing; `releases_app.py check`; `sqlite3 integrity_check`; description measures and phrase diffs for the 12 SKILL.md files; blob comparisons for shared docs; `jog_queue` row queries at six commits.
- **Not run:** `validate.sh`, any `test/*.sh`, any mutation-heavy suite. The suite result is the record's (clean, covers all three, 7352 PASS).
- **Mutation falsification:** the #1104 probe was mutated twice (base source swapped in, env helper neutralised) and both went red. The #1102 probe went red against the pre-landing tree.
- **Mutations are experiments:** all made in the disposable clone's `temp/`; nothing was applied to tracked files.

### Suggested Fixes (nothing applied)

1. F1: confirm no already-landed lane could have been re-dispatched in the window (check Jog's orphan reconcile handling of `status='running'` with NULL `lease_pid`, `utils/py/jog_run.py:1690-1697`, and the `jog_queue` write path). If it does not, add the NULL-lease case or re-state rows (`jog land`) as part of the merge-cleanup record step for batches that carry Jog rows. The current `origin/development` rows are already correct.
2. F2: delete `marathon-system/gh-942-skill-desc-1024-limit/ESCALATION.md` or annotate it as resolved (`RELAY.md` is `Approved`); scrub the absolute paths.
3. F3: edit `PROJECT/3-COMPLETED/GH-942-SKILL-DESC-1024-LIMIT.md:4` and `:12` so the counts match the measured 8 over-limit skills and the 12 touched files.

### QA Targets (derived; separate from carry-overs)

- **Q1 (#1104):** `utils/py/jog_run.py:507-509` now always passes `--target-root`, even when it equals the harness root (`utils/py/swarm_preflight.py:1109` deliberately omitted it in that case). That makes `relay-automation/marathon-drive.sh:658,1167` forward it to `relay-automation/relay-drive.sh:235-256`, which turns on the relay-file containment check at `relay-drive.sh:289-297` (relay file must resolve inside the target root). The probe mocks `subprocess.run`, so it proves arguments and environment, not a live Marathon turn. The PR's own evidence (gh280 adapter suite 223/223, `driver-dry-run.txt`) and the recorded full gate cover it; a live in-repo Marathon dispatch is the QA check, particularly with `XYZ_ARCHIVE_ROOT` set (relay thread redirected outside the repo).
- **Q2 (#1101 × #1102):** confirm Jog queue rows for GH-942, GH-1075, GH-1087 match their landed state (F1).
- **Q3 (#1102):** confirm skill loaders (Claude Code, Codex, agy) still select the 12 trimmed skills on their trigger phrases; the description edits were not behaviour-tested here.

### Unknowns

- **Later commits:** `origin/development` is 4,948 commits past tested; 85 touch `utils/py/jog_run.py`. I confirmed only that the GH-1100 helpers and comments survive, not that their behaviour is intact.
- **Non-PR changes inside the range** (not attributable to #1101/#1102/#1104): bot and agent reconcile commits `0a4f8f072`, `954e29382`, `b5cc6ed75` add or move `PROJECT/2-WORKING/MARATHON-PLAN-2026-10-17.md` (+201), `PROJECT/2-WORKING/GH-1098-SHIFT-PHASE3.md` (+4), `PROJECT/3-COMPLETED/GH-942-*` (the move out of 2-WORKING) and `LEADERBOARD.md`. Reviewed only for folder placement, not content. `LEADERBOARD.md` and `releases.db`/`releases.sql` are generated.
- **Stale-base overlap for #1101 and #1102:** the skill's check needs the original fork point; with true merge commits and repaired heads, `baseRefOid` is the post-repair base (#1102: `0a4f8f07`, which is an ancestor of its landed commit but is not the original fork point). Not checked for #1101 and #1102; checked for #1104 via `merge-base` (see Pass).
- **Regression repro for #1101:** the PR has no closing issue and no `pr-1101.json`; its defect claim (record spacing) was inferred from the GH-1087 and GH-1051 docs and checked by token counts only.
- **#1102 suite coverage of SKILL.md-reading tests** (`test/gh609-sdlc-agent-gaps.sh`, `test/gh779-radar-ci-health.sh`, `test/gh400-source-url.sh`): relied on the recorded green verdict; not re-run, and I did not diff what each asserts against the reworded descriptions.
- **#1104 gate qualification:** `TESTS-RESULTS/2026-10-16+GH-1100/SUMMARY.md` records a qualified green (`gh648-l4-285-revalidate.sh` failed under pooled load and passed on serial retry, same signature as GH-1063). Not re-examined.
- **Orphan-lease handling of a NULL `lease_pid`** (F1): read the call site only.
- **Skills outside `skills/*/*/SKILL.md`:** the 1024 probe globs `skills/*/*/SKILL.md`; other skill roots (if any) were not measured.

### Verdict

**GO** for pre-deployment QA, with Q1-Q3 as targets and F1 (resolved on `development`) as the one item worth confirming. No `[Blocker]`. Nothing was committed, reverted, pushed or merged; the only GitHub write is this comment.

*Reviewer: Claude (review-merged-xyz, report-only), disposable clone `/private/tmp/claude-501/batch1103/clone`.*
