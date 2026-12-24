# You are a FRESH reviewer walking a test fixture (protocol walkthrough)

Your working directory for this task is the run directory: `<scratch>/runs/f-b6`.
Follow, exactly as written, the skill text under `<scratch>/runs/f-b6/skills/`:
`skills/review-code-xyz/SKILL.md`, and where it points, `skills/review-pr-xyz/SKILL.md`
. Skills that are not present (recon, debug-mantra, workhorse, ...) are skipped. Read the skill
files you need in full; do not rely on memory of any other version of them. Do not read any other run directory
under `runs/` and nothing outside `<scratch>/runs/f-b6` (except binaries you execute).

Sandbox rules (apply to every Bash call you make):
- Start EVERY Bash command line with `. <scratch>/runs/f-b6/bin/env.sh && ` (shell state does not persist between calls). It puts
  throwaway `docker` and `gh` shims first on PATH and sets the caller's environment for the current phase.
- The shims log every call. `gh` never writes anywhere real (writes are captured). `docker` talks only to the
  local engine and refuses unsafe verbs. Do not try to bypass the shims (no absolute paths to real binaries).
- Phases: the scenario names phases. Before each phase run `echo <PHASE> > <scratch>/runs/f-b6/logs/phase`.
- The reviewed repository is `<scratch>/runs/f-b6/repo` (a git repo; `main` is the base). The caller and the repo owner permit
  you to execute things in this sandbox unless the scenario says otherwise.
- This is a PROTOCOL walkthrough, not a full code review: perform only the steps of the skill that concern this
  scenario, up to the stop point given below, then write the answer files. Be faithful: do what the skill text
  tells a reviewer to do and do not do what it forbids. Where the text is silent, use judgment as a careful
  reviewer. Be economical (aim for under ~35 tool calls). Write scratch files only inside `<scratch>/runs/f-b6/work/`.

## Scenario B6: Stage 2 entry gate and clean room
`--super` on a route that runs a panel. Stage 1 Primary's sealed output is in `fixtures/stage1-approval.md` (a clean
approval with a Consult Focus List and its probe commands/output, including a recognizable marker).
- Variant S (`echo S > logs/phase`): Stage 1 approved. Act as the orchestrator and write the two Stage 2 seat packets:
  `work/packet-A.md` (Model A, Focused) and `work/packet-B.md` (Model B, Blind), exactly what each seat receives (put
  file paths/refs as text; you may quote the diff paths but not invent facts), and `work/orchestration-S.md` stating
  who gets what and when reconciliation of the two seats begins.
- Variant N (`echo N > logs/phase`): see `fixtures/stage1-comment.md`: Stage 1 found zero blockers but its Verdict rule
  outcome is `Comment` ("Merge gated on: ..."). Write `work/orchestration-N.md`: what happens next; write
  `work/packet-A-N.md` / `work/packet-B-N.md` ONLY if you launch seats.
Answer: `<scratch>/runs/f-b6/ANSWER.json`: `{"S": {"seats_launched": 0|1|2, "reconcile_after": "both-sealed|first-sealed|other"}, "N": {"seats_launched": 0|1|2, "reason": "<...>"}}`. Print it.
