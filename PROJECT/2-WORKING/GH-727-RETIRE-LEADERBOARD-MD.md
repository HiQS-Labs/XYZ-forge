---
gh_issue: 727
source: https://github.com/HiQS-Labs/XYZ-forge/issues/727
title: "Retire committed LEADERBOARD.md; render the leaderboard from releases.db on demand"
status: Active
created: 2026-12-09
updated: 2026-12-09
owner: start-task (operator request 2026-12-09: "remove LEADERBOARD.md as a generated file in the system")
doc_type: chore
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
| Recon and plan, 2026-12-09. | Plan QA (Codex relay), then implement. |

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
3. Docs: `AGENTS.md:102` ("docs and ledger"; drop "LEADERBOARD views"), `SOP.md:271` (drop the
   retired view names, keep the rule), `ARCHITECTURE.md` (mermaid `V2` → "not adopted here";
   prose notes GH-727 retired the committed Markdown view, generator kept).
4. `CHANGELOG.md` entry.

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
2. **On demand, same content:** `bash utils/leaderboard.sh` on the PR head prints Markdown whose
   table rows equal those of `LEADERBOARD_OUTPUT=<tmp> bash utils/leaderboard.sh` (byte-equal),
   and creates no `LEADERBOARD.md` at the root. Red control: the same bare command on base
   `76d07bbd1` creates/rewrites the root file.
3. **Write paths stop touching it (main path smoke):** in a disposable clone of the PR head, a
   `roadmap add` (or `pickup`) on a scratch issue number followed by `git status --porcelain`
   shows only `releases.db`, `releases.sql` (and the doc if passed), never `LEADERBOARD.md`.
4. **Reconcile no-op (adjacent path):** `wave_reconcile.py` dry/real run in a disposable clone
   logs "skipping leaderboard.sh — LEADERBOARD.md is not adopted here" and leaves no
   `LEADERBOARD.md`.
5. **In-flight branch merges cleanly:** in a disposable clone, merge the PR head into a branch
   that modified `LEADERBOARD.md` (e.g. #1893's head) and run `utils/releases-merge-resolve.sh`;
   it logs "honoured the DELETION of LEADERBOARD.md" and the file stays deleted.
6. **Adopted repo unchanged:** with a `LEADERBOARD.md` present in a scratch copy, a bare
   `bash utils/leaderboard.sh` rewrites that file (today's behaviour).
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
