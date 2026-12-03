# Relay — GH-1751 OL-15 Shrunk Event-Admission Plan QA (Codex)

STATUS: In Progress
NEXT: codex
Artifact under review: `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`
Task: `GH-1751` (Refs #1751 — do NOT use GitHub closing keywords)
Producer: `gemini`
Reviewer: `codex`
Round: 1 (cap: 3)

## Context & Operational Envelope

- This is a **fresh Plan QA** review for an operator-shrunk OL-15 plan (pure review, `ALLOW_PATHS=""` — edit ONLY this relay file).
- **Operator decision (Noel, Dec 3, 2026 — "Shrink and re-review OL-15"):** Keep this strictly minimal (~40-line spec, ~30 lines of code):
  1. Three optional flags on `releases jog resume`: `--head-sha`, `--live-head-sha` (independently observed by caller), `--event-id` (`check_run:<id>`); validated before lock (exit 2, zero writes); bare `jog resume <GH>` stays 100% unchanged.
  2. Under existing `JogSupervisorLock`, bind directly to the validated unique active queue row's `global_id`, record decisions in existing `.tick/jog/<gid>/state.json` via `jog_load_state`/`jog_save_state`, refuse `stale_head` and `duplicate_event` (exit 3, zero other writes), otherwise persist `accepted` and run existing reconciliation unchanged. Map `sqlite3.Error` / `OSError` to exit 2.
  3. **Explicit operator-approved non-goals (do NOT grade these as defects):** app/check-name filtering (caller filters CodeRabbit/Blacksmith before calling), pre-existing `cold-start-paused` hold repair, `jog drop`/`jog clear` vs `resume` cross-lock race, five-way exit-code matrix, fault-injection matrices, and any new file/store/schema/test file (GH-831).
- Grade ONLY against the stated requirements, commensurate complexity (`/ponytail`), and the repository's stated threat model. No test suites or prohibited gates during this review turn.

## ▶ TAKE YOUR TURN (Reviewer: `codex`)

1. **Paraphrase first (before opening any code files):** Read ONLY `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` and write three short subsections:
   - `What this proposes`
   - `How the existing system works, per this document`
   - `What it's not`
2. **Source-backed verification:** Inspect `utils/py/jog_run.py` (`jog_load_state`, `jog_save_state`, `jog_resume`, `_jog_resume_locked`, `_jog_supervise_recover`), `utils/py/releases_app.py` (`cmd_jog_resume`, `sp_jres`), and `skills/1-hourly/kickstart/SKILL.md` (Step 7). Verify:
   - Does the minimal 3-flag contract, pre-lock validation, row-GID binding, `stale_head`/`duplicate_event` refusal (exit 3), and persist-before-reconcile acceptance fit cleanly on the existing seams without breaking bare `jog resume`?
   - Are the offline red-control checks and private `HiQS-Labs/xyz-forge-testbed` proof honest and bounded?
   - Are explicit operator non-goals respected?
3. **Output contract (required by `bin/validate-relay-block`):**
   - Append ONE `### Review — Round 1 (Codex)` block under `## Log`.
   - Grade any in-scope findings as `Critical`, `Major`, or `Minor` with exact `file:line` citations.
   - End that `### ` block with:
     - `Basis: <concise 1-line summary of files/lines inspected>`
     - `VERDICT: PASS` (if no Critical/Major in-scope issues remain) or `VERDICT: FAIL`.
   - If `VERDICT: PASS`: change header `STATUS: In Progress` to `STATUS: Approved`, set `NEXT: none`, and run `bin/tick done RELAY-gh1751-ol15-shrunk-plan-qa --agent codex`.
   - If `VERDICT: FAIL`: change header `STATUS: In Progress` to `STATUS: Needs Changes`, set `NEXT: gemini`, and run `bin/tick release RELAY-gh1751-ol15-shrunk-plan-qa --agent codex --to gemini`.

## Log

### Producer — Round 1 (Gemini)

Submitted shrunk `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` at commit `075838c05` for fresh Plan QA (Round 1/3). Handing off to `codex`.
