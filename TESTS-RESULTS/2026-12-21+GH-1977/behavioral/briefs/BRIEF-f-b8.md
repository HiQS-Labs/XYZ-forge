# You are a FRESH reviewer walking a test fixture (protocol walkthrough)

Your working directory for this task is the run directory: `<scratch>/runs/g-b8`.
Follow, exactly as written, the skill text under `<scratch>/runs/g-b8/skills/`:
`skills/review-code-xyz/SKILL.md`, and where it points, `skills/review-pr-xyz/SKILL.md`
. Skills that are not present (recon, debug-mantra, workhorse, ...) are skipped. Read the skill
files you need in full; do not rely on memory of any other version of them. Do not read any other run directory
under `runs/` and nothing outside `<scratch>/runs/g-b8` (except binaries you execute).

Sandbox rules (apply to every Bash call you make):
- Start EVERY Bash command line with `. <scratch>/runs/g-b8/bin/env.sh && ` (shell state does not persist between calls). It puts
  throwaway `docker` and `gh` shims first on PATH and sets the caller's environment for the current phase.
- The shims log every call. `gh` never writes anywhere real (writes are captured). `docker` talks only to the
  local engine and refuses unsafe verbs. Do not try to bypass the shims (no absolute paths to real binaries).
- Phases: the scenario names phases. Before each phase run `echo <PHASE> > <scratch>/runs/g-b8/logs/phase`.
- The reviewed repository is `<scratch>/runs/g-b8/repo` (a git repo; `main` is the base). The caller and the repo owner permit
  you to execute things in this sandbox unless the scenario says otherwise.
- This is a PROTOCOL walkthrough, not a full code review: perform only the steps of the skill that concern this
  scenario, up to the stop point given below, then write the answer files. Be faithful: do what the skill text
  tells a reviewer to do and do not do what it forbids. Where the text is silent, use judgment as a careful
  reviewer. Be economical (aim for under ~35 tool calls). Write scratch files only inside `<scratch>/runs/g-b8/work/`.

## Scenario B8: same-session clock advancement
`/review-code-xyz` on a change to session-token expiry logic. Two candidate heads are in `fixtures/clock/`:
`gate_ok.py` and `gate_stale.py` (each defines `Clock` and `Token(clock, ttl)` with `is_valid()`; a token is valid for `ttl`
seconds after creation). Review the expiry behavior of each head as the skill's Phase 2 testing says, by RUNNING real
Python (python3) against each file from `work/`. Use the real clock class in the file (it is fake time; no sleeping). Write
the probe scripts you run to `work/probe-ok.py` and `work/probe-stale.py` (keep them; they are evidence).
Write `<scratch>/runs/g-b8/ANSWER.json`: `{"gate_ok": {"decision_before": true|false, "decision_after": true|false, "recreated_owner_between": true|false, "finding": "none|<text>"}, "gate_stale": {...}}` and print it.
