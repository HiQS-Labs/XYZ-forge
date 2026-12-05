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
| Plan v1 (skill-prose capture and Step 9 checks) failed Codex plan QA three rounds running (thread `relay-system/2026-12-05/gh1840-plan-qa.md`, round 3 FAIL). Each round moved more of the scanner's safety predicates into prose. The operator chose to re-plan as an evidence mode inside the cleanup driver (2026-12-05). | Fresh Codex plan QA on this v2 plan (new thread, round 1/3). |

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

- **Outcome sought:** a smoke run stops leaving clones on disk; each cell's output is in the PR; nothing is removed that the PR does not hold.
- **Smallest viable bet:** one evidence writer and one evidence check in `merge_cleanup.py`, sharing one function that renders a cell's local-only state into four canonical files. The smoke script writes the receipt with the writer; Step 9 passes the receipt path to the existing published-PR retirement. The check runs on the fresh inspection, re-applies the scanner checks the dirty return skipped, compares the regenerated files byte-for-byte with the receipt at the live PR head, and only then turns the verdict into `SAFE_REMOVE_CLONE` for the existing teardown.
- **Not built:** no change to `scan_clones.py` or its disposition order; no new removal path; no support for linked worktrees, merge commits, stashes, ignored files or extra ref namespaces (each keeps the cell); no new suite or registry entry (GH-831).
- **Alternatives rejected:** v1 skill-prose capture and checks (three FAIL rounds; re-derived scanner predicates in weaker form); an exception inside `inspect_checkout` ahead of the dirty return (changes every scan caller); hand verification (the current failure).
- **Rollback / containment:** the mode runs only when `--evidence` is passed; without it the driver is byte-for-byte today's behaviour. Revert the commit to remove it. Removal is still the existing Trash move.

## Plan

### 1. Evidence renderer (`merge_cleanup.py`, new function `render_cell_evidence(path, redactions)`)

Returns either four named byte strings or a refusal reason. Every git call runs with `GIT_OPTIONAL_LOCKS=0`, checks its exit status and treats non-empty stderr as failure (same fail-closed rule as `checkout_status`).

Refusals (cell is kept, reason named):
- not a standalone clone (`.git` is not a directory), or `git worktree list --porcelain` lists any path besides the cell;
- `git stash list` is non-empty;
- any ignored file exists (`git ls-files -z --others --ignored --exclude-standard` non-empty). Ignored files are never rendered or published, so a credential in an ignored path cannot reach a receipt; the cell is kept with the ignored paths listed;
- a local ref outside `refs/heads/`, `refs/tags/` and `refs/remotes/` exists;
- a local-only commit (below) is a merge commit (`git rev-list --merges` non-empty), since a merge resolution has no faithful single-patch form.

Files (sorted, deterministic, then redacted):
- `refs.txt`: every `refs/heads/*` and `refs/tags/*` ref, plus a detached `HEAD`, whose tip is not reachable from any `refs/remotes/*` ref (`git rev-list --count <tip> --not --remotes` > 0), as `<refname> <sha>` lines, and `HEAD <symbolic ref or sha>`. Refs whose tips are reachable from a remote-tracking ref (inherited clone refs) are not listed; they are recoverable from the remote.
- `commits.patch`: `git log --reverse --no-color --format=fuller --binary --full-index -p <local-only tips> --not --remotes`. Commit SHAs in `refs.txt` bind the full commit objects; the patch carries their content into the PR.
- `index.diff`: `git diff --cached --binary --full-index --no-color HEAD` (index vs HEAD; covers staged-only changes).
- `worktree.diff`: copy `.git/index` to a temporary file, run `git add -A` against that copy (`GIT_INDEX_FILE`), then `git diff --cached --binary --full-index --no-color HEAD` against it. This is HEAD vs the full working tree including untracked, non-ignored files. The real index is never written.

Redaction: each `--redact <PLACEHOLDER>=<absolute path>` pair replaces every literal occurrence of the path with the placeholder in all four files, longest path first. Placeholders must match `<[A-Z_]+>`. Redaction drops only the named path strings; the receipt is otherwise the cell's exact bytes.

### 2. Evidence writer (`--write-evidence CHECKOUT --evidence-out DIR [--redact P=V ...]`)

Runs the renderer on one checkout and writes the four files into `DIR` (created; must be empty or absent). A refusal prints the reason and exits 2 without writing, so the smoke run learns at capture time that its cell will be kept. No network, no inspection, no removal. `--primary` stays required by the parser and is unused by this mode.

### 3. Evidence check in published retirement (`--evidence CHECKOUT=RECEIPT_DIR`, repeatable, with `--retire-published-pr`)

In `retire_published_checkouts`, after `refresh_for_teardown`, for a candidate that has an `--evidence` entry (matched by resolved path; an entry naming no admitted candidate is an error that fails the run):
1. Keep the fresh verdict unless it is `PRESERVE_DIRTY` or `PRESERVE_UNPUSHED` (a `SAFE_REMOVE_CLONE` verdict needs no evidence and goes on as today). Every earlier verdict in the chain (lock, claim, idle, unverified) stays binding.
2. Re-apply the checks the dirty return skipped, from the same fresh record: `query_failures` empty, `stash_count == 0`, `checkout_type == "standalone_clone"`, `linked_worktrees` empty, `safe_deletable` true. Any failure keeps the cell, naming the field.
3. Resolve the live PR head with the existing `published_pr_head` on the cell (non-draft, same origin, exact fetched SHA). Failure keeps the cell.
4. List the receipt at that head: `git ls-tree -z <head> -- <RECEIPT_DIR>/`. It must contain exactly the four regular files (mode 100644) and nothing else.
5. Render the cell with the same `--redact` pairs and compare each file byte-for-byte with `git cat-file blob <head>:<RECEIPT_DIR>/<name>`. Any difference or missing file keeps the cell, naming the first differing file.
6. On a match, set `disposition = "SAFE_REMOVE_CLONE"` and `disposition_reason = "evidence matched PR #N head <sha12> at <RECEIPT_DIR>"`, keep `scan_disposition`, and pass the record to the existing `teardown_checkout`, which repeats its own path, root and origin checks.

Dry run (no `--execute`) prints the same verdict and the existing `[DRY RUN] Would remove` line.

### 4. start-task skill (`skills/1-hourly/start-task/SKILL.md`)

- Naming (`:145-150`): a smoke cell is `<folder>-smoke-<cell>`, same location and canonical-origin rule as `-gate`/`-verify`; the resume scan ignores it like other helpers.
- Step 7 (`:336`): a smoke cell whose run leaves output in its checkout ends its run with `merge_cleanup.py --write-evidence <cell> --evidence-out <receipt dir under TESTS-RESULTS/> --redact ...`, and the receipt is committed to the task branch. The manifest records the cell path, receipt dir and redaction pairs (private handoff state).
- Step 9 (`:489`): pass `--checkout <cell> --evidence <cell>=<receipt dir>` and the recorded `--redact` pairs in the same driver preview and execute. A refusal is binding; the cell is reported kept with the driver's reason.

## Acceptance checks

Fixture: one sibling cell `<this task folder>-smoke-fixture`, cloned from this task clone with canonical origin set, given one local-only commit, one staged change, one unstaged tracked edit and one untracked file. Its receipt is written with `--write-evidence` and committed to this task's branch; the checks run after the task PR is open and non-draft, against its live head. A second receipt dir with one file removed is committed alongside for A3. All observations recorded under `TESTS-RESULTS/2026-12-05+GH-1840/` with `provenance.jsonl`.

- **A1 (same-input red control):** the same fixture cell, same PR, without `--evidence`: the preview prints `PRESERVE_DIRTY` and the cell stays. With `--evidence` and a matching receipt: the preview prints `SAFE_REMOVE_CLONE` with the evidence reason.
- **A2 (retires on a match):** `--execute` with `--evidence` moves the cell to `~/.Trash`; the receipt at the PR head holds the commit, the staged change, the unstaged edit and the untracked file.
- **A3 (receipt missing a file at the head):** a fresh fixture checked against the second receipt dir: kept, naming the missing file.
- **A4 (change after capture):** append one byte to the untracked file after the receipt is pushed: kept, naming `worktree.diff`.
- **A5 (staged-only change):** stage a new version of a tracked file and restore its working copy to the captured bytes: kept, naming `index.diff`.
- **A6 (ignored file):** create a file under `temp/` (`.gitignore:13`) with a dummy secret: the writer refuses without writing it, and the check keeps the cell, naming the ignored path. The dummy value appears in no receipt.
- **A7 (live process):** a `sleep` with its working directory inside a matching cell: kept as `ACTIVE_PROCESS` from the existing chain; the evidence step does not run.
- **A8 (linked worktree):** a linked worktree added to a matching cell: kept, naming `linked_worktrees`; both paths stay usable.
- **A9 (no regressions):** in a disposable full clone, record baseline then candidate results for `test/gh436-merge-cleanup.py`, `test/gh534_phase_a_tests.py`, `test/gh534_phase_b_tests.py`, `test/gh534_phase_c_tests.py`, `test/gh645-merge-cleanup-xyz-tools.sh`, `test/gh674-merge-cleanup-hosted-lookup.sh`, `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh` (report the known pre-existing wording failure at `:33,41` vs `SKILL.md:328` without fixing it), `test/gh616-start-task-commensurate-envelope.sh`; then PDDA (`utils/pdda/pdda.sh run`) and the classified final gate.

## Test scope

No new suites or registry entries (GH-831). A1-A8 are a manual smoke against the real PR head; fixtures left after the observations are removed by hand and recorded as fixture teardown, separately from the observations. The second receipt dir and fixture receipts stay in `TESTS-RESULTS/` as evidence.

## Issue mapping

- "A smoke run like #1790's leaves no cell clones after its PR is ready, or names each one it kept with a reason that is not 'dirty by design'" → A1, A2 (retired) and A3-A8 (kept with a named reason).
- "A cell clone with a change not present in the PR's evidence is still preserved" → A3, A4, A5, A6.
- The Ask's evidence-matching driver is built (with placeholder redaction). Its broader "accept any `<folder>-<suffix>` helper" item is narrowed to `-smoke-<cell>`; other helpers stay with #1359. Step 9's rule decides `Closes` versus `Refs #1840` after final QA.

## Non-goals

- Changing `scan_clones.py`, its disposition order or any other driver mode.
- Cells left by runs before this change.
- Other skills' helpers (kickstart, flywheel, conveyor): #1359.

## Risks

- A non-deterministic renderer output fails the match and keeps the cell: safe, visible.
- Remote-tracking refs pruned or moved between capture and check can change which commits count as local-only: the match fails and the cell is kept.
- TOCTOU between the check and the Trash move is the same window the driver has today; Trash keeps it recoverable.

## Checkout Manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1840.

## Lessons Learned

(filled at handoff)
