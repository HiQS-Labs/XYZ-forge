# RELAY · GH1880 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-08.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 1 / 4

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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
