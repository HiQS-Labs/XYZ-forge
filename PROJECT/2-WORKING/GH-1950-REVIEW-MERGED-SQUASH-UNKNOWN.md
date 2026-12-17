---
title: "review-merged-xyz: multi-commit squash merges forced to pre-landing SHA UNKNOWN even when .merge-cleanup.json sets preserve_commit_history false"
status: In progress
updated: 2026-12-17
created: 2026-12-17
owner: Noel Saw
gh_issue: 1950
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1950
doc_type: bugfix
complexity: 2
risk: 2
effort: 1
phases: 1
reported_from: LTVera-Pandas
harness_commit: 3670d35d6
non_goals:
  - Treating unverified one-parent commits (such as the tail commit of a rebase landing) as squash merges
  - Changing XYZ-forge's own preserve_commit_history=true merge-commit landing policy
goal: >
  Allow skills/2-daily/review-merged-xyz/SKILL.md to classify verified multi-commit squash landings
  as starting at <mergeCommit>^1 in repositories whose .merge-cleanup.json sets
  "preserve_commit_history": false, while continuing to fail closed as UNKNOWN whenever the squash
  proof cannot be established.
---

# GH-1950 — review-merged-xyz: multi-commit squash merges forced to pre-landing SHA UNKNOWN

## Status

| What was just completed | What's next |
|---|---|
| Plan approved, edited classifier and verified six real landings | Independent final QA and publication |

## Symptom
`/review-merged-xyz` marks multi-commit squash merges as `pre-landing SHA UNKNOWN` even when `.merge-cleanup.json` disables commit-history preservation.

## Environment
- **Observed from:** `LTVera-Pandas` (vendored `.xyz/` at `624ac40b`, tier 2)
- **Harness commit:** `3670d35d6`
- **Worker/CLI:** `skills/2-daily/review-merged-xyz/SKILL.md` (skill-doc protocol)
- **Runtime:** n/a (Markdown skill protocol, no Python/Bash twin invoked)
- **Sandbox:** off at the time of failure

## Reproduction
1. In a repository whose `.merge-cleanup.json` sets `"preserve_commit_history": false`, squash-merge any multi-commit PR via `/merge-cleanup`.
2. Run `/review-merged-xyz` on that landed batch or PR.

**Expected:** When `.merge-cleanup.json` sets `"preserve_commit_history": false` and a fail-closed proof confirms the single-parent commit is the full squash of the PR (not the tail of a rebase), classify its pre-landing start as `<mergeCommit>^1` so base comparisons run and an unqualified `GO` is possible.
**Observed:** `skills/2-daily/review-merged-xyz/SKILL.md:139-141` hardcodes XYZ-forge's own merge-commit policy (*"That squash is conservatively UNKNOWN because this repo lands with merge commits (`.merge-cleanup.json` `preserve_commit_history`), so it is rare"*), forcing `pre-landing: UNKNOWN`, skipping base comparisons, and forbidding an unqualified `GO` on every multi-commit PR in Wave A (`#1622`, `#1607`) and Wave B (`#1636`, `#1611`, `#1612`, `#1614`).
**Frequency:** every time (for any multi-commit PR in a squash-landing repo)

```text
skills/2-daily/review-merged-xyz/SKILL.md:139-141:
3. Anything else is UNKNOWN, including a multi-commit PR that landed as one squashed commit. That squash is
   conservatively UNKNOWN because this repo lands with merge commits (.merge-cleanup.json
   preserve_commit_history), so it is rare and the safe failure is a qualified GO.
```

## Impact
Every post-merge regression review in external squash-merge repos (such as `LTVera-Pandas`) is forced to report `pre-landing: UNKNOWN`, skip pre-landing base comparisons, and issue only a qualified `GO` even when each squash commit's tree matches its reviewed PR head.

## Phase 0 — Diagnose & scope
> Discovery phase: its findings are written **back into this doc** before its QA gate can pass
> (`PROJECT/PDDA.md` → Discovery & spike phases).

### Checklist
- [x] Reproduce the rule mismatch against `skills/2-daily/review-merged-xyz/SKILL.md` in the intake repo
- [x] Confirm whether any companion script or skill-check test validates Phase 0 landing classification rules
- [x] Define the minimal fail-closed squash-proof rule when `.merge-cleanup.json` has `"preserve_commit_history": false` (must still classify unproven rebase tails as `UNKNOWN`) (`/ponytail`)
- [x] Set/correct the triage ratings; clear `ratings_provisional` once real

### QA checklist — Phase 0
- [x] The repro is confirmed from the report, not assumed
- [x] An existing suite, or a recorded manual check, covers the failure path before the fix lands (no new test suites: `AGENTS.md` *No new tests*, GH-831)
- [x] The fix composes with the existing harness rather than adding a parallel path

## Scope and decision

See TESTS-RESULTS/2026-12-17+GH-1950/baseline.md for the corrected observations. The reporting repo explicitly opts out of preserving history, yet all six proven single-step changes fail the current rule. Prior art #1831 and #1832 solved the opposite bug (#1825) by rejecting all multi-commit squashes. Keep that protection against tail-only and unpinned reviews. No open fix found. The merge-cleanup driver (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:627–634`) allows an explicit rebase even with false. The range at `skills/2-daily/merge-cleanup/scripts/batch_record.py:532–533` is derived from the landing and cannot independently pin the start. No direct skill test or other classifier in test/. The consumer is merge-cleanup Step 7. The skill owns classification.

Triangulate → recon-lite and falsification for reversible cross-repo instructions. A false GO can hide an earlier regression. Limit edits to review-merged-xyz/SKILL.md and evidence. No driver, configuration, receipt format or suite changes. No changes to private projects. Easy rollback by reverting the rule, restoring conservative UNKNOWN.

| Issue | Scope and dependency | Checkout and plan | Acceptance | State and PR |
|---|---|---|---|---|
| [#1949](https://github.com/HiQS-Labs/XYZ-forge/issues/1949) | First, independent | GH-1949 scanner plan, separate fix branch | Bounded refusal | Blocked on healthy host QA |
| [#1950](https://github.com/HiQS-Labs/XYZ-forge/issues/1950) | Second, no code dependency | fix/XYZ-forge-gh1950-review-merged-squash-unknown-2026-12-17, this plan | Exact squash boundary with conservative fallback | Implementation verified, pending final QA |

Private manifest GH-1950. PRS read-back 2026-12-17 rated 65/55/50/85. Skipped baseline coverage across two reported waves, second by request, neutral appeal, localized documentation. Issue search for review-merged-xyz squash Dec 4–17 found #1950 and inverse #1825. No matching independent report identified Nov 20–Dec 3. Trend unknown given partial comment and reopening coverage.

## Implementation and QA

1. Require confirmed merged PR identity, full commit count, target ref and OIDs. Keep existing true merge, single-commit and independently pinned ordered rebase rules. For an unmatched multi-commit one-parent tip require a unique GitHub repository activity pr_merge event on the target ref ending at the exact mergeCommit, starting at its sole parent. No contradicting pins. Expect an unpinned rebase tail and derived batch range alone to fail.
2. Require explicit JSON false in the target policy at the verified before OID. Reproduce the full PR result by clean Git merge-tree of before and the reviewed head in the disposable clone. Require exact landed tree equality and no missing evidence or conflicts. Preserve UNKNOWN and qualified GO on failure. Update the pre-landing table and per-PR batch path. Keep stale-base analysis distinct.
3. Walk single PR and first-in-batch cases using the six observations plus #1825 controls, mismatched or missing events, wrong ref, wrong policy, failed replay and conflicting pins. Expect known starts only with complete proof. Verify adjacent merge and rebase cases and grade via independent Codex QA before the documentation gate.
