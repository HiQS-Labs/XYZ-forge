---
name: start-day
description: >-
  One morning routine over existing skills: today's themed work ledger first pass, a three-way
  cross-check of recent activity, sharpened plans, a Slack draft for the team, one canonical merge
  plan and delegated sub-sessions. Trigger on /start-day, "good morning" or "start my day"; the two
  plain phrases only preview and offer. Use daily-planner alone to post your own claim comment, or
  yesterday-today alone to refresh a ledger body.
metadata:
  argument-hint: "[repo] [today's theme] [ledger issue URL]"
---

# /start-day: open the working day

This skill only sequences other skills and adds the steps none of them own. Where a relative link
does not resolve (a flat deployed collection), find the skill by name. Each owner's stops and
approvals still apply; where this text and an owner disagree, the stricter one wins. It adds no
script, scheduler or merge path.

## What the invocation authorizes

- **A greeting or plain phrase** ("good morning", "start my day"): read-only. Show the ledger draft
  and Slack message in chat, look up the merge plan, then offer the writes, the `/sharpen` pass and
  supervision. Preview with plain `gh` reads as in [`/yesterday-today`](../yesterday-today/SKILL.md)
  step 1, judging the theme by `daily-planner`'s goal criteria; do not run the planner engine, which
  writes files.
- **`/start-day`, the skill by name:** also the ledger body update (step 2, step 5), the read-only
  sharpen pass (step 4). A merge plan refresh is offered, not implied (step 6).
- **Never implied:** publishing a claim comment, sending Slack, merging, creating a plan issue,
  installing a skill.

## Steps

1. **Theme.** One line naming today's focus (for example "Theme: v1.7x build"). Take the
   operator's words; otherwise settle it with [`/daily-planner`](../daily-planner/SKILL.md)
   `--mode ledger` Step 2 (overall goal), and ask if it stays unresolved. It goes first in the
   ledger body and first in the Slack message.
2. **Ledger first pass.** Fix today's date once, as the operator's local date (pass that timezone to
   the planner as `--ledger-tz`). Run `daily-planner` ledger discovery for that day's issue, give its
   URL to
   [`/yesterday-today`](../yesterday-today/SKILL.md) so it drafts and publishes that same issue's body under that
   skill's guard and validator, with the theme line on top (a deploy-day run sheet stays directly
   below it). No issue for today: offer to create it and write nothing.
3. **Triangulate.** Start three read-only Claude Haiku 5.5 sub-agents with the ledger URL and one
   lane each, never your conclusions: (a) commits, reviews and comments since the previous working
   day; (b) open PRs, heads and checks against the ledger and merge plan; (c) local branches,
   clones, running sessions, and the team channel when a connector is available. If that model is
   unavailable, stop this step and say so; do not substitute. Verify each finding firsthand.
4. **Sharpen.** Run [`/sharpen`](../../1-hourly/sharpen/SKILL.md) on today's plans, using the
   verified findings. It is read-only: nothing is written while it runs.
5. **Apply and draft Slack.** Put adopted changes into the ledger through step 2's guard. Then give
   the team message in chat, about 8 lines: theme, what landed, today's order with owners,
   blockers and asks, ledger and merge plan links. Draft only; no private names, hosts or secrets.
6. **Merge plan.** Use a checkout whose `origin` is the requested repository; if that is uncertain,
   stop. Look for the open plan with plain reads, using the candidate and marker rules in step 3 of
   [`/merge-prepare`](../merge-prepare/SKILL.md) (a `merge-batch` landing record never counts).
   - None: suggest computing one on a GitHub issue and wait. `merge-prepare` creates it as soon as
     it runs.
   - More than one: ask which is active. Damaged markers: stop and say so.
   - Hand-written (no script markers): ask first, because `merge-prepare` replaces its body.
   - One script-maintained plan: offer to recalibrate it with `merge-prepare`, passing
     `--plan-issue <number>` for the issue you inspected. Say that this also closes, as superseded,
     any other plan issue that appears before it publishes, and run only on a yes. If the publisher
     refuses because that issue is no longer an open plan, stop; do not rerun without it.
     (A refresh-only guard is tracked in
     [#1994](https://github.com/HiQS-Labs/XYZ-forge/issues/1994).)

Then report: theme, ledger link, what the cross-check changed, the Slack draft, merge plan link,
and what is waiting on the operator.

## Rules for the rest of the day

- **Keep this session free.** It orchestrates and does the QA after a build. Delegate other work to
  sub-sessions, and give a new task to an existing one that fits before starting another, within its
  owner's limits. Never have the session that built something review it; one writer per checkout.
- **No piecemeal merges.** A PR that is ready goes into today's merge plan (rerun step 6) and waits
  for the sequence. Only the operator can make an exception, named for that PR.
- **Landing.** Only through [`/merge-cleanup`](../merge-cleanup/SKILL.md), after the operator
  accepts. The operator wants: sequence locally, minimal checks between merges, full suite and lint
  at the end, then one push. No existing path does exactly that. The nearest is group landing, only
  where the repo sets `group_build`:
  1. Say that its build pushes a `group/<slug>` branch before the full suite has run, and ask the
     operator to accept that. No acceptance: push nothing.
  2. Build by `merge-cleanup`'s rules, then run the repo's full suite and lint on the group head in
     a disposable full clone and record the result.
  3. Only on green, offer the landing step.

  `group_build` off, a single PR, ineligible or conflicting PRs, or a red or unrun suite: stop and
  ask. Never fall back to landing PRs one at a time on your own.
- **Carrying on.** When the operator's invocation names them or they say yes, use
  [`/advance`](../advance/SKILL.md) for the authorized queue and
  [`/8-minutes`](../../1-hourly/8-minutes/SKILL.md) to supervise sub-sessions, under their own
  limits. Neither resets a session; when the watch expires, offer to arm it again.
