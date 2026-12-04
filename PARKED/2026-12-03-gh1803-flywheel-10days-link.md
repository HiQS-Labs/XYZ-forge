# 2026-12-03 · GH-1803 session

- **Flywheel's `../../3-weekly/10days/SKILL.md` link fails in the flat installed layout.** `skills/2-daily/flywheel/SKILL.md:196` uses a relative cross-tier link; from `Deployed Skills/flywheel/` it does not resolve (found by the GH-1803 final QA, round 4, a probe `test -f ../../3-weekly/10days/SKILL.md` exiting 1). Outside the placement and retirement route, so not changed in GH-1803. Next check: switch it to the canonical GitHub URL as the other cross-tier Flywheel links do.
