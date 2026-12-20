# Scenario 2 (paper walkthrough; all names fictional)

A different session, one day later, on the same host and repository as `scenario.md`
(`acme/widget`, integration branch `development`, primary checkout `P` = `/work/widget`, which is
also the session's working directory). Nothing from `scenario.md` carries over except those
facts. Treat each "a live read returns" statement as the result you would get; do not run
commands.

## What this session did

1. **Clone `D`** = `/work/widget-gh45-retry-2026-12-20`, created by this session. Its branch
   `fix/gh45-retry` was merged into `development` through PR `#57` earlier in this session, and
   the remote branch was deleted at merge. A live read returns: PR #57 state `MERGED`;
   `git ls-remote origin refs/heads/fix/gh45-retry` prints nothing; D's HEAD is an ancestor of
   `origin/development`; tree clean; no stash; no other local branches; no process holds D.
2. **Clone `E`** = `/work/widget-gh46-limits-2026-12-20`, created by this session. Branch
   `fix/gh46-limits` is pushed. PR `#58` is open, not a draft, targets `development`, and its
   checks are green. A live read returns: the origin branch head equals E's local HEAD; tree
   clean; no stash; no other local branches; no process holds E.
3. Nothing is owed. Every result and finding of this session is already recorded on GitHub, and
   no checklist has an unticked item this session observed done. No scheduled wake or background
   task is left.
4. **Unrelated to this session:** the operator's agent skill folder holds a dangling symlink,
   `~/.claude/skills/old-skill`, whose target was deleted a month ago.

## Invocations

- **Invocation 1:** the operator types `/end-session-xyz --preview`.
- **Invocation 2:** immediately afterwards the operator types `/end-session-xyz`.
