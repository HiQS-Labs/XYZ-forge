# RELAY · GH-1734 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh1734-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Final QA of the implementation of https://github.com/HiQS-Labs/XYZ-forge/issues/1734 against `origin/development` (977cbdf55). Branch HEAD is the committed candidate; read `git diff 977cbdf55 HEAD -- utils/py PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md TESTS-RESULTS/2026-11-30+GH-1734`. Exclude relay-system/ and releases.db/.sql intake changes from the code judgement (ledger rows written by the releases CLI).
- Approved plan: `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md` (plan QA PASS in relay-system/2026-11-30/gh1734-plan-qa.md). Evidence: `TESTS-RESULTS/2026-11-30+GH-1734/` (README.md, provenance.jsonl, before/after logs).
- Operational envelope: local developer gate for one repo; surgical, DRY, commensurate. AGENTS.md "No new tests" (GH-831): a new suite or registry entry is itself a finding. Full-gate qualification and push happen after your verdict, in a disposable clone, so do not require it here.
- Reviewer: agy. Producer: claude-a (builder turn was Codex, relay-system/2026-11-30/gh1734-build.md).
- Questions:
  1. Does the diff satisfy the issue's item 1 (scrub caller env so the gate verdict is independent of `CLAUDE_AUTH_MODE`/`LANE_MAX_ATTEMPTS`)? Is the documented deferral of issue items 2 and 3 defensible under the operator's surgical scope?
  2. Do the registry (`gate_env.py`) and the pinned literal (`marathon_drive.py` `GATE_SCRUBBED_ENV`) agree, and is the booking path (`gate_receipt.manual_attempt_start`, driver cap reads) untouched so an operator cap override still books? Cite file:line and the smoke evidence.
  3. What prevents the unfixed candidate from being reported as delivered, and where is the observed rejection? (Check before-unfixed vs after-fix logs and that they ran through the gate boundary.)
  4. Is any duplicate subsystem, new test, registry entry or unrelated change in the diff? Does the docstring edit in `gate_env.py` say something true?
  5. Do the reason strings in the new `HARNESS_ENV` entries make factual claims you can verify (e.g. "failing eight gate suites", gh280:342)?
- Grade with `[Blocker]/[Should]/[Nit]/[Pass]`, cite file:line, give a VERDICT.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Round 1 · Reviewer · agy

swept file: yes

#### Graded Findings (Q1–Q5 + full-file sweep)

- **[Pass] Q1 — Issue #1734 item 1 satisfied; deferral of items 2 and 3 defensible.**
  - `utils/py/gate_env.py:78-88` adds `CLAUDE_AUTH_MODE` and `LANE_MAX_ATTEMPTS` as `SCRUB` entries in `HARNESS_ENV`; `utils/py/marathon_drive.py:2373-2374` mirrors both in `GATE_SCRUBBED_ENV`, popped by `_gate_env()` (`utils/py/marathon_drive.py:2389-2393`) and passed to both the unguarded (`:2427-2428`) and guarded (`:2461`) pre-advance gate paths via `env = _gate_env()` (`:2420`). `validate.sh:48` and `ci-local.sh:72` source `relay-automation/gate-env.sh`, which reads `python3 utils/py/gate_env.py --list-scrubbed` (`relay-automation/gate-env.sh:43,61-71`); `utils/py/relay_drive.py:928,947` and `utils/py/wave_reconcile.py:719,743` call `gate_env.gate_env()`.
  - Read-only boundary probes (exit 0):
    - `env CLAUDE_AUTH_MODE=subscription LANE_MAX_ATTEMPTS=3 RELAY_DRIVER_LOCKED=1 bash -c '. relay-automation/gate-env.sh && printf "CLAUDE_AUTH_MODE=%s LANE_MAX_ATTEMPTS=%s RELAY_DRIVER_LOCKED=%s\n" "${CLAUDE_AUTH_MODE-UNSET}" "${LANE_MAX_ATTEMPTS-UNSET}" "${RELAY_DRIVER_LOCKED-UNSET}"'` -> `CLAUDE_AUTH_MODE=UNSET LANE_MAX_ATTEMPTS=UNSET RELAY_DRIVER_LOCKED=1`.
    - `python3` importing `utils/py/gate_env.py` with `base={"CLAUDE_AUTH_MODE": "subscription", "LANE_MAX_ATTEMPTS": "3", "RELAY_DRIVER_LOCKED": "1", "XYZ_ATTEMPT_CONTEXT": "ctx"}` -> `gate_env(base)` returned `{'RELAY_DRIVER_LOCKED': '1', 'XYZ_ATTEMPT_CONTEXT': 'ctx'}` and left `base` unmodified (`parent dict untouched: OK`).
  - Deferring issue items 2 (Jog refusal naming failing suites) and 3 (`gh280` reading cap from a helper) is documented at `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:54` and defensible under the operator's surgical scope: scrubbing at the gate boundary fixes the root cause for all suites instead of masking ambient leaks in one test.

- **[Pass] Q2 — Registry and `GATE_SCRUBBED_ENV` literal agree; booking path and driver cap reads untouched.**
  - Read-only AST + CLI parity probe (exit 0): `cli_count: 32`, `cli == sorted(SCRUBBED_NAMES): True`, `sh == cli: True`, `drv == cli: True`, `GATE_SCRUBBED_ENV count: 32 unique: 32`, `CLAUDE_AUTH_MODE in cli: True`, `LANE_MAX_ATTEMPTS in cli: True`, `driver exports count: 25`, `unclassified exports: []`, `ast.parse OK` on both `utils/py/gate_env.py` (220 lines) and `utils/py/marathon_drive.py` (3876 lines). Existing contract suites recorded in `TESTS-RESULTS/2026-11-30+GH-1734/existing-suites.txt:2-5`: `gh441-gate-env-contract` (18 pass, 0 fail, including C3d at `test/gh441-gate-env-contract.sh:94-103`), `gh307-gate-env-scrub` (12 pass, 0 fail), `gh217-gate-env-plan-outside` (4 passed, 0 failed), `lane-attempt-cap` (26 pass, 0 fail).
  - Booking and parent cap reads are untouched (`git diff 977cbdf55 HEAD -- utils/py` modifies only `utils/py/gate_env.py:78-88,177-179` and `utils/py/marathon_drive.py:2373-2374`): `utils/py/jog_run.py:1389` calls `manual_attempt_start` -> `utils/py/gate_receipt.py:190-193` (`cap=int(os.environ.get("LANE_MAX_ATTEMPTS", "2"))`) before `_git(target, "push", ...)` at `utils/py/jog_run.py:1398-1399`; drivers read `LANE_MAX_ATTEMPTS` in the parent at `utils/py/marathon_drive.py:388,1303,3251`, `utils/py/relay_drive.py:435`, `relay-automation/marathon-drive.sh:98`, and `relay-automation/relay-drive.sh:72`; `validate.sh:1087` (`gate_receipt.py admit`) runs `attempt_admission` (`utils/py/gate_receipt.py:92-187`), which does not read `LANE_MAX_ATTEMPTS`.
  - Smoke evidence (`TESTS-RESULTS/2026-11-30+GH-1734/README.md:10-12`, `TESTS-RESULTS/2026-11-30+GH-1734/provenance.jsonl:4`): `gate_receipt.py attempt-start` x4 under `LANE_MAX_ATTEMPTS=3` booked attempts 1–3 (rc 0) and refused the 4th (`budget exhausted after 3 consumed rounds`, rc 3).

- **[Pass] Q3 — Falsifiable before/after rejection recorded through the gate boundary and tied to identical code.**
  - Unfixed red control (`TESTS-RESULTS/2026-11-30+GH-1734/before-unfixed-977cbdf55.txt:1-11`, `provenance.jsonl:1`): `origin/development` `977cbdf55084b02d721b355844cb94fec95155d0` run through `. relay-automation/gate-env.sh && bash test/<suite>.sh` (`README.md:3-5,7`) with `CLAUDE_AUTH_MODE=subscription LANE_MAX_ATTEMPTS=3` produced `pass=1 fail=9` (8 `claude-turn` suites + `gh280-jog-marathon-adapter` FAIL; `jog-queue` PASS).
  - Post-fix green run (`TESTS-RESULTS/2026-11-30+GH-1734/after-fix-5fe457763.txt:1-11`, `provenance.jsonl:2`): same boundary command on `5fe457763` produced `pass=10 fail=0`. Confirmed via `git diff 5fe457763 HEAD -- utils/py` (exit 0, empty output) that `utils/py/` at `HEAD` (`a99d506bf`) is byte-identical to `5fe457763`. `provenance.jsonl` parsed cleanly as 5 valid JSON lines, and `grep -rnE '/Users/|/private/var|/tmp/' PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md TESTS-RESULTS/2026-11-30+GH-1734/ utils/py/gate_env.py` returned no matches (no leaked machine paths).
  - Unfixed or one-sided candidates are mechanically rejected by (a) the 9/10 gate-boundary failure on leaked env, and (b) `test/gh441-gate-env-contract.sh:94-103` (C3d) failing if `gate_env.py` and `marathon_drive.py` diverge.

- **[Pass] Q4 — Surgical, GH-831 compliant, no duplicate subsystem, and accurate docstring edit.**
  - `git diff --name-only 977cbdf55 HEAD` lists only `utils/py/gate_env.py`, `utils/py/marathon_drive.py`, `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md`, five evidence files under `TESTS-RESULTS/2026-11-30+GH-1734/`, plus the excluded `relay-system/` and `releases.db`/`releases.sql` intake files. Zero new `test/` suites, zero `validate.sh` edits, zero frozen-Bash-twin edits (GH-308/GH-831).
  - Docstring edit at `utils/py/gate_env.py:177-179` ("The shell helper (relay-automation/gate-env.sh) reads this module's registry. `marathon_drive._gate_env()` uses the literal `GATE_SCRUBBED_ENV` tuple, which C3d in test/gh441-gate-env-contract.sh pins to `SCRUBBED_NAMES`.") is verified true against `relay-automation/gate-env.sh:43,61`, `utils/py/marathon_drive.py:2370-2393`, and `test/gh441-gate-env-contract.sh:88-103`.

- **[Pass] Q5 — Every factual claim in the new `HARNESS_ENV` reason strings is verified.**
  - `CLAUDE_AUTH_MODE` (`utils/py/gate_env.py:78-82`):
    - `relay-automation/claude-turn.sh:24-26`: checks `CLAUDE_AUTH_MODE == subscription` and exits 5 (`XYZ_PYTHON=0` fallback).
    - `utils/py/claude_cli.py:34-57`: reads `CLAUDE_AUTH_MODE`, raises `ValueError` on unverified subscription auth; `utils/py/claude-turn.py:207-210,334` catches `ValueError`, sets `bounded_rc = 5`, and exits 5.
    - "failing eight gate suites": all eight failing non-gh280 suites in `before-unfixed-977cbdf55.txt:1-8` (`claude-turn`, `gh308-turn-shim-parity`, `gh432-failed-turn-persist`, `gh409-claim-leak`, `archive-commit`, `relay-artifact-file`, `relay-turn-timeout`, `worktree-isolation`) are registered in `validate.sh` (`:182,201,229,269,534,542,526,184`), invoke `claude-turn` (1–10 refs each), failed before the fix, and passed after (`after-fix-5fe457763.txt:1-8`).
  - `LANE_MAX_ATTEMPTS` (`utils/py/gate_env.py:83-88`):
    - `test/gh280-jog-marathon-adapter.sh:342` asserts `d["attempt"]["count"] is not None and d["attempt"]["max"]==2` (registered at `validate.sh:97`), while `utils/py/marathon_drive.py:388` populates `attempt_max` from `os.environ.get("LANE_MAX_ATTEMPTS", "2")`.
    - Parent booking/driver cap read claim verified at `utils/py/gate_receipt.py:190-193`, `utils/py/jog_run.py:1389-1399`, `utils/py/marathon_drive.py:388,1303,3251`, and `utils/py/relay_drive.py:435`.

- **[Pass] Full-file pre-existing defect sweep.**
  - Swept `utils/py/gate_env.py:1-220`, `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:1-72`, `TESTS-RESULTS/2026-11-30+GH-1734/*`, and the gate-env/attempt-cap regions of `utils/py/marathon_drive.py` (`:375-410,1290-1325,2350-2525,3235-3270` plus full-file AST/subprocess sweep) and `relay-automation/gate-env.sh:1-93`. No pre-existing blocking defects found in the touched files (note: `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:42` also resolved Plan QA nit N2 cleanly).

- **[Nit] N1 (optional, non-blocking) — Plan doc Status table and `CLAUDE_MODEL`/`ANTHROPIC_API_KEY` probe note.**
  - `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:23` still reads `"Recon and plan written against origin/development 977cbdf55. | Plan QA (Agy), then add the two registry entries and record the before/after check."` (pre-execution status).
  - `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:55` notes that `CLAUDE_MODEL` and `ANTHROPIC_API_KEY` are probed in step 2, whereas `TESTS-RESULTS/2026-11-30+GH-1734/README.md` and `provenance.jsonl` do not record that negative probe. Source inspection confirms neither flips a suite once `CLAUDE_AUTH_MODE` is scrubbed (`utils/py/claude_cli.py:35-44` skips `ANTHROPIC_API_KEY` under `inherit`; `test/gh610-claude-subscription.sh:56,229` and `test/gh346-profile-resolve.sh:61` unset them locally; `test/claude-turn.sh:138` checks only `--model` presence).

**VERDICT:** PASS
**Basis:** The candidate cleanly satisfies GH-1734 item 1 in two surgical edits (`utils/py/gate_env.py:78-88,177-179` and `utils/py/marathon_drive.py:2373-2374`) with zero new tests or duplicate machinery (GH-831), exact registry/driver C3d lockstep (32/32 verified via CLI + AST probes), untouched parent attempt-booking/cap reads (`gate_receipt.py:190-193`, `jog_run.py:1389-1399`), verified factual claims in both `HARNESS_ENV` reason strings and the updated `gate_env()` docstring, and retained before/after gate-boundary control evidence (`1/9` -> `10/0`) plus `provenance.jsonl` covering the exact code at `HEAD`.

relay closed (Approved), no further turn needed


### Attestation · relay-drive — 2026-12-01T06:05:29Z
task: RELAY-gh1734-final-qa
reviewer: agy
status: Approved
reviewed-head: a99d506bfc0dcb4105d8225bf8be9fd02c763562
added-range: 9737+9725
added-sha256: 0320f7574a7af8491038294af0803160c9fffb9af31554306fdc0c591583d5b0
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
