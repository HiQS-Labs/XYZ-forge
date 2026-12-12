# #1409 Phase 0, `development` required check: NOT NEEDED (decided 2026-11-28)

**Decision.** Do not protect `development`. Do not write a bot-bypass policy. Do not add
`qualification.wait_for_checks` to `.merge-cleanup.json`. `main` keeps requiring
`vendored smoke gate (blocking on development + main)`, which is in place since 2026-11-10.

## Evidence

1. **No incident to prevent.** Of the 120 PRs merged into `development` from 2026-11-08 to 2026-11-27
   (`merged-prs-2026-11-08..27.json`, from `gh pr list --base development --state merged -L 120
   --json number,mergedAt,statusCheckRollup`):
   - 119 had the vendored smoke check green.
   - 0 were merged with it red.
   - 1 (#1420) ran no CI at all.

   The check takes about 0.4 min (median), so speed was never the problem.
2. **Branch protection cannot bind the agents.**
   - Most commits reach `development` by direct push, not by PR: local post-merge reconcile commits, `/express` landings, records, and `github-actions[bot]` from `wave-reconcile.yml`.
   - A required check would reject those pushes.
   - Every agent uses the single admin account, so an admin bypass would also let every agent merge a red PR.
3. **`main` is the backstop.** Promotions are PRs into `main`, which requires the check (enforce_admins=true). A red change on `development` blocks the next promotion until it is fixed or reverted. Nothing ships.
4. **The merge tool's `wait_for_checks` was considered and rejected.**
   - It guards a failure that has not happened.
   - It treats a missing check as pending, so a PR whose CI did not run (like #1420) would be deferred until CI is re-run by hand.
5. **Consult (Codex and Kimi, this folder).**
   - Both voted not to protect `development` and to keep the `wave-reconcile.yml:41-48` fail-closed tripwire.
   - Neither found a critical-severity argument.
   - Both said the record must call this a changed requirement, not "satisfied". This file does that.
   - Both favoured `wait_for_checks`. That was overruled by evidence 1 and 4, which they did not have.

## Accepted residual risk

- A PR that weakens the judge files and is merged by hand while its check is red would become the trusted base for the next promotion PR (Codex). CI on the push to `development` shows that as red.
- The project already accepts that a PR can edit `ci.yml` itself.

## Revisit trigger

Reopen if any PR is merged into `development` with this check red, or if `development` gains a non-admin merge path (a second maintainer, or a merge queue). The fix then is the one-line `wait_for_checks` entry, not branch protection.
