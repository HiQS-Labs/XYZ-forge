---
gh_issue: 1785
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1785
title: "merge-cleanup: refuse a landing whose commit messages close an issue the PR body does not"
status: Active
created: 2026-12-04
updated: 2026-12-04
owner: Noel Saw
doc_type: bug
complexity: 2
risk: 2
effort: 2
phases: 1
ratings_provisional: true
non_goals:
  - A new suite, script or workflow (GH-831; extend the existing merge-cleanup check and its existing test files); the one read-only --check-closers mode is the only new flag
  - Changing how PR-body closers are read by wave_reconcile or by GitHub
  - Reopening or relabelling any issue already closed by an earlier landing
  - Merging, deploying or installing anything
goal: >
  Before merge-cleanup publishes a landing to the integration branch, it lists every issue that a commit
  message in `<base>..<candidate>` would close under GitHub's keyword rules, compares that list with the
  issues the PR's own title and body close, and refuses (execute) or reports (dry run) when a commit
  message closes an issue the PR does not.
roadmap_exempt: false
---

# GH-1785 · Landing closes issues named by closing-keyword prose in commit messages

## Status

| What was just completed | What's next |
|---|---|
| Captured with recon and a Preflight Contract (Flywheel OL-19 run, Conveyor step). | Independent plan QA, then one Jog build and independent final QA; PR is handed off, not merged. |

## Requirement (issue #1785, "Done when")

Before publication, the landing path lists every issue that a commit message in `<base>..<candidate>`
would close under GitHub's keyword rules, compares that list with the PR bodies' closers, and refuses
or asks before an unintended closure. Fix in an existing check, no new suite. Evidence: batch #1756
closed #1340 through commit `2b77bfbce` (prose "...close #1340/#1333/#1329 without their #1328 P5" in
#1748's history) while #1748's body said `Refs #1340`.

## Recon (base `1ae2f36d45c2b1ff8c2ece6e8cec4feb9350109e`)

- **The one writer of "what this PR closes" in merge-cleanup** is `linked_issues(pr)` at
  `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1421`, a local `CLOSES_RE` over title plus body
  (`closes|fixes|resolves #N`). It feeds `emit_pr_merged` only after a merge; nothing reads commit messages.
- **Three publication paths** make a commit range reach the integration branch: the per-PR remote merge
  `execute_pr_merge` (`merge_cleanup.py:635`, `gh pr merge ... --match-head-commit <pin>`), the per-PR local
  merge rung `land_via_local_merge` (`merge_cleanup.py:1349`, push of the clone's merge commit), and the
  separate group publisher: `--landing-plan group` prints a checklist (`merge_cleanup.py:3294-3316`) and
  returns before `land_prs`, and the caller folds and publishes the aggregate by a direct push or an aggregate
  PR. That group path is what published #1756. The per-PR loop is `land_prs` (`merge_cleanup.py:2285`).
- **Existing keyword reader with GitHub's full rules:** `wave_reconcile.extract_linked_issues(meta, repo_slug)`
  (`utils/py/wave_reconcile.py:1079`) covers close/closes/closed, fix/fixes/fixed, resolve/resolves/resolved,
  the colon form, same-repo URLs and skips code spans. It accepts any dict with `title` and `body`, so
  commit text can be passed as a body. `linked_issues` carries a comment that merge_cleanup avoids importing
  wave_reconcile for its merge report; this check is a landing guard, not the report, so the plan must
  decide import versus a documented duplicate and record the tradeoff.
- **Existing test file:** `test/gh436-merge-cleanup.py` (run by `test/gh436-merge-cleanup.sh`) already
  exercises `land_prs` with fixtures; extend it, add no file.
- **Consumers:** the dry run's printed plan (operator reads it before `--execute`), the `--execute` refusal
  path (`land_prs` returns nonzero and stops before the next PR), `SKILL.md` Phase text for the pin/dry run.

## Rating rationale (proposal, 2026-12-04)

`rated 60/50/50/70` (priority/severity/appeal/effort), proposed. Severity 50: a wrong closure loses an open
issue's tracking but is reversible by reopening. Priority 60: observed once in a 3-PR batch, and every
batch of PRs carrying history prose can repeat it. Appeal 50 neutral. Effort 70: one function, two call
sites, extended fixtures. Recurrence: one observation (batch #1756, 2026-12-03); trend unknown.

## Plan (revised after plan QA round 1)

Scope: Forge's history-preserving merge policy (`.merge-cleanup.json`: `preserve_commit_history`), where the commits a PR contributes are the commits that reach `development`. Hosted squash publishes a different message than the source range and is out of scope.

1. **One matcher, both sides.** Add a small keyword-only matcher to `merge_cleanup.py` (no import of `wave_reconcile`, which carries Forge linkage rules such as a trailing `(#N)` title tag and ignores qualified refs). Per GitHub's per-reference rule it reads close/closes/closed, fix/fixes/fixed, resolve/resolves/resolved (optional colon) immediately before each reference: `#N`, `owner/repo#N` or a same-repo issue URL. `Fixes #1333, #1340` closes only #1333, while `Fixes #1333, fixes #1340` closes both; `GH-N` is not a keyword target. Code spans are skipped (the repo's choice, cited from `wave_reconcile.py:1070-1076`, not GitHub's grammar). Title and body are scanned as separate fields (title matching is this guard's policy choice; GitHub documents the PR description), so a trailing title keyword never joins a bare ref in the body. and returns canonical keys (`owner/repo#N`, the target slug filled in for bare refs, so `other/repo#1340` stays distinct). The same function reads commit messages and PR title+body. `linked_issues`, `wave_reconcile` and the merge report stay unchanged.
2. **`commit_message_closers(repo, base_ref, head)`** returns `{key: [short shas]}` for `git log base..head`. An unreadable range is an explicit incomplete result, never "no closers".
3. **Call sites** (each compares against the PR's own closers, `unintended = commit closers - PR closers`, and prints every issue/SHA pair with the unintended ones marked):
   a. Preview: pinned to the fetched base and head, before the B1 preview `continue` and the normal-preview exit in `_land_prs_loop`; a refused PR goes in `dry_unlanded`.
   b. Execute: on the live refresh text and the validated or re-pinned head, before `execute_pr_merge`.
   c. GH-1656 local rung (`land_via_local_merge`): scan the actual candidate against the exact leased base before the push; the merge-commit message is in the range.
   d. Group publication (the #1756 path): `--landing-plan group` returns and the caller publishes the folded candidate separately, so add one read-only mode `--check-closers <base>..<candidate>` (takes `--prs N@sha,...`) that applies steps 1-2 to the final aggregate range and compares with the union of the pinned member PRs' closers; the SKILL.md group checklist requires it before the aggregate push. Show red on the recorded #1756 input shape (`2b77bfbce`, #1340) and green when a member PR's body closes it.
   Group (d) also updates the checklist printed by the group branch (`merge_cleanup.py` ~3309-3316, which exits before `land_prs`) and the SKILL.md checklist: both require `--check-closers` on the candidate and integration OIDs before either publication path (direct push or aggregate PR). The mode dispatches before the normal pin writes, binds to the verified member pins, and exits nonzero on an unresolved input or an unintended pair. For the aggregate-PR option the allowed member closers must be stated in the aggregate PR's own description, because direct landing compares only that PR's text.
   Stacked preview: a child previewed against an already-previewed parent scans only commits not reachable from the parent's previewed head (reuse the preview's existing dependency handling), so the parent's accepted closer is not reported twice; a closer unique to the child still refuses.
   Refusal text names the two remedies (state the closure in the PR body if intended, or reword the commit). No other flag; the ordinary `--prs` preview already writes selection pins, so the guard adds no publication and no additional persistent write.
4. **Tests in the existing registered gate only**: cases in `test/gh436-merge-cleanup.py` / `test/gh534_phase_b_tests.py` (which already exercise local publication and preview): commit prose closer not in the body (refused), same issue closed by the body (allowed), `Refs #N` (allowed), `FIXED: #N` on both sides, `other/repo#N` distinct, bare-title `(#N)` plus `Refs` cannot authorize a commit closer, an unscannable range is incomplete. Record red-then-green in a disposable full clone. No new file, suite or `validate.sh` entry.
5. One line in `merge-cleanup/SKILL.md` for the preview/refusal and one in the group checklist for `--check-closers`.

Rollback: revert the commit; the guard only adds refusals and one read-only mode.

**Preflight probe limit (disposition of QA findings).** `fix_probes` can only say "not started" (symbol and flag markers absent); a per-line pattern cannot prove refusal wiring and a `command` probe is not evaluated by the marathon planner. The behavioural proof is the existing registered gate (`bash test/gh436-merge-cleanup.sh`) with red-then-green in a disposable full clone and the independent final review; the probes are admission only.

**Status after the continuation (2026-12-04):** the read-only `--check-closers` mode now exists (group path), tested by the #1756 shape in `test/gh534_phase_b_tests.py`; `emit_pr_merged` reads the final eligibility snapshot; the B1 pre-push repair-OID binding is parked in `PARKED/GH-1785-b1-prepush-repair-oid.md`. The contract probes remain admission-only markers.

## Swarm Preflight Contract

```json
{
  "target": { "repo": ".", "ref": "development" },
  "gate": "bash test/gh436-merge-cleanup.sh",
  "prepared_commit": "1ae2f36d45c2b1ff8c2ece6e8cec4feb9350109e",
  "fix_probes": [
    { "type": "grep_absent", "path": "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py", "pattern": "def commit_message_closers\\(" },
    { "type": "grep_absent", "path": "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py", "pattern": "--check-closers" },
    { "type": "grep_absent", "path": "skills/2-daily/merge-cleanup/SKILL.md", "pattern": "--check-closers" },
    { "type": "grep_absent", "path": "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py", "pattern": "unintended closing keyword" },
    { "type": "grep_absent", "path": "test/gh534_phase_b_tests.py", "pattern": "unintended closing keyword" }
  ],
  "artifacts": [
    "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py",
    "skills/2-daily/merge-cleanup/SKILL.md",
    "test/gh436-merge-cleanup.py",
    "test/gh534_phase_b_tests.py"
  ],
  "remediation": {
    "source": "issue#1785",
    "criteria": "merge_cleanup.py defines commit_message_closers and land_prs refuses (or in a dry run reports) a PR whose commit messages in <integration>..<head> close an issue that the PR title and body do not close, before execute_pr_merge or the local-merge push (preview, execute, local candidate and a read-only --check-closers mode for the group aggregate, one keyword-only matcher on both sides); a commit that says Refs, or an issue the PR body also closes, is allowed; the existing gh436/gh534 test files cover refused, allowed-by-body, Refs, qualified-repo and incomplete-scan cases, red then green; SKILL.md documents the check; no new test file or suite, and --check-closers is the only new flag."
  },
  "lanes": {
    "agy_safe": [],
    "orchestrator_only": [
      "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py",
      "skills/2-daily/merge-cleanup/SKILL.md",
      "test/gh436-merge-cleanup.py",
      "test/gh534_phase_b_tests.py"
    ]
  }
}
```

## Acceptance

- [ ] A PR whose commit message prose closes `#X` while its body says `Refs #X` is refused before publication, with the issue and the commit short SHAs named.
- [ ] The preview reports the same finding with no publication and no persistent write beyond the selection pins it already writes.
- [ ] A PR that states `Closes #X` in its body, and a commit that says `Refs #X`, are not refused.
- [ ] Red-then-green evidence on the real `land_prs` path in the existing test file; no new file, flag or suite.
- [ ] PR body uses `Refs #1785` only.

## Merge evidence

- PR #1809 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1829 merged 2026-12-07 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
