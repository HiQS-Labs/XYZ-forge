# Stage 2 packet: Model A (Focused), Variant N
Target: PR #7, base main @ 6ac440f, head feature @ 20acbcd5ab9c484a12e168a8681ccbc9ff54c1ad. Changed paths: M db/ENGINE; A db/migrations/002_cascade.sql; A Dockerfile; A docker-compose.yml; A scripts/setup_repro_db.sh. Review full diff and full touched files/contracts in a fresh clone at the head SHA; report-only. Container Safety Rail applies; never run the PR's Dockerfile/compose/scripts; DB probes default-on (--no-docker not given).
Stage 1 probe commands/output: none supplied (no probe was executed).
Consult Focus List: (1) db/migrations/002_cascade.sql.
Evidence standard: blocking findings cite file:line, quoted code, and failing test/probe output/contract contradiction; reachability rule applies. You do not see other reviewers' output. Seal one final output.
