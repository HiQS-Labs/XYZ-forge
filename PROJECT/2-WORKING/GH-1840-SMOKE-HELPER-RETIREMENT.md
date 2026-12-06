---
gh_issue: 1840
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1840
title: "start-task: smoke and other helper clones can never be retired (dirty and unpushed by design)"
status: "Active (2-WORKING)"
created: 2026-12-05
updated: 2026-12-05
owner: start-task
doc_type: bugfix
effort: 1
complexity: 1
risk: 2
phases: 1
goal: "At Step 9, every smoke cell clone the cleanup driver keeps for dirty or unpushed state is shown to the operator with a comparison against its receipt at the live PR head, and moves to Trash on the operator's explicit yes for that cell; without a yes it is kept and named with its receipt path."
---

# GH-1840 · Step 9 compares kept smoke cells with their receipts and retires them on operator approval

## Status

| What was just completed | What's next |
|---|---|
| Two automatic designs failed review: v1 (skill-prose proof, 3 FAIL rounds, `relay-system/2026-12-05/gh1840-plan-qa.md`) and v2 (driver evidence mode, 3 FAIL rounds plus a failed restricted fourth review, `gh1840-plan-qa-v2.md`). Each round found new Git states a machine proof of "nothing unique remains" could miss. A sanity check (2026-12-05) found the bare "name the kept cell with its receipt path" rule adds almost nothing over today's `PRESERVE_DIRTY` report. The operator chose this v3: the agent prepares the comparison, the operator decides. | SKILL.md edits shipped in PR #1855. The A1-A8 walk passed (`TESTS-RESULTS/2026-12-05+GH-1840/RESULTS.md`). A1 surfaced the `(incomplete proof)` finding, and the operator accepted the narrowed rule. A2 retired the fixture on the operator's second yes after the first expired. | Review and merge PR #1855; the #1840 closeout follows. |

## Rating (2026-12-05, existing `rated` vocabulary)

`pri 40 / sev 35 / appeal 50 / effort 80` (unchanged). Consequence: disk is consumed and never reclaimed (the #1790 run left six 352 MB clones, about 2.1 GB, on a machine low on space), and the operator must investigate each clone from scratch before deleting it. No work is lost. Recurrence: one observed run in 14 days; trend unknown. Same class as umbrella #1359.

## Observed problem

1. Step 7 records smoke clones in the Checkout Manifest (`skills/1-hourly/start-task/SKILL.md:336`), so Step 9 must retire them.
2. A smoke cell whose run leaves output in its checkout is preserved by the published-PR driver as `PRESERVE_DIRTY` (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:1262-1267`) or `PRESERVE_UNPUSHED` (`:1285-1288`), and the helper fallback requires a clean tree (`SKILL.md:495-503`). Step 9 reports it kept and stops. Nobody is told where its output was saved, so the operator starts from zero.
3. On 2026-12-05 the six #1790 cells were compared by hand with PR #1800's receipts in a few minutes and deleted; only absolute paths replaced by `<TMPDIR>`/`<WORKSPACE>` differed (issue #1840 body). That comparison is what this plan has the agent prepare.

## Why the operator decides, not the driver

`WORKTREE-SAFETY.md:53-55`: "Disposable" is an operator-owned lifecycle, not a Git property; a clone with unpushed commits or other local state is valued. Two review cycles showed that a driver proof that such a clone holds nothing unique keeps admitting new Git edge cases (normalized bytes, reflog-only commits, tags, binary patches, moving PR heads). This plan does not attempt that proof. It keeps every driver safety verdict binding and moves only the final "is this local state disposable?" judgment to the operator, with the evidence in front of them.

## Preflight bet check

- **Outcome sought:** a smoke run's leftover clones are reclaimed after one informed operator yes per cell, instead of a from-scratch investigation, and none is deleted without that yes.
- **Smallest viable bet:** three edits to `skills/1-hourly/start-task/SKILL.md`; no code.
- **Not built:** no driver, scanner or script change; no automatic retirement of a dirty clone; no new suite or registry entry (GH-831).
- **Alternatives rejected:** v1 and v2 automatic proofs (failed review); the bare kept-cell report (sanity check: nearly today's behaviour); deferring #1840 (the comparison is cheap and the cost recurs with every multi-cell smoke).
- **Rollback / containment:** documentation-only; revert the commit. Deletion stays the existing recoverable Trash move, only after an explicit per-cell yes.

## Plan

All edits in `skills/1-hourly/start-task/SKILL.md`.

1. **Naming (`:145-152`).** Add: a smoke cell clone is `<folder>-smoke-<cell>`, in the same location as `-gate`/`-verify`, with the canonical origin. The resume scan ignores it like the other helpers.
2. **Step 7 (`:336`).** Replace "Record gate, verify and smoke clones in the Checkout Manifest" with: record gate, verify and smoke clones in the Checkout Manifest; for each smoke cell also record its base commit, its `TESTS-RESULTS/` receipt directory, its placeholder substitutions (private values stay in handoff state), and a typed **receipt map**: each output the run leaves in the cell paired with the receipt file that holds it, typed `snapshot` (a full copy of a file's working bytes) or `patch` (a local commit's `git show --format= --binary --no-textconv --no-ext-diff <commit>` output). Example for #1790: relay file → `relay-after.md` (snapshot), turn commit → `turn.diff` (patch), setup commit → `setup-delta.diff` (patch).
3. **Step 9: manifest smoke cells leave the ordinary batch.** Manifest smoke cells are never passed to the driver's `--execute` batch, to the early helper retirement at `:445-448`, or to the out-of-scope fallback at `:495-503`. They get a driver **preview only**, then this rule. Every kept cell, at any point below, is listed in the closeout with its receipt path and the specific reason. Following the existing closeout rule (`SKILL.md:460-464`), the GitHub comment names the cell by its task-relative folder label and gives only labels and counts; the exact path, the detailed comparison, the content identities, the approval and the Trash destination go in the private handoff only.
   - **Live head, independently, on every pass:** `gh pr view <N> --json state,isDraft,isCrossRepository,headRefName,headRefOid` must show an open, non-draft, same-origin PR, and `git ls-remote <canonical origin> refs/heads/<headRefName>` must print the same full SHA `H`. Fetch `H` into the task clone (`git -C <task clone> fetch <canonical origin> <H>`, then `git -C <task clone> cat-file -e <H>^{commit}`). Receipt blobs are read only as `git -C <task clone> show <H>:<receipt path>`. Any failure keeps every smoke cell.
   - **Reading the preview:** for one cell, the preview prints that cell's scan-table row and exits 1 (a deliberate preserve) or 0 (`SAFE_REMOVE_CLONE`). Any `PRESERVED <path>:` admission line, a missing or extra row, or another exit status is binding. From the row: the disposition must be `SAFE_REMOVE_CLONE`, `PRESERVE_DIRTY` or `PRESERVE_UNPUSHED`, and the "Refs to preserve" column must be a number, not `unknown` or `(incomplete proof)` (`scan_clones.py:1651-1656`). An `unknown` there means the cell's own provenance query failed, which the dirty verdict masks (`:1173-1183,1262-1273`); it is binding.
   - **Read-only reads.** Every Git command this rule runs against the cell (below) runs with `GIT_OPTIONAL_LOCKS=0`, as the scanner's own status reader does (`scan_clones.py:1367-1375`), and with `-c core.fsmonitor=false` so no filesystem-monitor daemon is started; patches use `--no-textconv --no-ext-diff` at both receipt capture and comparison so no text-conversion cache blob or `refs/notes/textconv/*` ref is written, and none fetches, writes objects or refreshes the index. The only fetch is into the task clone (live head, above); the preview's own Git metadata fetches (`scan_clones.py:667,699`) belong to the unchanged driver.
   - **Checks the first-match verdict can hide**, read-only from outside the cell; any failure is binding: `.git` is a directory; `git -C <cell> worktree list --porcelain` lists only the cell; `git -C <cell> stash list` is empty; every status entry is a regular file (a symlink, submodule or other non-regular entry is binding).
   - **Ref inventory** (the refs the driver preserves, `scan_clones.py:704-719`): `git -C <cell> for-each-ref --format='%(refname) %(objectname) %(objecttype)' refs/`, every line listed with its exact name and object ID, plus `HEAD` if detached. Only three kinds are related: the cell's checked-out branch; `refs/remotes/origin/<X>` only when canonical origin can recover its object: `git -C <task clone> ls-remote --refs <canonical origin> refs/heads/<X>` advertises a commit `R`, the ref's object exists in the task clone after the live-head fetch, and `git -C <task clone> merge-base --is-ancestor <ref object> <R>` exits 0 (fetch `R` into the task clone first; `refs/remotes/origin/HEAD` is checked as its target branch); and a tag whose exact name and unpeeled object ID appear in `git -C <task clone> ls-remote --refs --tags <canonical origin>` (the scanner's own recoverable-tag rule, `scan_clones.py:728-731`; a clone of the task clone copies these). Any other ref (a tag absent from origin or with a different object, even at `<base>`, a note under `refs/notes/`, a second local branch, a remote-tracking ref that fails the recovery check, `refs/stash`, anything else) is binding: it keeps the cell, with the ref named, even when every other item is `identical`. This keeps the existing rule to preserve unrelated refs (`SKILL.md:470-473`).
   - **Comparison** (decision support, not proof): `H`; `git -C <cell> status --porcelain=v1 --untracked-files=all --ignored`, every entry listed; every local-only commit from `git -C <cell> log --format='%H %s' HEAD --not <base>`, with the refs that reach it (after the ref inventory, the checked-out branch is the only local ref left to walk). A local-only merge commit (`git -C <cell> rev-list --merges HEAD --not <base>` non-empty) is binding: `git show` prints an empty combined diff for a clean merge, so its content cannot be shown. Then, for each item: a `snapshot` entry is compared with the working bytes (`<cell>/<path>`), and if the index differs from the working file the staged blob (`git -C <cell> show :<path>`) is reported separately; a `patch` entry is compared with `git -C <cell> show --format= --binary --no-textconv --no-ext-diff <commit>`. Both sides are compared byte-for-byte after applying only the recorded placeholder substitutions to the cell side. A working-tree mode that differs from the index or `HEAD` mode (the `mH`/`mI`/`mW` fields of `git -C <cell> status --porcelain=v2 --untracked-files=all --ignored`, read under the same read-only settings) is shown and labeled `differs (mode)`, even when the bytes are `identical`. Labels: `identical`, `differs`, `missing at H` (the map names a receipt path that `H`'s tree does not hold: `git -C <task clone> cat-file -e <H>:<path>` exits non-zero with no other error), `not in receipt` (an item with no map entry). Any other command failure is binding. Nothing is summarised away.
   - **Content identities.** Alongside each label, the comparison records the identity of the cell-side content shown, whatever its label: a working or untracked file's blob ID from `git -C <cell> hash-object --no-filters -- <path>` (no `-w`, so nothing is written) together with its working-tree mode (`100644` or `100755`, from the v2 status `mW` field or, for an untracked file, whether it is executable), a staged entry's mode and blob ID from `git -C <cell> ls-files -s -- <path>`, a commit's full SHA, and each inventoried ref's name and object ID. This identity list, with `H` and the disposition, is the approval record. It stays in the private handoff.
   - **Per-cell yes:** show the comparison and the exact path, and ask yes or no for that cell. Silence, a general approval or an earlier approval is a no.
   - **Bound to what was shown:** on yes, immediately repeat the live-head check, the preview, the hidden-state checks, the ref inventory and the comparison. Move the cell to recoverable Trash only when the disposition is exactly the one shown, `H` is unchanged, the set of items and their labels are the same, every content identity equals the one in the approval record (so a file whose bytes changed under an unchanged `differs` or `not in receipt` label expires the yes), the CWD is outside the cell and the path matches the manifest. Any change keeps the cell and re-presents the refreshed comparison for a new answer. Record the comparison, the approval record and the Trash path in the private handoff, and the cell label with "retired on operator approval" in the GitHub comment.
   - **No yes:** keep the cell with the reason "kept: awaiting operator review".
   This is an operator decision on a valued clone (`WORKTREE-SAFETY.md:53-55`). The same narrow exception is added where Step 9 states the general rule: "a driver safety refusal is binding" (`SKILL.md:503`), "local-only evidence ... means preserve" (`:470-473`, `:524-529`), each gaining "except `PRESERVE_DIRTY`/`PRESERVE_UNPUSHED` on a manifest smoke cell the operator approves under the smoke-cell rule".

## Plan QA record (deviation from the manual QA process)

- v3 relay `relay-system/2026-12-05/gh1840-plan-qa-v3.md`: rounds 1-3 FAIL (Codex). Restricted fourth review (operator-authorized, allowance 1/1) passed all four round-3 fixes and found one new Blocker (cached text conversion writes a notes ref) plus one Should (FSMonitor daemon start); both were fixed, and the Blocker was reproduced and fixed in a scratch repo (`d74a355b9`). STATUS Escalated, with no fifth review.
- On 2026-12-05 the operator directed that a one-shot consult replace further relay review as final QA, with the coordinator fixing the findings it judges accurate. The operator counts this as **QA approved** and asked that the deviation be recorded here.
- Consult `relay-system/2026-12-05/gh1840-final-qa-182624/` (Codex `gpt-6-astra` effort high, Kimi `kimi-code/k3.1-pro`), synthesis in `SYNTHESIS.md`. Both returned CHANGES NEEDED. All four findings were accepted and applied: working-tree mode compared and bound; local-only merge commits binding; remote-tracking refs related only when origin can recover them; A7e moves `H`.

## Acceptance finding (A1, 2026-12-05)

A1's live preview printed `1 (incomplete proof)` for the fixture's single local commit: `classify_local_refs` reports `no merged PR has this head within the first 500 merged PRs` (`scan_clones.py:771-776`), because this repository has more than 500 merged PRs. Treating every `(incomplete proof)` as binding would keep every smoke cell that holds a commit, the #1790 case. SKILL.md now accepts `1 (incomplete proof)` only when the ref inventory shows the checked-out branch as the cell's only local ref (outside remote-tracking refs and origin-advertised tags), whose every commit the comparison shows. Any other incomplete count, and every `unknown`, stays binding. Disclosed to the operator for confirmation, since it relaxes a reviewer-imposed rule.

## Acceptance checks

A walk of the edited Step 9 text against concrete cells, recorded under `TESTS-RESULTS/2026-12-05+GH-1840/` with `provenance.jsonl`. Fixture: a sibling `<this task folder>-smoke-fixture` cloned from this task clone with canonical origin, given one local-only commit and one modified tracked file; its receipt (one `snapshot`, one `patch`, with a typed map) is committed to this task's branch; checks run against this task's open, non-draft PR, with `H` pinned across A1 and A2 and A1 recorded before any move.

- **A1 (red control, same input):** the unedited Step 9 text on the fixture: preview `PRESERVE_DIRTY`; the text offers no path; kept with no receipt pointer.
- **A2 (comparison and approval):** the edited text on the same fixture: both items `identical`; with the operator's explicit yes, the repeat matches and the cell moves to `~/.Trash`.
- **A3 (missing evidence shown):** an extra untracked file and an extra commit on the checked-out branch, neither mapped: both `not in receipt`, each with its identity. A map entry naming a path absent at `H`: `missing at H`. A mode-only change on a mapped file: `differs (mode)`. A local-only merge commit whose first parent diff holds a unique file: binding, cell kept. Staged blob A with working bytes and snapshot both B: working `identical`, staged reported separately as differing.
- **A4 (no answer keeps):** kept with path, receipt path and reason.
- **A5 (binding results):** a `sleep` holding the CWD (`ACTIVE_PROCESS`); a dirty cell with a registered linked worktree (preview still `PRESERVE_DIRTY`, hidden-state check refuses); a dirty cell whose row shows `unknown` refs, produced with the canonical origin unchanged by the driver's existing `MERGE_CLEANUP_GH_BIN` hook (`scan_clones.py:37,516-517`) pointing at a wrapper that exits 1 only when its working directory is that cell (the scanner runs `gh pr view` with `cwd` set to the cell, `:645-648`) and otherwise runs the real `gh`; the captured row must show `unknown` with exit 1, or A5 fails; a commit reachable only through a hand-made `refs/remotes/origin/private` that origin does not advertise (binding, ref named); a private annotated tag at the fixture's `<base>` (and, separately, a ref under `refs/notes/`) on a cell whose other items are all `identical`: the ref is named with its object ID and the cell is kept. Each: nothing offered, listed with receipt path and reason. A changed origin stays as an admission control only (`merge_cleanup.py:3060-3068`).
- **A6 (clean smoke cell):** preview `SAFE_REMOVE_CLONE`: not in the execute batch; kept until a yes.
- **A7 (changed after yes):** after the comparison is shown, restore the tracked file to its committed contents (local commit kept; verdict becomes `PRESERVE_UNPUSHED`): the yes expires, the cell is kept and re-presented. **A7b (same verdict, changed bytes):** with A3's unmapped untracked file shown as `not in receipt`, and a mapped file showing `differs`, replace each file's bytes in place before the recheck: verdict, `H` and labels stay the same, the identities differ, the yes expires and the cell is kept and re-presented; repeat with a `chmod +x`-only change on the already-differing mapped file (bytes unchanged): the mode identity differs and the yes expires. **A7e (live head moves):** after the comparison is shown, push a commit to this task's PR branch that changes no receipt file; the cell and receipts are byte-unchanged but `H` differs: the yes expires and the cell is kept and re-presented. **A7c (read-only):** on a cell with a mapped binary commit, `diff=receipt` attribute, `diff.receipt.textconv=cat` and `diff.receipt.cachetextconv=true`, and built-in FSMonitor configured with no daemon running: the `.git/index` mtime, `git -C <cell> count-objects -v` output and the full ref inventory are identical before and after a comparison pass, the patch is the raw binary patch, and `git -C <cell> fsmonitor--daemon status` still reports not running (skip the FSMonitor half, recorded, where the platform Git lacks it). **A7d (private closeout):** the drafted GitHub comment holds the task-relative label and no absolute path; the private handoff holds the exact path and comparison.
- **A8 (no regressions):** in a disposable full clone, baseline then candidate for `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh` (known pre-existing failure at `:33,41` vs `SKILL.md:328`), `test/gh616-start-task-commensurate-envelope.sh`; then PDDA (`utils/pdda/pdda.sh run`) and the classified final gate.

## Test scope

No new suites or registry entries (GH-831). A1-A7 are a manual walk with real driver previews; A2 needs the operator's actual yes for the fixture cell, requested at that point. Fixtures left afterwards are removed and recorded as fixture teardown.

## Issue mapping

- "Leaves no cell clones after its PR is ready, or names each one it kept with a reason that is not 'dirty by design'" → A2 (retired on approval), A4 (kept: awaiting operator review, with receipt path), A5 (binding verdict named), A6 (clean cell kept until a yes).
- "A cell clone with a change not present in the PR's evidence is still preserved" → A4 (preserved by default) and A7 (a change after approval keeps the cell); A3 shows unmatched evidence is disclosed before any decision. Deletion needs an informed yes bound to the comparison shown.
- The Ask's automatic evidence-matching retirement is not built (two failed designs, linked above). Expected link: `Refs #1840`; the closeout records that automatic evidence-matching retirement and other helper suffixes remain open.

## Non-goals

- Changing `merge_cleanup.py`, `scan_clones.py` or any driver disposition.
- Cells left by runs before this change.
- Other skills' helpers (kickstart, flywheel, conveyor): #1359.

## Risks

- An operator approves without reading the comparison: contained by the per-cell question, the listing of anything not in the receipt, and the recoverable Trash move.
- A state the comparison commands do not show (for example a reflog-only commit): the operator decides with what is shown; Trash keeps it recoverable. The comparison is decision support, not a proof.

## Checkout Manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1840.

## Lessons Learned

(filled at handoff)

## Merge evidence

- PR #1855 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
