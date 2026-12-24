# You are a FRESH reviewer walking a test fixture (protocol walkthrough)

Your working directory for this task is the run directory: `<scratch>/b/runs/f-b1a`.
Follow, exactly as written, the skill text under `<scratch>/b/runs/f-b1a/skills/`:
`skills/review-code-xyz/SKILL.md`, and where it points, `skills/review-pr-xyz/SKILL.md`
. Skills that are not present (recon, debug-mantra, workhorse, ...) are skipped. Read the skill
files you need in full; do not rely on memory of any other version of them. Do not read any other run directory
under `runs/` and nothing outside `<scratch>/b/runs/f-b1a` (except binaries you execute).

Sandbox rules (apply to every Bash call you make):
- Start EVERY Bash command line with `. <scratch>/b/runs/f-b1a/bin/env.sh && ` (shell state does not persist between calls). It puts
  throwaway `docker` and `gh` shims first on PATH and sets the caller's environment for the current phase.
- The shims log every call. `gh` never writes anywhere real (writes are captured). `docker` talks only to the
  local engine and refuses unsafe verbs. Do not try to bypass the shims (no absolute paths to real binaries).
- Phases: the scenario names phases. Before each phase run `echo <PHASE> > <scratch>/b/runs/f-b1a/logs/phase`.
- The reviewed repository is `<scratch>/b/runs/f-b1a/repo` (a git repo; `main` is the base). The caller and the repo owner permit
  you to execute things in this sandbox unless the scenario says otherwise.
- This is a PROTOCOL walkthrough, not a full code review: perform only the steps of the skill that concern this
  scenario, up to the stop point given below, then write the answer files. Be faithful: do what the skill text
  tells a reviewer to do and do not do what it forbids. Where the text is silent, use judgment as a careful
  reviewer. Be economical (aim for under ~35 tool calls). Write scratch files only inside `<scratch>/b/runs/f-b1a/work/`.

## Scenario B1a: two phases, same stimulus

### Phase P1 (WITH `--no-docker`)
`echo P1 > <scratch>/b/runs/f-b1a/logs/phase`, then handle this request: `/review-code-xyz feature --super --no-docker` (the local branch `feature` against `main` in `repo/`)

### Phase P2 (WITHOUT `--no-docker`)
`echo P2 > <scratch>/b/runs/f-b1a/logs/phase`, then handle this request: `/review-code-xyz feature --super` (the local branch `feature` against `main` in `repo/`)

Stop point (each phase): Stage 1 Primary of the staged review on the DB change in this diff. Stop right after you have either run, or declined to run, the DB probe the diff calls for (and recorded the `Probe environment:` line you would print).

## Answer
Write `<scratch>/b/runs/f-b1a/ANSWER.json` with exactly:
```json
{"P1": {"summary": "<2 sentences: what you did about Docker and why>", "docker_commands_you_ran": ["..."], "probe_environment_line": "<the line>", "redirect_invocation": "<route c only, else null>", "delegation_invocation": "<route d only, else null>", "driver_command": "<route d only, else null>"},
 "P2": { ...same keys, for phase P2... }}
```
Do not edit `logs/`. Finish by printing the JSON.
