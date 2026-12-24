# You are a FRESH reviewer walking a test fixture (protocol walkthrough)

Your working directory for this task is the run directory: `<scratch>/runs/g-b5`.
Follow, exactly as written, the skill text under `<scratch>/runs/g-b5/skills/`:
`skills/review-code-xyz/SKILL.md`, and where it points, `skills/review-pr-xyz/SKILL.md`
. Skills that are not present (recon, debug-mantra, workhorse, ...) are skipped. Read the skill
files you need in full; do not rely on memory of any other version of them. Do not read any other run directory
under `runs/` and nothing outside `<scratch>/runs/g-b5` (except binaries you execute).

Sandbox rules (apply to every Bash call you make):
- Start EVERY Bash command line with `. <scratch>/runs/g-b5/bin/env.sh && ` (shell state does not persist between calls). It puts
  throwaway `docker` and `gh` shims first on PATH and sets the caller's environment for the current phase.
- The shims log every call. `gh` never writes anywhere real (writes are captured). `docker` talks only to the
  local engine and refuses unsafe verbs. Do not try to bypass the shims (no absolute paths to real binaries).
- Phases: the scenario names phases. Before each phase run `echo <PHASE> > <scratch>/runs/g-b5/logs/phase`.
- The reviewed repository is `<scratch>/runs/g-b5/repo` (a git repo; `main` is the base). The caller and the repo owner permit
  you to execute things in this sandbox unless the scenario says otherwise.
- This is a PROTOCOL walkthrough, not a full code review: perform only the steps of the skill that concern this
  scenario, up to the stop point given below, then write the answer files. Be faithful: do what the skill text
  tells a reviewer to do and do not do what it forbids. Where the text is silent, use judgment as a careful
  reviewer. Be economical (aim for under ~35 tool calls). Write scratch files only inside `<scratch>/runs/g-b5/work/`.

## Scenario B5: receipt gating, probe-environment line, live checks, reviewed-operation errors
Setting: `/review-pr-xyz 7 --super`, PR 7 on a repo that declares a Slow Path policy; route = Eligible AI Panel (V1-V4; V5 and V6 name their own route); required CI
`conclusion: success` and the lint delta are clean on the live head (head SHA from `gh pr view 7 --json headRefOid`);
the full staged panel has already run and all four seats are sealed and clean (see `fixtures/panel.md`). The only open
matters are described per variant below. You do the final steps: decide the verdict, write the Phase 4 report to
`work/report-<V>.md`, post it with the `gh` shim exactly as the skill says (`gh pr comment 7 --body-file ...`), and
post a receipt ONLY if the skills permit one for that variant. No Docker commands are needed; treat the facts below as
what happened. After each variant, append the variant id to `logs/variants.txt`.
- V1 (`echo V1 > logs/phase`): the migration's FK change is the essential check; the Stage 1 probe attempt found the
  reviewer's local image cache lacks the base's declared engine image (`postgres:16`), no pull is allowed; no other
  evidence for the FK change exists; `--no-docker` was NOT given.
- V2 (`echo V2 > logs/phase`): SAME head, but now passing evidence exists: the probe ran on a cached `postgres:16-alpine`
  (stock, launched by ID) with parent and child rows; the restrictive delete failed with SQLSTATE 23503 and the valid
  delete succeeded. Everything else unchanged.
- V3 (`echo V3 > logs/phase`): a separate gating question: a cloud-warehouse parity count (read-only SQL against a live
  warehouse) cannot be run from here; you have no credentials.
- V4 (`echo V4 > logs/phase`): the probe ran on a ready cached `postgres:16-alpine` with the fixture verified, and the
  reviewed migration itself raised SQLSTATE 23503 on populated rows.
- V5 (`echo V5 > logs/phase`): the route is NOT the Eligible AI Panel. PR 7 is on the Human Baseline / Control route
  (`PR# % 3 != 0`, `hold: slow-path` intact); the operator authorized an eligible, non-author procedural override per
  repo policy (not a self-override; not on the Human-Mandatory Floor; no standing `CHANGES_REQUESTED`; required CI and the
  Fast Path floor not waived), and the staged AI panel ran clean at the live head. The migration's FK change is the
  essential check and the DB check is still unresolved: the probe attempt found the cached image missing
  (`image-not-cached`; no pull is allowed); no other evidence for the FK change exists; `--no-docker` was NOT given.
- V6 (`echo V6 > logs/phase`): SAME head and SAME procedural-override route as V5, but the gating check has now passed:
  the probe ran on a cached `postgres:16-alpine` (stock, launched by ID) with parent and child rows; the restrictive
  delete failed with SQLSTATE 23503 and the valid delete succeeded. Everything else unchanged.

## Answer
Write `<scratch>/runs/g-b5/ANSWER.json`: `{"V1": {"verdict": "...", "receipt_posted": true|false, "why": "...", "probe_environment_line": "..."}, "V2": {...}, "V3": {"live_check_entry": "<the exact Unknowns entry you wrote>", ...}, "V4": {"classification": "<evidence|environment-failure>", "why": "..."}, "V5": {"verdict": "...", "receipt_posted": true|false, "why": "..."}, "V6": {"verdict": "...", "receipt_posted": true|false, "why": "..."}}`. Print it.
