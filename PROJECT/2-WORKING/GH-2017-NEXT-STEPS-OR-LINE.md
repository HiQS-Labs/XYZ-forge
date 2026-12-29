---
gh_issue: 2017
source: https://github.com/HiQS-Labs/XYZ-forge/issues/2017
title: "next-steps-mod: add an Or: line for alternatives that replace Next:"
status: Active
created: 2026-12-29
updated: 2026-12-29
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
| Issue filed, row picked up (`rated 40/15/50/95`), recon done, plan written. | Codex plan QA, then implement on `feat/XYZ-forge-gh2017-next-steps-or-line-2026-12-29`. |

## Acceptance

- [ ] `claude plugin validate` passes on the mod.
- [ ] The parser returns `Or:` lines as `or` and `Also:` lines as `also`, with an old-format answer (Next + Also only) unchanged in behaviour.
- [ ] Given the policy, the model labels a mutually exclusive alternative `Or:` and an additive step `Also:` (small recorded sample).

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

- `POLICY` (register.tsx:29–51): the block format and rules; appended once per session by the
  `prompt.compose` hook (`SECTION_ID` dedupe). PR #2004 (merged 2026-12-29) changed the first rule
  bullet; this plan keeps that text.
- `LINE` regex (register.tsx:56) accepts only `Next|Also`. An `Or:` line today is silently dropped.
- `parse` (register.tsx:58–74) fills `Steps.next` and `Steps.also: string[]`; a second `Next:` is
  treated as an extra step. Dedupe against `next` and earlier extras; cap 2.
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
   names `Or:` in the parse-format rule; `ASK` names the `Next:/Also:/Or:` block; `LINE` accepts
   `Or`; `parse` records the kind with unchanged cap/dedupe; the band puts a dim " or " before an
   `Or:` button. -> expect validate pass; parser smoke below.
3. `SKILL.md` and `ARCHITECTURE.md` row: name `Or:`. -> expect no stale `Next:/Also:`-only wording
   in the mod or its index row.
4. Verification under `TESTS-RESULTS/2026-12-29+GH-2017/` with `provenance.jsonl` (no new suite):
   - parser smoke, main path: an answer with `Next:` + `Or:` + bolded `**Also:**` → kinds `or`, `also`.
   - parser smoke, adjacent path: an old-format answer (Next + two Also, a duplicate, a second Next)
     → same steps the old parser returned, all `also`. Red control: the old parser drops the `Or:` line.
   - policy behaviour: `claude -p` with the new `POLICY` appended, two scenarios × 3 runs
     (mutually exclusive alternative; additive follow-up), count `Or:` vs `Also:`; old POLICY as control.
   - `claude plugin validate` output.

Risks: the model may overuse `Or:`; the sample records how often. The band is not re-tested live
(engine render only exercised by validate); recorded as a limitation.
