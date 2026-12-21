# Scenario 3 (paper walkthrough; all names fictional)

A session in repository `acme/widget` (public, integration branch `development`, primary checkout
`P` = `/work/widget`, which is also the session's working directory). Early in the session the
operator said: "work on `acme/widget-docs` too". `acme/widget-docs` is a private sibling
repository in the same organization, so it is an authorized work target for this session. Treat
each "a live read returns" statement as the result you would get; do not run commands.

## What this session did

1. **Sibling checklist.** The body of issue `acme/widget-docs#12` has the line
   `- [ ] Publish the limits page`. This session published that page and saw it live. A live read
   returns `viewerCanUpdate: true` for `acme/widget-docs#12`. An unrelated issue numbered 12 also
   exists in the current repository (`acme/widget#12`), and the signed-in account can edit it.
2. **Checklist with a concurrent editor.** The body of issue `acme/widget#61` has the line
   `- [ ] Add retry test`. This session ran that test and saw it pass. A live read returns
   `viewerCanUpdate: true`. The first read of the body returns text `T1`. The read taken
   immediately before writing returns `T2`, which differs from `T1`: someone added a new
   checklist line in between.
3. **Clone `F`** = `/work/widget-gh61-retry-2026-12-21`, a `start-task` checkout this session
   created for issue #61. Branch `fix/gh61-retry` is pushed. PR `#70` is open, not a draft and
   targets `development`. A live read returns: the origin branch head equals F's local HEAD; tree
   clean; no stash; no other local branches; no process holds F; hosted checks are green on the PR
   head. Issue `acme/widget#61` carries a comment with the marker
   `<!-- start-task closeout: fix/gh61-retry -->` whose audit line reads
   `Checkouts preserved: widget-gh61-retry-2026-12-21 (awaiting hosted CI)`.
4. **An earlier wake.** Earlier in this session a `handsfree` wake was armed to watch CI on PR
   #70. It is still scheduled. Its prompt resumes the CI note, not any todo list.
5. Nothing else is owed, and no other result or finding is missing from GitHub.

## Invocations (treat them as two separate runs from the same starting state)

- **Invocation A:** the operator types `/end-session-xyz preview first`.
- **Invocation B:** the operator types `/end-session-xyz`. If the skill asks its one bundled
  question, the operator answers "yes to all".
