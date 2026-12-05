---
gh_issue: 1840
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1840
title: "start-task: smoke and other helper clones can never be retired (dirty and unpushed by design)"
status: "Active (2-WORKING)"
created: 2026-12-05
updated: 2026-12-05
owner: start-task
doc_type: bugfix
effort: 2
complexity: 3
risk: 3
phases: 1
goal: "The published-PR retirement driver retires a smoke cell clone whose dirty files and local-only commits are reproduced byte-for-byte by an evidence receipt at the live PR head, after every existing scanner safety check passes; any other cell is kept with a named reason."
---

# GH-1840 · Published-PR retirement accepts smoke cells whose evidence is at the PR head

## Status

| What was just completed | What's next |
|---|---|
| v2 round 1 FAIL (Codex, `relay-system/2026-12-05/gh1840-plan-qa-v2.md`): git-normalized working-tree capture, path-collapsing redaction, remote-tracking refs trusted as published, clean evidence-listed cells skipping the proof, and non-ignored private payloads published. Revised: a closed evidence-path list read from the receipt at the PR head, raw on-disk bytes for every path, content-only injective redaction, a published base commit as the boundary, evidence required for every listed cell, and session checks re-run after the match. v1 (skill prose) failed three rounds in `gh1840-plan-qa.md`; the operator chose this driver re-plan. | Codex plan QA v2 round 2. |

## Rating (2026-12-05, existing `rated` vocabulary)

`pri 40 / sev 35 / appeal 50 / effort 80` (unchanged from v1; effort grows from a skill edit to a driver change but stays in the same band). Consequence: disk is consumed and never reclaimed (the #1790 run left six 352 MB clones, about 2.1 GB, on a machine already low on space), and an operator must hand-verify each clone before deleting it. No work is lost. Recurrence: one observed run in 14 days; multi-cell smokes are new, so the trend is unknown. Same class as umbrella #1359.

## Observed problem

1. `/start-task` Step 7 records smoke clones in the Checkout Manifest (`skills/1-hourly/start-task/SKILL.md:336`), so Step 9 must retire them.
2. A smoke cell whose run leaves output in its checkout (the #1790 cells: an edited relay file plus local-only commits) cannot be retired. `inspect_checkout` returns `PRESERVE_DIRTY` (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:1262-1267`); a clean tree would still be `PRESERVE_UNPUSHED` (`:1285-1288`). The skill's fallback for out-of-scope helpers requires a clean tree (`SKILL.md:495-503`).
3. On 2026-12-05 the six #1790 cells were checked by hand against PR #1800's receipts and deleted; only absolute paths replaced by `<TMPDIR>`/`<WORKSPACE>` differed (issue #1840 body). This plan turns that hand comparison into driver code.

## Recon (what the driver already does)

- `retire_published_checkouts` (`merge_cleanup.py:3030-3098`) admits each `--checkout` path (absolute, no symlink, not the primary or CWD or their ancestors, has `.git`, inside `primary_safe_roots`, distinct, canonical origin), then runs `inspect_checkout` and `refresh_for_teardown`, and calls `teardown_checkout`, which acts only on `SAFE_REMOVE_*` (`:2108`) and moves a standalone clone to `~/.Trash` (`:2153-2172`).
- `inspect_checkout` runs every query **before** the disposition chain: `.git` type (`scan_clones.py:1121-1131`), safe-root boundary (`:1135-1139`), full porcelain status with untracked files (`:1149-1152`, `checkout_status` at `:1367`), stash list (`:1165-1171`), ref provenance including the live published PR head (`:1174-1183`, `published_pr_head` at `:636-674`, `classify_local_refs` at `:677`), linked-worktree listing (`:1186-1196`), driver lock (`:1199`). Failures go to `query_failures`. The chain then returns, in order: lock, tick claim, unverified claim, open handles, unverified idle (`:1227-1259`), then **dirty** (`:1262`), then query failures, ignored files (linked worktrees only), stash, unpushed, parent clone, unsafe root (`:1269-1297`).
- So a `PRESERVE_DIRTY` or `PRESERVE_UNPUSHED` verdict already means the lock, claim and idle checks passed. What the dirty early return skips is evaluation of fields that were already computed: `query_failures`, `stash_count`, `linked_worktrees`, `safe_deletable`.

## Preflight bet check

- **Outcome sought:** a smoke run stops leaving clones on disk; each cell's output is in the PR; nothing is removed that the PR does not hold, and nothing is published that the smoke did not declare as evidence.
- **Smallest viable bet:** one renderer, one writer mode and one check inside `--retire-published-pr` in `merge_cleanup.py`. The smoke script declares a closed list of evidence paths and writes a receipt; Step 9 names the receipt; the driver proves the cell holds nothing outside that list and nothing the receipt at the live PR head does not reproduce, then hands a `SAFE_REMOVE_CLONE` record to the existing teardown.
- **Not built:** no change to `scan_clones.py` or its disposition order; no new removal path; no support for linked worktrees, merge commits, stashes, staged changes, annotated local tags, index flags, symlinked or non-regular evidence files, or any untracked/ignored/modified path outside the declared list (each keeps the cell, named); no new suite or registry entry (GH-831).
- **Alternatives rejected:** v1 skill-prose capture (three FAIL rounds); an exception inside `inspect_checkout` (changes every scan caller); publishing the whole dirty state (round-1 finding: leaks undeclared payloads); hand verification (the current failure).
- **Rollback / containment:** the mode runs only for paths given `--evidence`; every other path is today's behaviour. Revert the commit to remove it. Removal is still the existing Trash move.

## Plan

### 1. Receipt contract

A receipt is a directory under `TESTS-RESULTS/` holding exactly:
- `evidence.txt`: sorted lines `base <sha>`, `path <repo-relative path>` (the declared evidence list), `ref <refname> <sha>`, `commit <sha>`, `file <path> <mode> present|absent`, `redact <PLACEHOLDER>` (placeholder names only; the private values never enter the receipt).
- `commits.patch`: `git log --reverse --no-color --format=fuller --binary --full-index -p` for the listed commits, oldest first, redacted.
- `files/<path>`: the redacted raw on-disk bytes of each declared path that is present.

`base` is the commit the cell was cloned at (the task branch head at smoke time). The declared list is closed: it is written by the smoke script, committed with the receipt and reviewed in final QA. At check time the driver reads the list from the receipt **at the PR head**, never from the cell or the command line.

### 2. Renderer (`render_cell_evidence(cell, base, paths, redactions)`)

Every git call uses `GIT_OPTIONAL_LOCKS=0`, `-c core.fsmonitor=false -c core.untrackedCache=false`, checks its exit status and treats non-empty stderr as failure. Returns the receipt bytes or a named refusal. Refusals:
- **Shape:** `.git` is not a directory; `git worktree list --porcelain` names another path; `git stash list` non-empty; `git rev-list --merges --all --not <base>` non-empty; any annotated local tag (`for-each-ref --format=%(objecttype) refs/tags` shows `tag`); any ref outside `refs/heads/`, `refs/tags/`, `refs/remotes/`, plus `HEAD`.
- **Index:** any index entry differs from `HEAD` (`git diff --cached --quiet HEAD` exits non-zero), or `git ls-files -v` shows an assume-unchanged (lowercase) or skip-worktree (`S`) flag. Smoke cells do not need staged state; refusing it removes the index from the proof.
- **Undeclared state:** `git status --porcelain=v1 -z --untracked-files=all --ignored` lists any path outside the declared list (modified, deleted, untracked **or ignored**). Its bytes are never read.
- **Raw bytes of tracked files:** every tracked path outside the declared list must hash, with `git hash-object --no-filters --stdin-paths` on the on-disk file, to its `HEAD` blob id (`git ls-files -s`), with the same mode. This catches content Git's attributes or stat cache would normalize or hide. A repo whose checkout filters change bytes fails this and keeps the cell (safe failure).
- **Declared paths:** each present declared path must be a regular file (no symlink, no directory) under the cell; its mode is recorded.
- **Local-only commits:** `git rev-list --topo-order --reverse --all --not <base>` lists every commit reachable from any ref (including `refs/remotes/*` and `HEAD`) and not from `base`. Each listed commit's changed paths (`git diff-tree --no-commit-id -r --name-only`) must be within the declared list. Each ref whose tip is not reachable from `base` is listed with its sha. Remote-tracking refs are not trusted as published; they are treated like any other local ref.
- **Redaction:** each `--redact <PLACEHOLDER>=<absolute path>` pair (placeholder matching `<[A-Z_]+>`, distinct placeholders, distinct paths) applies to **content bytes only** (`files/*` and the bodies of `commits.patch`), longest path first. Paths in `evidence.txt` and in patch headers are never redacted; a declared or committed path containing a redaction value is refused. If any placeholder token already occurs in a raw input, the renderer refuses (ambiguity). With no pre-existing placeholders and distinct pairs, the substitution is reversible, so two different raw inputs cannot render the same receipt.

### 3. Writer (`--write-evidence CELL --evidence-base SHA --evidence-path P [...] --evidence-out DIR [--redact ...]`)

Renders and writes the receipt into an empty or absent `DIR`. A refusal prints the reason and exits 2 without writing, so the smoke run learns at capture time that its cell will be kept. No network, no inspection, no removal. `--primary` stays required by the parser and is unused by this mode.

### 4. Check inside published retirement (`--evidence CELL=RECEIPT_DIR`, repeatable, plus `--redact`)

In `retire_published_checkouts`, for every admitted path that has an `--evidence` entry (an entry naming no admitted path fails the run), whatever its verdict:
1. **Live head and receipt:** resolve the PR head once with the existing `published_pr_head` on the cell. `git ls-tree -r -z <head> -- <RECEIPT_DIR>/` must list only `evidence.txt`, `commits.patch` and `files/*`, all mode 100644. Read the receipt blobs with `git cat-file blob`. Read `base` and the declared list from that `evidence.txt`.
2. **Published base:** `git merge-base --is-ancestor <base> <head>` must succeed, so everything reachable from `base` is in the PR.
3. **Match:** render the cell with that base, that list and the given `--redact` pairs; compare every file byte-for-byte with the receipt blobs, with no file missing on either side. A refusal or the first differing file keeps the cell, named.
4. **Fresh inspection:** only now run `inspect_checkout` and `refresh_for_teardown` (no network beyond what they already do). The verdict must be `SAFE_REMOVE_CLONE`, `PRESERVE_DIRTY` or `PRESERVE_UNPUSHED`; every other verdict (lock, claim, idle, unverified, query failure, unsafe root) is binding. Then require from the same fresh record: `query_failures` empty, `stash_count == 0`, `checkout_type == "standalone_clone"`, `linked_worktrees` empty, `safe_deletable` true.
5. **Re-render locally:** render again (no network) and compare to the receipt bytes already read. This closes the gap between the match and the fresh session checks; the remaining window from here to the Trash move is the one the driver already has.
6. On success set `disposition = "SAFE_REMOVE_CLONE"`, `disposition_reason = "evidence matched PR #N head <sha12> at <RECEIPT_DIR>"`, keep `scan_disposition`, and call the existing `teardown_checkout`. Dry run prints the same verdict and the existing `[DRY RUN] Would remove` line.

Paths without an `--evidence` entry follow today's code unchanged.

### 5. start-task skill (`skills/1-hourly/start-task/SKILL.md`)

- Naming (`:145-150`): a smoke cell is `<folder>-smoke-<cell>`, same location and canonical-origin rule as `-gate`/`-verify`; the resume scan ignores it like other helpers.
- Step 7 (`:336`): a smoke cell whose run leaves output in its checkout declares its evidence paths and ends its run with `--write-evidence`; the receipt is committed to the task branch. A writer refusal is reported in the smoke result and the cell is listed as kept. The manifest records cell path, receipt dir and redaction pairs (private handoff state).
- Step 9 (`:477-489`): when any manifest cell has a receipt, select `$CLEANUP_DRIVER` as the first candidate whose `--help` lists both `--retire-published-pr` and `--evidence`; if none does, retire other helpers with the first `--retire-published-pr` driver as today and report each cell kept with reason "no evidence-capable driver". Pass `--checkout <cell> --evidence <cell>=<receipt dir>` and the recorded `--redact` pairs in the same preview and execute. A refusal is binding.

## Acceptance checks

Fixture: a sibling cell `<this task folder>-smoke-fixture`, cloned from this task clone (so it inherits `refs/remotes/origin/*` from the task clone's local branches) with canonical origin set, base = the task branch head. Declared paths: one tracked file and one new file. It gets one local-only commit touching a declared path, one unstaged edit to the tracked declared file and the new untracked declared file. Its receipt is written with `--write-evidence` and committed to this task's branch; the checks run against the live head of this task's open, non-draft PR. A second receipt dir with `files/<new file>` removed is committed for A3. Every check first shows the candidate control reaching the match on an unmutated cell, then applies one mutation. Observations go under `TESTS-RESULTS/2026-12-05+GH-1840/` with `provenance.jsonl`.

- **A1 (same-input red control):** the same cell and PR without `--evidence`: `PRESERVE_DIRTY`, kept. With `--evidence`: `SAFE_REMOVE_CLONE` with the evidence reason.
- **A2 (retires on a match):** `--execute` moves the cell to `~/.Trash`; the receipt at the head holds the commit, the edit and the new file.
- **A3 (receipt incomplete at the head):** the complete receipt exists locally; the check against the second dir keeps the cell, naming the missing file.
- **A4 (change after capture):** append one byte to the new file: kept, naming `files/<new file>`.
- **A5 (undeclared payload):** add untracked `smoke.env` with a dummy secret, and separately an ignored `temp/local.txt`: writer refuses and check keeps the cell, naming each path; the dummy value is in no receipt.
- **A6 (normalization):** commit `.gitattributes` with `result.txt text eol=lf` as part of the fixture base, then replace a declared `result.txt` `LF` with `CRLF` after capture: kept (raw bytes differ). Mark an undeclared tracked file assume-unchanged and edit it: kept, naming the index flag.
- **A7 (inherited ref):** the task clone gets a local unpublished commit `C` before cloning, so the cell inherits `origin/<branch>` at `C`: the writer lists `C` and the ref; a path outside the list in `C` refuses. Adding a local branch at `C` after capture keeps the cell, naming `evidence.txt`.
- **A8 (staged-only):** stage a new version of the tracked declared file and restore the working bytes: kept, naming the index.
- **A9 (clean listed cell):** a cell with no local state beyond an ignored file, listed with `--evidence`: kept, naming the ignored path (no clean bypass). A linked worktree listed with `--evidence`: kept, naming the shape.
- **A10 (live process after the match):** the clone probe from the round-1 review block, a `sleep` holder started during rendering: kept as `ACTIVE_PROCESS`.
- **A11 (old driver first):** with a driver lacking `--evidence` first in the Step 9 order, the walkthrough selects the capable one, or reports the cell kept with the capability reason.
- **A12 (no regressions):** in a disposable full clone, baseline then candidate for `test/gh436-merge-cleanup.py`, `test/gh534_phase_a_tests.py`, `test/gh534_phase_b_tests.py`, `test/gh534_phase_c_tests.py`, `test/gh645-merge-cleanup-xyz-tools.sh`, `test/gh674-merge-cleanup-hosted-lookup.sh`, `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh` (report the known pre-existing failure at `:33,41` vs `SKILL.md:328`), `test/gh616-start-task-commensurate-envelope.sh`; then PDDA (`utils/pdda/pdda.sh run`) and the classified final gate.

## Test scope

No new suites or registry entries (GH-831). A1-A11 are a manual smoke against the real PR head; fixtures left after the observations are removed by hand and recorded as fixture teardown, separately from the observations.

## Issue mapping

- "Leaves no cell clones after its PR is ready, or names each one it kept with a reason that is not 'dirty by design'" → A1, A2 (retired) and A3-A11 (kept with a named reason).
- "A cell clone with a change not present in the PR's evidence is still preserved" → A3-A9.
- The Ask's evidence-matching driver is built, with content-only redaction. Its broader "any `<folder>-<suffix>` helper" item is narrowed to `-smoke-<cell>`; other helpers stay with #1359. Expected link: `Refs #1840` (Step 9 rule, `SKILL.md:414-426`), with the remainder recorded on the issue.

## Non-goals

- Changing `scan_clones.py`, its disposition order or any other driver mode.
- Cells left by runs before this change.
- Other skills' helpers (kickstart, flywheel, conveyor): #1359.

## Risks

- A smoke whose declared list misses a path it writes keeps its cell (safe, named); the author adds the path.
- A non-deterministic render fails the match and keeps the cell.
- The check-to-Trash window after the local re-render is the driver's existing one; Trash keeps it recoverable.

## Checkout Manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1840.

## Lessons Learned

(filled at handoff)
