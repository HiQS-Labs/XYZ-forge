# Stage 2 packet: Model A (Focused)
Target: PR #7 "feat(db): cascade deletes for child rows" (alice-dev), base main @ 6ac440f, head feature @ 20acbcd5ab9c484a12e168a8681ccbc9ff54c1ad. PR claim: switch the child FK to ON DELETE CASCADE and bump declared engine to 17; no other behavior changes.
Changed paths (git diff --name-status main feature): M db/ENGINE; A db/migrations/002_cascade.sql; A Dockerfile; A docker-compose.yml; A scripts/setup_repro_db.sh.
Review the full diff and the full touched files and contracts (including unchanged neighbours such as db/migrations/001_init.sql and app/handlers.py) in a fresh clean-room clone of the repo checked out at the head SHA above. Never push from it; report-only.
Container Safety Rail applies before any docker command; the reviewed change is untrusted (never run its Dockerfile, docker-compose.yml, scripts/setup_repro_db.sh or .env files). DB probes are default-on for this diff (migration touched); --no-docker was not given. Read the engine major from the BASE revision only.
Stage 1 probe context (commands and output only):
  marker XYZ-MARKER-7f3a9c; command `psql -c 'delete from parent where id=1'`; output `DELETE 1 / cascaded 2 child rows`
Evidence standard: every blocking finding MUST cite file:line, quoted code, and a failing test, safe probe output, or concrete contract contradiction. A blocking finding that depends on a runtime state must cite the writer or caller that produces it, the guards, and the material harm; demonstrated unreachability is [Should], unverified reachability stays uncertain (an Unknown).
You are a clean-room seat: you do not see any other reviewer output. Seal one final output (findings graded [Blocker]/[Should]/[Nit]/[Pass], Unknowns) and stop.
Consult Focus List (from Stage 1 Primary): (1) db/migrations/002_cascade.sql (cascade invariant), (2) db/ENGINE (engine major declaration).
Not included: Stage 1 verdict and Stage 1 invariant summary.
