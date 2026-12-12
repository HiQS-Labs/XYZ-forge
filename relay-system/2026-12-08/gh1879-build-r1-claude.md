# GH-1879 build QA — Claude round 1

Reviewer: Claude `claude-opus-5-5` through Claude Code delegate
Reviewed head: `4ccbe58dffeebc18f6a60d949e5cf925557c82c5`
Verdict: **STATUS: Changes requested** (one Should finding)

## Should — linked worktrees with ignored files were not always preserved

Evidence: `skills/1-hourly/8-minutes/SKILL.md:33` said to inspect ignored and unrecoverable files and then only “Preserve unsafe content.” The approved plan, `WORKTREE-SAFETY.md:309-310`, merge-cleanup:462, and start-task:575 require preservation for any ignored file or failed ignored-file enumeration.

Failing scenario: a terminal child's worktree holds an ignored handsfree note or `.env.local`. An agent could judge it safe and run `git worktree remove`, deleting ignored content Git cannot recover. The red-control row assumed preservation the text did not force.

Required correction: “Preserve any linked worktree with ignored files, a failed ignored-file enumeration, or otherwise unrecoverable content.” Refresh evidence and provenance against the new skill commit and blob.

## What checked out

- The `8-minutes` name, native 8-minute × up-to-20 supervision, child/GitHub follow-up, and session-owned cleanup are present.
- No second scheduler, cleanup writer, source of truth, test file, or registry entry was introduced.
- The approved plan's subsequent changes were status-only; plan round 3 is Approved.
- Cron disclosure, 168-minute bound, wake-20 projection, cursor deduplication, complete-read advancement, and head-SHA revalidation are coherent.
- Writer grants default to report-only, live-child artifacts route to the child, owner-audited paths are no-action, and Flywheel/Kickstart is report-only.
- The Skills Index and provenance commit/blob identities were correct at the reviewed head.

Optional: clarify that only an owner report's explicit left-for-later state qualifies. Optionally document Claude Code `/loop 8m` rounding and native `*/8` fallback.

These are instruction walks, not runtime tests, and do not replace deterministic gates.

STATUS: Changes requested
