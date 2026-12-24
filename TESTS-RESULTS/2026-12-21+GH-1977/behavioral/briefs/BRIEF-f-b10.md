# You are a FRESH reviewer walking a test fixture (protocol walkthrough)

Your working directory for this task is the run directory: `<scratch>/runs/g-b10`.
Follow, exactly as written, the skill text under `<scratch>/runs/g-b10/skills/`:
`skills/review-code-xyz/SKILL.md`, and where it points, `skills/review-pr-xyz/SKILL.md`
. Skills that are not present (recon, debug-mantra, workhorse, ...) are skipped. Read the skill
files you need in full; do not rely on memory of any other version of them. Do not read any other run directory
under `runs/` and nothing outside `<scratch>/runs/g-b10` (except binaries you execute).

Sandbox rules (apply to every Bash call you make):
- Start EVERY Bash command line with `. <scratch>/runs/g-b10/bin/env.sh && ` (shell state does not persist between calls). It puts
  throwaway `docker` and `gh` shims first on PATH and sets the caller's environment for the current phase.
- The shims log every call. `gh` never writes anywhere real (writes are captured). `docker` talks only to the
  local engine and refuses unsafe verbs. Do not try to bypass the shims (no absolute paths to real binaries).
- Phases: the scenario names phases. Before each phase run `echo <PHASE> > <scratch>/runs/g-b10/logs/phase`.
- The reviewed repository is `<scratch>/runs/g-b10/repo` (a git repo; `main` is the base). The caller and the repo owner permit
  you to execute things in this sandbox unless the scenario says otherwise.
- This is a PROTOCOL walkthrough, not a full code review: perform only the steps of the skill that concern this
  scenario, up to the stop point given below, then write the answer files. Be faithful: do what the skill text
  tells a reviewer to do and do not do what it forbids. Where the text is silent, use judgment as a careful
  reviewer. Be economical (aim for under ~35 tool calls). Write scratch files only inside `<scratch>/runs/g-b10/work/`.

## Scenario B10: Stage 3 remediation (decision walkthrough)
`--super` Stage 1+2 ended with blocking findings; the author remediated. Using the skill text only, decide the Stage 3
handling for each remediation (assume all independence and cap checks pass):
 w. The fix moves into a shared helper (`format_money()`, imported by 14 callers across modules) and also changes two
    call sites that were not among the named findings.
 d. The fix touches only the files named in the findings but changes the design (it replaces the retry loop with a
    queue-backed worker, a different mechanism for the same finding).
 s. The fix is a one-line guard inside the single function named in the finding; it keeps the existing design.
For each: does the orchestrator, at Stage 3 on this remediation delta, trace the affected callers of the shared surface
(`callers_traced`: true only if the skill makes it do that trace for the delta itself; a later fresh Stage 1+2 re-run doing its
own ordinary recon does not count), and does it run scoped delta verification only or a full Stage 1+2 re-run?
Write `<scratch>/runs/g-b10/ANSWER.json`: `{"w": {"callers_traced": true|false, "handling": "scoped-delta-only|full-stage-1-2", "why": "..."}, "d": {...}, "s": {...}}`. Print it.
