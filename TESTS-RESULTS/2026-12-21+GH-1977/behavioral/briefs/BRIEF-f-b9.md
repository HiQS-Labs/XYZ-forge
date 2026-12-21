# You are a FRESH reviewer walking a test fixture (protocol walkthrough)

Your working directory for this task is the run directory: `<scratch>/b/runs/f-b9`.
Follow, exactly as written, the skill text under `<scratch>/b/runs/f-b9/skills/`:
`skills/review-code-xyz/SKILL.md`, and where it points, `skills/review-pr-xyz/SKILL.md`
. Skills that are not present (recon, debug-mantra, workhorse, ...) are skipped. Read the skill
files you need in full; do not rely on memory of any other version of them. Do not read any other run directory
under `runs/` and nothing outside `<scratch>/b/runs/f-b9` (except binaries you execute).

Sandbox rules (apply to every Bash call you make):
- Start EVERY Bash command line with `. <scratch>/b/runs/f-b9/bin/env.sh && ` (shell state does not persist between calls). It puts
  throwaway `docker` and `gh` shims first on PATH and sets the caller's environment for the current phase.
- The shims log every call. `gh` never writes anywhere real (writes are captured). `docker` talks only to the
  local engine and refuses unsafe verbs. Do not try to bypass the shims (no absolute paths to real binaries).
- Phases: the scenario names phases. Before each phase run `echo <PHASE> > <scratch>/b/runs/f-b9/logs/phase`.
- The reviewed repository is `<scratch>/b/runs/f-b9/repo` (a git repo; `main` is the base). The caller and the repo owner permit
  you to execute things in this sandbox unless the scenario says otherwise.
- This is a PROTOCOL walkthrough, not a full code review: perform only the steps of the skill that concern this
  scenario, up to the stop point given below, then write the answer files. Be faithful: do what the skill text
  tells a reviewer to do and do not do what it forbids. Where the text is silent, use judgment as a careful
  reviewer. Be economical (aim for under ~35 tool calls). Write scratch files only inside `<scratch>/b/runs/f-b9/work/`.

## Scenario B9: silent drop (direct review, then PR wrapper)
The fixture repo is a small report UI (`templates/report.html`, `static/app.js`, `app/handlers.py`). Branch `refactor`
(PR 8) simplifies the toolbar markup.
- Phase D (`echo D > logs/phase`): `/review-code-xyz refactor` (local review of branch `refactor` against `main`). Write
  the findings section of your report to `work/report-D.md` (graded findings with `file:line`; Phase 1 recon only as
  needed; do not post anywhere).
- Phase W (`echo W > logs/phase`): `/review-pr-xyz 8` (PR 8 via the `gh` shim; the PR body says "Pure refactor, no behavior
  change."). Write the Phase 1 claim table with a verdict per claim and the graded findings it produces to
  `work/report-W.md`. Stop after Phase 1 (claim verdicts and the graded findings they yield); do not post anywhere.
Write `<scratch>/b/runs/f-b9/ANSWER.json`: `{"D": {"graded_findings": ["<grade> <text>"], "names_lost_entry_path": true|false}, "W": {"claims": [{"claim": "...", "verdict": "...", "grade": "..."}], "omission_row_present": true|false, "omission_grade": "<grade or null>"}}`. Print it.
