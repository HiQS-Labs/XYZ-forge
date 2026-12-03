# RELAY · GH-1790 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1790-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`
- Reviewer: codex   ·   Producer: author
- Started: 2026-12-02
- Issue & scope: https://github.com/HiQS-Labs/XYZ-forge/issues/1790 (verify Form 2 closure premise — one driven smoke with a headless Producer running a Clone probe across three clone placements under default flags; zero changes to code, skills, tests, flags, or containment; zero new test suites per GH-831).
- Operational envelope: Grade strictly against the stated requirements in #1790, commensurate complexity (this is a diagnostic manual smoke recording observed runtime behavior, not a runtime or protocol change), and XYZ-forge's stated threat model (GH-564 disposable full clones, GH-831 no new tests, privacy/security scan clean). Do not demand protocol workarounds, new test suites, or changes to containment/flags/scaffold.
- Source files to verify against: `relay-automation/new-relay.sh`, `relay-automation/relay-turn-lib.sh`, `utils/py/codex-turn.py`, `utils/py/agy-turn.py`, `utils/py/relay_drive.py`, `skills/1-hourly/start-task/SKILL.md`, `TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl`, `TESTS-RESULTS/2026-11-23+GH-1587/layer-b2-smoke-relay-transcript.md`, `RELEASES-DB-FAQS.md`, `LESSONS-LEARNED.md`.
- Definition of Done:
  1. Every requirement and non-goal in #1790 (including its Consult dispositions comment) is accurately captured in `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`, with zero code/skill/test/flag/containment changes planned.
  2. The experimental protocol actually tests `producer_driven: true` via `relay-drive.sh` under default flags on both `codex-turn.sh` (required, sandboxed) and `agy-turn.sh` (secondary, unsandboxed), covering both the unaltered `verbatim` scaffold baseline and all three clone placements (`worktree-relay-scratch`, `tmpdir-sibling`, `harness-clone-sibling`) in isolated disposable sibling clones.
  3. The classification contract cleanly separates `stage_reached` (`dispatched`, `probe-read`, `clone-created`, `probe-executed` gated on `clone_created: true`), single-run `outcome` vs lane roll-up `outcome` (all five values from #1790), single-turn `relay-drive.sh` stop shapes, and in-worktree fallbacks, so an unexecuted or non-cloned probe cannot be misreported as `probe-executed`.
  4. Grounded recon (line anchors verified at `origin/development@608f3cb86`), red control for the offline TOCTOU fixture, clone identity bracketing, privacy/security-scan sanitization, rating rationale (`70/60/50/85`), and stop-on-refusal follow-up comment contract are sound and internally consistent.
- Questions for Reviewer (Codex):
  1. **Paraphrase-first (GH-1414):** Before reading supplementary source files or the issue, write 2–5 sentences each under **What this proposes**, **How the existing system works, per this document**, and **What it's not** grounded only in `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`. Then switch to source-backed validation against the repo files and #1790.
  2. Are all cited source paths, line anchors, driver/shim flags, and single-turn stop shapes accurate at `608f3cb86`?
  3. Does the verbatim + 3-placement matrix (with `codex-turn.sh` and `agy-turn.sh` in separate disposable sibling clones) genuinely isolate instruction-policy refusal (`refused-policy`), OS sandbox denial (`refused-sandbox`), and clone-placement boundaries without distorting default `relay-drive.sh` behavior?
  4. Is the classification contract (`stage_reached`, `clone_created`, `ran_in_worktree_without_clone`, per-run vs lane roll-up `outcome`, `after_fix_sync`, `inconclusive` retry-once) airtight — or is there any concrete runtime case it would misclassify?
  5. What prevents an unchanged/non-driven run or decorative fixture from passing acceptance? Are the offline fixture red control, `producer_driven: true` proof, identity bracket, and privacy/security-scan checks sufficient?
  6. Is the persisted rating (`pri 70 / sev 60 / appeal 50 / effort 85`) grounded in the recurrence/consequence evidence and consistent with `RELEASES-DB-FAQS.md`?
  7. End your review block with `swept file: yes` (or `no`), `VERDICT: PASS` (with `STATUS: Approved` and `NEXT: done` if ready) or `VERDICT: FAIL` (with `STATUS: Open` and `NEXT: Producer`), and a non-empty `Basis:` line.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
