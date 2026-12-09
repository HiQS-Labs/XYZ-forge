# GH-1879 plan QA — Claude round 1

Reviewer: Claude `claude-opus-5-5` through Claude Code delegate
Frozen plan: `f40368ea88329fadd538f210ad4aa3212556fc77`
Review mode: read-only, independent; no author conversation history
Verdict: **STATUS: Changes requested** (four Should findings)

## What this proposes

The plan adds one instruction file, `skills/1-hourly/session-watch/SKILL.md`. It calls `handsfree` to wake the same conversation every 8 minutes, up to 20 handled wakes, inside a hard 160-minute deadline. On each wake it checks recorded sub-sessions and recent GitHub activity on recorded issues and PRs, takes only remediation already authorized, and surfaces new scope or decisions. It retires full clones, linked worktrees, and plain marathon/run folders only when recorded as session-family-owned and their owning workflow has finished, through existing preview/inspect/apply paths. It reads “8 × 20” as a ceiling, reports the actual count, and never renews the timer to reach 20.

## How the existing system works, per this document

- `handsfree` accepts caller overrides for cadence, deadline, cap, note path, and wake prompt. It requires same-conversation scheduler create/readback/cancel proof and coalesces busy ticks.
- `pr-minder` is one manual current-repository PR pass, plan-only by default; `--apply` writes to GitHub.
- `start-task` Step 9, Flywheel closeout, and merge-cleanup provide manifest-scoped retirement, fail-closed reinspection, native worktree removal, and Trash-only full-clone removal.
- `marathon-cleanup` archives tracked `PROJECT/**` plans and does not authorize runtime-folder deletion.

## What it's not

Explicit exclusions: no daemon, scheduler/deletion executable, automatic merge/deploy, unrelated remediation, broad sweep, `rm -rf`, new test suite, or registry entry. Tracked marathon plans are not runtime-folder candidates, and the timer grants no GitHub write authority. Implementation waits for plan QA. Host child-session APIs and cursor overlap remain runtime choices; reserved decisions and new scope require later authorization. Whether children created after launch join the note was inferred as unstated.

Phase 1 used only the plan at `f40368ea8`, without author conversation history.

## Source-backed assessment

The cited contracts match the live files: handsfree:33-47 and 105-147, pr-minder:1-20, start-task:463-607, flywheel:335-392, merge-cleanup:141-147 and 458-465, and marathon-cleanup:35. The plan adds no duplicate scheduler, distinguishes tracked marathon plans from runtime folders, follows the no-new-tests rule, and preserves neutral appeal 50 in rating 70/75/50/85.

### S1 · Should — the twentieth wake lands on the deadline

Evidence: the plan anchors the deadline to launch plus 160 minutes and checks the deadline before work. Arming and scheduler delivery delays make the twentieth 8-minute wake too late, silently narrowing the requested count.

Required change: anchor the deadline to the scheduler creation receipt plus 160 minutes and at most one cadence of grace. Read back the armed interval or cron expression and refuse/disclose if it is not 8 minutes.

Falsifier: the main-path smoke includes at least one second of arming delay and expects wake 20 to be handled.

### S2 · Should — session-watch can become a second cleanup writer

Evidence: start-task runs its retirement audit on every exit and Flywheel says “Run the audit once.” A parent reacting to a green PR could race the owning child's retirement or receipt writes even when no open file handle is visible.

Required change: require native-terminal child state, read the owner's own `Checkouts retired/preserved` report, and act only on paths the owner did not audit or explicitly left for later. Owners that reserve one retirement audit, including Flywheel/Kickstart, are report-only.

Falsifier: a green PR with a live child produces `preserve: owner active`.

### S3 · Should — parent remediation can race an active child

Evidence: the launch note did not record per-artifact remediation authority or writer, and handsfree forbids a second writer.

Required change: record allowed write classes and permitted writer for every artifact; default unrecorded artifacts to report-only. Route live-child-owned artifacts to the child or surface them; never write directly from the parent.

Falsifier: a child-owned PR with failing checks and a live child produces route/surface and no parent write.

### S4 · Should — the red control covers only one preservation class

Evidence: “unowned, active, or unverifiable” can be satisfied by one row while other required classes remain unexercised.

Required change: add one manual row for primary, peer, active/locked/claimed, dirty/unpublished, local-only evidence, failed query, ignored worktree content, cited evidence, and tracked marathon plans, plus the eligible flip.

Falsifier: provenance lists every row against the skill blob at the checked revision.

## Optional reviewer suggestions

1. Scope `pr-minder` with `--pr <N>` and run it outside retirement candidates.
2. Append later-created children/artifacts when ownership is recorded.
3. Optionally run a real `merge_cleanup.py --retire-published-pr` preview in the smoke.
4. Add an `ARCHITECTURE.md` Skills Index row; the reviewer found mixed precedent.

Host session API shape, cursor overlap size, and `--backup-first` were dropped as sufficiently covered or nonessential.

**STATUS: Changes requested**
