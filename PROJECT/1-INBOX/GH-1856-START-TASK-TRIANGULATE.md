---
gh_issue: 1856
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1856
title: "start-task: Step 4 runs the triangulate order (recon, falsify, shrink) by default"
status: Proposed (1-INBOX — not yet active)
created: 2026-12-05
doc_type: feedback
effort: 1
complexity: 1
risk: 1
phases: 1
---

## Problem

`/start-task` Step 4 (`skills/1-hourly/start-task/SKILL.md:171-191`) always runs recon, but loads `/debug-mantra` and `/ponytail` only on an explicit tag (`:186-188`). Without a tag nothing makes the plan falsify its core assumption, or ask whether an existing platform feature already does the job, before Step 5 fixes the mechanism. `/ponytail` returns only in Step 6 (`:264-266`) to adjudicate review findings, after the mechanism is chosen.

Evidence: #1809 (#1785) spent five review rounds on a hand-rolled Markdown parser that GitHub's `closingIssuesReferences` made unnecessary, and its one genuinely new defect (a group path that only printed its check) surfaced only when a reviewer read the code. #1825 failed three rounds on a diff-text squash rule until the comparison was deleted. `/triangulate` (`skills/1-hourly/triangulate/SKILL.md`) already defines the order: recon, then debug-mantra, then ponytail.

## Plan (wording only, one file)

1. In Step 4, replace the tag-only sentence (`:186-191`) with a short default: after the recon above, apply the remaining triangulate lenses before Step 5. Falsify the plan's core assumption with debug-mantra, including "does the platform, a dependency or an existing subsystem already provide this?". Then shrink the mechanism with ponytail (native or existing first, shortest working change). Cite `skills/1-hourly/triangulate/SKILL.md` for the order and its evidence rule. Record the result in the plan.
2. Keep explicit `/debug-mantra` and `/ponytail` tags working (they still load the skills), keep debug-mantra's plan pivot for acceptance criteria, keep the missing-skill report and the `workhorse` sentence.
3. Allow a one-line recorded skip for documentation-only or simple changes, where only one lens applies (triangulate's own "do not fire when only one lens applies").

Non-goals: no change to Steps 5 to 9, to Step 6's ponytail adjudication sentence (pinned by `test/gh615-start-task-reinforce.sh:26-27`), to the triangulate skill itself, or to Kickstart/Jog/Marathon planning. No new skill, suite, registry entry or gate (GH-831).

## Acceptance and verification

- Step 4 names the triangulate order as the default and cites the triangulate skill; tags still load the skills; the docs-only/simple skip exists and must be recorded.
- Red control: the current text (`origin/development`) has no default falsify or shrink step outside tags (read the diff; a grep for `triangulate` in Step 4 finds nothing on the base and one citation after).
- Existing suites green: `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh`, `test/gh616-start-task-commensurate-envelope.sh`, `test/gh620-skills-army-mini-sync.sh`, `test/gh589-xyz-mini-sync.sh`; docs gate on push.
- Smoke (docs-only): read the changed Step 4 once from start-task's entry point as a new task would, and once as a documentation-only task that takes the skip; record both under `TESTS-RESULTS/2026-12-05+GH-1856/`.

Rollback: revert the one-paragraph edit.

## Rating

`rated 45/35/50/85` (pri/sev/appeal/effort). Severity 35: no data loss; the cost is wasted review rounds and gate runs (#1809 used six review rounds and two extra gate rounds; #1825 three). Priority 45: recurred twice in the last week. Appeal 50 (neutral, no user score). Effort 85: one paragraph of wording.
