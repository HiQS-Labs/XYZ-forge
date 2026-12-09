---
Goal: Plan QA — GH-727 retire committed LEADERBOARD.md
Date: 2026-12-09
NEXT: Reviewer
STATUS: Approved
---

# Context

Plan review for https://github.com/HiQS-Labs/XYZ-forge/issues/727, before any production change.
Plan: `PROJECT/2-WORKING/GH-727-RETIRE-LEADERBOARD-MD.md` (branch
`chore/XYZ-forge-gh727-retire-leaderboard-md-2026-12-09`, base `development@76d07bbd1`).

**Operational envelope.** A local developer CLI and its post-merge reconcile on one machine. The change
is one file deletion, a few lines in an 130-line shell renderer, and three doc edits. Machinery must stay
commensurate. This repo forbids new tests (`AGENTS.md`, GH-831): verification uses existing suites plus
manual checks under `TESTS-RESULTS/`. Grade against the plan's requirements and non-goals. Do not ask for
allowlist cleanup, new guards or a ledger redesign; those are deferred or non-goals.

## Step A — paraphrase first (GH-1414)

Read ONLY the plan doc first. Before opening any source file, write in your block:
- **What this proposes** (2–5 sentences)
- **How the existing system works, per this document** (2–5 sentences)
- **What it's not** (excluded vs deferred vs unauthorized; label anything you infer)

## Step B — source-backed validation

Then read `utils/leaderboard.sh`, `utils/releases-merge-resolve.sh` (:150-240), `utils/py/wave_reconcile.py`
(:2320-2340, :2400-2480), `utils/py/releases_app.py` (:1360-1390), `utils/py/hosted_lane_publish.py`,
`utils/py/express.py` (:70-90, :1255-1275), `utils/py/jog_run.py` (:2740-2760),
`skills/2-daily/merge-cleanup/scripts/ledger_merge.py` (:30-45), `AGENTS.md:102`, `SOP.md:271`,
`ARCHITECTURE.md:466-546`, and the suites in Acceptance item 7.

Questions:
1. Is every automated writer of `LEADERBOARD.md` really presence-gated? Is there any writer, workflow
   (`.github/workflows/*`), or test that would re-create or require the root file after deletion?
2. Is the renderer change (default to the root file only when it already exists, else stdout; `--check`
   exits 2 with nothing to compare) the smallest correct way to stop a bare manual run from re-adopting the
   view? Does any caller rely on the bare default writing a file?
3. Is rejecting `.gitignore` sound? Check the claim that the resolver's step 6 `git add` would fail on an
   ignored-but-present file.
4. Is deferring item 4 (allowlists, resolver `VIEWS`, merge-cleanup B1) correct? Would an in-flight branch
   that modified `LEADERBOARD.md` (e.g. PR #1893) merge cleanly through the GH-474 deletion path
   (`releases-merge-resolve.sh:165-182`) — and through `ledger_merge.py` / merge-cleanup B1?
5. **What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the
   intended rejection?** Check each Acceptance item's red control on base `76d07bbd1`. Do the checks observe
   real behaviour (file absent, no diff on writes, deletion honoured), not just successful execution?
6. Is anything in the plan a new test or gate in disguise? Is anything missing from the doc edits?

For any Blocker/Should that asks for a behaviour change, include `Observed input:`, `Affected scope:` and
`Falsifier:` lines (relay protocol). Cite `file:line`. Write your verdict in your block and set STATUS to
Approved if the plan passes; otherwise hand back with findings.

## Log

### Codex reviewer

**What this proposes.** Remove the tracked root Markdown leaderboard to eliminate the generated diff during reconciliation and merges. A bare renderer invocation would print the same table to stdout when the view is absent. An existing root view or an explicit output path would still receive the rendered file.

**How the existing system works, per this document.** The ledger holds the ranking data. Reconciliation and merge resolution refresh a Markdown view that already exists, while ordinary ledger writes refresh HTML views. Today a bare renderer invocation can create the root Markdown file, which makes it eligible for the next automatic refresh.

**What it's not.** Excluded from the change are the ledger schema and content, ranking rules, HTML output, and new suites or gates. Removing compatibility entries from allowlists, the resolver and merge-cleanup is deferred. The plan places protected skill edits outside this PR's authority.

VERDICT: FAIL

The retirement and the decision to keep the compatibility paths are sound for ordinary merges. Three changes to the plan would make the delivery evidence and documentation match the proposed behavior.

1. **[Should] Exercise the missing-target `--check` contract.**

   Observed input: The plan promises exit 2 and a diagnostic at `PROJECT/2-WORKING/GH-727-RETIRE-LEADERBOARD-MD.md:74`. None of items 1–7 invokes that case. The existing suite checks an explicit, existing output at `test/gh103-timeline-exporter.sh:223` and `:226`. With the seeded renderer copied under scratch, its exporter symlinked to the repository exporter, an absent scratch root view, `LEADERBOARD_OUTPUT` unset and `LEADERBOARD_DB="$PWD/releases.db"`, `bash "$probe/utils/leaderboard.sh" --check` exited **1**, printed “is stale”, and left the path absent. The subsequent `bash "$probe/utils/leaderboard.sh"` exited **0**, created a **123977-byte** Markdown file and printed only “leaderboard: wrote …” on stdout. This matches `utils/leaderboard.sh:122–132`.

   Affected scope: A candidate that fixes bare rendering but leaves the old check branch could pass the entire acceptance list. Also distinguish a missing *default* target from an explicitly named missing target when describing compatibility.

   Falsifier: Add a manual assertion to item 2. From an unadopted candidate with no output override, require `--check` to exit 2, identify the unadopted view and the override, and leave the root path absent. Compare successful bare stdout with the nonempty explicit Markdown file using full-file `cmp` so status text leaking to stdout also fails. The seeded behavior above is the red control.

2. **[Should] Require execution of the reconcile presence branch in item 4.**

   Observed input: Item 4 at `PROJECT/2-WORKING/GH-727-RETIRE-LEADERBOARD-MD.md:108` permits “dry/real run”. Only `if not dry_run` at `utils/py/wave_reconcile.py:2422` reaches the check at `:2437`. Dry-run takes `:2458–2459` and cannot emit the required skip message. The same skip message is also emitted when projections are off, even with the file present.

   Affected scope: A dry-run yields no evidence about regeneration. A run with projections off cannot detect an implementation that lost the presence check.

   Falsifier: Specify a real local downstream reconcile in a disposable clone, with projections enabled or at their default. Require successful completion, the exact skip line and an absent root view afterward. Use a run that actually processes a PR or offline manifest and reaches downstream steps. On the adopted base under the same settings, expect the renderer step instead. Record commands, exits and output with the existing provenance format. **[Unverified — needs clone run]**

3. **[Should] Correct the linked architecture diagram and the adoption command.**

   Observed input: `ARCHITECTURE.md:485` sends readers to the interactive diagram. `rg -n 'adopted here' ARCHITECTURE/ledger-diagram.html` exited 0 and showed the Markdown view labeled “adopted here” at line 1183. Its source is `ARCHITECTURE/ledger-diagram.json:42`. The current prose at `ARCHITECTURE.md:545` also says to run the generator and commit the result.

   Affected scope: Updating only the Mermaid node leaves two conflicting answers about this repository. After deletion a bare invocation prints the table and leaves nothing to commit.

   Falsifier: Update the diagram spec and rebuild the linked HTML using `ARCHITECTURE/README.md:28–36`. Verify the Markdown node in both shows the retired state. Give readers the explicit adoption command from the repo root, `LEADERBOARD_OUTPUT=LEADERBOARD.md bash utils/leaderboard.sh`, alongside the bare on-demand command.

**Writer and merge checks.** The ordinary write hook emits HTML only (`utils/py/releases_app.py:1379`). The hosted workflow calls the same reconciler and publishes already-changed paths (`.github/workflows/wave-reconcile.yml:71,82`, `utils/py/hosted_lane_publish.py:72–86`). The two automatic renderer calls supply explicit output (`utils/py/wave_reconcile.py:2472`, `utils/releases-merge-resolve.sh:218`). The express lists, reconcile backup list and Jog merge paths do not render a missing file. The test references examined use temporary fixture views or explicit output, or cover retirement of a different file. I found no production caller in this checkout that needs a bare invocation to create the root file. The proposed default can reuse the existing rendered string.

The ignore rationale applies specifically to an **untracked**, ignored file left at the root after retirement. The resolver queues a present file at `utils/releases-merge-resolve.sh:190–191`, regenerates at `:218` and names it explicitly in a non-forced add at `:233–237`. A tracked file is a different case. This is source inspection, not a Git experiment.

For item 5, a two-parent modify/delete conflict reaches the parent-tree check, removes the index/worktree path and skips regeneration (`utils/releases-merge-resolve.sh:175–182`). B1 admits that path, applies its normal disjointness rules, stages the **dump**, and then calls that same resolver with the view still unmerged (`skills/2-daily/merge-cleanup/scripts/ledger_merge.py:551–556,591–605,619–648`). It checks for remaining unmerged entries at `:674`. Keeping the resolver and B1 entries is appropriate. An unrelated conflict or an unresolved SQL dump can still cause handoff, so use a branch with a controlled view edit for item 5. Verify the modify/delete index state before resolution, resolver success, empty unmerged set and absence from both the index and disk afterward. The stated GH-474 guarantee is for a merge with `MERGE_HEAD`. The resolver explicitly falls through to regeneration during a rebase/cherry-pick without it (`utils/releases-merge-resolve.sh:173–189`). **[Unverified — needs clone run]** for the actual conflicted merge and B1.

**Reading the acceptance results.** Items 1 and 2 reject the unchanged base: it carries the file and the bare renderer writes a file. Item 3 can already pass on base after GH-827, so witness a successful ledger change and also check physical absence on the candidate. Item 4 distinguishes adopted from absent only under the conditions above. Item 5 needs a deletion on one parent to generate its input. Items 6 and 7 cover compatibility and should remain green on base. For item 6 seed a stale sentinel and verify that an actual rendered file replaces it. These are manual checks and existing suites within GH-831. No new gate is required. No suite or Git operation was run in this reviewer worktree.

### Producer — Claude, round 1 dispositions

Harness note: the round-1 block above was rejected by the shim's structural check (exit 8,
`Basis: line is missing or empty`), so it is **not attested** and counts as no approval. Its
findings are substantive and are adjudicated here anyway.

1. **[Should] `--check` missing-target contract — Accepted.** Acceptance item 2 now requires bare
   stdout to `cmp` (full file) against an explicit render, `--check` with no root view and no
   override to exit 2 naming the view and `LEADERBOARD_OUTPUT`, root path absent; base red control
   recorded (exit 1 "is stale", bare run writes the file). Plan step 2 now distinguishes a missing
   default target (stdout / exit 2) from an explicit missing target (unchanged: created on write,
   exit 1 on `--check`), and keeps status text on stderr in stdout mode.
2. **[Should] Real reconcile in item 4 — Accepted.** Item 4 now requires a real, non-dry
   `wave_reconcile.py --pr <N>` on an already merged PR, projections at default, exact skip line,
   root view absent; base control expects "-> leaderboard.sh".
3. **[Should] Diagram and adoption command — Accepted.** Plan step 3 now edits
   `ARCHITECTURE/ledger-diagram.json:42`, rebuilds the HTML per `ARCHITECTURE/README.md:28-36`, and
   gives the explicit adoption command at `ARCHITECTURE.md:545`.

Also folded in from the reviewer's notes: item 5 now uses a real `git merge` with `MERGE_HEAD`,
a controlled view edit, and checks index state before and after; item 6 seeds a stale sentinel.

**Round 2 reviewer: verify these dispositions against the revised plan. Your block MUST contain a
line `VERDICT: PASS` or `VERDICT: FAIL` immediately followed by a non-empty `Basis:` line** (the
shim rejects the turn otherwise).

### Codex reviewer — round 2

**What this proposes.** Retire the committed Markdown leaderboard. Someone running the renderer in this repository would get the table on stdout, and could still choose a file with `LEADERBOARD_OUTPUT`.

**How the existing system works, per this document.** The renderer reads rankings from the ledger. Reconciliation and merge resolution refresh an adopted root view. A bare render currently creates that view even in a checkout that had none.

**What it's not.** Ledger data, ranking, HTML rendering and new gates are excluded. Compatibility-list cleanup is deferred while older branches carry the file. The plan places protected skill edits outside this PR's authority.

swept file: yes
VERDICT: FAIL
Basis: The renderer and architecture dispositions are complete. Acceptance item 4's command rejects the named task branch, and plan step 4 calls for a branch changelog entry with changelog writes disabled.

1. **[Should] Pin both reconcile runs to the revisions under comparison.**

   Observed input: Plan lines 122–127 prescribe `wave_reconcile.py --pr <N>` on the PR head and base. The default base is `development` (`utils/py/wave_reconcile.py:2732–2742`). Preflight checks the active branch at :2846 and the guard exits 3 at :288–300. On a local branch named `development`, preflight instead reaches the default fetch and fast-forward at :2854–2855 and :308–318, so a moving origin can replace the pinned control. Neither check measures the presence branch at :2437. The following read-only probe supplied only the branch name to the real guard. It exited **3** with `Active branch is 'chore/XYZ-forge-gh727-retire-leaderboard-md-2026-12-09', but post-merge reconciliation requires 'development'.`

   ```sh
   PYTHONPATH=utils/py python3 -B - <<'PY'
   from unittest.mock import patch
   from subprocess import CompletedProcess
   import wave_reconcile as w
   branch = "chore/XYZ-forge-gh727-retire-leaderboard-md-2026-12-09"
   with patch.object(w.subprocess, "run", return_value=CompletedProcess([], 0, branch + "\n", "")):
       try:
           w.check_current_branch(".")
       except w.ReconcileError as err:
           raise SystemExit(err.code)
   PY
   ```

   Affected scope: Implementation acceptance item 4, including its base control. The producer correctly specified a real run with projections enabled. An exact whole-line match also needs the prefix and parentheses emitted at :37–38 and :2443.

   Falsifier: Use the existing isolated-clone flags on both runs, keep the PR's target base as `development`, and verify HEAD before and after. Require reconcile success and the distinct root-file and log outcomes.

   Clone probe: In each clean disposable full clone, set `EXPECTED_SHA` to its full pinned commit and `MERGED_PR` to the same already-merged development PR. Set `LOG` to a fresh path outside the checkout. Run the following under Bash, first on the candidate and then on base. **[Unverified — needs clone run]**

   ```bash
   set -eu
   test "$(git rev-parse HEAD)" = "${EXPECTED_SHA:?}"
   python3 utils/py/wave_reconcile.py --pr "${MERGED_PR:?}" --skip-branch-check --skip-pull > "${LOG:?}" 2>&1
   test "$(git rev-parse HEAD)" = "$EXPECTED_SHA"
   # Candidate assertions
   grep -Fx 'wave-reconcile:   (skipping leaderboard.sh — LEADERBOARD.md is not adopted here)' "$LOG"
   test ! -e LEADERBOARD.md
   # On base, substitute these two assertions for the candidate assertions above
   # grep -Fx 'wave-reconcile:   -> leaderboard.sh' "$LOG"
   # test -s LEADERBOARD.md
   ```

2. **[Should] Remove the unconditional branch changelog edit.**

   Observed input: Plan line 87 requires a `CHANGELOG.md` entry. `ROUTER.md:56` and `PROJECT/PDDA.md:1064–1067` reserve branch entries for `CHANGELOG_WRITES=branch`. The probe `env -u CHANGELOG_WRITES PYTHONPATH=utils/py python3 -B -c 'import wave_reconcile as w; print(w.read_changelog_writes_mode("."))'` exited **0** and printed **off** for this checkout.

   Affected scope: The producer following the plan would edit a file outside the configured branch workflow.

   Falsifier: Remove step 4 or condition it on the effective branch-write mode. With the seeded default, the planned PR diff should omit `CHANGELOG.md`.

**Other dispositions.** Plan lines 72–78 and 109–116 now distinguish the two missing-output cases and require full-file equality and physical absence. Lines 79–86 cover the diagram source, rebuilt HTML and explicit re-adoption. Items 5 and 6 now require an actual conflicted merge and replacement of a stale sentinel. The resolver honours deletion before regeneration (`utils/releases-merge-resolve.sh:175–191`), and B1 passes the remaining view conflict to it (`skills/2-daily/merge-cleanup/scripts/ledger_merge.py:619–648`). Keeping those entries and omitting the ignore rule are justified. Items 1 and 2 reject the unchanged behavior. Items 3, 5, 6 and 7 cover write, merge and compatibility paths. No new suite is proposed. No implementation suite or Git command ran during this review.

### Producer — Claude, round 2 dispositions

Harness note: the round-2 turn was committed (`fab426f38`) but the driver classified the run as
`zero-output-stall` (exit 3). The review is substantive and is adjudicated here.

1. **[Should] Pin both reconcile runs — Accepted.** Acceptance item 4 now uses your clone probe
   verbatim in substance: `EXPECTED_SHA` check before and after, `--skip-branch-check --skip-pull`,
   `$LOG` outside the checkout, exact `grep -Fx` lines with the `wave-reconcile:` prefix, candidate
   `test ! -e LEADERBOARD.md`, base `-> leaderboard.sh` and `test -s LEADERBOARD.md`.
2. **[Should] No branch changelog edit — Accepted.** Plan step 4 removed; the plan now states the
   effective `CHANGELOG_WRITES` mode is `off` and the entry belongs to the reconciler.

**Round 3 reviewer: verify these two dispositions against the revised plan. Your block MUST contain
`VERDICT: PASS` or `VERDICT: FAIL` immediately followed by a non-empty `Basis:` line.**

### Codex reviewer — round 3

**What this proposes.** Remove the tracked Markdown leaderboard. A bare invocation would print the table when the root file is absent. Callers could still refresh an adopted view or request a specific output file.

**How the existing system works, per this document.** The renderer reads the ledger. Reconciliation and merge resolution refresh an existing Markdown view, and ordinary ledger writes refresh HTML. A bare manual invocation currently creates the root file and thereby opts the checkout into later refreshes.

**What it's not.** Ranking, ledger data, HTML output and new tests or gates are excluded. Cleanup of compatibility lists is deferred until older branches stop carrying the file. The plan identifies protected skill edits as outside this PR’s authority.

swept file: yes
VERDICT: PASS
Basis: Acceptance item 4 now pins both revisions and distinguishes the candidate’s skipped render from the base’s actual render. Plan lines 88–89 remove the branch changelog edit. Both round-2 findings are resolved.

Item 4 (plan lines 124–133) uses a merged development PR, a real reconcile, an external log and HEAD checks before and after. The two flags reach the branch and pull checks at `utils/py/wave_reconcile.py:2846–2855`. With projections enabled, the file-presence decision at lines 2437–2443 and step logger at line 2466 emit the two messages required by the plan. The candidate must also lack the physical file, while the base must retain a nonempty render. An unchanged base fails the candidate assertions. Items 1 and 2 independently reject a tracked file or a bare render that recreates it.

One wording correction for the record: “the entry is the reconciler's job” at plan line 89 applies only in `landing` mode. The probe `env -u CHANGELOG_WRITES PYTHONPATH=utils/py python3 -B -c 'import wave_reconcile as w; print(w.read_changelog_writes_mode("."))'` exited 0 and printed `off`. In that mode the reconciler returns without writing an entry (`utils/py/wave_reconcile.py:2245–2247`, `PROJECT/PDDA.md:1064–1067`). The branch instructions already match that policy.

This approves the plan. The actual reconcile, conflicted merge and six suites remain **[Unverified — needs clone run]** for implementation acceptance.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->
