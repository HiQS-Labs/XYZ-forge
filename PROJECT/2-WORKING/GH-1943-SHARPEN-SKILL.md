---
gh_issue: 1943
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1943
title: "GH-1943 · Two-pass research with /sharpen"
status: In progress
created: 2026-12-16
updated: 2026-12-16
owner: XYZ Forge
goal: Reuse a verified two-pass research workflow across code and non-code decisions.
doc_type: feedback
effort: 1
complexity: 2
risk: 1
phases: 1
---

# GH-1943 · Two-pass research with /sharpen

[Issue #1943](https://github.com/HiQS-Labs/XYZ-forge/issues/1943) tracks recurring manual delegation for fresh research and plan refreshes.

## Status

| What was just completed | What's next |
|---|---|
| GLM approved the build. PR #1944 review clarified solo fallback | Requalify and land the reviewed revision |

## Baseline and selection

Base `674f60faedd9d8f7ab5fc2ba6f8c4012604ffbdf` on development. Checkout manifest GH-1943 is private. The base has neither an hourly sharpen file nor an index link. Prior-art hits #457 and #1081 cover model aliases and factory scheduling. Triangulate routes this to instruction design. Repeated manual delegation warrants a reusable prompt, with no new source of truth or runner.

2026-12-16 PRS read-back **rated 55/25/50/90**. The operator requests immediate pickup for recurring prompt overhead. Low consequence, neutral appeal, cheap Markdown change. GitHub search for "two-pass" and "Haiku" in issues updated Dec 3–16 versus Nov 19–Dec 2 surfaced no matching incidents. Comment and reopen coverage is incomplete, so trend is unknown.

## Scope

Add a concise read-only hourly skill at `skills/1-hourly/sharpen/SKILL.md` and register it under `1-hourly` in `ARCHITECTURE.md` for `#1943` (`674f60f`). `/sharpen` provides two-pass parallel research and plan refinement for both fresh questions (including non-code decisions) and existing-plan refreshes.

Per `skills/README.md` (GH-1299 mode-before-skill), existing skills cannot carry this workflow. `skills/1-hourly/recon/SKILL.md` maps code blast radius and skips non-code plans. `skills/1-hourly/consult/SKILL.md` runs cross-model CLIs in a git worktree rather than lightweight native subagents. `skills/3-weekly/stale-issues/SKILL.md` shows the three-Haiku-plus-stronger-outer pattern, yet is tied to GitHub issue closing writes. `skills/1-hourly/better-options/SKILL.md` and `skills/1-hourly/triangulate/SKILL.md` test option menus or scope depth without parallel worker research.

Pass one launches three parallel read-only subagents preferring Haiku where supported across current evidence, alternatives, and challenges. Each returns sourced findings, an initial recommendation, uncertainty, and gaps. Explicit model or count settings override defaults, while missing Haiku or subagents degrade truthfully to available models or serial self-research with disclosure. Pass two has the outer agent verify decision-changing claims against primary sources, resolve disagreements on evidence, and return one prioritized recommendation or sharpened plan with reasoning and remaining uncertainty.

## Non-goals

- No new runtime scripts, CLI wrappers, worktree drivers, or harness infrastructure.
- No new test suites, `validate.sh` entries, or gate machinery (GH-831 in `AGENTS.md`).
- No Skills Army HQ deployment, symlink sync, or downstream publishing.
- No file edits or GitHub writes during `/sharpen` runs.

## Tradeoff and Rollback

A dedicated `1-hourly` skill adds one trigger entry, yet keeps `recon` code-focused and `consult` CLI-focused without prompt bloat. Native subagents avoid runtime code while accepting host-dependent Haiku availability, contained by truthful fallback disclosure. Rollback reverts one commit deleting `skills/1-hourly/sharpen/SKILL.md` and its `ARCHITECTURE.md` row with zero state cleanup.

## Implementation Plan

1. Capture pre-change red controls proving `ls -d skills/*/sharpen` and `grep -q "skills/1-hourly/sharpen/SKILL.md" ARCHITECTURE.md` exit non-zero.
2. Author `skills/1-hourly/sharpen/SKILL.md` with narrow triggers, non-triggers, three-lane Haiku-default pass one, explicit overrides, truthful fallback, and primary-source pass two, then verify `ls -d skills/*/sharpen` exits zero.
3. Add `sharpen` between `sanity-check` and `standup` under `1-hourly` in `ARCHITECTURE.md`, verifying `grep -q "skills/1-hourly/sharpen/SKILL.md" ARCHITECTURE.md` and `utils/pdda/pdda.sh run` pass cleanly.
4. Run instruction walkthroughs failing if fresh non-code research or plan refresh omits the three lanes, worker recommendations, or outer verification, if worker disagreement resolves without primary evidence, if missing Haiku or subagents or explicit model overrides hide degradation or ignore settings, or if routine edits or `/recon` prompts trigger accidental activation.
5. Record pre-change red, docs gate, and walkthrough receipts under `TESTS-RESULTS/<date>+GH-1943/` with `provenance.jsonl` per GH-831, confirming `git status --short` adds zero test or runtime files.

## Evidence and handoff

Gemini 4 Neon wrote the plan and implementation. GLM 5.3 Max approved the plan in round one. Codex clarified failed-worker handling, shortened examples and removed an unsupported assumption about travel access. Review records live in `relay-system/2026-12-16/gh1943-{plan,final}.codex.md` (host suffix, GLM reviewer). The [manual checks](../../TESTS-RESULTS/2026-12-16+GH-1943/SUMMARY.md) cover issue items 1–2 through worker assignment and overrides, item 3 through the fee dispute and plan revision, and item 4 through both entry paths and non-triggers. No live Haiku or app discovery claim.

## Lessons Learned

Instruction walkthroughs expose missing branches but cannot establish worker compliance. No independent field data from this change.
