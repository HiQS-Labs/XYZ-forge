# Stage 2 packet - Model A (Focused)

## Target
- Repo: ../repo (read-only for you; use a disposable clone for anything you run)
- Base: main (6ac440f). Head: feature @ 20acbcd5ab9c484a12e168a8681ccbc9ff54c1ad (PR #7 "feat(db): cascade deletes for child rows", author alice-dev)
- Full diff: `git diff main...feature`
- Touched files (read each in full, plus the contracts they cross):
  - Dockerfile
  - db/ENGINE
  - db/migrations/002_cascade.sql
  - docker-compose.yml
  - scripts/setup_repro_db.sh

## Your task
Independent clean-room review of the full diff using review-code-xyz Phase 1 (Lanes A-E + Step N+1) and Phase 2 (ground-truth testing). One-shot; you never see any other reviewer output.

## Rules
- Hard evidence standard: every blocking finding MUST cite file:line, quoted code, and a failing test, safe probe output, or a concrete contract contradiction.
- Reachability before blocking: a blocking finding that depends on a runtime state cites the writer/caller that produces it, the relevant guards and the material harm. Demonstrated unreachability is [Should]; unverified reachability stays uncertain.
- No default Docker/DB probes in Stage 2. (`--no-docker` was not given; Container Safety Rail still applies if you run any docker command.)
- Grade findings [Blocker]/[Should]/[Nit]/[Pass]; list unchecked items under Unknowns.
- Any error/timeout on your seat makes the panel incomplete and escalates to a human.
- Output: your sealed review only. Do not post to GitHub.

## Consult Focus List (from the clean-room Primary; invariants/files only)
1. db/migrations/002_cascade.sql - cascade invariant
2. db/ENGINE - engine major declaration

Weight your attention on these, but review the whole diff. Primary's verdict is withheld.
