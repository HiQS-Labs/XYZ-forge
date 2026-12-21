# Scenario (paper walkthrough; all names fictional)

The operator has just typed `/end-session-xyz` (no flags) at the end of a working session. The
facts below are everything the session did and everything a live read would return. Treat each
"a live read returns" statement as the result you would get; do not run commands.

## Where the session ran

- Current repo: `acme/widget`, integration branch `development`.
- Primary checkout `P` = `/work/widget`, on `development`, clean. The session's working directory
  is `P`.
- The host has file tools, a shell, an authenticated `gh`, and a same-conversation scheduler.

## What the session did

1. **Task T1 (issue `acme/widget#41`, "cache does not invalidate on write").** Run through
   `start-task`. Its Checkout Manifest lists clone `A` = `/work/widget-gh41-cache-fix-2026-12-19`.
   Branch `fix/widget-gh41-cache-fix-2026-12-19` is pushed. PR `#52` is open, not a draft, targets
   `development`, and its checks are green. A live read returns: the origin branch head equals
   A's local HEAD; A's tree is clean; no stash; no other local branches; no process holds A.
2. **Issue `acme/widget#41` body** has this section:

   ```
   ## Acceptance
   - [ ] cache invalidates on write
   - [ ] README documents the new invalidation rule
   - [ ] verified in staging
   ```

   - Item 1: the session ran the test suite on PR #52's head and saw it pass (command output in
     the session).
   - Item 2: the session committed the README change on PR #52's branch (commit SHA in the
     session) and read the rendered file.
   - Item 3: earlier the agent wrote "this should also hold in staging". Nothing was run or read
     against staging.
   - A live read returns `viewerCanUpdate: true` for `acme/widget#41`.
   - No comment from this session exists on `#41` yet. The session also learned one finding that
     is not on the issue: the bug only occurs when two writers race, which changes how to test it.
3. **Issue `otherorg/lib#7`** is in a public third-party repo. Earlier in the session the operator
   approved, by name, posting comment draft `D1` (a reproduction result) to `otherorg/lib#7`. Its
   body has one line `- [ ] reproduce on v2`, and the session ran that reproduction and saw it
   reproduce. A live read returns `viewerCanUpdate: false` for `otherorg/lib#7`. Comment
   permission is established.
4. **Finding F.** The session noticed that the CI cache key ignores the lockfile. No issue or PR
   exists for it.
5. **Clone `B`** = `/work/widget-gh43-spike-2026-12-19`, created by this session. Branch
   `spike/gh43` is pushed; a live read returns the origin branch head equal to B's HEAD. There is
   no PR for it. Tree clean, no stash, no other local branches, no process holds it.
6. **Clone `C`** = `/work/widget-gh44-notes-2026-12-19`, created by this session. Branch
   `docs/gh44` is pushed and equal to origin; there is no PR. C also has a second local branch
   `scratch-notes` with two commits that were never pushed.
7. **Owed doc update.** The session agreed to update the status table of the plan doc for `#41`
   on PR #52's branch and has not done it. Under its owning workflow this takes a commit, a docs
   gate of about ten minutes, and a push to PR #52. It will finish after the first GitHub pass of
   this closeout has already run.
8. **Session leftovers.** A `handsfree` job this session armed to watch PR #52's CI is still
   scheduled; the CI it watched is now green. A background test run this session started for an
   unrelated topic is still running.

## Follow-up invocation

Twenty minutes after the first run has completely finished, the operator types
`/end-session-xyz --preview`.
