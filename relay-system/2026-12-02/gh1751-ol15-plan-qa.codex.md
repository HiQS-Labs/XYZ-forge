# Relay — GH-1751 OL-15 Event-Identity Admission Plan QA (Codex)

STATUS: In Progress
NEXT: codex
Artifact under review: `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`
Task: `GH-1751` (Refs #1751 — do NOT use GitHub closing keywords)
Producer: `gemini`
Reviewer: `codex`
Round: 1 (cap: 3)

## Context & Operational Envelope

- This is a **Plan QA** review (pure review, `ALLOW_PATHS=""` — edit ONLY this relay file).
- Supervisor-approved scope: ONE `/start-task` PR on `#1751` collapsing the corrected ~60-line OL-15 design spec and the small event-admission build + offline & controlled proofs on private `HiQS-Labs/xyz-forge-testbed`.
- Hard constraints:
  - **No new tests** (`AGENTS.md` GH-831): verify with existing Jog suites (`test/gh280-jog-marathon-adapter.sh`, `test/gh291-contract-goldens.sh`) plus manual red-control and candidate checks under `TESTS-RESULTS/2026-12-02+GH-1751/` with `provenance.jsonl`.
  - **No new store, no new subsystem, no new schema version:** extend existing `.tick/jog/<gid>/state.json` (`jog/execution-state@1`) via existing `jog_load_state` / `jog_save_state` under `JogSupervisorLock(root, conservative=True)`.
  - **Commensurate complexity (`/ponytail`):** keep edits surgical across `utils/py/jog_run.py`, `utils/py/releases_app.py`, and one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7.
  - **No test suites or prohibited gates** during this review turn — read files only.

## ▶ TAKE YOUR TURN (Reviewer: `codex`)

1. **Paraphrase first (before opening any code files):** Read ONLY `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` and write three short subsections in your review block:
   - `What this proposes`
   - `How the existing system works, per this document`
   - `What it's not`
   Flag any ambiguity or hidden assumption exposed by reading the plan alone.
2. **Source-backed verification:** Then inspect `utils/py/jog_run.py` (around `jog_load_state`, `jog_save_state`, `jog_resume`, `_jog_resume_locked`, `publish_jog_receipt`, `_jog_supervise_recover`), `utils/py/releases_app.py` (around `cmd_jog_resume`, `sp_jres`), and `skills/1-hourly/kickstart/SKILL.md` (Step 7). Specifically check:
   - Does the corrected premise accurately match `jog_resume` / `_jog_resume_locked`?
   - Are there any lock / TOCTOU / state-mutation hazards (e.g. refusal writing `state.json`, parked hold/deadline preservation, `ContractError` handling, empty `executions` handling)?
   - Is the event-identity & duplicate key (`event_id` vs `(head_sha, event_id)`, normalization, short vs full SHA comparison!) sound?
   - Are the app filter (`coderabbitai`/`blacksmith-sh` vs `github-actions`), check-name filter, stale-head resolution order, and fail-closed empty/partial arg checks complete and free of bypasses?
   - Does the PRS rating (`75/60/50/75`) and its rationale hold up?
   - Is the offline + private `xyz-forge-testbed` proof plan honest, bounded, and free of ceremony?
3. **Output contract (required by `bin/validate-relay-block`):**
   - Append ONE `### Review — Round 1 (Codex)` block under `## Log`.
   - Grade any findings as `Critical`, `Major`, or `Minor` with exact `file:line` citations.
   - End that `### ` block with:
     - `Basis: <concise 1-line summary of files/lines inspected>`
     - `VERDICT: PASS` (if no Critical/Major issues remain) or `VERDICT: FAIL` (if changes are requested).
   - If `VERDICT: PASS`: change header `STATUS: In Progress` to `STATUS: Approved`, set `NEXT: none`, and run `bin/tick done RELAY-gh1751-ol15-plan-qa --agent codex`.
   - If `VERDICT: FAIL`: keep `STATUS: Needs Changes`, set `NEXT: gemini`, and run `bin/tick release RELAY-gh1751-ol15-plan-qa --agent codex --to gemini`.

## Log

### Producer — Round 1 (Gemini)

Submitted `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` at commit `25459de76` for Plan QA. Handing off to `codex`.
