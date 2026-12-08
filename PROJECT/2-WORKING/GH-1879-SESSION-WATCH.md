---
gh_issue: 1879
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1879
title: "Add session-watch skill for bounded supervision and safe teardown"
status: "Active (2-WORKING — plan QA)"
created: 2026-12-08
updated: 2026-12-08
owner: session-watch skill maintainer (skills/1-hourly)
doc_type: feature
effort: 1
complexity: 1
risk: 3
phases: 1
ratings_provisional: false
goal: "Compose existing supervision, GitHub remediation, and scoped retirement workflows into one 8-minute by 20-wake session-watch skill."
rating: "pri/sev/appeal/effort 70/75/50/85 · calc 280"
rating_ovr:
is_manual_override: false
---

# GH-1879 · Session watch

## Status

| What was just completed | What's next |
|---|---|
| Prior-art and recon-lite traced the handsfree, GitHub remediation, and existing scoped retirement seams; triangulate classified the change reversible × crossing and found the thinnest shape is one composition skill. Nested `debug-mantra` and `ponytail` loads hit the runtime depth limit, so their loaded triangulate checklists were applied directly. | Codex 6.1 writes the surgical implementation plan in this document; Claude Code performs independent plan QA before any skill implementation. |

## Request

Create a Forge-owned skill that sets an 8-minute timer for 20 handled wakes to inspect sub-session progress and recent GitHub updates needing remediation, and safely removes full clones, linked worktrees, and marathon folders finished by the current session or its sub-sessions.

## Acceptance

- [ ] Add `skills/1-hourly/session-watch/SKILL.md` as a thin composition of existing mechanisms, not a new scheduler or deletion subsystem.
- [ ] Use `handsfree` caller overrides for exactly 8 minutes by 20 handled wakes, with same-conversation scheduler proof, coalescing, cancellation, and no automatic renewal.
- [ ] Inspect current native sub-session state and fresh relevant GitHub updates on each wake; take only already-authorized remediation and surface new scope or reserved decisions.
- [ ] Retire only recorded session-family-owned finished artifacts through existing preview/inspect/apply safety paths. Full clones go to recoverable Trash, worktrees use native Git removal, and plain marathon/run folders use existing scoped checks.
- [ ] Preserve primaries, peers, active or unverifiable work, local-only evidence, and failed safety queries with exact reasons.
- [ ] Stop on terminal state, user stop, required decision, hard blocker, 20 wakes, or 160 minutes; late wakes do no work.
- [ ] Add no daemon, automatic merge/deploy, unrelated remediation, broad clone sweep, `rm -rf`, new test suite, or registry entry.

## Rating rationale

Rated **70/75/50/85** (priority/severity/appeal/effort-cheapness), no override. Unsafe cleanup could lose work, while missed sub-session or GitHub updates leave authorized work stalled. The implementation should be inexpensive because it composes existing workflows. Searches for exact prior art and for clone/worktree-cleanup issues in 2026-11-24..2026-12-08 and 2026-11-10..2026-11-23 returned no rows; recurrence trend is unknown, not zero-risk.
