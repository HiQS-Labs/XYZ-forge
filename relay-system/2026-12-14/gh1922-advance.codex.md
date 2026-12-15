# GH-1922 · Plan QA

Independent T3 Claude Opus 5.5 reviews, separate plan-first contexts.
Kimi K3.1 Pro high wrote the plan. Codex integrated and revised it.
The following paraphrases are from the reviewer before technical validation.

## Round 1 · e2797fc5f · Changes requested

**What this proposes.** When `/advance` is authorized and recon finds a concrete bug or new feature, it hands straight to `/start-task` without asking again. The work must have a credible fix, a checkable "done" and strong signs the operator will build it. The handoff can run all the way to a reviewed, ready PR within the step count. Only Advance's instructions change; `/start-task`'s existing permission and pipeline are reused.

**How the existing system works, per this document.** Advance's campaign must trace to the operator (lines 29–40, 81–86), and nothing in it marks a move from research to delivery. Running `/start-task` to do work already permits ordinary writes up to an open PR (lines 25–34).

**What it's not.** No merge, deploy, irreversible actions, new machinery, new tests, looser QA, or extra retries, timers or budget. Ideas the agent came up with don't qualify.

Source-backed findings and dispositions against Advance and Start-task:

- Medium, step counting and resume unclear. Added an approval outcome, checkpoint and remaining-count example.
- Medium, Start-task line 28 discussion boundary and red control. Explicit execution invocation and unchanged-source comparison added.
- Low, strong signals ambiguous. Added a chosen format and expected output versus comparison alone.
- Low, QA routing missing. Recorded reviewers, order and PR reporting.
- Nit, queued ledger. Retained until approved plan per Start-task Step 7.

## Round 2 · fa3912315 · Approved

- **What this proposes:** Change only `/advance`, so that once recon is enough it can hand off straight to `/start-task` with no second confirmation. This applies only when the operator has authorized advancing and the work is a concrete problem or a concrete new feature. It also needs a credible way to solve it, acceptance that can be checked, and strong signs from the operator that they mean to build it. A reviewed, ready PR is the ceiling, still limited by the step count and the operator's limits.
- **How the existing system works, per the doc:** Advance only acts on a campaign that traces back to the operator, and it has no rule for moving from research to delivery (Advance:29–40, 81–86). Start-task already says that invoking it to execute work authorizes the ordinary writes through to a PR (Start-task:25–34). Advance already owns step counting, budgets, checkpoints and handback, and the design reuses all of that.
- **What it's not:** It does not merge, deploy, take irreversible actions, add execution machinery or tests, relax QA, or add retries, timers, runtime or spending authority. It does not auto-start ideas the agent came up with. It does not ask again for permission the operator already gave.

Source-backed recheck confirmed dispositions, queued timing and 61/40/50/87.
Clarify drafting versus independent approval and name the execution invocation.
Both incorporated in the candidate. Build review and Codex verdict follow on the PR.

## Build round 1 · 38ceade4d · Approved

Claude Opus 5.5 verified both paths, limits, rollback, the red control and rating.
Low ambiguity in ordinary permissions addressed by naming Start-task Step 9
closeout and scoped retirement. Added plan-only and blocked walkthroughs.
The CLI preserves rating columns without a redundant raw-text suffix (SOP Step 1b).
Kimi K3.1 Pro high drafted the implementation and revised reversibility.
Codex edited for clarity, integrated the text and performed the walkthrough.
Final recheck and operator-requested Codex review are recorded on the PR.
