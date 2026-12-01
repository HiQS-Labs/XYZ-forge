# RELAY · GH-1742 final QA (/anti-stall router skill)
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
6. **Manual relay: commit only the relay file** (`relay(gh1742-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file skills/1-hourly/anti-stall/SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: every acceptance item of issue #1742 section 4 is met by the committed change, the text matches
  the plan approved in plan QA, and the recorded checks substantiate the claims. Graded against commensurate complexity.

### What to review
The committed implementation on this branch, `git diff 4065b33e9..HEAD` (base is `development` at `4065b33e9`):
- the new skill (the artifact above; its repository path is skills/1-hourly/anti-stall/SKILL.md) and the one added
  row in ARCHITECTURE.md;
- the plan and its per-issue acceptance map, PROJECT/2-WORKING/GH-1742-ANTI-STALL-SKILL.md, approved in the plan QA
  thread next to this file (gh1742-plan-qa.md, three rounds, attested Approved);
- the approved scope, gh1742-requirements.md next to this file (verbatim issue #1742 body and first comment);
- the evidence folder TESTS-RESULTS/2026-11-30+GH-1742 (SUMMARY.md, manual-checks.log, replay.md, its two replay logs,
  smoke-run.log, provenance.jsonl);
- the owners the skill points to: the unstuck, triangulate, handsfree, sanity-check and kickstart skills under
  skills/1-hourly, the workhorse, todo-list, laser-focus and flywheel skills under skills/2-daily,
  utils/py/gate_receipt.py (`manual_attempt_start`, `attempt-start`) and the "Commit to the QUEUE" rail in AGENTS.md.

### Operational envelope
A single-maintainer repo whose agents act under one account. The deliverable is one instruction-only markdown skill
(134 lines) plus one index row: no code, no script, no new suite or registry entry (AGENTS.md "No new tests", GH-831).
Grade against #1742's stated scope and commensurate complexity; do not ask for a new tool, script, test, tripwire or
state file. A wording-only finding is `[Nit]`. You may run narrow read-only probes; do not run `validate.sh` or
`test/*.sh` here (the Producer ran the two existing suites in a disposable full clone; see manual-checks.log).

### Questions
1. **Issue satisfied.** Is each acceptance item of issue #1742 section 4 met? Cite the skill line or evidence line for
   each, or the gap.
2. **Plan fidelity.** Does the skill text match the approved plan's route map and R1-R8, including the round 1-3
   dispositions (time limit vs attempt cap, killed-job branch, unconditional repeated-red stop, owner continuation rule,
   one branch rule for scope creep, the "none" exit)? Name any drift.
3. **No duplication, no new authority.** Does the skill restate a rule its owner could later change (Kickstart,
   Flywheel, `/unstuck`, `/triangulate`, the reservation), or state an owner's rule incorrectly? Does any sentence let
   the skill raise a cap, pass an override flag, bypass the push gate, or grant a permission? Cite `file:line` on both sides.
4. **One route.** Reading only the skill, does each of the eight replay cases land on exactly one move, and is there a
   concrete stall that fits two rows with no tie-break, or none? Is the precedence red control (replay-red-control.log) real?
5. **Evidence honesty.** Do the checks in SUMMARY.md observe what they claim, would each reject an unchanged or unfixed
   candidate, and is anything reported as verified that was only read? Is the "expected values fixed first" claim in
   replay.md supported by the commit order (`345646c71` plan, `f992adfee` skill)?
6. **Scope and hygiene.** Any new test file, registry entry, script or publish-manifest change in the diff (each would be
   a finding)? Any machine path, credential or personal data in the committed evidence? Is the persisted rating
   (`rated 60/40/50/85`) still consistent with the evidence? House style: frontmatter shape and link forms consistent
   with the unstuck and triangulate skills?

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
