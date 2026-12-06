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

## Plan (wording only, one file) — revised after plan QA round 1

Replace Step 4's tag-only sentence (`skills/1-hourly/start-task/SKILL.md:186-191`) with this paragraph. Keep the recon text above it unchanged.

> After recon, apply the rest of [`triangulate`](../triangulate/SKILL.md) before Step 5: its routing (Step 0a: a single-lens task goes to that one skill, for example greenfield work with nothing to trace goes to ponytail, and a typo needs none), its "does this need to exist at all?" check (Step 0b: does the platform, a dependency or an existing subsystem already provide it?), and its evidence floor (Step 2). Where more than one lens applies, use debug-mantra to try the quickest grounded disproof of the plan's load-bearing belief; if the disproof kills it, revise the plan or stop before Step 5. Then use ponytail to choose the smallest mechanism that meets the requirement, native or existing first. Record the outcome in the plan, or a one-line reason for skipping; the kind of file changed is not by itself a reason, because a documentation edit can change a shared contract. Explicit `/debug-mantra` and `/ponytail` tags still load those skills (an installation may name the latter `ponytail-refined`); use debug-mantra's plan pivot when available for acceptance criteria. If an explicitly requested skill cannot be located, report that dependency instead of claiming it ran. `workhorse` is available for deeper diagnosis/design; invoking this lifecycle does not require its entire consult ladder on every routine task.

Non-goals: no change to Steps 5 to 9, to Step 6's ponytail adjudication sentence (pinned by `test/gh615-start-task-reinforce.sh:26-27`), to the triangulate skill itself, or to Kickstart/Jog/Marathon planning. No new skill, suite, registry entry or gate (GH-831).

## Acceptance and verification

Semantic acceptance (a recorded manual check under `TESTS-RESULTS/2026-12-05+GH-1856/`, applied with the same written expectations to the base Step 4 text, to a citation-only mutation, and to the candidate):

1. **Untagged, non-simple greenfield task** (nothing exists to trace). Expected: routed to ponytail only, with the reason recorded. Base: no guidance beyond recon (reject). Candidate: Step 0a routing, recorded (accept).
2. **Docs typo with an explicit `/ponytail` tag.** Expected: the tagged skill loads, and the default is skipped with a recorded one-line reason. Base and candidate both load the tag; only the candidate requires the recorded skip.
3. **The #1809 shape:** an untagged plan that would hand-build a Markdown parser to decide which closing keywords GitHub honors, where GitHub's `closingIssuesReferences` already exposes the linked set. Expected: the load-bearing belief ("we must parse Markdown like GitHub") is tested and killed, and the plan is revised to the native field (or stops) before Step 5. Base: nothing before Step 5 requires the disproof (reject). Citation-only mutation: still nothing operative (reject). Candidate: Step 0b plus the disproof rule revise the plan (accept).

Pin preservation: the literal strings in `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh` and `test/gh616-start-task-commensurate-envelope.sh` sit outside Step 4 and must stay byte-identical; run those three suites as a no-regression check. Qualification: the ordinary docs gate on push. The gh620/gh589 publisher suites are dropped (they do not read Step 4).

Rollback: revert the one-paragraph edit.

## Rating

`rated 45/35/50/85` (pri/sev/appeal/effort). Severity 35: no data loss; the cost is wasted review rounds and gate runs (#1809 used six review rounds and two extra gate rounds; #1825 three). Priority 45: recurred twice in the last week. Appeal 50 (neutral, no user score). Effort 85: one paragraph of wording.
