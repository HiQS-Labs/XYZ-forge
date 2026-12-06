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

## Plan (wording only, one file) — revised after plan QA round 2

Replace Step 4's tag-only sentence (`skills/1-hourly/start-task/SKILL.md:186-191`) with this paragraph. Keep the recon text above it unchanged. The paragraph defers to triangulate instead of restating its rules, so it cannot broaden or drift from them.

> Before Step 5, run [`triangulate`](../triangulate/SKILL.md) on the plan, reusing the recon above. Its routing (Step 0a) decides whether and which lenses apply, its Step 0b decides whether the mechanism needs to exist at all, and its evidence floor (Step 2) decides how much proof to buy. If its disproof kills the plan's load-bearing belief, revise the plan or stop before Step 5. Record its routing line or outcome in the plan (for a simple change with no written plan, in the task notes). Explicit `/debug-mantra` and `/ponytail` tags still load those skills (an installation may name the latter `ponytail-refined`); use debug-mantra's plan pivot when available for acceptance criteria. If an explicitly requested skill cannot be located, report that dependency instead of claiming it ran. `workhorse` is available for deeper diagnosis/design; invoking this lifecycle does not require its entire consult ladder on every routine task.

Non-goals: no change to Steps 5 to 9, to Step 6's ponytail adjudication sentence (pinned by `test/gh615-start-task-reinforce.sh:26-27`), to the triangulate skill itself, or to Kickstart/Jog/Marathon planning. No new skill, suite, registry entry or gate (GH-831).

## Acceptance and verification

Semantic acceptance (a recorded manual check under `TESTS-RESULTS/2026-12-05+GH-1856/`), applying the same written expectations to the base Step 4 text, to a citation-only mutation ("see triangulate" with no operative instruction), and to the candidate. Each case is walked through triangulate as the candidate tells the planner to.

1. **Untagged greenfield task** (nothing exists to trace). Expected: Step 0a routes to ponytail only; the routing line is recorded. Base: nothing beyond recon (reject). Candidate: accept.
2. **Known-system change with no over-build temptation, and an already-understood live bug.** Expected: Step 0a routes the change to recon then swe, and the bug to debug-mantra only; no forced three-lens sequence. Base: no routing (reject). Candidate: accept.
3. **Docs typo with an explicit `/ponytail` tag.** Expected: the tagged skill loads; triangulate routes the typo to "none of the three"; that line is recorded in the task notes. Base loads the tag but records nothing (reject on the record). Candidate: accept.
4. **The #1809 shape, belief killed:** an untagged plan that would hand-build a Markdown parser to decide which closing keywords GitHub honors, where `closingIssuesReferences` already exposes the linked set. Expected: Step 0b and the disproof kill "we must parse Markdown like GitHub"; the plan is revised to the native field or stops before Step 5. Base and citation-only mutation: nothing operative before Step 5 (reject). Candidate: accept.
5. **The #1809 shape, belief survives in part:** the native field omits one explicitly required input. Expected: the disproof result is recorded, the plan reuses the native field where it fits and builds only the missing input (triangulate's shrink after disproof). A candidate missing the "run triangulate before Step 5" instruction fails this case.

Pin preservation (static, no suite run): the diff touches only Step 4 (`git diff --stat` shows one file and the changed hunk is inside Step 4), and the literal strings asserted by `test/gh609-sdlc-agent-gaps.sh:94-106`, `test/gh615-start-task-reinforce.sh:20-37` and `test/gh616-start-task-commensurate-envelope.sh:20-34` are byte-identical before and after (grep each). Qualification: the ordinary docs gate on push.

Rollback: revert the one-paragraph edit.

## Rating

`rated 45/35/50/85` (pri/sev/appeal/effort). Severity 35: no data loss; the cost is wasted review rounds and gate runs (#1809 used six review rounds and two extra gate rounds; #1825 three). Priority 45: recurred twice in the last week. Appeal 50 (neutral, no user score). Effort 85: one paragraph of wording.
