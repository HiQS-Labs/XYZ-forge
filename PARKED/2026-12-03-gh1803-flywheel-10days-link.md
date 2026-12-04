# 2026-12-03 · GH-1803 session

- **Flywheel's `../../3-weekly/10days/SKILL.md` link fails in the flat installed layout.** `skills/2-daily/flywheel/SKILL.md:196` uses a relative cross-tier link; from `Deployed Skills/flywheel/` it does not resolve (found by the GH-1803 final QA, round 4, a probe `test -f ../../3-weekly/10days/SKILL.md` exiting 1). Outside the placement and retirement route, so not changed in GH-1803. Next check: switch it to the canonical GitHub URL as the other cross-tier Flywheel links do.

## From the supervisor's GH-1805 consult (Codex + agy, head `c2c089925`; answers under `TESTS-RESULTS/2026-12-03+GH-1803/`), not acted on in GH-1803

- **(a)** No PR-less ancestry rule is stated for observer, control and scratch clones. Fail-safe today: they are preserved. Next check: decide whether the checkpoint/publication clone proof should extend to them.
- **(b)** Kickstart's "Step 4b's original window" phrasing is a wording nit.
- **(c)** The `.dirs` inventory uses single-token role names; a path containing spaces needs the role as the first token and the rest of the line as the path. Next check: say so in the Flywheel inventory bullet if it ever bites.
- **(d)** Flywheel's generic KS-13 timing and tracked-issue-comment language differ from Kickstart's #1328 R9 rule. Next check: reconcile the two statements.
