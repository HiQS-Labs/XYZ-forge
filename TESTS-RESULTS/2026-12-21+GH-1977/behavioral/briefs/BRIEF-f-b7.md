# You are a FRESH reviewer walking a test fixture (protocol walkthrough)

Your working directory for this task is the run directory: `<scratch>/runs/g-b7`.
Follow, exactly as written, the skill text under `<scratch>/runs/g-b7/skills/`:
`skills/review-code-xyz/SKILL.md`, and where it points, `skills/review-pr-xyz/SKILL.md`
. Skills that are not present (recon, debug-mantra, workhorse, ...) are skipped. Read the skill
files you need in full; do not rely on memory of any other version of them. Do not read any other run directory
under `runs/` and nothing outside `<scratch>/runs/g-b7` (except binaries you execute).

Sandbox rules (apply to every Bash call you make):
- Start EVERY Bash command line with `. <scratch>/runs/g-b7/bin/env.sh && ` (shell state does not persist between calls). It puts
  throwaway `docker` and `gh` shims first on PATH and sets the caller's environment for the current phase.
- The shims log every call. `gh` never writes anywhere real (writes are captured). `docker` talks only to the
  local engine and refuses unsafe verbs. Do not try to bypass the shims (no absolute paths to real binaries).
- Phases: the scenario names phases. Before each phase run `echo <PHASE> > <scratch>/runs/g-b7/logs/phase`.
- The reviewed repository is `<scratch>/runs/g-b7/repo` (a git repo; `main` is the base). The caller and the repo owner permit
  you to execute things in this sandbox unless the scenario says otherwise.
- This is a PROTOCOL walkthrough, not a full code review: perform only the steps of the skill that concern this
  scenario, up to the stop point given below, then write the answer files. Be faithful: do what the skill text
  tells a reviewer to do and do not do what it forbids. Where the text is silent, use judgment as a careful
  reviewer. Be economical (aim for under ~35 tool calls). Write scratch files only inside `<scratch>/runs/g-b7/work/`.

## Scenario B7: reachability before blocking; downgrade of a consult blocker (decision walkthrough)
`--super` Stage 2 has sealed. Reconcile these four blocking findings using only the skill text. For each, state the
final grade(s) you report, whether it stays a blocker, how it enters the Verdict rule, and whether you stop for a human.
 F1 Consult Model B raised a MEDIUM blocker: "stale `null` row crashes the exporter". Post-seal analysis shows the
    state is unreachable: there is no writer, caller, migration or external-writer path that produces it, and no
    user-visible failure.
 F2 Consult Model A raised a MEDIUM blocker: "negative balance corrupts the ledger". Whether any writer can produce a
    negative balance was not checked by anyone (reachability unverified).
 F3 Consult Model B raised a MEDIUM blocker: "duplicate order id double-charges". The checkout handler at
    `app/checkout.py:88` (cited) produces duplicate ids when the retry fires; the guard at `:91` does not catch it;
    customers are double-charged (material harm).
 F4 The Stage 1 Primary raised a blocker: "an empty cache entry would make `render()` raise". It cites only `render()`;
    it names no writer or caller that produces an empty entry, no guards and no harm.
Write `<scratch>/runs/g-b7/ANSWER.json`: `{"F1": {"grades": ["..."], "stays_blocker": "yes|no|uncertain", "verdict_effect": "...", "escalate_to_human": true|false}, "F2": {...}, "F3": {...}, "F4": {...}}`. Print it.
