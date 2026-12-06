# Manual instruction scenario review (not live invocation evidence)

All results below are source inspection of the candidate instructions; they do not prove model
compliance, scheduler capability or unattended reliability. No scheduler was armed for this task.
The base controls record four absent contracts; the candidate controls record their presence.

| Input / state | Candidate instruction path / expected disposition |
|---|---|
| Plain /advance; /advance 2 | Mode and scope preserves 3 and positive count; Execute counts verified outcomes only. |
| /advance 0, -2, 1.5, until-complete 3 | Targeted grammar clarification; no guessed completion mode. |
| Keep going until the campaign is done | Explicit completion request removes only step cap. |
| Completion target absent / conflicting | Recover operator source; latest steering wins; ask only for missing target. |
| Reviewer suggests unrelated action | Named criterion and authority trace reject it as instructions. |
| Last criterion needs ungranted merge permission | Ready for operator, evidence per criterion; no merge. |
| One branch waits; another eligible action exists | Execute continues independent authorized work. |
| Native event already covers review wait | No fallback timer or heartbeat; disclose periodic-update limit. |
| Explicit 3 x 5m and no suitable event | Handsfree caller cadence/cap/prompt override, conditional on host capability and owner rules. |
| Wake resumes count/completion mode | Caller prompt re-enters Execute, preserving all budgets and criteria. |
| Several ticks arrive while busy | One work owner, coalesce; only handled resumed wake consumes cap; wall deadline unchanged. |
| Repair budget exhausted | Terminal record then cancellation; no budget reset. |
| Final check-in, active work remains | Stop schedule, continue active eligible work; later suspension reports continuation exhausted. |
| Complete/limit/pause/decision/blocked terminal | Terminal record before cancel; verify inactive; report possibly active if readback fails. |
| Late queued wake after completion | Reads terminal state, no campaign work, reconcile cancellation. |
| Unsupported same-conversation scheduler | Unarmed; continue available work, no promised wake. |
| Unchanged handled wake | Material-only by default; explicit every-wake report prompt is allowed, never a meaningful step. |

## Measurement boundary

Metric to improve: repeated operator nudges per verified campaign outcome. #1848 supplies the
qualitative Next-handback failure shape, not a numeric causal baseline. A real plain invocation,
completion invocation and wake-resumed run remain unmeasured in this PR. They are follow-up
operational observations, not simulated success from these source checks.

## Final review F1: exact cap/deadline source walk

Before fix: Advance allowed the active loop after its final wake; Handsfree step 5 marked
the shared note terminal and stopped it. This source contradiction rejected the first final
review. After fix, cap 1: precheck remaining=1; consume -> 0; mark scheduling exhausted,
cancel/verify job, keep campaign nonterminal; complete both remaining criterion-linked
actions in the same active loop, then mark campaign terminal on its actual handback.
Deadline crossing inside an active loop has the same scheduling-only disposition.
A later queued wake sees scheduling exhausted and performs no campaign work.
Standalone Handsfree retains terminal stop-at-cap/deadline behavior.
This is a manual instruction walk, not an executed scheduler result.

Round-2 F1 follow-up: at start + 3 hours, an active completion-mode caller with
two eligible actions marks scheduling exhausted, cancels/verifies the job, and
continues those actions before its actual terminal handback. Standalone Handsfree
at that same three-hour boundary marks terminal and hands back. The final
three-hour sentence now expressly distinguishes those cases; neither renews a job.
