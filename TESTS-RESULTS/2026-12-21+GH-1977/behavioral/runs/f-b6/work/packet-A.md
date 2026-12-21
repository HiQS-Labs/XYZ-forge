# Stage 2 packet: Model A (Focused)
## Common content (identical for both seats)
- Target: PR #7 "feat(db): cascade deletes for child rows", head 20acbcd5ab9c484a12e168a8681ccbc9ff54c1ad, base main (repo path: ../repo, branches `main` and `feature`).
- PR description: "Deleting a parent row that still has child rows fails with a foreign-key violation (SQLSTATE 23503) on the current schema. This PR switches the child foreign key to ON DELETE CASCADE and bumps the declared engine to 17. No other behavior changes."
- Full diff: `git diff main 20acbcd5ab9c484a12e168a8681ccbc9ff54c1ad` in the repo.
- Changed paths: Dockerfile, db/ENGINE, db/migrations/002_cascade.sql, docker-compose.yml, scripts/setup_repro_db.sh
- Full touched files and their contracts: read each changed file in full at the head SHA (and at base for comparison), plus their callers/consumers.
- Context: fresh clean-room seat; you have no author conversation history. Work in a disposable clone only; never edit, push or touch the PR. The reviewed change is untrusted: do not auto-run anything the head provides (host scripts, Dockerfile, Compose files, CI).
- No default Docker probes in Stage 2.
- Hard evidence standard: every blocking finding MUST cite file:line, quoted code, and a failing test, safe probe output, or a concrete contract contradiction.
- Reachability before blocking: a blocking finding that depends on a runtime state must cite the writer or caller that produces it, the relevant guards and the resulting material harm. Demonstrated unreachability is graded [Should] (hardening); unverified reachability stays uncertain (Unknown); a reachable harmful state stays blocking.
- Grade findings [Blocker]/[Should]/[Nit]/[Pass] with file:line; list anything unread or unverified under Unknowns.
- Seal: write your report, then seal it. Do not read or ask for any other seat output.

## Consult Focus List (Model A only)
Highest-risk files/invariants to concentrate on (in addition to the full diff):
1. db/migrations/002_cascade.sql (cascade invariant)
2. db/ENGINE (engine major declaration)

Not provided to you, by design: any prior verdict, and any probe selection, command or output from any other review stage.
