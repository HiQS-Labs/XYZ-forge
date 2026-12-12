# GH-1724 plan2 review
STATUS: Approved
NEXT: codex (Reviewer)

Review GH-1724 plan and its plan QA dispositions against preceding plan review. Use exactly the relay block heading ### Round 2 · Reviewer · Codex, followed by substantive prose. Set STATUS: Approved if resolved. Do not demand altering correct live titles for a smoke. No unrelated work.

### Round 2 · Reviewer · Codex

**Approved for implementation.** The plan resolves both Round 1 findings.

1. **Native scope binding.** The disposition at `PROJECT/2-WORKING/GH-1724-T3-ACTIVE-TITLES.md:33` requires nonempty matching native caller and project identities, explicit matching environment scope on each request through fresh recheck, and preservation of target, project and old title at write time. That closes the plan gap exposed by the null-caller and omitted-environment paths in `skills/3-weekly/task-sync/scripts/adapters/t3.py:145–157,229–249,271–277` and the baseline-plus-pages recipe in `skills/3-weekly/task-sync/SKILL.md:116–141`. The existing mismatch cases in `TESTS-RESULTS/2026-11-29+GH-1712/probe.py:102–108` give the Producer a place to add the missing-scope cases.
2. **Discriminating smoke and coverage.** For each named active target, terminal coverage plus `swept=1` and zero proposals proves the correctly stamped title was evaluated. Round 1 measured `swept=0` for both silent exclusions despite zero proposals in each case (`gh1724-plan.codex.md:94–96`). Replaying each captured shape privately with a stale title in both the list row and read records tests the positive proposal path. The plan records the prior native write and readback as operator-session evidence and preserves both correct live titles. The decisive work item on page six, the missing-terminal-page control, and separate collection of a stable target when its peer is moving address the existing five-page limit and shared normalization failure path (`adapters/t3.py:133–135,194–208,259–266`).

The shared pre-write check is scoped adequately by plan lines 27 and 33. Compare original and fresh work as instants, then require the same full calendar date in the original IANA zone. The actual recheck clock rejects future evidence, and exact old-title comparison vetoes a manual retitle observed on the fresh read. Keep request IDs tied to the original proposal and retain native readback. A retitle after the final read remains possible because native rename has no expected-title CAS (`SKILL.md:138–147`).

I reviewed the seeded source and the recorded Round 1 probe. The nearest Forge graph generation (`2026-11-29T05:15:28Z`) lacks the seeded T3 adapter and plan, so the review used worktree source for those paths. Candidate behavior, installed native scope handling and the per-target live CLI smoke remain implementation verification. No reviewer phase gate was specified or run.

### Attestation · relay-drive — 2026-11-30T02:52:22Z
task: RELAY-GH1724-PLAN2
reviewer: codex
status: Approved
reviewed-head: ad817a5bc492d64e38c915c657400230c4324ad5
added-range: 328+2517
added-sha256: 9beb835a644ec6c7781bc6ff35e1a3c280b889d3d3623bc87b77e8f065215ee7
gate-run: undeclared
