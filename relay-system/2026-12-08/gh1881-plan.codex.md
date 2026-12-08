# RELAY · GH1881 plan QA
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
6. **Manual relay: commit only the relay file** (`relay(gh1881-plan.codex): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md` (the plan; no code yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-08
- Definition of Done: the plan's `## Acceptance` list is complete, grounded and falsifiable, its scope is limited to Ruff's safe F401/F541 fixes plus the named exceptions, and every kept or removed import has been checked against real consumers.

Operational envelope: a mechanical cleanup in a local developer gate for a single repo, stacked on GH-1880 (this branch already contains GH-1880's `ruff.toml`, `test_ruff_lint` and pin). The change is one `select` line, Ruff's safe autofix output across 38 files, two `# noqa: F401` lines and two hand removals. Grade against the stated requirements, commensurate complexity and AGENTS.md. Do not ask for extra machinery. A new suite or validate.sh TESTS entry would be a finding (GH-831).

**Step 1: paraphrase first (GH-1414).** Read ONLY the plan file above before anything else. Write 2-5 sentences under **What this proposes**, 2-5 under **How the existing system works, per this document**, and a short **What it's not**. Label any inference. Then continue.

**Step 2: source-backed validation.** Requirements: issue https://github.com/HiQS-Labs/XYZ-forge/issues/1881 and the adjudicated spike at https://github.com/HiQS-Labs/XYZ-forge/issues/1880#issuecomment-7529995919. Read: `ruff.toml`, `test/test_python_layer.py` (the `test_ruff_lint` function), `utils/py/swarm_preflight.py` (lines 1-30, 440-455, 1245-1280), `utils/py/work_connectors/__init__.py` (lines 20-40, 135-150), `utils/py/board_sync.py` (the `from work_connectors import` lines), `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (lines 20-50), `utils/py/gate_receipt.py` (lines 15-30), `AGENTS.md` (*No new tests*). Label this section **Source-backed assessment**. Read-only probes are allowed under the ground rules. `ruff` may not be installed in your environment; do not install anything. `rg` is available for consumer sweeps.

Questions:

1. Scope: does the plan restrict the diff to Ruff's safe F401/F541 fixes plus the four named exceptions? Is the acceptance check "re-run `ruff check --fix` on the base and diff against the commit; only the two named files differ" a sound way to prove that? What would let an unscoped hand edit slip through?
2. Consumer safety: pick at least five F401 removals (including `merge_cleanup.py`'s `DEFAULT_NEVER_DELETE` / `resolve_canonical_issue` and `gate_receipt.py`'s `archive_lane_attempts`). Run an independent `rg` sweep (Python heredocs inside `test/*.sh` included) for anything that reaches the name through the importing module. Is the plan's "zero external consumers" claim right?
3. `swarm_preflight.py:18-26`: is keeping both `try` and `except ImportError` imports identical with `# noqa: F401` the right call, compared with removing the two dead names from both lines? Is either option behaviour-changing for the fallback path?
4. `work_connectors/__init__.py`: is deleting the unused `typing` line and `_has_column` safe, given that it is a package `__init__` (re-export risk) and has no `__all__`?
5. F541: is every fix purely the `f` prefix removal, including `rf'…'` → `r'…'`? Is there a case where a literal `{`/`}` would change meaning when the `f` is dropped?
6. Red control: does reintroducing one unused import and watching `test_ruff_lint` fail prove the widened gate rejects F401? Should there also be an F541 control, or is one enough given the single `select` line?
7. Is anything over-built or missing (smoke paths, provenance, the stacked-PR retarget note)?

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
