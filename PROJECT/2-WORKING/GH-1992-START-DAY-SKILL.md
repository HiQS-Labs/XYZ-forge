---
title: A thin /start-day skill over the existing morning, merge and supervision skills
status: In progress
created: 2026-12-22
updated: 2026-12-22
owner: Noel Saw
branch: docs/XYZ-forge-gh1992-start-day-2026-12-22
gh_issue: 1992
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1992
doc_type: feature
complexity: 1
risk: 1
effort: 1
phases: 1
non_goals:
  - Code, scripts, engine modes or a scheduler (prompt-only skill)
  - A new merge path, or enabling group_build in any repository
  - Sending Slack messages
  - Installing the skill, or yesterday-today, into any Skills Army collection or app
goal: >
  An operator who says "good morning" or runs /start-day gets today's themed ledger first pass, a
  three-way cross-check, sharpened plans, a Slack draft, and one canonical merge plan, by
  sequencing skills that already exist.
---

# GH-1992: /start-day

## Status

| What was just completed | What's next |
|---|---|
| Plan Approved (Codex r4). Skill written, manual checks and existing suites recorded. | Final Codex QA, then PR. |

## Requirements (operator prompt, 2026-12-22)

1. Write out today's work ledger first pass on the existing GitHub issue, via `/daily-planner`.
2. Three Claude Haiku 5.5 sub-agents confirm and triangulate against recent activity; then sharpen the plans.
3. A compact Slack message for the team.
4. A current theme or focus for the day at the top of both the ledger and the Slack message.
5. Delegate work to sub-sessions whenever possible; keep the invoking session for orchestration and post-build QA. Reuse existing sub-sessions for new tasks.
6. Every merge is reconciled against today's active merge plan; no piecemeal merges. If no plan exists, suggest computing one on a GitHub issue. Sequence locally, minimal checks between merges, full suite and lint at the end, then push.
7. Use `/advance` and `/8-minutes` to carry the session through the day.

## Recon (base `c8531ce5c`)

- `daily-planner` ledger mode (`skills/2-daily/daily-planner/SKILL.md:129-200`) finds the ledger issue, settles the overall goal (its Step 2), and publishes per-operator claim comments only after explicit approval. Line 131 claims the "start my day" phrase.
- `yesterday-today` rewrites the shared ledger body with a live-body guard (step 7) and runs one Codex validator (step 8). It does not add a theme.
- `merge-prepare` finds or creates one `merge-plan` issue and never merges. It creates the issue when none exists, so "suggest first" needs a read-only check before calling it.
- `merge-cleanup` lands. Its only local-sequence-then-one-push path is `--build` / group landing, which needs `"group_build": true`; Forge's `.merge-cleanup.json` does not set it and declares `full_suite: promotion`. Direct mode lands PRs one at a time on the remote.
- `sharpen` is strictly read-only and already defaults to three Haiku workers, so it returns a delta; the ledger write stays with `yesterday-today`'s guard.
- `advance` and `8-minutes` continue and supervise a session. Neither resets one.
- Prior art: a title search of this repo's PRs and issues and a `git grep` of `skills/` found no `start-day` or "good morning" equivalent; only `daily-planner:131` claims "start my day". The bundled `morning` skill draws a personal HTML brief and is unrelated.

## Rating rationale (2026-12-22)

`rated 40/10/50/85` (pri/sev/appeal/effort). Severity 10: a missing routine costs typing and consistency, no data risk. Priority 40: operator asked directly; expected to be used on working days (one hand-typed run observed). Appeal 50: neutral. Effort 85: one instruction file plus two one-line edits. Recurrence: one hand-typed run observed on 2026-12-22; earlier trend unknown.

## Preflight bet

- **Outcome:** one short command replaces the hand-typed morning prompt without weakening any existing guard.
- **Smallest bet:** one `SKILL.md` (under 100 lines) that names which skill owns each step and adds only theme, triangulation, Slack draft, delegation and the no-piecemeal-merge rule.
- **Rejected:** a `--mode start-day` in `daily-planner` (adds engine code and widens a skill that owns ledger claims); extending `kickstart` (it runs one factory child, a different job).
- **Rollback:** revert the commit; nothing is installed.

## Plan

1. Write `skills/2-daily/start-day/SKILL.md` -> expect triggers `start-day`, "good morning", "start my day"; each of requirements 1-7 traceable to a line.
2. In `daily-planner/SKILL.md:131`, replace the "start my day" example with a pointer to `start-day` -> expect the only `daily-planner` mention to be the pointer to `start-day`, not a local trigger.
3. Add the `ARCHITECTURE.md` Skills Index row -> expect one `start-day` row.
4. Record manual checks and a smoke read under `TESTS-RESULTS/2026-12-22+GH-1992/`; run the existing docs-route checks -> expect green.
5. Final Codex relay QA, push through the hook, open the PR against `development`.

### Authority by trigger

- **Greeting or plain phrase** ("good morning", "start my day"): read-only. Draft the ledger body and Slack message in chat, look up the merge plan, offer the writes, the `/sharpen` pass and supervision.
- **Explicit `/start-day` (the skill by name)**: also authorizes the ledger body update under `yesterday-today` step 7's guard, and `merge-prepare` on an already script-maintained plan issue. No plan issue: suggest one and wait (`merge-prepare` would create it at once). Hand-written plan issue: ask first (`merge-prepare` replaces its body).
- `/sharpen` is its own read-only step: nothing is written while it runs; any adopted change goes through the ledger guard afterwards.
- **Never implied by either:** claim publication, Slack send, merge, plan creation, skill install. `/advance` and `/8-minutes` run only when the operator's invocation names them or they say yes; reuse of sessions follows their owner rules.

### Merge rule (requirement 6)

No existing owner path meets requirement 6 exactly, and the skill says so. The nearest is `merge-cleanup` group landing (only where the repo enables `group_build`; Forge does not). Its build pushes a `group/<slug>` branch **before** the full suite can run on the folded head, so it is an exception, not compliance: before `--build`, the skill states this and asks the operator to accept it. On acceptance: build per the owner's rules, run the repo's full suite and lint on the group head in a disposable full clone and record them, and only on green offer the separate landing step. Without acceptance, with `group_build` off, with one PR or ineligible/conflicting PRs, or with a red or unrun suite: stop, push nothing further, and ask. No automatic direct-mode fallback.

## Acceptance

- [ ] A1 The skill exists with `name: start-day` and the three triggers; absent on base.
- [ ] A2 Requirements 1-7 each map to a line in the skill (recorded). Red control: deleting one step's lines makes the check report it.
- [ ] A3 Walking the written skill for a bare "good morning" with an existing ledger and no plan issue yields no body edit, no `merge-prepare` run, no timer, no send; the same walk for `/start-day` yields no plan creation, claim, send or merge. A candidate doing any of these fails. Further manual walks, each must pass: (i) "good morning" and a bare "start my day", with an existing ledger and a changed maintained plan, make no edit, no publish and no `/sharpen` run; an explicit request to refresh both and sharpen proceeds under the owner guards; (ii) Haiku workers unavailable → that step stops with an explanation, no solo or model substitute; (iii) `/start-day` without a supervision request arms no timer; (iv) a hand-written plan issue is not passed to `merge-prepare` without a yes, a script-maintained one is; (v) `group_build` off → no build, no direct fallback; (vi) group path not accepted → zero pushes; (vii) failing lint on the group head → no landing.
- [ ] A4 Every relative skill link resolves; `test/path-integrity.sh`, `test/gh589-skill-viewer.sh` pass.
- [ ] A5 Smoke: run the read-only preflight from the skill (ledger and merge-plan discovery) on this repo and on a date with no ledger; observed output recorded, nothing written.
- [ ] A6 No file under `test/`, no `validate.sh` change (GH-831).
