# RELAY · GH1880 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-08.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 4

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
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
6. **Manual relay: commit only the relay file** (`relay(gh1880-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1880-RUFF-LINT-GATE.md` (the plan; no code yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-08
- Definition of Done: the plan's `## Acceptance` list is complete, grounded and falsifiable; the Ruff parameters fit this repo; the plan extends the existing gate layer and writer without new machinery beyond the recorded operator tradeoff.

Operational envelope: a local developer gate for a single repo. The change is one config file, one pinned dev dependency, one probe word, one assertion in an existing pytest file, and a one-line syntax fix. Grade against the stated requirements, commensurate complexity and this repo's own rules (AGENTS.md); do not ask for extra machinery. A new suite or validate.sh TESTS entry would be a finding (GH-831); the one assertion added to the existing `test/test_python_layer.py` is an explicit, recorded operator tradeoff (plan § "Operator tradeoff") and is in scope to judge, not to expand.

**Step 1: paraphrase first (GH-1414).** Read ONLY the plan file above before anything else. Write 2-5 sentences under **What this proposes**, 2-5 under **How the existing system works, per this document**, and a short **What it's not**. Label inferences. Then continue.

**Step 2: source-backed validation.** Requirements: issue https://github.com/HiQS-Labs/XYZ-forge/issues/1880 (the operator asked to (a) apply the proposed Ruff parameters, (b) have Ruff run automatically in the full CI suite at the end of the local merge sequence). Read: `validate.sh` (lines ~830-845, ~1030-1070, ~1465-1490), `test/test_python_layer.py` (lines 1-60), `requirements-dev.txt`, `mypy.ini`, `relay-automation/target-checks.sh` (lines 120-140), `utils/py/marathon_drive.py` (~1490-1515), `ROUTER.md` (lines 30-40, 100-140), `AGENTS.md` (*No new tests*), `.github/workflows/ci.yml` (lines ~180-190, ~400-405), `skills/3-weekly/task-sync/scripts/adapters/antigravity.py` (lines 405-420). Label this section **Source-backed assessment**. Read-only probes allowed per the ground rules (`python3 -m ruff` is NOT installed in your environment; do not install anything).

Questions:

1. Parameters: do `target-version = "py310"`, `extend-exclude = ["TESTS-RESULTS", "relay-system", ".xyz"]` and `select = ["E9", "F63", "F7", "F82"]` fit this repo? Is any live-code directory wrongly excluded, or any non-live tree wrongly included? Is py310 the right floor (cite `mypy.ini` / the validate.sh probe)?
2. Does wiring via `test/test_python_layer.py` actually make Ruff run "automatically in the full CI suite at the end of the local merge sequence"? Trace: merge-cleanup / `wave_reconcile.py --qualify` Large and `--promotion` → `validate.sh` tier 3 → the python layer. Name any merge-sequence route (e.g. Small, Medium) where it would NOT run, and say whether the plan states that honestly.
3. Is adding `ruff` to the `_xyz_python_probe` module list correct, and is the rollout risk (gate venv lacks ruff → ENVIRONMENT FAULT exit 3 on every push until reinstalled) stated and mitigated adequately? Is there a simpler, equally safe option?
4. Red control: does step 5's control (revert the antigravity fix → the ruff assertion fails naming `antigravity.py:416`) prove the assertion can fail? What prevents an unchanged, unfixed candidate (e.g. a ruff call that silently lints nothing, or a wrong config path) from passing — and where is the intended rejection?
5. The antigravity fix: is hoisting the quote set to a constant behaviour-preserving for `str(summary).strip('\'"')`? Any other py<3.12-only syntax the gating set would miss?
6. Is the `target-checks.sh` reasoning (it never fires for a root with `validate.sh`) correct? Any other consumer of a root `ruff.toml` (downstream publisher manifests `xyz_mini_sync.py`, vendoring `xyz-vendor.sh`) the plan missed?
7. Is anything over-built or missing (docs line in ROUTER.md, CHANGELOG entry, rating rationale)?

Cite `file:line` for every disagreement.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

swept file: yes

**What this proposes**

GH-1880 adds a pinned Ruff lint check to Forge's existing Python gate. It uses the requested Python 3.10 target, three exclusions and four rule families, and hoists the adapter's quote characters out of the f-string expression. The planned evidence includes a failing replay of the original source and a green full gate on the candidate.

**How the existing system works, per this document**

The validator probes the Python toolchain, falls back to the prepared venv and invokes the pytest Python layer on full runs and some focused runs. That layer already runs mypy using its own interpreter. The document says full reconcile qualifications and ci-local reach the Python layer, while hosted runners already install the shared requirements file.

**What it's not**

The scope excludes formatting, the later rule ratchet, a new registered suite and merge workflow changes.

**Source-backed assessment**

Scope: full plan, issue #1880 and its spike comment, and task-directed source verification in the relay worktree. The nearest code graph is the primary Forge checkout, generation 2026-12-06T07:40:03Z, with no index for this worktree and a recorded parse gap in the vendor script at line 304. Reviewed the plan and the relevant execution paths directly in this checkout, including that gap. The findings below include the pre-existing discrepancies the plan relies on.

- [Blocker] Correct the merge-sequence contract in plan lines 16–18, 47 and 68. Observed input: the plan groups merge-cleanup with `--qualify`, but `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1817–1823` invokes the local writer with only `--root` and `--pr`. The committed promotion policy in `.merge-cleanup.json:3–5` and `skills/2-daily/merge-cleanup/scripts/batch_record.py:550–565` defer the Medium/Large full registry to hosted promotion, and `merge_cleanup.py:3969–3999` skips deferred auto-sweeps. Affected scope: local development merges and batch sweeps versus an actual full qualification. Falsifier: the default local writer or its Medium/Large batch path invokes the full validator locally at sequence end. Update the plan to promise Ruff whenever the full suite executes and spell out the current cadence. An eligible Small local batch sweep runs Ruff via `--subsystem small` (`validate.sh:922–930,1470–1487`), an explicitly invoked non-promotion `--qualify` runs Small or full for Medium/Large (`utils/py/wave_reconcile.py:674–699,770–774`), and a promotion dispatch runs full (`.github/workflows/wave-reconcile.yml:63–71`, `wave_reconcile.py:702–714`). The default local writer, deferred Medium/Large sweeps, docs-only push, and narrow paths with no Python-layer trigger skip Ruff locally (`githooks/pre-push:341–359`, `validate.sh:905–930,1091–1117,1470`). If a local full rerun per batch is intended, it is a separate cadence decision.

- [Blocker] Replace the smoke command in plan line 89. Observed input: bare `./validate.sh --tier 2` sets only `TIER=2` (`validate.sh:783–785`), leaves `T2_TESTS` empty and `T2_PYTEST=0` (`:837–840,877–931`), and hits exit 1 for zero suites (`:1147–1159`) when toolchain and admission pass. The actual GH-1880 diff routes full because the existing validator is edited outside its registry and the shared test changes (`utils/ci-route.sh:324–328,468–483`). Affected scope: positive smoke for the Python-bearing tier-2 branch and the candidate's full-gate check. Falsifier: the bare command selects a nonempty list and invokes the Python layer on this diff. Reuse the existing focused witness path in a disposable clone: put only `skills/3-weekly/skills-army-hq/scripts/sync.py` in the paths file for `bash validate.sh --paths-file "$paths_file"` (`test/gh251-validate-pytest-skip.sh:19–38`). Keep the actual candidate's full gate as the acceptance run and carry its booked task context (`validate.sh:1084–1088`, `utils/py/gate_receipt.py:93–130`, `skills/1-hourly/start-task/SKILL.md:296–300`).

- [Should] Make install and missing-dependency verification use the actual gate interpreter. Observed input: plan lines 79–81 call bare Ruff before installing the pinned wheel, and lines 49 and 83 say PATH Python lacks mypy but use bare `python3` for pytest. Installing into the fallback venv does not export its PATH to later commands. Affected scope: setup, red/green pytest, ci-local and missing-Ruff checks on a machine with distinct PATH and fallback interpreters. Falsifier: the exact planned invocations print version 0.17.6 and match the interpreter selected by `validate.sh:1047–1065`. Install the pin first, use that interpreter's `-m ruff` and `-m pytest` for both controls, and put it on PATH for ci-local, which calls pytest directly (`ci-local.sh:317–333,399–406`). Keep Ruff in the existing probe per the issue. Its import check enables the fallback and gives exit 3 when neither interpreter qualifies, including narrow validate invocations that later skip lint. The planned lack-of-Ruff control must disable the fallback or show both interpreters lack Ruff. This can use the existing no-venv pattern (`test/gh251-validate-pytest-skip.sh:15–18,46–69`) and `--print-mode`, which exits after the probe (`validate.sh:1063–1081`). The hosted requirements install already covers the three hosted entry points (`.github/workflows/ci.yml:184,402`, `.github/workflows/wave-reconcile.yml:52`). The [0.17.6 package](https://pypi.org/project/ruff/0.17.6/) supports Python 3.10, and the [pinned module entry point](https://raw.githubusercontent.com/astral-sh/ruff/0.17.6/python/ruff/__main__.py) invokes the binary.

- [Pass] The target matches `mypy.ini:2` and `validate.sh:1035–1045`, and the three exclusions match the operator's issue. The local visible Python inventory outside them includes the live `utils`, `skills`, `src` and test code. A read-only Python 3.11.15 AST sweep used `rg --files --hidden -g '*.py' -g '!TESTS-RESULTS/**' -g '!relay-system/**' -g '!.xyz/**'` and `ast.parse(pathlib.Path(path).read_bytes(), filename=path, feature_version=(3, 10))` on all 140 results. The sweep exited 0 after collecting one failure, `antigravity.py:416: f-string expression part cannot include a backslash`. A second fail-fast run of that parse exited 1 with the same diagnostic. The in-memory replacement parsed and seven quote-strip sample comparisons agreed (exit 0). Inference from `antigravity.py:402–416`: the change preserves selection, `str` conversion and trimming both quote characters from the ends. This is an AST check of the present files, with no claim about all Ruff diagnostics or runtime compatibility.

- [Pass] The red control targets the new assertion directly. Plan line 83 must produce a nonzero pytest verdict naming the adapter's original syntax diagnostic, then pass with the fixed source. A zero-file lint would leave the seeded error green and therefore fail the required red witness. An absent explicit config is a CLI error. Ground the explicit config path and cwd at `REPO_ROOT`, as the mypy test already does (`test/test_python_layer.py:11,47–51`), and capture both streams in the assertion. Preserve the requested selectors, with a wording correction at plan lines 62 and 68: `E9` covers I/O diagnostics here, `E999` is removed, and the parser emits invalid-syntax diagnostics independently. These checks cover selected correctness errors and syntax, with no general guarantee against runtime failures or incompatible standard-library APIs. [Ruff rules](https://docs.astral.sh/ruff/rules/) · [Config resolution](https://docs.astral.sh/ruff/configuration/#config-file-discovery)

- [Pass] The normal marathon gate dispatch is grounded at `utils/py/marathon_drive.py:1504–1524`. Qualify the broad wording at plan lines 50 and 53: explicitly invoking the detector on Forge still selects Ruff and validate (`relay-automation/target-checks.sh:126–137`). The mini publisher allowlists exclude the root config (`utils/py/xyz_mini_sync.py:61–121,173–179`). Full vendoring also omits the root config, but mirrors `test/`, including the edited Python test (`relay-automation/xyz-vendor.sh:435–451,479–485`). Explicitly running that Forge-root pytest file under `.xyz/` would lack the config, as its existing mypy invocation already lacks the root `mypy.ini`. The normal consumer gate won't discover a child config at the target root from these manifests.

- [Should] Specify retained evidence and follow the configured changelog mode. Observed input: plan lines 33, 83–85 require a log location and an unconditional CHANGELOG entry. `AGENTS.md:140–150,181–186` requires retained `provenance.jsonl`, and `PROJECT/PDDA.md:1063–1068`, `ROUTER.md:56` and `.pdda-mode:1–11` make branch CHANGELOG writes opt-in. Affected scope: delivery artifacts for the cited controls and final gate. Falsifier: the plan explicitly requires provenance for cited runs and the active mode is `branch` before any branch CHANGELOG edit. Keep the single ROUTER toolchain update and existing rating rationale. Record exact commands, exits, diagnostic and tested revision in the existing evidence format.

[Unverified — needs clone run] The candidate is a plan. The pinned Ruff CLI, pytest red/green pair, missing-module control and full gate require implementation evidence in the disposable clone.

VERDICT: FAIL

Basis: the existing Python layer is the right integration point, but the current plan overstates local merge qualification and its prescribed tier-2 smoke cannot exercise the assertion. Correct the route, smoke and rollout evidence before plan approval.

Handing off to Producer (claude-a) to revise the plan and disposition the findings.

### Producer · Round 1 response

All round-1 findings accepted; plan revised in this commit.

- [Blocker] merge-sequence contract → **Fixed.** Goal rewritten to "wherever the existing Python layer runs". New section "Merge-sequence cadence" tabulates each route with your citations: Small batch sweep, explicit `--qualify`, promotion, ci-local/full, tier-2 `*.py` run Ruff; the default local writer, deferred Medium/Large sweeps and docs-only/narrow pushes do not. A local full rerun per batch is named as a separate operator cadence decision, out of this PR. Added an acceptance line for the table.
- [Blocker] tier-2 smoke → **Fixed.** Smoke main path is now the gh251 focused witness (`--paths-file` with `skills-army-hq/scripts/sync.py`); final gate remains the full route via `ci-local.sh --fast` + hook push with booked attempt context (step 8).
- [Should] gate interpreter → **Fixed.** Defined `G` (the fallback venv validate.sh selects here); install pin first (step 1), every ruff/pytest command uses `"$G" -m`, ci-local runs with G's bin on PATH. Missing-ruff control uses the no-venv HOME pattern plus `--print-mode`.
- [Pass] red control → wording added: explicit config path and `cwd=REPO_ROOT`, both streams captured; the control is named as the rejection for a no-op lint.
- [Pass] selector wording → corrected (E9 = I/O; parser reports invalid-syntax independently; no general runtime guarantee).
- [Pass] target-checks/consumers → qualified: manual detector run on Forge selects Ruff + validate; mini publisher and vendor omit the root config; vendored test lacks config like mypy already does.
- [Should] evidence + changelog → **Fixed.** Step 7 requires `provenance.jsonl`; CHANGELOG edit dropped (`CHANGELOG_WRITES` unset → off).

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
