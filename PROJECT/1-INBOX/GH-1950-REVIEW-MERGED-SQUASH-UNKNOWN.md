---
title: review-merged-xyz: multi-commit squash merges forced to pre-landing SHA UNKNOWN even when .merge-cleanup.json sets preserve_commit_history false
status: Proposed (1-INBOX — not yet active)
created: 2026-12-17
owner: Noel Saw
gh_issue: 1950
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1950
doc_type: bugfix
complexity: 2
risk: 2
effort: 1
phases: 1
ratings_provisional: true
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

> **1-INBOX capture**, not the active-work doc — no `## Status` table yet. On promotion to
> `PROJECT/2-WORKING/`, add the status table + per-phase QA gates and carry `gh_issue` forward
> (`PROJECT/PDDA.md` → GitHub issue intake).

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
- [ ] Reproduce the rule mismatch against `skills/2-daily/review-merged-xyz/SKILL.md` in the intake repo
- [ ] Confirm whether any companion script or skill-check test validates Phase 0 landing classification rules
- [ ] Define the minimal fail-closed squash-proof rule when `.merge-cleanup.json` has `"preserve_commit_history": false` (must still classify unproven rebase tails as `UNKNOWN`) (`/ponytail`)
- [ ] Set/correct the triage ratings; clear `ratings_provisional` once real

### QA checklist — Phase 0
- [ ] The repro is confirmed from the report, not assumed
- [ ] An existing suite, or a recorded manual check, covers the failure path before the fix lands (no new test suites: `AGENTS.md` *No new tests*, GH-831)
- [ ] The fix composes with the existing harness rather than adding a parallel path
