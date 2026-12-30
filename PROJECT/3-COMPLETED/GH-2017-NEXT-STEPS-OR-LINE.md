---
gh_issue: 2017
source: https://github.com/HiQS-Labs/XYZ-forge/issues/2017
title: "next-steps-mod: add an Or: line for alternatives that replace Next:"
status: Complete
created: 2026-12-29
updated: 2026-12-30
owner: start-task (Claude Code orchestrator)
doc_type: feedback
effort: 1
complexity: 1
risk: 1
phases: 1
non_goals:
  - New hooks, or any change to how a button submits its step
  - Any change to the Next: line's meaning or the merge-plan wording from PR #2004
  - A new test suite or registry entry (GH-831)
goal: >
  The next-steps block can say "do this instead of Next" (Or:) separately from "do this as well
  as Next" (Also:), and the band shows the difference.
---

# GH-2017 · next-steps-mod Or: line

## Status

| What was just completed | What's next |
|---|---|
| Plan QA approved by Codex (round 2); implemented; final QA approved by Codex (round 1); PR #2018 opened. CodeRabbit review: parser now ignores Also:/Or: lines before Next:; render-check wording corrected; ledger row text carries its rated token again. | Docs gate and PR to `development`; after the merge, Skills Army HQ sync, then check the dim "or" in a new session. |

## Acceptance

- [x] `claude plugin validate` passes on the mod.
- [x] The parser returns `Or:` lines as `or` and `Also:` lines as `also`, with an old-format answer (Next + Also only) unchanged in behaviour.
- [x] Given the policy, the model labels a mutually exclusive alternative `Or:` and an additive step `Also:` (small recorded sample).

## Problem

`POLICY` in `skills/2-daily/next-steps-mod/hooks/register.tsx` defines one extra line kind:
`Also: <an alternative or the second step>`. So `Also:` carries both "as well as Next" and
"instead of Next". Operator example: `Next: apply Jose's suggestions to PR #10, then merge` /
`Also: merge PR #10 as approved, suggestions in a follow-up PR`. The second is an alternative;
"Also" reads as "do both".

## Rating

`rated 40/15/50/95`, 2026-12-29. Severity 15: a misleading label; no lost work, no crash. Priority
40: seen in every session's closing block, operator asked for it directly. Appeal 50 (neutral, no
operator value given). Effort 95: four small files, no new hooks. Recurrence: one earlier wording
fix to the same policy in the last 14 days (PR #2004, a different defect); none in the 14 before.
Trend otherwise unknown.

## Recon (base `d5504ab6f`, origin/development)

- `POLICY` (register.tsx:28–47): the block format and rules; appended once per session by the
  `prompt.compose` hook (`SECTION_ID` dedupe). PR #2004 (merged 2026-12-29) changed the first rule
  bullet; this plan keeps that text.
- `LINE` regex (register.tsx:52) accepts only `Next|Also`. An `Or:` line today is silently dropped.
- `parse` (register.tsx:54–69) fills `Steps.next` and `Steps.also: string[]`; a second `Next:` is
  treated as an extra step. `Also:` extras are deduped against `next` and earlier extras; a repeated
  `Next:` is deduped only against earlier extras (register.tsx:63), so a second `Next:` identical to
  the first shows as a duplicate button. Cap 2.
- `turn.complete` stores `Steps` in the `steps` atom (shape tag `steps-1`) and suggests `next`.
- `ui.render{AbovePrompt}` maps `found.also` to buttons with hotkeys 2–3.
- `types/index.d.ts` declares `Steps`; `claude plugin validate` checks state keys against it.
- Consumers outside the mod: the `ARCHITECTURE.md` index row only (grep for `Also:` / `Next:/Also`
  across `skills/`, `utils/`, `relay-automation/`; historical relay/CHANGELOG text excluded).
- Triangulate routing: change to a known system, no over-build temptation → recon then swe; files
  read in full, no lens conflict, no source-of-truth change.

## Plan

Preflight bet:
- *Outcome:* the operator can tell an alternative from an addition at a glance, in text and band.
- *Smallest bet:* one new line kind `Or:`; extras keep their kind; one dim "or" label. Not built:
  more than two extras, reordering, any `Or:` for the Next line itself.
- *Alternative rejected:* policy-text-only ("write `Also: Or …`"). The parser would keep working,
  but the submitted prompt would start with "Or …", and the band could not mark it.
- *Rollback:* revert the commit. The shape-tag bump means each version reads the other's saved
  value as absent, so no state migration either way.

Steps:
1. `types/index.d.ts`: replace `also: string[]` with `alts: { text: string; kind: 'also' | 'or' }[]`.
   -> expect `claude plugin validate` to pass.
2. `register.tsx`: shape tag `steps-1` → `steps-2`; `POLICY` defines `Also:` (as well as Next) and
   `Or:` (instead of Next), keeps "zero to two" in total, adds one rule on choosing the label, and
   rewrites the parse-format rule to name `Or:` and to say "the Next: line first in the block, and
   the whole block last in the answer" (the old "Next: line first and last" contradicts itself once
   extras follow Next). PR #2004's merge-plan bullet stays byte-for-byte. `ASK` names the
   `Next:/Also:/Or:` block; `LINE` accepts `Or`; `parse` records the kind, cap 2, and dedupes every
   extra against `next` and earlier extras — a deliberate change: a second `Next:` identical to the
   first no longer shows a duplicate button. The band puts a dim " or " before an `Or:` button. The
   header comment (register.tsx:5) and the `LINE` comment (:51) name `Or:`. -> expect validate pass;
   parser smoke below.
3. `SKILL.md` and `ARCHITECTURE.md` row: name `Or:`. -> expect no stale `Next:/Also:`-only wording
   in the mod or its index row.
4. Verification under `TESTS-RESULTS/2026-12-29+GH-2017/` with `provenance.jsonl` (no new suite):
   - parser smoke, main path: an answer with `Next:` + `Or:` + bolded `**Also:**` → kinds `or`, `also`.
     Output is compared with the expected JSON and the script exits non-zero on a mismatch.
   - parser smoke, adjacent path: old-format answers (Next + two Also; a duplicate Also; a third
     extra past the cap; a second, different Next) → the same texts in the same order as the old
     parser, all `also`. One expected difference, asserted: a second `Next:` identical to the first
     is dropped (old parser: duplicate). Red control: the old parser on the main-path input drops
     the `Or:` line (expected-output mismatch).
   - policy behaviour: `claude -p` with the new `POLICY` appended, two scenarios × 3 runs
     (mutually exclusive alternative; additive follow-up); record each run's extra-line labels, not
     only totals; old POLICY as the control.
   - `claude plugin validate` output.

Risks: the model may overuse `Or:`; the sample records how often. The band is not re-tested live:
`claude plugin validate` typechecks the render code but does not run it; recorded as a limitation.
