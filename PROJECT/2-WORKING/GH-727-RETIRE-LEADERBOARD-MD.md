---
gh_issue: 727
source: https://github.com/HiQS-Labs/XYZ-forge/issues/727
title: "Retire committed LEADERBOARD.md; render the leaderboard from releases.db on demand"
status: Active
created: 2026-12-09
updated: 2026-12-09
owner: 'start-task (operator request 2026-12-09: "remove LEADERBOARD.md as a generated file in the system")'
doc_type: chore
effort: 1
complexity: 2
risk: 1
phases: 1
non_goals:
  - Any change to releases.db / releases.sql, the ranking, or what the leaderboard shows
  - Deleting utils/leaderboard.sh or the HTML leaderboard path (export_timeline.py --leaderboard)
  - Removing LEADERBOARD.md from tool allowlists and the merge resolver's view set (see Deferred)
  - Editing protected SKILL.md files (merge-cleanup B1 text) in this PR
  - A new test, suite or gate (GH-831)
goal: >
  LEADERBOARD.md stops being a committed file, so ledger writes, reconciles and merges stop
  producing a conflict-prone generated diff, while the leaderboard stays available on demand.
---

# GH-727 · Retire committed LEADERBOARD.md

## Status

| What was just completed | What's next |
|---|---|
| Plan QA approved (Astra, round 3, `relay-system/2026-12-09/gh727-plan.codex.md`). Implemented in `3a1292368`; acceptance items 1–7 pass with base red controls (`TESTS-RESULTS/2026-12-09+GH-727/`). | Final QA (Codex relay), then gate and PR. |

## Observed problem

`LEADERBOARD.md` is a generated Markdown view of `releases.db` (`utils/leaderboard.sh`). It is
committed, so every reconcile rewrites it: 128 commits touched it in the 14 days to 2026-12-09
(97 in the 14 days before; 65 of the recent 128 are reconcile commits). On 2026-12-08, PR #1893
hit a generated-file conflict three times in a row (`releases.sql`, `releases.db`,
`LEADERBOARD.md`) while its ~17-minute push gate ran. The file has no information of its own;
`releases.db` is the source.

#727 proposal item 2 (stop the post-write re-render in `releases_app.py`) already shipped in
PR #827. Items 1, 3 and 4 remain. The 2026-09-07 recon
(`PROJECT/1-INBOX/recon-leaderboard-removal.md`) kept the Markdown view; the operator has now
asked for it to go, which supersedes that adjudication.

## Recon (base `76d07bbd1`)

Every automated writer is **adopted by presence** (`ARCHITECTURE.md` "The Ledger and its Derived
Views"): it refreshes `LEADERBOARD.md` only when the file already exists.

| Writer / consumer | Location | Behaviour once the file is gone |
|---|---|---|
| Reconcile regen | `utils/py/wave_reconcile.py:2437-2443` | `os.path.exists` false, so it logs "not adopted here" and skips |
| Merge resolver | `utils/releases-merge-resolve.sh:161-224` | Not unmerged and not present, so no regen. A modify/delete conflict already **honours the deletion** (GH-474 block, lines 165-182) |
| Post-write refresh | `utils/py/releases_app.py:1370-1385` | Only HTML views; Markdown refresh removed in #827 |
| Path allowlists | `utils/py/express.py:80,1266`, `harness_paths.py:152`, `hosted_lane_publish.py:51`, `jog_run.py:2750`, `merge-cleanup/scripts/ledger_merge.py:37`, `wave_reconcile.py:2328` | Lists of paths a tool *may* touch; an absent path is a no-op |
| Renderer | `utils/leaderboard.sh:20` | Default output is `$ROOT/LEADERBOARD.md`, so a bare manual run **re-creates** the file and the presence-gated writers above would re-adopt it |

Both automated renderer callers pass `LEADERBOARD_OUTPUT` explicitly
(`wave_reconcile.py:2472`, `releases-merge-resolve.sh:218`). Tests that render pass it too
(`test/gh103-timeline-exporter.sh`, `test/gh57-live-merge-resolve.sh`); `test/gh202-…` builds its
own fixture file. No test asserts the root file exists. `HiQS-Labs/LTVera-Pandas` has no
`LEADERBOARD.md` (contents API 404), so vendored consumers are unaffected.

Doc references that state the file is adopted here: `AGENTS.md:102`, `SOP.md:271`,
`ARCHITECTURE.md:470,504,544`.

Triangulate routing: recon (above) settles the blast radius; debug-mantra's disproof target is
"something regenerates the file after deletion", checked by the smoke below; ponytail cuts the
change to one deletion, one renderer default and three doc edits.

## Plan

1. `git rm LEADERBOARD.md`.
2. `utils/leaderboard.sh`: when `LEADERBOARD_OUTPUT` is unset, write to `$ROOT/LEADERBOARD.md`
   **only if that file already exists** (an adopted repo keeps today's behaviour); otherwise print
   the rendered Markdown to stdout. `--check` with no file to compare exits 2 with "not adopted;
   set LEADERBOARD_OUTPUT". Update the header comment and usage text.
   An explicitly named `LEADERBOARD_OUTPUT` keeps today's behaviour (written, created if absent;
   `--check` against a missing explicit target still reports stale, exit 1). Status text stays on
   stderr in stdout mode so stdout is exactly the Markdown.
3. Docs: `AGENTS.md:102` ("docs and ledger"; drop "LEADERBOARD views"), `SOP.md:271` (drop the
   retired view names, keep the rule), `ARCHITECTURE.md` (mermaid `V2` → "not adopted here";
   prose notes GH-727 retired the committed Markdown view, generator kept; the re-adoption line at
   :545 names the explicit command `LEADERBOARD_OUTPUT=LEADERBOARD.md bash utils/leaderboard.sh`
   beside the bare on-demand `bash utils/leaderboard.sh`), and the linked interactive diagram:
   edit `ARCHITECTURE/ledger-diagram.json:42` (Markdown view → not adopted here) and rebuild
   `ARCHITECTURE/ledger-diagram.html` with `bash utils/swe-diagram/assets/build-diagram.sh
   ARCHITECTURE/ledger-diagram.json` (`ARCHITECTURE/README.md:28-36`).

No `CHANGELOG.md` edit on the branch: this checkout's effective `CHANGELOG_WRITES` mode is `off`
(`ROUTER.md:56`, `PROJECT/PDDA.md:1064-1067`); in that mode no changelog entry is written for this change.

### Deferred (not this PR)

#727 item 4 (drop `LEADERBOARD.md` from the merge-cleanup B1 set, path allowlists and the
resolver `VIEWS` list) waits until no open branch carries the file. Keeping it now is what lets
in-flight PRs such as #1893 resolve their modify/delete conflict through the existing GH-474
deletion path instead of a manual fix. #727 stays open for that item.

### Rejected

- **`.gitignore` entry (#727 item 1).** Rejected: with the file ignored but present, the merge
  resolver's presence check regenerates it and its `git add` then fails on an ignored path; the
  renderer default in step 2 removes the cause instead. Re-adoption stays a deliberate
  "render to the root and commit", as `ARCHITECTURE.md` documents.
- **Deleting `utils/leaderboard.sh`.** The on-demand read is the replacement; keep it.

## Acceptance

Manual checks under `TESTS-RESULTS/2026-12-09+GH-727/` (no new tests, GH-831):

1. **Tree:** `git ls-files LEADERBOARD.md` is empty at the PR head.
2. **On demand, same content:** on the PR head with no root view and `LEADERBOARD_OUTPUT` unset,
   bare `bash utils/leaderboard.sh > out.md` exits 0, and `cmp out.md <explicit>` (full file)
   succeeds against a nonempty `LEADERBOARD_OUTPUT=<tmp> bash utils/leaderboard.sh` render, so
   status text leaking to stdout also fails; the root path stays absent. Then `--check` with no
   root view and no override exits **2**, names the unadopted view and `LEADERBOARD_OUTPUT`, and
   leaves the root path absent. Red control: on base `76d07bbd1` in the same state, `--check`
   exits 1 ("is stale") and the bare command creates the root file and prints only
   "leaderboard: wrote …".
3. **Write paths stop touching it (main path smoke):** in a disposable clone of the PR head, a
   successful `roadmap add` (or `pickup`) on a scratch issue number followed by
   `git status --porcelain` shows only `releases.db`, `releases.sql` (and the doc if passed), and
   `LEADERBOARD.md` is physically absent afterward. (This can already pass on base after #827; it
   witnesses the candidate, not the defect.)
4. **Reconcile no-op (adjacent path):** a **real, non-dry** local reconcile for one already merged
   `development` PR, projections at their default (not `off`), in two clean disposable full clones
   pinned to the PR head and to base. Each run:
   `test "$(git rev-parse HEAD)" = "$EXPECTED_SHA"`, then
   `python3 utils/py/wave_reconcile.py --pr "$MERGED_PR" --skip-branch-check --skip-pull > "$LOG" 2>&1`
   (exit 0), then HEAD re-checked equal. Candidate: `grep -Fx 'wave-reconcile:   (skipping
   leaderboard.sh — LEADERBOARD.md is not adopted here)' "$LOG"` and `test ! -e LEADERBOARD.md`.
   Base control: `grep -Fx 'wave-reconcile:   -> leaderboard.sh' "$LOG"` and
   `test -s LEADERBOARD.md`. `$LOG` lives outside the checkout. Commands, exits and output go to
   `provenance.jsonl`.
5. **In-flight branch merges cleanly:** in a disposable clone, take a branch off base with a
   controlled `LEADERBOARD.md` edit plus a ledger change, `git merge` the PR head (a real merge, so
   `MERGE_HEAD` exists; the GH-474 guarantee does not cover rebase/cherry-pick,
   `releases-merge-resolve.sh:173-189`). Verify: modify/delete index state before resolution;
   `utils/releases-merge-resolve.sh` succeeds and logs "honoured the DELETION of LEADERBOARD.md";
   `git ls-files -u` is empty; the file is absent from the index and disk afterward.
6. **Adopted repo unchanged:** with a stale sentinel `LEADERBOARD.md` present in a scratch copy,
   a bare `bash utils/leaderboard.sh` replaces it with an actual render (today's behaviour).
7. Existing suites pass: `test/gh103-timeline-exporter.sh`, `test/gh57-live-merge-resolve.sh`,
   `test/gh202-wave-reconcile-issue-state.sh`, `test/gh267-express-skill.sh`,
   `test/gh424-roadmap-status-marker.sh`, `test/gh568-releases-md-retired.sh`.

## Preflight bet check

- **Outcome sought:** reconciles and merges stop producing a generated Markdown diff and conflict.
- **Smallest viable bet:** delete the file, stop the bare renderer from re-creating it, fix three
  docs. Not built: allowlist/resolver cleanup, `.gitignore`, any new guard.
- **Alternative rejected:** keep the file and rely on hosted reconcile to refresh it (today's
  state, which is the conflict source); `.gitignore` (above).
- **Rollback:** `bash utils/leaderboard.sh` with `LEADERBOARD_OUTPUT=LEADERBOARD.md`, commit;
  every presence-gated writer resumes. Revert the renderer default with the PR.

## Rating

`rated 60/35/50/85` (pri/sev/appeal/effort), 2026-12-09. Severity 35: merge friction and
review churn, no data loss; recoverable by replaying writers. Priority 60: recurring and rising
(128 vs 97 touching commits, 14-day windows) and it blocked PR #1893 three times on 2026-12-08.
Appeal 50 neutral (no operator score given). Effort 85: one deletion, a small renderer change,
three doc edits.

## Merge evidence

- PR #1896 merged 2026-12-10 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
