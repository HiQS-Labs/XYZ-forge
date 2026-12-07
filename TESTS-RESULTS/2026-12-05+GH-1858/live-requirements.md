# Live issue #1858 REST read

## Problem

Landing PR #1809 (the GH-1785 closing-keyword guard) closed two issues it did not deliver: #12 and #1340, both at 2026-12-06T03:34Z. Both have been reopened by hand.

The cause is in the PR **description**, not in the commits. The body quoted closer prose as examples: "close #1340" (the #1756 incident shape) and "this does not close #12" (a residual-risk example). GitHub linked both as closing references (`closingIssuesReferences` = `[12, 1340]`) and closed them on merge. The new guard treats `closingIssuesReferences` as the **authorized** set by design, so it reported "none" for this landing (`--check-closers 85b517e96..b44577bdf`) and never surfaced the problem.

It is the same failure class as #1785, through the one channel the round-6 redesign trusts. The 2026-12-05 consult (Fable 5.2 and Astra 6.2) flagged negated and quoted closers as residual risk on the commit side, but not on the PR-body side.

## Proposed fix (smallest)

Before publication, preview and `--execute` should print the full set of issues the landing **will close**: `closingIssuesReferences` plus any authorized commit closers. The landing should refuse unless the operator confirms that set explicitly, for example `--closes 1785` or `--closes none` must equal it. A wrong link then becomes a visible refusal instead of a silent closure. No Markdown parsing is needed.

Also worth checking: `wave_reconcile.py` already printed `PR #1809 closes [12, 1340]` in its post-merge dry run, so the reconciler sees the same links. That was too late to prevent the closure, but the same signal is available before the merge.

## Done when

- A landing whose PR body links an unintended issue refuses in preview and `--execute` until the operator's confirmed set matches.
- There is a regression test in the existing `test/gh534_phase_b_tests.py` using the #1809 body shape.

Refs #1785, #1809



## Comments

Post-merge sweep of #1809 + #1783 (Codex Sol, https://github.com/HiQS-Labs/XYZ-forge/pull/1809#issuecomment-7451243463) confirms this mechanism and judges the explicit-set comparison sufficient for this class. It adds these done criteria:
- Compare canonical repository-qualified identities. Surface body and manual links even when the commit scan is empty. Fail closed on lookup failure.
- Apply the check at every publication boundary: preview, `--execute`, local-merge rung, and the final group-candidate check.
- Re-read the closing set immediately before publication, and require confirmation again if it changed. A PR-body edit does not change the head SHA, so a pin alone cannot catch it.
