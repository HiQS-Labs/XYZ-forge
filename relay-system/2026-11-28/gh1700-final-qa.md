# RELAY · GH-1700 final QA: spike evidence
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-28.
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
6. **Manual relay: commit only the relay file** (`relay(gh1700-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Review brief (round 1)

**Goal.** Final QA of an evidence-only lane for GH-1700. The lane makes no runtime change. It commits the evidence of two calibration steps, a working doc, and a roadmap row.

**Operational envelope.** A local developer CLI repository. No new suite, gate or Bash script (GH-831, GH-551). Machinery must stay commensurate: these are evidence scripts and receipts, not product code. Grade against the issue's own acceptance (section 4 of #1700, copied into `PROJECT/2-WORKING/GH-1700-MORNING-ROUTER-SPIKE.md`).

**Read, in this order.**

- `TESTS-RESULTS/2026-11-28+GH-1700/SUMMARY.md` (the entry point) and `manual-check.md`
- `step3a.py` with `step3a.md`; `score3b.py` with `score3b.md`; `step3b.py` with `step3b-as-run.diff`
- `PROJECT/2-WORKING/GH-1700-MORNING-ROUTER-SPIKE.md`
- The diff against `origin/development`: `git diff origin/development...HEAD --stat`

**Paraphrase first (GH-1414).** Before reading anything else, write 2 to 5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not**. Then read the files and answer:

1. **Arithmetic.** Does every number in `SUMMARY.md` and in the working doc follow from the receipts (`step3a.json`, `step3b-run-1.receipt.json`, `score3b.md`)? Name any that does not.
2. **Gates.** Does `score3b.py` apply G1, G3, G4 and G5 as the issue freezes them? In particular, is "flagged in both repeats" a fair reading of G1, and is the two-way G4 report honest?
3. **The author's own error.** The model request carried one predicate the issue never asked for, and its refusals fail G4 by the letter. Is that disclosed plainly enough, and is the decision not to re-run sound, given that G1 and G3 fail regardless?
4. **Labels never used as input.** Could any script in the folder have read the labels before scoring? Cite the line that keeps them apart, or the line that does not.
5. **Red controls.** Does each of the four controls in `step3a.py`, and the scorer control in `manual-check.md` (M4), have the power to fail? Is any of them decorative?
6. **Privacy.** Do the committed files carry a key, a machine path, a private repository name, a login or a personal name? One public issue title contains a personal name; it must not appear.
7. **Decision.** The lane proposes "close with evidence". Does that follow from the issue's result table? Is the post-hoc "union" observation labelled as a hypothesis and not as a result?
8. **Scope.** Is there any new test file, `validate.sh` entry, Bash script under `utils/` or `relay-automation/`, or unrelated change in the diff? Any machine-specific path in the working doc?

Tag each finding `[Blocker]`, `[Should]`, `[Nit]` or `[Pass]` with a `file:line` citation. A finding that asks for a behaviour change needs `Observed input:`, `Affected scope:` and `Falsifier:` lines. End with `STATUS: Approved` or `STATUS: Changes requested`, and one `CONFIDENCE:` line.

## Setup
- Artifact under review: **.relay-artifacts/SUMMARY.md** — the read-only path that
  `relay-drive.sh --artifact-file TESTS-RESULTS/2026-11-28+GH-1700/SUMMARY.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-28
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
