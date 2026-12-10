---
Goal: Final QA — GH-727 retire committed LEADERBOARD.md
Date: 2026-12-09
NEXT: Reviewer
STATUS: Approved
---

# Context

Final review for https://github.com/HiQS-Labs/XYZ-forge/issues/727. The plan was approved in
`relay-system/2026-12-09/gh727-plan.codex.md` (round 3).
Plan: `PROJECT/2-WORKING/GH-727-RETIRE-LEADERBOARD-MD.md`. Implementation commit `3a1292368` on branch
`chore/XYZ-forge-gh727-retire-leaderboard-md-2026-12-09` (base `development@76d07bbd1`). Evidence:
`TESTS-RESULTS/2026-12-09+GH-727/README.md` and `provenance.jsonl` (includes the smoke runs: a ledger
write on the main path, plus a real reconcile and an in-flight merge on adjacent paths).

Review the diff with `git diff 76d07bbd1 -- . ':!releases.db' ':!releases.sql' ':!LEADERBOARD.md'`
(`releases.*` carries only the GH-727 row registration; `LEADERBOARD.md` is the deletion).

**Operational envelope.** A local developer CLI and its post-merge reconcile on one machine. The change is
one file deletion, ~25 lines in a shell renderer, and doc/diagram edits. Machinery must stay commensurate.
This repo forbids new tests (`AGENTS.md`, GH-831); a new test file or registry entry in the diff is a
finding. Grade against the plan's requirements and its Deferred / Rejected sections.

## Step A — paraphrase first (GH-1414)

Read ONLY the plan doc and the diff first. Before opening other source files, write:
- **What this delivers** (2–5 sentences)
- **How the existing system works, per these documents** (2–5 sentences)
- **What it's not** (excluded vs deferred; label inference)

## Step B — source-backed validation

Questions:
1. Does `utils/leaderboard.sh` implement plan step 2 exactly: explicit `LEADERBOARD_OUTPUT` wins (created
   if absent; `--check` on a missing explicit target still exit 1), adopted root file is rewritten, else
   stdout with no status text; `--check` with no target exits 2? Any path where status text reaches stdout
   in stdout mode, or `set -u` trips?
2. Do the doc edits (`AGENTS.md`, `SOP.md`, `ARCHITECTURE.md`, `ARCHITECTURE/ledger-diagram.json`, the
   rebuilt `.html`) match plan step 3 and the code? Is the HTML a faithful rebuild (only the spec node
   changed)?
3. **What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the
   observed rejection?** Check each acceptance item's recorded base control in the README. Do the receipts
   observe the real behaviour?
4. Did anything outside the plan slip in (a new writer, allowlist edits, a `.gitignore` entry, a changelog
   edit, a new test)? Is the persisted rating `60/35/50/85` consistent with the evidence?
5. Does `releases.db`/`releases.sql` differ from base only by the GH-727 row?

For any Blocker/Should that asks for a behaviour change, include `Observed input:`, `Affected scope:` and
`Falsifier:` lines (relay protocol). Cite `file:line`. **Your block MUST contain `VERDICT: PASS` or
`VERDICT: FAIL` immediately followed by a non-empty `Basis:` line.** Set STATUS to Approved if it passes;
otherwise hand back with findings.

## Log

### Codex reviewer — final QA

**What this delivers.** Forge drops the tracked Markdown ranking. A developer can still render the full ranking on demand or name a file to save it.

**How the existing system works, per the plan and diff.** The ranking comes from the release ledger. Reconcile refreshes an existing root view, and the merge resolver already handles a branch that modified a view deleted by its merge partner. The old renderer could re-create the root file on a bare invocation and thereby opt the repo back in.

**What's excluded or deferred.** The plan retains the ranking, HTML exporter and existing tests. It rejects ignoring the root file and defers narrowing the resolver and allowlists until branches carrying the view have cleared. I infer that the GH-727 planning row is ordinary task registration.

swept file: yes
VERDICT: PASS
Basis: The tracked view is gone. The candidate prints the same 123,967 bytes as an explicit render and leaves the root absent. The recorded base re-created the file on a bare run and rewrote it during reconcile. Both observations would reject an unchanged candidate.

1. **Renderer.** `utils/leaderboard.sh:22` handles the unset override under `set -u` and assigns `OUT` on every branch. Lines 126–129 send the top list to stderr. Lines 133–151 handle check mode and exit after printing Markdown in stdout mode. With the override unset, `bash utils/leaderboard.sh` exited 0 with empty stderr. With `--top 1`, stdout was byte-identical and stderr had one line. With `--check`, it exited 2 and named the unadopted view and override. Using `LEADERBOARD_OUTPUT="$TMPDIR/review-rank.md"`, the missing-file check exited 1, the write exited 0, and the subsequent check exited 0. The root remained absent throughout.
2. **Docs and diagram.** `AGENTS.md:102` and `SOP.md:270` retain the reconciliation and routine-view rules. `ARCHITECTURE.md:504` and `:543–549` describe retirement, on-demand rendering and explicit re-adoption. Only the Markdown view node changed in the spec and embedded HTML (`ARCHITECTURE/ledger-diagram.json:42`, `ARCHITECTURE/ledger-diagram.html:1183`). `bash utils/swe-diagram/assets/build-diagram.sh ARCHITECTURE/ledger-diagram.json "$TMPDIR/ledger-diagram.html" && cmp "$TMPDIR/ledger-diagram.html" ARCHITECTURE/ledger-diagram.html` exited 0, with 27 nodes and 33 edges.
3. **Acceptance evidence.** In `TESTS-RESULTS/2026-12-09+GH-727/README.md:15–19`, items 1 and 2 reject base on tracking, full output, root creation and the check exit. Item 6 witnesses preservation by replacing a stale adopted file with a full render. Item 3 records a successful pickup that dirtied only the two ledger files (lines 23–26). Item 4 records the decisive real reconcile of PR #1885: base ran the renderer and modified the file, candidate logged one skip and left it absent (lines 30–44; presence check at `utils/py/wave_reconcile.py:2437`). Item 5 records the real merge, its pre-resolution UD index state, prior SQL conflict resolution, the resolver's deletion message and a clean index with the file absent (lines 48–57; deletion branch at `utils/releases-merge-resolve.sh:175`). Item 7 records all six existing suites green (lines 61–68). The clone operations and suites are credited to the producer's receipts at `TESTS-RESULTS/2026-12-09+GH-727/provenance.jsonl:4–8`.
4. **Scope and rating.** A read-only libgit2 tree comparison against `76d07bbd1` found the renderer, view deletion, documentation and diagram, GH-727 plan, registration, receipts and relay files. It found no new writer, test, registry entry, ignore rule, allowlist or changelog edit. A read-only SQLite query for issue 727 returned `(727, 60, 35, 50, 85)`. The stated frequency, recoverable merge friction, neutral appeal and small change support those axes (`PROJECT/2-WORKING/GH-727-RETIRE-LEADERBOARD-MD.md:158–162`).
5. **Ledger scope.** Comparing base and candidate SQLite logical dumps and SQL dump lines found one new roadmap item (`releases.sql:1165`), two receipts for its GID (lines 5099–5100), two events for issue 727 (lines 7219–7220) and the generation advance from 3493 to 3495 (line 3 and its settings row). All data changes belong to this registration. The implementation and reviewed heads have the same logical ledger contents.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->
