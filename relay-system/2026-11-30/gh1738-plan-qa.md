# RELAY · GH-1738 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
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
6. **Manual relay: commit only the relay file** (`relay(gh1738-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: the plan is grounded in the real paths, covers the requirements of issue
  https://github.com/HiQS-Labs/XYZ-forge/issues/1738 (Tier 0 script, Tier 1 Haiku, Tier 2 close +
  summary issue, guards), extends rather than duplicates existing skills, and its acceptance checks
  would visibly reject an unfixed or empty-evidence result.

## Review packet (from the Producer)

Operational envelope: a local developer CLI skill in XYZ-forge. Grade against the stated requirements,
commensurate complexity (the Tier 0 script is meant to stay around 100 lines, stdlib Python plus `gh`
and `git`) and the repo's own rules: AGENTS.md "No new tests" (GH-831; a new test file or registry entry
is a finding, verification is existing suites or manual checks under `TESTS-RESULTS/`), the North Star
in GUIDING-PRINCIPLES.md (extend what exists, DRY), `skills/README.md` "Mode before skill" (GH-1299) and
the tier folder contract. Challenge unneeded machinery; do not request speculative layers.

Operator decisions, already made (do not reopen without concrete evidence): (1) standalone skill, not a
mode of merge-cleanup; (2) the strong-model tier closes issues directly, each with an evidence comment,
only after reading the code on the base branch, only at high or medium confidence. Out of scope: PR
template changes and wording changes to `Closes`/`Refs` in other skills (follow-ups only).

Real-run evidence the plan cites: https://github.com/BinoidCBD/LTVera-Pandas/issues/1342 (you may not
have network; treat the plan's summary of it as the claim).

**Step 1 — paraphrase first (GH-1414).** Before reading anything except the artifact, write under
`**What this proposes**` 2-5 sentences, under `**How the existing system works, per this document**`
2-5 sentences, and under `**What it is not**` a short list grounded in the plan's sections (label
inference; do not invent non-goals). Then read the source paths below and write a clearly labelled
**Source-backed assessment**; flag any mismatch between the two.

Read: the artifact; `skills/README.md`; `skills/1-hourly/kickstart/scripts/build_queue.py` (regexes
near lines 110-125 and 250-275); `skills/2-daily/pr-minder/SKILL.md`; `skills/2-daily/prs-backfill/SKILL.md`;
`skills/2-daily/merge-cleanup/SKILL.md` (only to check the "mode before skill" claim); `AGENTS.md`;
`PROJECT/PDDA.md` "GitHub issue intake" (closing-at-merge decision 4, completion sweep); `utils/ci-route.sh`
(how a new non-core skill and its `scripts/*.py` route).

Questions (cite file:line):
1. Are the plan's claims about the existing skills and the tier folder grounded in those paths? Is
   `skills/3-weekly/` the right tier, and is the "mode before skill" table accurate?
2. Is any requirement of #1738 missing from the plan (signals, buckets, guards, idempotency, summary
   issue)? Is the plan's deviation on idempotency (no comment on kept issues, rerun re-judges them)
   acceptable, and is the handling of umbrella/tracker issues (hard-keep words vs tracker-done routing
   to T1) consistent with the issue's "never close umbrella/ledger/ballot issues automatically" guard?
3. Does closing directly at Tier 2 conflict with PDDA decision 4 / the completion sweep or any repo
   rule? Is `--reason completed` right for the sweep's `stateReason` handling?
4. For each acceptance check: what prevents an unfixed or empty-evidence result from being reported as
   delivered, and where is the observed rejection (the red control)? Is the smoke plan against
   BinoidCBD/LTVera-Pandas read-only and sufficient for a main path plus one adjacent path? Will a
   failed `gh` read exit nonzero instead of printing zero candidates?
5. Is the Tier 0 design (matching rules, bucket precedence, `--only` pre-close guard, `truncated`
   flag, no fetch) correct and commensurate? Anything that over-matches or under-matches in a way that
   could lead to a wrong close? Anything overbuilt?
6. Does `utils/ci-route.sh` route the planned diff (SKILL.md, `scripts/stale_issues.py`, ARCHITECTURE.md
   row, plan doc, `TESTS-RESULTS/`) to the docs gate, or does the `.py` change the gate? Any GH-777
   inventory ratchet or other repo gate the plan misses?
7. Is the plan surgical and DRY? Flag duplicate subsystems, missing reuse, or unneeded machinery.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
