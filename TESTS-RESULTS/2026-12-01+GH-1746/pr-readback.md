# GH-1746 post-publication readback (plan step 7), recorded 2026-12-01

command (exit 0): `gh pr view 1748 --repo HiQS-Labs/XYZ-forge --json number,state,isDraft,baseRefName,headRefOid,mergeable,body`
PR: https://github.com/HiQS-Labs/XYZ-forge/pull/1748   state=OPEN isDraft=False base=development mergeable=MERGEABLE
head SHA at first readback: 3688eb67f1f3e58acff10105791777846197b0cd (the approved evidence commit; this receipt is the evidence-only update that follows it)

Authored issue-map lines matched in the emitted body:
- complete kind (#1746): `Closes #1746`
- partial kind (#1340): `Refs #1340 (this PR delivers only the start-task PR-body task folded into it on ...` (reference form plus the remaining-work line: other tasks and task 7's merge-step work stay open on #1340)
Full-body scan for closing keywords (close/closes/closed/fix/fixes/resolve + issue ref): ['Closes #1746', 'Closes #1746']  -> only the intended target #1746 (the same line appears twice: issue-map table and the standalone line); no second target, #1340 appears only as `Refs`.
Diff of emitted body against the staged `pr-body.md` (generated additions reported): ['+', '+🤖 Generated with [Claude Code](https://claude.com/claude-code)', '+', '+<!-- codesmith:footer -->', '+---', '+<a href="https://dashboardbackend.blacksmith.sh/track/run-proof?...(URL elided)']smith</a> · Need help on this PR? Tag <code>@codesmith-bot</code> with what you need.</sup>', '+', '+<!-- codesmith:autofix:disabled -->', '+<!-- /codesmith:footer -->']
  (additions: the authored attribution footer I appended at creation, and a `<!-- codesmith:footer -->` block with a Blacksmith run-proof link that the hosting tooling appended after creation; neither contains a closing keyword or an issue reference)
Before-rule partial example: `pr-1745-baseline.md` (captured before the first push).
verdict: PASS for the publication-time observation. The issue-state transition (#1746 closing) is NOT observed: it waits for the merge into `development`.
