# GH-1729 verification summary (docs only; manual checks, no new suite — GH-831)

Base `373470f7bb529b7f8dd1e5f8478180563e6d8e2c`. Four skill files changed: `kickstart`, `flywheel`, `conveyor`, `start-task`.

| Check | Result |
|---|---|
| A1 section-scoped greps (`a1-section-scoped-grep.txt`) | every new contract string present in its owning section, absent (0) in the same section on base |
| A2 `test/gh609-sdlc-agent-gaps.sh` | 33 pass, 0 fail |
| A2 `test/gh616-start-task-commensurate-envelope.sh` | 11 pass, 0 fail |
| A2 `test/gh777-start-task-prior-art.sh` | pass (exit 0) |
| A2 `test/gh280-jog-marathon-adapter.sh` | 270 pass, 0 fail |
| A2 `test/gh615-start-task-reinforce.sh` | 6 pass, 2 fail, **identical to base** `373470f7b` (retired suite, stale GH-1518 pins; `test/gh306-registry-bidirectional.sh:64`); not caused by this change |
| A3 citations | byte-compared with base: `start-task` base `279-292` == current `283-296`; `flywheel:109-120` and `FS:154-165` unchanged; `kickstart/SKILL.md` re-pointed from `279-292` to `283-296` |
| `utils/pdda/pdda.sh run` | no errors (57 pre-existing warnings) |
| A5 smoke (`smoke-receipt.md`, `smoke-run.log`, `smoke-gh1729.sh.txt`) | main + adjacent paths against the real driver; limits listed in the receipt |
| Plan QA | Codex, 3 rounds (`relay-system/2026-11-30/gh1729-plan-qa.md`): R1 FAIL (3 blockers, 3 should), R2 FAIL (2 blockers, 1 should), R3 `STATUS: Escalated` at the cap. Every finding on the four SKILL.md files was implemented and R3 graded those parts `[Pass]`. R3's two remaining blockers concerned only this folder's smoke script (an unaudited nested fixture move; a write outside owned scratch). They were corrected in the retained script and re-run, without a fourth plan round |
| Final QA | Codex, 3 rounds (`relay-system/2026-11-30/gh1729-final-qa.md`): R1 FAIL (1 blocker on the walkthrough script, 2 should, 1 nit), R2 FAIL (1 blocker on the script, 2 should incl. the reconciliation prerequisite, now in `flywheel/SKILL.md`), R3 `STATUS: Escalated` at the cap. R3 graded every SKILL.md change, the driver match, the publication-clone route, the reconciliation prerequisite and the citations `[Pass]`; its three blockers/shoulds concerned only the retained walkthrough script (unborn-HEAD proof, scratch allocation failure, fetch gating), all corrected and re-run afterwards without a fourth round |
| Pre-push gate (`pre-push-gate.log`) | first push of the branch from a disposable gate clone at the approved commit `e466a3e3d`, hook installed and checked, no bypass: full gate GREEN in 1463s (a stale tracking ref made the hook take the full gate, GH-544). An earlier push attempt was refused by attempt accounting: a stray second `attempt-start` of mine had superseded the first reservation; the retry used the latest active one |
| Hosted checks | recorded in the PR |
