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
| v2 round 2 FAIL (Codex): unproven lightweight tags and reflog-only commits, the PR lookup's fetch moving refs the receipt captured, declared ignored paths and root commits, and signed commits a patch cannot rebuild. Revised for round 3: the admitted shape is narrowed to one branch of plain single-parent commits on a published base; tags must pass the scanner's exact-tag rule; remote-tracking refs are excluded from the receipt and proven by ancestry; ignored files refuse even when declared; a reconstruction witness rebuilds each commit's OID; the fresh inspection runs last before teardown. Round 1 FAIL and v1 history are in `relay-system/2026-12-05/gh1840-plan-qa-v2.md` and `gh1840-plan-qa.md`. | v2 round 3 FAIL (binary patch redaction, fresh head not exposed, offline tag proof, late same-path write): fixed by a binary refusal under redaction, the pinned head as sole decision head, a no-tags shape, and a documented check-to-move limit. Restricted fourth verification review authorized by the operator (2026-12-05). |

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

The admitted cell shape is deliberately narrow: it is what the #1790 cells held (one branch, a few plain local commits on top of the base, a few changed files). Anything else is refused and the cell is kept with a named reason. The rule throughout is "prove it or refuse".

### 1. Receipt contract

A receipt is a directory under `TESTS-RESULTS/` holding exactly:
- `evidence.txt`: sorted lines `base <sha>`, `branch <refname> <sha>`, `path <repo-relative path>` (the declared evidence list), `commit <sha>`, `file <path> <mode> present|absent`, `redact <PLACEHOLDER>` (names only; private values never enter the receipt).
- `commits.patch`: `git log --reverse --no-color --format=raw --binary --full-index -p <base>..<branch>`, content redacted.
- `files/<path>`: the redacted raw on-disk bytes of each declared path that is present.

`base` is the task branch head the cell was cloned at. The declared list is closed, written by the smoke script and committed with the receipt. Before the task is pushed, final QA reads `commits.patch` and `files/` as public payload (Step 7). At check time the driver reads `base` and the list from the receipt **at the PR head**, never from the cell or the command line.

### 2. Renderer (`render_cell_evidence(cell, base, paths, redactions)`)

Every git call uses `GIT_OPTIONAL_LOCKS=0`, `-c core.fsmonitor=false -c core.untrackedCache=false`, checks its exit status and treats non-empty stderr as failure. Returns the receipt bytes or a named refusal.

- **Shape:** `.git` is a directory; `git worktree list --porcelain` names only the cell; `git stash list` is empty; no `MERGE_HEAD`, `CHERRY_PICK_HEAD`, `REVERT_HEAD`, `BISECT_LOG`, `rebase-merge/` or `rebase-apply/` in the git dir; `ORIG_HEAD`, if present, is an ancestor of the branch.
- **Refs:** `HEAD` is a symbolic ref to exactly one local branch, and that is the only `refs/heads/*` ref. No ref outside `refs/heads/`, `refs/tags/`, `refs/remotes/`. No ref exists under `refs/tags/` at all, lightweight or annotated; any tag refuses. The writer is offline and cannot prove a tag against origin, so tags are out of the admitted shape. Cells are cloned with `--no-tags`, which sets `remote.origin.tagOpt=--no-tags`, so the check's own fetches do not auto-follow tags into the cell. Every `refs/remotes/*` tip must be an ancestor of `base` at capture time (the smoke clones with `--single-branch --no-tags`, so an inherited unpublished tip such as `origin/wip` at `C` refuses). Remote-tracking refs are excluded from the receipt, so later fetches that move them cannot change it; at check time each tip must be an ancestor of `base`, the pinned PR head or the fetched integration tip.
- **History:** `base` is an ancestor of the branch tip. Local-only commits are `git rev-list --reverse <base>..<branch>`. Each must have exactly one parent (no merges, no roots), and its raw object (`git cat-file commit`) may hold only `tree`, `parent`, `author` and `committer` headers (a `gpgsig`, `mergetag`, `encoding` or other header refuses). Each commit's changed paths (`git diff-tree -r --root --name-only`) must be declared, non-ignored paths. `git rev-list --reflog --not --branches --remotes --tags <base>` must be empty, so no reflog-only commit exists.
- **Reconstruction witness:** before redaction, the writer rebuilds each local commit from `base` in a temporary index (`git apply --cached` of that commit's patch, `git write-tree`, `git commit-tree` with the author and committer lines from the raw header) and requires the resulting OID to equal the original. A mismatch refuses. This proves the unredacted receipt recovers every accepted commit byte-for-byte.
- **Index:** `git diff --cached --quiet HEAD` succeeds and `git ls-files -v` shows no assume-unchanged or skip-worktree flag.
- **Ignored files:** `git ls-files -z --others --ignored --exclude-standard` is empty, declared or not. Ignored bytes are never read. A declared path that matches an ignore rule (`git check-ignore`) refuses.
- **Undeclared state:** `git status --porcelain=v1 -z --untracked-files=all` lists no path outside the declared list.
- **Raw bytes of tracked files:** every tracked path outside the declared list hashes, with `git hash-object --no-filters --stdin-paths` on disk, to its `HEAD` blob id with the same mode.
- **Declared paths:** each present declared path is a regular file under the cell.
- **Binary content:** when any `--redact` pair is given, every local-only commit's changes and every present declared file must be text: `git diff --numstat <base>..<branch>` shows no `-\t-` (binary) entry and no declared file contains a NUL byte. Git's binary patch form is compressed, so literal redaction could not reach a private path inside it; such a cell is refused before anything is written. Without redaction pairs, binary content is admitted (nothing is substituted).
- **Redaction:** `--redact <PLACEHOLDER>=<absolute path>` pairs (placeholder `<[A-Z_]+>`, distinct placeholders and paths) apply to content bytes only (`files/*` and patch bodies), longest path first. Paths and headers are never redacted; a path containing a redaction value refuses; a placeholder token already present in a raw input refuses. The substitution is then reversible given the same private pairs, which the manifest keeps.

### 3. Writer (`--write-evidence CELL --evidence-base SHA --evidence-path P [...] --evidence-out DIR [--redact ...]`)

Renders and writes the receipt into an empty or absent `DIR`. A refusal prints the reason and exits 2 without writing. No network, no inspection, no removal. `--primary` stays required by the parser and is unused by this mode.

### 4. Check inside published retirement (`--evidence CELL=RECEIPT_DIR`, repeatable, plus `--redact`)

For every admitted path with an `--evidence` entry (an entry naming no admitted path fails the run), whatever its verdict:
1. **Pin the head:** call `published_pr_head` once. Its fetch uses the configured refmap and so may move `refs/remotes/*`; the receipt excludes those refs, and the ancestry rule above covers them. Record the head SHA.
2. **Read the receipt at the head:** `git ls-tree -r -z <head> -- <RECEIPT_DIR>/` lists only `evidence.txt`, `commits.patch` and `files/*`, all mode 100644; read blobs with `git cat-file blob`. `git merge-base --is-ancestor <base> <head>` must succeed.
3. **Match:** render the cell with that base, list and the given pairs (the reconstruction witness included) and compare every file byte-for-byte with the receipt blobs, none missing on either side. A refusal or the first differing file keeps the cell, named.
4. **Fresh inspection last:** run `inspect_checkout` and `refresh_for_teardown`. The verdict must be `SAFE_REMOVE_CLONE`, `PRESERVE_DIRTY` or `PRESERVE_UNPUSHED`; every other verdict is binding. From the same fresh record require: `query_failures` empty, `stash_count == 0`, standalone, no linked worktrees, `safe_deletable`, every `dirty_files` entry a declared path, and every `unpushed_branches` entry the receipt's `branch` (tags never). The pinned head from step 1 is the only head used for the decision; the fresh inspection's own published lookup must succeed (no `query_failures`), which confirms the PR is still a valid non-draft same-origin PR, but its head is not compared because the scanner does not return it. These are reads of the fresh record, so the idle check is the last expensive step before teardown.
5. On success set `disposition = "SAFE_REMOVE_CLONE"`, `disposition_reason = "evidence matched PR #N head <sha12> at <RECEIPT_DIR>"`, keep `scan_disposition`, and call the existing `teardown_checkout` immediately. Dry run prints the same verdict and the existing `[DRY RUN] Would remove` line. Known limit: a write to an already-dirty declared file after the match in step 3 and before the move leaves every fresh field unchanged and is not detected. This is the same check-to-move window the driver has today for any checkout; the Trash move keeps the cell recoverable, and the receipt is not re-read at teardown.

Paths without an `--evidence` entry follow today's code unchanged.

### 5. start-task skill (`skills/1-hourly/start-task/SKILL.md`)

- Naming (`:145-150`): a smoke cell is `<folder>-smoke-<cell>`, cloned from the task clone with `--single-branch --no-tags` and canonical origin set; the resume scan ignores it like other helpers.
- Step 7 (`:336`): a smoke cell whose run leaves output in its checkout declares its evidence paths and ends its run with `--write-evidence`; the receipt is committed to the task branch, and final QA reads its `commits.patch` and `files/` as public payload before the push. A writer refusal is reported and the cell is listed as kept. The manifest records cell path, receipt dir and redaction pairs (private handoff state).
- Step 9 (`:477-489`): when any manifest cell has a receipt, select the first driver whose `--help` lists both `--retire-published-pr` and `--evidence`; if none does, retire other helpers as today and report each cell kept with reason "no evidence-capable driver". Pass `--checkout <cell> --evidence <cell>=<receipt dir>` and the recorded `--redact` pairs in the same preview and execute. A refusal is binding.

## Acceptance checks

Fixture: a sibling cell `<this task folder>-smoke-fixture`, cloned from this task clone with `--single-branch --no-tags`, canonical origin set, base = the task branch head, default refmap left in place. Declared paths: one tracked file and one new file. One local-only commit touching a declared path, one unstaged edit to the tracked declared file, the new untracked declared file. The receipt is written with `--write-evidence` and committed to this task's branch, so the PR head advances past `base` with a commit touching `TESTS-RESULTS/` only. Checks run against the live head of this task's open, non-draft PR. A second receipt dir with `files/<new file>` removed is committed for A3. Each mutation check first shows the control reaching the match on an unmutated cell. Observations go under `TESTS-RESULTS/2026-12-05+GH-1840/` with `provenance.jsonl`.

- **A1 (same-input red control):** same cell, same PR, without `--evidence`: `PRESERVE_DIRTY`, kept. With `--evidence`: `SAFE_REMOVE_CLONE` with the evidence reason, after the lookup has moved `refs/remotes/origin/<task branch>` to the head. Before the evidence arm, reset that tracking ref to `base` (`git update-ref`) so the evidence arm's own lookup performs the advance, since the baseline dry run can already move it.
- **A2 (retires on a match):** `--execute` moves the cell to `~/.Trash`.
- **A3 (incomplete receipt at the head):** kept, naming the missing file.
- **A4 (change after capture):** one byte appended to the new file: kept, naming it.
- **A5 (undeclared or ignored payload):** untracked `smoke.env` with a dummy secret; separately, a declared path under ignored `temp/`: writer refuses, check keeps, dummy value in no receipt. A committed declared file holding a NUL byte and a planted dummy private path, captured with a matching `--redact` pair: writer refuses before writing.
- **A6 (normalization):** CRLF replacement of an LF declared file under `text eol=lf`; an assume-unchanged undeclared file edited: each kept, named.
- **A7 (refs and history):** any tag (a lightweight tag at `base` added after capture, and one present at capture); a cell cloned without `--single-branch` that inherits an unpublished `origin/wip`; a commit made then reset away (reflog-only); a signed local commit; an orphan root commit: each refused or kept, named.
- **A8 (staged-only):** a staged new version with working bytes restored: kept, naming the index.
- **A9 (clean listed cell; linked worktree):** kept, named; no clean bypass.
- **A10 (late holder):** the round-2 second-render probe, adapted to the final order (holder entering before the fresh inspection): kept as `ACTIVE_PROCESS`.
- **A11 (old driver first):** the capable driver is selected, or the cell is reported kept with the capability reason.
- **A12 (reconstruction):** from `base`, the unredacted receipt and the private pairs, rebuild the fixture commit and match its OID.
- **A13 (no regressions):** in a disposable full clone, baseline then candidate for `test/gh436-merge-cleanup.py`, `test/gh534_phase_a_tests.py`, `test/gh534_phase_b_tests.py`, `test/gh534_phase_c_tests.py`, `test/gh645-merge-cleanup-xyz-tools.sh`, `test/gh674-merge-cleanup-hosted-lookup.sh`, `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh` (known pre-existing failure at `:33,41` vs `SKILL.md:328`), `test/gh616-start-task-commensurate-envelope.sh`; then PDDA (`utils/pdda/pdda.sh run`) and the classified final gate.

## Test scope

No new suites or registry entries (GH-831). A1-A12 are a manual smoke against the real PR head; fixtures left after the observations are removed by hand and recorded as fixture teardown, separately from the observations.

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
- A write to a declared file between the match and the Trash move is not detected (plan item 4, step 5); this is the driver's existing check-to-move window, and Trash keeps the cell recoverable.

## Checkout Manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1840.

## Lessons Learned

(filled at handoff)
