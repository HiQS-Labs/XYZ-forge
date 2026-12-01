# RELAY · GH-1742 plan QA (/anti-stall router skill)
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
6. **Manual relay: commit only the relay file** (`relay(gh1742-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1742-ANTI-STALL-SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: the plan is grounded, complete against issue #1742's approved scope (sections 3 and 4 plus the
  consult dispositions), surgical, and its acceptance checks can fail. Graded against commensurate complexity.

### Paraphrase first (GH-1414), before reading anything else
Read ONLY the plan above. Before opening the requirements file, source files or the diff, write 2-5 sentences each under
**What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** where a
consequential expectation could be mistaken. Ground exclusions in the plan's sections and label inference. Then read the
requirements and sources below and give a separate, source-backed assessment.

### Requirements and sources (read after the paraphrase)
- Approved scope: the requirements copy in this folder, file name gh1742-requirements.md under relay-system/2026-11-30
  (verbatim issue #1742 body and its first comment with the Codex + Agy consult dispositions). The operator's decisions
  recorded there are settled: a new thin router skill (not an extension of `/unstuck`), and `/laser-focus` for scope creep.
- Skills the router points to (read the cited parts, they are the owners of the rules): the `unstuck` and `triangulate`
  skills under skills/1-hourly (house style, frontmatter shape, trigger phrases; triangulate Step 0a/0b), the `kickstart`
  skill section 6 Steps 7 and 8, the `flywheel` skill paragraphs "Wait on the result that can unlock work" and
  "Accounting belongs to the operation's owner", `manual_attempt_start` and the `attempt-start` action in
  utils/py/gate_receipt.py, and the "Commit to the QUEUE" rail in AGENTS.md.
- Repo rules that bound the change: AGENTS.md "No new tests" (GH-831), skills/README.md "The contract" (Skills Index row,
  "Mode before skill"), and the docs classification in utils/ci-route.sh (`is_docs_surface`).

### Operational envelope
A single-maintainer repo whose agents act under one account. The deliverable is one instruction-only markdown skill under
150 lines plus one index row: no code, no script, no new suite or registry entry. Grade against #1742's stated scope and
commensurate complexity; do not ask for a new tool, script, test, tripwire or state file. A wording-only finding is `[Nit]`.
No production code is written until this plan is approved, so there is no skill text to review yet: review the plan.

### Questions
1. **Grounding.** Are the plan's claims about the existing skills and contracts true at the cited paths (what `/unstuck`
   lacks, triangulate's Step 0 exit, Kickstart section 6 Steps 7 and 8, Flywheel's wait and accounting paragraphs,
   `LANE_MAX_ATTEMPTS` read at booking, the AGENTS.md override rail)? Cite `file:line` where a claim is wrong.
2. **Completeness.** Is any requirement of issue #1742 sections 3 and 4, or any accepted consult disposition (rows 1-10),
   missing from the plan's R1-R8 table, route map or implementation list?
3. **One route.** Does the precedence order plus the route map give exactly one move for each of the five Run D stalls and
   for a stall that fits two classes? Name a concrete stall that would fit two routes or none.
4. **Authority.** Does any planned route let the skill itself raise a cap, pass an override flag, bypass a gate, or
   redefine a rule that Kickstart, Flywheel, `/unstuck` or the reservation owner already owns?
5. **Acceptance honesty.** For each check in the implementation list (steps 3-7): what artifact or behaviour does it
   observe, would it reject an unchanged or unfixed candidate, and is its red control real? In particular, is the manual
   replay (step 6) able to fail, and does the plan's claim that test/path-integrity.sh cannot witness the new links hold?
6. **Scope and rating.** Flag over-engineering, a duplicate subsystem or anything missing. Is the rating
   (`rated 60/40/50/85`) grounded, the recurrence claim supported, and appeal neutral?

Add exactly one block headed `### Reviewer · Round 1`. Include a literal `swept file: yes` or `swept file: no` line.
End it with exactly:

    VERDICT: PASS
    Basis: <one line naming what the verdict rests on>

(or `VERDICT: FAIL` with findings).

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
