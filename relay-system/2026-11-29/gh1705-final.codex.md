# RELAY · GH-1705 final documentation QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-29.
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
6. **Manual relay: commit only the relay file** (`relay(gh1705-final): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: skills/3-weekly/skills-army-hq/SKILL.md and references/recovery.md; plan PROJECT/2-WORKING/GH-1705-RECEIPT-REPAIR-DOCS.md; evidence TESTS-RESULTS/2026-11-29+GH-1705/
- Reviewer: codex   ·   Producer: author
- Started: 2026-11-29
- Definition of Done: Correct the obsolete no-supported-repair claim using the existing CLI; preserve snapshot permission semantics and operator authorization; documentation-only change with truthful evidence.

## Review questions and envelope

Local developer CLI documentation hotfix, no runtime change, no new test or gate.
Read the two changed documentation files completely and inspect the update branch,
source_record, snapshot and transact in scripts/intake.py. Compare to origin/development.
Grade commensurate complexity and the stated requirements, no speculative machinery.

1. Does the existing writer perform the documented receipt-only operation for a stale digest? Does the evidence distinguish repair, unchanged rerun and permission-mismatch COPY?
2. Are preview/apply argument order, root/source boundaries, preserved prerequisites, no copy/backup/Pulse commit claims accurate?
3. Does the text preserve source verification and approval boundaries without making a byte-only comparison sufficient?
4. Is the task rating supported and the plan QA skip justified for this local documentation correction? No new tests permitted. Identify any contradiction in existing related guidance.
5. What rejects the unchanged unfixed artifact? Base SKILL.md's false no-supported-repair statement conflicts with the recorded successful CLI operation. Final qualification will follow approval; do not demand gate results that have not yet run.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

VERDICT: PASS
Basis: Ship this bounded documentation correction. The existing writer supports the documented repair; source verification, snapshot permission semantics and scoped operator authorization remain intact. Approval covers documentation QA, not final qualification or deployment.
swept file: yes

- [Pass] Read both documentation files completely, including existing recovery/migration guidance. `skills/3-weekly/skills-army-hq/scripts/intake.py:800-827` checks name/source identity and non-overlap, distinguishes RECORD from COPY, returns Unchanged only for matching recorded source/digest, and preserves prerequisites. `intake.py:618-626` uses the existing transaction; `intake.py:864-866` excludes receipt-only updates from the commit path. This supports `references/recovery.md:20-33` (paths relative to `skills/3-weekly/skills-army-hq/`).
- [Pass] Permission semantics and approval boundaries are preserved: `scripts/intake.py:147-199` hashes modes, entries, bytes and link targets; `references/recovery.md:35-42` rejects byte-only sufficiency and requires separate authorization for COPY. `SKILL.md:40-43` still requires source repository, branch, clean state, intended revision and whole-folder verification; `SKILL.md:170-176` retains normal-operation authorization and explicit exceptions.
- [Pass] Seeded evidence, rather than a new execution this turn: `TESTS-RESULTS/2026-11-29+GH-1705/smoke.md` records valid stale-digest repair, unchanged payload/backup inventory, Unchanged rerun, and mode-0600 COPY control; `smoke.json` and `provenance.jsonl` retain the result and candidate identity. The invalid initial digest is disclosed. The recorded base false “no supported” claim is contradicted by that successful existing CLI operation; no new decision gate needs a red control.
- [Pass] `PROJECT/2-WORKING/GH-1705-RECEIPT-REPAIR-DOCS.md` explicitly bounds the change to documentation, records rating rationale and unknown recurrence, and justifies skipping plan QA for an existing local writer while requiring final QA. That is proportionate; no new tests or machinery are warranted.
- [Nit] Existing broad summaries still describe all updates as copying/committing (`SKILL.md:72-74,87-88`) and creating backups (`references/recovery.md`, “Updates and removals create verified ... archives”). Optionally qualify these as payload-changing updates, with a pointer to receipt-only repair. The new specific recipe clearly states the exception, so this does not block approval. No other pre-existing defect found in the two-file sweep.

Limits: no Git command, runtime fixture, suite or phase gate executed. The user forbids Git here, so origin/development comparison was not independently performed; the base contrast relies on seeded evidence. No configured post-turn gate is assumed. Final qualification remains the Producer's delivery work.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-11-29T08:15:36Z
task: RELAY-gh1705-final
reviewer: codex
status: Approved
reviewed-head: a39f9d5a2d88627e871b4056eb82e8576254705a
added-range: 9322+2945
added-sha256: fea9f19bd264d027f2184f170809154b80823b772dfec045923e9eddcd724bd8
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
