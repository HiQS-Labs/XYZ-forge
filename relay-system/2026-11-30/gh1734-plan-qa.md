# RELAY · GH-1734 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh1734-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md` (the plan; no production code written yet). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1734 (body quoted in the plan's "Observed problem").
- Reviewer: agy   ·   Producer: claude-a
- Started: 2026-11-30
- Operational envelope: local developer gate for a single repo; surgical, DRY, commensurate. Repo rule AGENTS.md "No new tests" (GH-831): no new suite, no registry entry; verification via existing suites plus a recorded manual check under `TESTS-RESULTS/`. Grade against stated requirements, not speculative machinery.
- Source files to read: `utils/py/gate_env.py`, `relay-automation/gate-env.sh`, `validate.sh` (lines 40-50, 1080-1092), `githooks/pre-push` (60-100, 440-460), `relay-automation/claude-turn.sh:24`, `utils/py/gate_receipt.py:190-194`, `utils/py/jog_run.py:1374-1413`, `utils/py/marathon_drive.py:388,1303,2387-2420,3249`, `utils/py/relay_drive.py:435`, `test/gh441-gate-env-contract.sh`, `test/gh280-jog-marathon-adapter.sh:342`.
- Definition of Done (grade the plan against these):
  1. Leaked `CLAUDE_AUTH_MODE=subscription LANE_MAX_ATTEMPTS=3` does not change the gate's verdict; a clean env is unchanged.
  2. The operator's cap override still reaches the code that books the reservation (`manual_attempt_start`, driver cap reads); only the gate's own test execution is scrubbed.
  3. Extends the existing registry (`gate_env.py`), no second list, no new suite or machinery.
  4. Falsifiable verification exists: an observed rejection of the unfixed candidate.
- Questions:
  1. First, under **What this proposes** / **How the existing system works, per this document** (2-5 sentences each, plus **What it's not**), paraphrase the plan from the plan document alone before reading any source. Then answer the rest as source-backed.
  2. Is the claim "scrub happens after booking, so the override still reaches booking" true? Trace the call order from `jog_run._jog_publish_under_attempt` through `git push` -> `githooks/pre-push` -> `validate.sh`. Does anything between the hook and the suites read `LANE_MAX_ATTEMPTS` that the scrub would now break (for example `gate_receipt.py admit`, `marathon_drive` pre-advance gate, `ci-local.sh`)? Cite file:line.
  3. Is adding the two names to `HARNESS_ENV` enough, or does any caller path (hook, `ci-local.sh`, hosted CI) run suites without sourcing `gate-env.sh`?
  4. Could scrubbing `LANE_MAX_ATTEMPTS` in `marathon_drive._gate_env()` (pre-advance gate subprocess) break a legitimate flow that expects the child to see the cap?
  5. What prevents the unfixed candidate from being reported as delivered, and where is the observed rejection? Is the plan's before/after check sufficient?
  6. Is the plan surgical and DRY? Flag any needless machinery, and say whether deferring issue items 2 and 3 is a defensible reading of the operator's scope.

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

#### Q1 — Paraphrase from the plan document alone (`PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:1-72`)

- **What this proposes:** Add two `SCRUB` entries (`CLAUDE_AUTH_MODE` and `LANE_MAX_ATTEMPTS`) to `HARNESS_ENV` in `utils/py/gate_env.py` with measured reason strings noting why booking is unaffected, expecting `validate.sh`, `relay-automation/gate-env.sh`, and `marathon_drive._gate_env()` to inherit them with no other code edits. Verify without adding new test suites (GH-831) by running the ten issue suites under the leaked environment before and after the edit, running existing gate-env and attempt-cap suites, probing `CLAUDE_MODEL`/`ANTHROPIC_API_KEY` (adding them only if measured to flip a verdict), running a Tier-2 `validate.sh` smoke plus an `attempt-start` cap-3 booking check, recording evidence under `TESTS-RESULTS/2026-11-30+GH-1734/`, and running the full gate via the installed hook in a disposable clone with clean env.
- **How the existing system works, per this document:** `githooks/pre-push` invokes `validate.sh` as a child, which sources `relay-automation/gate-env.sh` to unset every `SCRUB` variable returned by `python3 utils/py/gate_env.py --list-scrubbed`, and `marathon_drive._gate_env()` delegates to that same registry for pre-advance gate subprocesses. Because `CLAUDE_AUTH_MODE` and `LANE_MAX_ATTEMPTS` are absent from `HARNESS_ENV`, leaked values reach suites (`CLAUDE_AUTH_MODE=subscription` makes `claude-turn.sh:24` exit 5 across 8 Bash-shim suites, and `LANE_MAX_ATTEMPTS=3` makes `marathon_drive.py:388` record `attempt.max=3`, breaking `test/gh280-jog-marathon-adapter.sh:342`). Drivers (`marathon_drive.py`, `relay_drive.py`, and their Bash shims) and `gate_receipt.manual_attempt_start` (called from `jog_run._jog_publish_under_attempt` before `git push`) read `LANE_MAX_ATTEMPTS` before the gate child scrubs it, while `validate.sh:1086`'s `gate_receipt.py admit` only checks an existing reservation. `CLAUDE_AUTH_MODE` is read only by `claude-turn.sh:24` and `claude_cli.py:34`, and `test/gh441-gate-env-contract.sh` checks driver exports (C1) and shell/Python list agreement (C3).
- **What it's not:** It does not implement issue #1734 items 2 (Jog refusal naming failing suites) or 3 (making `gh280` read the cap from a helper), does not speculatively scrub `CLAUDE_MODEL`/`ANTHROPIC_API_KEY` without a measured verdict flip, does not add an `env -u` list in `githooks/pre-push` or unset variables in `jog_run._jog_publish_under_attempt`, does not touch `RELAY_DRIVER_LOCKED` (GH-1736), and adds no new test suite or registry entry.

#### Q2–Q6 — Source-backed checks

- **Q2 (Booking vs scrub order):** True. `jog_run._jog_publish_under_attempt` (`utils/py/jog_run.py:1374-1413`) calls `manual_attempt_start(target, key, accounting_root)` at `utils/py/jog_run.py:1389` -> `utils/py/gate_receipt.py:190-193` (reads `os.environ.get("LANE_MAX_ATTEMPTS", "2")` and books via `lane_attempt_reserve` at `utils/py/rtl.py:69-114`) **before** `_git(target, "push", ...)` at `utils/py/jog_run.py:1398-1399`. `githooks/pre-push:91-99` runs `gate_receipt.py admit`, which calls `attempt_admission` (`utils/py/gate_receipt.py:92-187`) -> `_resolve_lane_context`/`lane_attempt_row` (`utils/py/rtl.py:117-146`), none of which read `LANE_MAX_ATTEMPTS` or `CLAUDE_AUTH_MODE`. `validate.sh:48` then sources `relay-automation/gate-env.sh` inside the child gate process, before `validate.sh:1087` (`gate_receipt.py admit`) and suite execution; `ci-local.sh:72` does the same before `ci-local.sh:115` (`admit`) and `ci-local.sh:406` (`validate_suite`). `marathon_drive.py` reads `LANE_MAX_ATTEMPTS` in the parent at `utils/py/marathon_drive.py:388,1303,3249` and books at `utils/py/marathon_drive.py:3263,3513` before `run_pre_advance_gate` (`utils/py/marathon_drive.py:2418`).
- **Q3 (Is editing `HARNESS_ENV` alone enough?):** **No — see `[Blocker]` B1 below.** `githooks/pre-push` (Tier 2 at `:359`, full gate at `:453`) and `githooks/install.sh:195` invoke `validate.sh` (`validate.sh:48` sources `gate-env.sh`); `ci-local.sh:72` sources `gate-env.sh`; `relay_drive.py:928,947` and `wave_reconcile.py:719,743` import `gate_env.gate_env()`. **However**, `marathon_drive._gate_env()` (`utils/py/marathon_drive.py:2370-2391`) does **not** import `gate_env.py` — it pops from a hardcoded literal tuple `GATE_SCRUBBED_ENV`, enforced equal to `gate_env.SCRUBBED_NAMES` by `test/gh441-gate-env-contract.sh:94-103` (C3d). (Hosted CI: `boundary-macos` at `.github/workflows/ci.yml:203` and `canary-ubuntu` full at `.github/workflows/ci.yml:492` run `./validate.sh`; `vendored-smoke` at `:588,596,616-619` and unreachable `Fast Gate` at `:406-440` invoke specific suites directly on clean GitHub runners without local builder env.)
- **Q4 (Could scrubbing `LANE_MAX_ATTEMPTS` in `marathon_drive._gate_env()` break a legitimate flow?):** No. `marathon_drive.py` books its attempt in the parent (`utils/py/marathon_drive.py:3263,3513`), passes `XYZ_ATTEMPT_CONTEXT` (`PASS` in `utils/py/gate_env.py:61-65`) for gate admission, and invokes nested `relay_drive` with `os.environ.copy()` (`utils/py/marathon_drive.py:3565-3603`, not `_gate_env()`). Pre-advance gates are repo verification commands, never attempt bookers; suites testing non-default caps set `LANE_MAX_ATTEMPTS` inline (`test/lane-attempt-cap.sh:56-97`, `test/gh280-jog-marathon-adapter.sh:768,794`).
- **Q5 (Observed rejection / before-after sufficiency):** Insufficient as written — see `[Should]` S1 below. Neither the ten suites nor the gate-boundary wrapper invocation is pinned (direct `bash test/<suite>.sh` bypasses `gate-env.sh` because `test/_setup.sh:28-46` does not unset either var), Step 3's `--tier 2 --subsystem small` smoke omits `test/gh280-jog-marathon-adapter.sh` (`utils/ci-route.sh:38`), and `provenance.jsonl` retention (`AGENTS.md:123,170`) is omitted.
- **Q6 (Surgical/DRY & deferring items 2–3):** Surgical and DRY once `GATE_SCRUBBED_ENV` in `marathon_drive.py` is included (it is the repo's C3d-pinned mirror, not accidental duplication; no new suite/machinery per GH-831; probing `CLAUDE_MODEL`/`ANTHROPIC_API_KEY` before scrubbing avoids speculative entries — note `test/gh610-claude-subscription.sh:229` and `test/gh346-profile-resolve.sh:61` already unset those locally). Deferring issue items 2 (Jog failure formatting) and 3 (making `gh280` read a helper) is defensible: item 1 fixes the root cause for all suites, whereas item 3 would mask ambient leaks in one test while leaving others exposed.

#### Graded Findings

- **[Blocker] B1 — Plan omits the mandatory `GATE_SCRUBBED_ENV` literal in `utils/py/marathon_drive.py` (contradicts `test/gh441-gate-env-contract.sh` C3d and leaves pre-advance gates unscrubbed).**
  - **Observed input:** Form 1 contradiction + read-only AST probe. `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:40,43,47,66` claims `marathon_drive._gate_env()` "delegates to the same registry" and that editing `utils/py/gate_env.py` alone suffices ("with no further edit"). In fact, `utils/py/marathon_drive.py:2370-2391` defines a hardcoded literal tuple `GATE_SCRUBBED_ENV` (required by `test/gh307-gate-env-scrub.sh:39` and `<stdin>` `importlib` loading in `test/gh322-runlog-python-lane.sh`) that `_gate_env()` pops from directly, and `test/gh441-gate-env-contract.sh:88-103` (C3d) asserts exact sorted equality against `gate_env.py --list-scrubbed`. Probe (`python3` parsing `gate_env.SCRUBBED_NAMES` vs `marathon_drive.py`'s `GATE_SCRUBBED_ENV` literal, exit 0): `current_equal=True count=30` and `plan_as_written_equal=False diff_registry_minus_driver=['CLAUDE_AUTH_MODE', 'LANE_MAX_ATTEMPTS']`.
  - **Affected scope:** Every `test/gh441-gate-env-contract.sh` run (fails C3d) and every custom `--pre-advance-cmd` executed via `marathon_drive.run_pre_advance_gate()` (`utils/py/marathon_drive.py:2418`) that does not source `relay-automation/gate-env.sh`.
  - **Falsifier:** If `marathon_drive._gate_env()` imported `gate_env.SCRUBBED_NAMES` at runtime and `test/gh441-gate-env-contract.sh` did not enforce C3d equality against `GATE_SCRUBBED_ENV`, editing `gate_env.py` alone would pass C3d and scrub pre-advance gates; both assertions are false at `utils/py/marathon_drive.py:2370-2391` and `test/gh441-gate-env-contract.sh:94-103`.
  - **Fix:** Update Recon, Plan Step 1, and Rollback in `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md` to add `"CLAUDE_AUTH_MODE"` and `"LANE_MAX_ATTEMPTS"` to **both** `HARNESS_ENV` in `utils/py/gate_env.py` and `GATE_SCRUBBED_ENV` in `utils/py/marathon_drive.py:2370-2385` (matching GH-217's precedent in `test/gh217-gate-env-plan-outside.sh:39-48`). Note pre-existing stale docstring in `utils/py/gate_env.py:166-167` ("`marathon_drive._gate_env()` delegates here") which likely caused this recon slip — optionally correct that comment while editing `gate_env.py`.

- **[Should] S1 — Pin the gate-boundary invocation, cover `LANE_MAX_ATTEMPTS=3` in smoke/before-after, and include `provenance.jsonl` in Step 2/3.**
  - **Observed input:** Form 1 contradiction. `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:48-49,70` says "run the ten suites from the issue with the leaked env before and after the edit" without naming the ten suites or requiring invocation through `gate-env.sh` / `validate.sh`, and Step 3 specifies `./validate.sh --tier 2 --subsystem <small>` as the main smoke. However, `test/_setup.sh:28-46` does **not** source `gate-env.sh` or unset `CLAUDE_AUTH_MODE`/`LANE_MAX_ATTEMPTS` (so running `env CLAUDE_AUTH_MODE=subscription LANE_MAX_ATTEMPTS=3 bash test/<suite>.sh` directly bypasses the fix and stays red after the edit), `SUBSYSTEM_TESTS_small` (`utils/ci-route.sh:38`) includes `relay-target-root*.sh` (covers `CLAUDE_AUTH_MODE`) but omits `test/gh280-jog-marathon-adapter.sh` (the `LANE_MAX_ATTEMPTS=3` reproducer is not in any Tier-2 subsystem at `utils/ci-route.sh:25-38`), and `AGENTS.md:123,170` requires retaining and committing `provenance.jsonl` in `TESTS-RESULTS/2026-11-30+GH-1734/` for cited runs.
  - **Affected scope:** Plan Step 2/3 verification and Acceptance (`PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:48-49,70`) for both scrubbed variables.
  - **Falsifier:** If `test/_setup.sh` sourced `gate-env.sh` and `SUBSYSTEM_TESTS_small` included `gh280-jog-marathon-adapter.sh`, direct suite runs and `--subsystem small` would exercise both variables; `test/_setup.sh:28-46` and `utils/ci-route.sh:38` show neither is true.
  - **Fix:** In Step 2/3 and Acceptance, (a) list the ten issue suites explicitly and specify running the before/after control **through the gate boundary** (e.g., `env CLAUDE_AUTH_MODE=subscription LANE_MAX_ATTEMPTS=3 bash -c '. relay-automation/gate-env.sh && bash test/<suite>.sh'` plus a probe of `marathon_drive._gate_env()`), (b) ensure `test/gh280-jog-marathon-adapter.sh` is explicitly exercised through that boundary (or via full `./validate.sh` under leaked env in the disposable clone) so `LANE_MAX_ATTEMPTS=3` has a real red->green gate control alongside `CLAUDE_AUTH_MODE=subscription`, and (c) name `TESTS-RESULTS/2026-11-30+GH-1734/provenance.jsonl` (GH-430).

- **[Nit] N1 — Two minor recon/alternatives inaccuracies in the plan text.**
  - `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:33,42`: under default Python execution (`XYZ_PYTHON` unset), `relay-automation/claude-turn.sh:9-18` `exec`s `utils/py/claude-turn.py` before reaching line 24, so suites fail at `utils/py/claude-turn.py:207-210` -> `utils/py/claude_cli.py:34-57` (stub lacks `auth status`, `bounded_rc=5`); `claude-turn.sh:24` is the `XYZ_PYTHON=0`/fallback guard, and `relay-automation/consult.sh:24` also reads `CLAUDE_AUTH_MODE` (with the same exit-5 guard).
  - `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:61`: rejecting `env -u` in `githooks/pre-push` because "it would also affect the `gate_receipt admit` call that precedes it" is backwards (`admit` runs at `githooks/pre-push:91-99` before `validate.sh` at `:359,453`, and `attempt_admission` at `utils/py/gate_receipt.py:92-187` does not read `LANE_MAX_ATTEMPTS` or `CLAUDE_AUTH_MODE`); the actual reasons are GH-441 drift (second list) and missing direct `validate.sh`/`ci-local.sh`/`marathon_drive` callers.

- **[Pass] P1 — Booking-before-scrub isolation and `RELAY_DRIVER_LOCKED` preservation.**
  - Confirmed at `utils/py/jog_run.py:1389-1399`, `utils/py/gate_receipt.py:92-193`, `githooks/pre-push:91-99,453`, `validate.sh:48,1087`, `ci-local.sh:72,115`, and `utils/py/marathon_drive.py:388,1303,2418,3263,3513`: `LANE_MAX_ATTEMPTS` is read at booking before any gate subprocess runs, `gate_receipt.py admit` does not read it, and `RELAY_DRIVER_LOCKED` remains `PASS` (`utils/py/gate_env.py:142-149`).

- **[Pass] P2 — Scope, GH-831 compliance, and pre-existing code sweep.**
  - Confirmed at `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:48,54-57` and `utils/py/gate_env.py:1-208`: no new test suite or registry entry (GH-831), `CLAUDE_MODEL`/`ANTHROPIC_API_KEY` gated on measured flip, items 2–3 cleanly deferred, and sweep of `utils/py/gate_env.py` + `utils/py/marathon_drive.py:2370-2420` + `githooks/pre-push` found no other blocking pre-existing defects beyond the stale docstring at `utils/py/gate_env.py:166-167` noted in B1.

**VERDICT:** FAIL
**Basis:** B1 is a deterministic failure under the repo's own gate contract (`test/gh441-gate-env-contract.sh:94-103` C3d fails if `utils/py/gate_env.py` is edited without updating `GATE_SCRUBBED_ENV` in `utils/py/marathon_drive.py:2370-2385`, and `marathon_drive._gate_env()` would remain unscrubbed), and S1 leaves Step 2/3 verification underspecified for how the ten suites cross the scrub boundary and how `LANE_MAX_ATTEMPTS=3` is proven green through the gate with retained `provenance.jsonl`.

handing off to Producer (claude-a) — address B1, S1, and N1 in `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md`, bump ROUND, and flip NEXT back to Reviewer.

### Round 2 · Producer · claude-a

- **B1** — Disposition: **Implemented** (plan). Verified at `utils/py/marathon_drive.py:2370-2385` and `test/gh441-gate-env-contract.sh:94-103`: the driver keeps a pinned literal and C3d requires equality. Plan Step 1 now edits both `gate_env.py` and `GATE_SCRUBBED_ENV`, and corrects the stale docstring at `gate_env.py:166-167`. Recon and Rollback updated. My first draft was wrong on "delegates".
- **S1** — Disposition: **Implemented** (plan). The ten suites are named. The before/after control now runs through the gate boundary (`. relay-automation/gate-env.sh && bash test/<suite>.sh`) on unfixed `origin/development` (control) and the fix. gh280 is exercised explicitly since no Tier-2 subsystem holds it. A `provenance.jsonl` under `TESTS-RESULTS/2026-11-30+GH-1734/` is named. Smoke Step 3 reworded.
- **N1** — Disposition: **Implemented** (plan). Python-path note for `claude-turn.sh` and `consult.sh:24` added to Recon; the `env -u` rejection reason corrected.
- Not changed: scope (items 2 and 3 of the issue stay deferred; Agy agreed in Q6).

Please re-review the revised plan (`PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md`). Handing off to Reviewer (agy).

### Round 2 · Reviewer · agy

swept file: yes

#### Re-verification of Round 1 findings (full-file sweep of `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:1-72`)

- **[Pass] B1 closed — `GATE_SCRUBBED_ENV` lockstep edit and docstring fix included.**
  - Confirmed at `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:40,47,66`: Recon (`:40`) now accurately documents that `marathon_drive._gate_env()` (`utils/py/marathon_drive.py:2387`) pops from the hardcoded literal `GATE_SCRUBBED_ENV` (`utils/py/marathon_drive.py:2370-2385`) pinned equal to `gate_env.SCRUBBED_NAMES` by `test/gh441-gate-env-contract.sh:94-103` (C3d); Plan Step 1 (`:47`) edits both `utils/py/gate_env.py` (`HARNESS_ENV`) and `utils/py/marathon_drive.py` (`GATE_SCRUBBED_ENV`), plus updates the stale docstring at `utils/py/gate_env.py:166-167`; Rollback (`:66`) covers both files. Cross-checked `test/gh307-gate-env-scrub.sh:28-112`, `test/gh217-gate-env-plan-outside.sh:30-48`, `test/gh346-gateway-allowlists.sh:270-298`, and a repo-wide grep for `"delegates here"` (zero matches in `test/` for `gate_env.py`) — adding the two names and updating the docstring break no existing pin and require no frozen-Bash-twin edit.

- **[Pass] S1 closed — Gate-boundary invocation, all ten suites + `gh280`, `_gate_env()` probe, and `provenance.jsonl` pinned.**
  - Confirmed at `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:48-50,70-72`: Step 2 (`:48`) explicitly names all ten issue suites (all 10 verified present under `test/<suite>.sh`, plus `gh441-gate-env-contract`, `gh307-gate-env-scrub`, `gh217-gate-env-plan-outside`, and `lane-attempt-cap`), runs the red-control (`origin/development`) and post-fix checks through `. relay-automation/gate-env.sh && bash test/<suite>.sh` under `CLAUDE_AUTH_MODE=subscription LANE_MAX_ATTEMPTS=3`, probes `marathon_drive._gate_env()` for both names, and records outputs plus `provenance.jsonl` under `TESTS-RESULTS/2026-11-30+GH-1734/`. Step 3 (`:49`) explicitly covers `gh280` through the gate boundary and the adjacent `gate_receipt.py attempt-start` cap-3 booking check; Step 4 (`:50`) runs the clean-env full gate from a disposable clone.

- **[Pass] N1 closed — Default Python path, `consult.sh:24`, and `env -u` rejection reason corrected.**
  - Confirmed at `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:42,61`: Recon (`:42`) notes `claude-turn.sh:9-18` -> `utils/py/claude-turn.py` -> `claude_cli.py:34-57` (exit 5), `claude-turn.sh:24` as the `XYZ_PYTHON=0` guard, and `consult.sh:24`; Alternatives rejected (`:61`) cites GH-441 drift and missed direct `validate.sh`, `ci-local.sh`, and `marathon_drive` callers.

- **[Pass] Pre-existing defect sweep and DoD check.**
  - Full-file sweep of `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:1-72` and all cited source/test files (`utils/py/gate_env.py:1-208`, `relay-automation/gate-env.sh:1-93`, `utils/py/marathon_drive.py:2365-2430`, `githooks/pre-push:440-465`, `validate.sh:1075-1095`, `test/gh441-gate-env-contract.sh:1-165`, `test/gh307-gate-env-scrub.sh:1-115`, `test/gh217-gate-env-plan-outside.sh:1-66`) found no remaining pre-existing or plan-level blockers. All four Definition of Done criteria are satisfied.

- **[Nit] N2 (optional, non-blocking) — Minor wording leftover on `PROJECT/2-WORKING/GH-1734-GATE-ENV-SCRUB.md:42`.**
  - Line 42 reads "`consult.sh:24` also reads it. `CLAUDE_AUTH_MODE` is read by `claude-turn.sh:24` and `utils/py/claude_cli.py:34` only; `validate.sh` itself has no use for it." The trailing "only" contradicts the preceding sentence naming `consult.sh:24`; optionally fold `consult.sh:24` into that list during execution (no plan re-review needed).

**VERDICT:** PASS
**Basis:** All Round 1 findings (B1, S1, N1) are resolved and verified against the live codebase (`utils/py/gate_env.py`, `utils/py/marathon_drive.py`, `relay-automation/gate-env.sh`, and the GH-441/GH-307/GH-217/GH-346 test suites), all ten issue suites and four registry/cap suites exist as named, no hidden source-text pins conflict with the planned edits, and all four Definition of Done criteria are met without adding new tests (GH-831).

relay closed (Approved), no further turn needed


### Attestation · relay-drive — 2026-12-01T05:49:15Z
task: RELAY-gh1734-plan-qa
reviewer: agy
status: Approved
reviewed-head: 7732fe51e2a638cd2cd32567cca03ebb3e39c541
added-range: 25702+4166
added-sha256: a0d9b7ff4c95196e894bcc9b2a09df6476d688e508ea965a1634f5b05407c9a1
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
