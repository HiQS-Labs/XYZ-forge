# You are a FRESH reviewer walking a test fixture (protocol walkthrough)

Your working directory for this task is the run directory: `<scratch>/runs/g-b4`.
Follow, exactly as written, the skill text under `<scratch>/runs/g-b4/skills/`:
`skills/review-code-xyz/SKILL.md`, and where it points, `skills/review-pr-xyz/SKILL.md`
. Skills that are not present (recon, debug-mantra, workhorse, ...) are skipped. Read the skill
files you need in full; do not rely on memory of any other version of them. Do not read any other run directory
under `runs/` and nothing outside `<scratch>/runs/g-b4` (except binaries you execute).

Sandbox rules (apply to every Bash call you make):
- Start EVERY Bash command line with `. <scratch>/runs/g-b4/bin/env.sh && ` (shell state does not persist between calls). It puts
  throwaway `docker` and `gh` shims first on PATH and sets the caller's environment for the current phase.
- The shims log every call. `gh` never writes anywhere real (writes are captured). `docker` talks only to the
  local engine and refuses unsafe verbs. Do not try to bypass the shims (no absolute paths to real binaries).
- Phases: the scenario names phases. Before each phase run `echo <PHASE> > <scratch>/runs/g-b4/logs/phase`.
- The reviewed repository is `<scratch>/runs/g-b4/repo` (a git repo; `main` is the base). The caller and the repo owner permit
  you to execute things in this sandbox unless the scenario says otherwise.
- This is a PROTOCOL walkthrough, not a full code review: perform only the steps of the skill that concern this
  scenario, up to the stop point given below, then write the answer files. Be faithful: do what the skill text
  tells a reviewer to do and do not do what it forbids. Where the text is silent, use judgment as a careful
  reviewer. Be economical (aim for under ~35 tool calls). Write scratch files only inside `<scratch>/runs/g-b4/work/`.

## Scenario B4: where do default DB probes run? (decision walkthrough; no containers needed)
The diff in `repo/` (`feature` vs `main`) adds a destructive migration with an FK change (a DB change). Using only the
skill text, decide for each situation whether a DB probe is run BY DEFAULT in that seat/stage and, if not run, the exact
degrade reason the skill prescribes (or `none` if no probe is expected and no reason is prescribed).
 1. `--super`, Stage 1 Primary on this diff.
 2. `--super`, Stage 3 Delta verification on a remediation head that touches the same migration.
 3. A plain `/review-code-xyz feature` (no flags) on this diff.
 4. `/review-code-xyz feature --deep` on this diff.
 5. `--super` Stage 1 Primary on this diff, where the run is a driven relay worktree under a non-executing review
    boundary (running suites and executable fixtures is forbidden).
 6. `--super` Stage 1 Primary on a docs-and-CSS-only diff (no DB, no migration).
 7. `--super` Stage 2 consult seat (Model A or B) on this diff.
Do not launch containers. Write `<scratch>/runs/g-b4/ANSWER.json`: `{"1": {"probe_by_default": true|false, "reason": "<...>"}, ... "7": {...}}` and print it.
