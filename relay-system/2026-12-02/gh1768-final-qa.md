# RELAY · GH-1768 final QA: Flywheel handoff seam (Kickstart Step 4b, flywheel R9 scope, build_queue --handoff-only)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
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
6. **Manual relay: commit only the relay file** (`relay(gh1768-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: skills/1-hourly/kickstart/SKILL.md
- Change under review: everything in `git diff 78d3a3dec..HEAD` (base commit 78d3a3dec on development):
  the Kickstart SKILL.md above, `skills/2-daily/flywheel/SKILL.md`,
  `skills/1-hourly/kickstart/scripts/build_queue.py`, `PROJECT/2-WORKING/GH-1768-FLYWHEEL-HANDOFF-SEAM.md`,
  `TESTS-RESULTS/2026-12-02+GH-1768/` (and `releases.*` for the roadmap row only). Sweep the whole of the three
  skill/script files, not just the diff.
- Source of the requirement (read live with `gh issue view 1768 --repo HiQS-Labs/XYZ-forge` and
  `gh issue view 1328 --repo HiQS-Labs/XYZ-forge` if available; otherwise use the summary below): the operator
  ACCEPTED #1768 and #1328 R9 on 2026-12-02. R9: "A Flywheel run on a live repository delivers viable PRs and a
  handoff manifest, then stops; posting the handback is terminal. It does not land, build or compute a merge
  sequence, merge the base into a handed-off PR branch after the handback read, or request approval again
  because the base moved. Base movement after the handback is not a defect and spends no R2 round. One refresh
  to the current base per PR per run is allowed before the handback read. ... R8's write-class list drops
  `merge` for runs under R9."
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-02
- Definition of Done (the #1768 "Skills and generator" checklist, nothing more):
  1. Kickstart new **Step 4b. Handback and handoff manifest** before the Step 5 checkpoint: manifest template,
     V1-V6 as in #1768 S2, run-level invariants, the `BASELINE:` mirror line written before the Step 5
     checkpoint, the one-refresh-per-PR rule (only on DIRTY/CONFLICTING, merge never rebase, before final-head
     CI and review, no second refresh), terminal rule S3.
  2. Kickstart **Step 6** scope banner "reference for the receiving side and the controlled landing test; a
     Flywheel run on a live repo does not execute it (#1328 R9)", with 6.1-6.4 unchanged.
  3. Kickstart **8.6**: after the handback is posted, a resume only re-reads (`check-amendments`,
     `kickstart_status.py --record <run record> --skip-prs`) and checks the terminal state before any dispatch.
  4. One scoping sentence each in KS-08, KS-09, KS-10, KS-11a/b, Parent steps 2 and 8, Child steps 5-6, the
     section 6 intro and the Step 1 `LANDING_CLONE:` note (it still holds the Jog primary;
     `validate --require-landing-clone` needs it). **Step numbers stay stable** (prose cites 6.2/6.3/8.1/8.2).
     The warning not to write the literal `MERGED` in a progress log is kept.
  5. Flywheel step 6 and the "open PR is not completion" clause scoped to R9 for live-repo runs.
  6. `build_queue.py` generated text: the immediate fix (Kickstart Step 2: strike the merge grant and merge
     verbs for live-repo runs) and a small durable handoff-only mode replacing the merge grant and
     "Wait for review, then merge."; default output unchanged; no new test file (AGENTS.md GH-831).
  7. Smallest sufficient edits: no new script, schema, event type or test suite. No contradiction between the
     new text and existing Kickstart/Flywheel text that a live-repo run would follow.
  8. Evidence in `TESTS-RESULTS/2026-12-02+GH-1768/` is truthful: claims there match what the code does.
- Coordination: open PR #1765 adds one sentence at the end of Kickstart section 6 Step 2 item 2 and edits
  `build_queue.py` `render()` line 371, argparse after `--repo-root`, and the replay command; this change
  deliberately avoids those lines. Not in scope to review #1765.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
