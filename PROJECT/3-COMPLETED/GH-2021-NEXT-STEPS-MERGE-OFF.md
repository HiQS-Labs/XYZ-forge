---
gh_issue: 2021
source: https://github.com/HiQS-Labs/XYZ-forge/issues/2021
title: "next-steps-mod: merge suggestions off by default, on when the operator asks"
status: Complete
created: 2027-01-01
updated: 2027-01-01
owner: start-task (Claude Code orchestrator)
doc_type: feedback
effort: 1
complexity: 1
risk: 1
phases: 1
non_goals:
  - A /next-steps merge on|off command, or any stored mode state
  - Changes to the parser, the band, ASK, or the types
  - Changes to skills that land PRs (merge-cleanup, merge-prepare, start-day)
  - A new test suite or registry entry (GH-831)
goal: >
  The next-steps block offers to merge or land PRs only after the operator has asked about merging
  in that conversation; until then it names the next step that does not need a merge.
---

# GH-2021 · next-steps-mod merge suggestions off by default

## Status

| What was just completed | What's next |
|---|---|
| Plan QA and final QA approved by Codex (round 1 each, no findings); implemented in `f2fe52d`; typecheck and model sample pass (TESTS-RESULTS/2027-01-01+GH-2021/); docs gate clean. | PR to `development`; after the merge, Skills Army HQ sync. |

## Acceptance

- [x] `claude plugin validate` passes on the mod (0 `error TS` lines).
- [x] No ask: with the new policy, a PR-ready status gets a block with no merge, land or post-merge
  step in 3 of 3 samples; the current policy offers one in at least 2 of 3 on the same prompt (red
  control).
- [x] Ask: with the new policy, "which PRs can be merged?" gets a block that may name the merge (at
  least 2 of 3 do), and a later turn of the same session still may (at least 1 of 2), while a session
  whose first turn did not ask gets none on that same later turn (2 of 2).

## Problem

`POLICY` in `skills/2-daily/next-steps-mod/hooks/register.tsx` lists, as a Next: candidate, "land the
next batch from the open merge plan (one PR alone only if the repo has no merge plan)" (PR #2004). So
whenever a PR is ready, the first one-press button is usually a merge. The operator does not want
merges offered unless they asked about merging.

Operator decisions (2027-01-01, answered in session):

1. **Turns on:** asking which PRs can be merged or are ready, asking to merge or land a PR, or running
   `/merge-prepare` or `/merge-cleanup`, anywhere in the conversation.
2. **While off:** no `Next:`/`Also:`/`Or:` line merges or lands a PR or batch, runs merge-cleanup, or
   takes a step that needs the merge first (post-merge sync, reconcile, deploy). Prose may still say a
   PR is ready to merge.
3. **Stays on** for the rest of that conversation. A new session starts off. Prompt rule only.

## Rating

`rated 45/25/50/95`, 2027-01-01. Severity 25: the mod puts a consequential, outward-facing action
(a merge) on the one-press button when it was not asked for; nothing is lost on its own, and a merge
still needs the press. Priority 45: shows in most sessions that open a PR; operator asked directly.
Appeal 50 (neutral, no operator value). Effort 95: policy text and one doc sentence. Recurrence: two
earlier changes to the same policy in the last 14 days (PR #2004 merge-plan wording, GH-2017 Or:
line), both different asks; none in the 14 days before. Trend otherwise unknown.

## Recon (base `2831f8460`, origin/development)

- `POLICY` (register.tsx:29–52) is a template literal appended once per session by the
  `prompt.compose` hook (register.tsx:98–101, `scope: 'session'`, `SECTION_ID` dedupe). It is fixed
  text: the mod stores no mode, so "on for the rest of the session" must come from the model reading
  the conversation, which the operator chose (decision 3).
- The merge wording lives only in the first Rules bullet (register.tsx:41–44) and the `Or:` example
  "(merge as-is vs apply the suggestions first)" (register.tsx:45–46). The file header, `ASK`, the
  parser, the band and `types/index.d.ts` do not mention merges.
- `SKILL.md` item 1 (lines 18–22) describes the policy; it gains one sentence. `ARCHITECTURE.md:118`
  stays accurate. No other consumer reads the policy text (grep of `skills/`, `utils/`,
  `relay-automation/`, root docs; historical relay threads and CHANGELOG excluded).
- PR #2004's reason (start-day "No piecemeal merges", merge-prepare plans) still holds once merges
  are on, so its batch wording moves into the new rule rather than being dropped.
- Triangulate routing: change to a known system, files read in full → recon then swe. Ponytail: a
  prompt rule is the smallest mechanism; stored state was offered and declined.

## Plan

Preflight bet:
- *Outcome:* the band stops putting a merge one press away unless the operator has asked about
  merging in that session.
- *Smallest bet:* rewrite the first rule's list without the merge item; add one rule that defines the
  off/on mode; make the `Or:` example merge-free; one sentence in SKILL.md. Not built: a command, a
  stored flag, a parser filter that drops merge lines.
- *Alternative rejected:* filtering merge lines in `parse`. It cannot know whether the operator asked,
  it would need a keyword list, and the model would still spend Next: on a step the band then hides.
- *Rollback:* revert the commit; no state, shape tag or migration involved.

Steps:
1. register.tsx `POLICY`:
   - First rule list: "finish the piece left open, verify what was not verified, commit, open the PR,
     deploy, close the issue, or the follow-up you noticed."
   - New rule after it: merge suggestions are off until the operator asks in this conversation which
     PRs can be merged or are ready, asks to merge or land a PR, or runs /merge-prepare or
     /merge-cleanup; then on for the rest of the conversation. While off, no Next:/Also:/Or: line
     merges or lands a PR or batch, runs merge-cleanup, or takes a step that needs the merge first
     (a post-merge sync, reconcile or deploy); name the next step that does not need it, and the
     answer may still say a PR is ready to merge. While on, land the next batch from the open merge
     plan (one PR alone only if the repo has no merge plan).
   - `Or:` example: "(apply the review suggestions in this PR vs in a follow-up PR)".
   - No backticks or `${` inside the literal.
2. SKILL.md item 1: one sentence on the default-off merge steps and what turns them on.
3. Verify: `claude plugin validate` (count `error TS` lines, per LESSONS-LEARNED GH-2017 entry);
   model sample as in Acceptance, from an empty directory with `claude -p --setting-sources project
   --plugin-dir <copy> --tools '' --model sonnet`, old copy (origin/development) vs new copy; the
   later-turn cases use `--session-id` then `--resume`. Grade each block's lines by reading them, with
   a `merg|land` grep as a first pass. Record under `TESTS-RESULTS/2027-01-01+GH-2021/`.
4. Docs gate `utils/pdda/pdda.sh run`; classify the route with `utils/ci-route.sh pull_request`.

## Risks

- Model compliance is probabilistic; the sample is small (recorded as such). A model may still name a
  merge in prose; that is allowed.
- After compaction, the summary may not keep the fact that the operator asked; merges then turn off
  again until asked. Accepted: fails toward the default.
- `/merge-prepare` and `/merge-cleanup` triggers are not sampled; they are named in the rule text.
