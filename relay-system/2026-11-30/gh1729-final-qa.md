# RELAY · GH-1729 final QA (checkout-retirement contract)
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
6. **Manual relay: commit only the relay file** (`relay(gh1729-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1729-CHECKOUT-RETIREMENT-GAPS.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1729-CHECKOUT-RETIREMENT-GAPS.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: issue #1729 items 1, 2, 3 and 5b are satisfied by the committed diff, with every `WORKTREE-SAFETY.md` §7
  fail-closed rule intact, the plan's Acceptance table met, and commensurate complexity.

### Packet (final QA, GH-1414 paraphrase first)
Read ONLY the plan above first and write 2-5 sentences each under **What this proposes** and **How the existing system works,
per this document** (plus **What it's not** if useful). Then read the requirements and sources and give a source-backed assessment.

### Requirements and sources
- Approved scope: issue #1729 (`gh issue view 1729 --repo HiQS-Labs/XYZ-forge`): kickstart + flywheel run-closeout retirement
  including `jog-preserved-*` retry refs; conveyor post-PR retirement with `Checkouts retired:` / `Checkouts preserved:` in Handoff;
  start-task Checkout Manifest, Step 7 and Step 9 for task scratch directories and verified-synthetic repro refs in `-verify`/`-gate`
  helpers. Zero overlap with #1726 (merge_cleanup scratch retention). Operator authorized these additions.
- The change: `git diff 373470f7b..HEAD -- skills/` (four SKILL.md files) plus the full current text of each changed section.
  Evidence: `TESTS-RESULTS/2026-11-30+GH-1729/` (SUMMARY.md, smoke-receipt.md, smoke-run.log, smoke-gh1729.sh.txt, a1 grep, provenance.jsonl).
- Prior review: plan QA `relay-system/2026-11-30/gh1729-plan-qa.md` (3 rounds, Escalated at the cap; round 3 `[Pass]`ed all SKILL.md
  text and raised two evidence-script blockers which the Producer then fixed without a fourth round). Verify those fixes in the
  retained script and log rather than trusting the disposition. Driver facts: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`
  (`retire_published_checkouts`), `scan_clones.py` (`published_pr_head`), `utils/py/jog_run.py` (`_jog_align_target`), `WORKTREE-SAFETY.md` §3, §7.
- Citations that must stay exact: `kickstart/SKILL.md` cites `start-task/SKILL.md:283-296`, `flywheel/SKILL.md:109-120` and `FS:154-165`.

### Operational envelope
Single-maintainer repo; docs-only change; no new suite or registry entry (`AGENTS.md` "No new tests", GH-831). `test/gh615` and
`test/gh616` are retired suites; gh615 is red on base for stale GH-1518 pins and is out of scope. Grade against #1729's stated scope and
commensurate complexity; do not ask for a new tool, script, scheduler or test. A wording-only finding is `[Nit]`. Hosted checks and
the classified pre-push gate run after this review.

### Questions
1. Is each of items 1, 2, 3 and 5b met, with the mandatory report lines, and does any new text weaken a §7 rule or widen deletion authority?
2. Do the instructions match the real driver (admission predicate, `path == primary` refusal, no-PR and deleted-branch routes, `--integration-branch`)?
3. Are the retry-ref and synthetic-ref proofs safe (exact ancestry, worktree-family check, `--no-overwrite-ignore`, compare-and-delete), and does any input satisfy them while losing real work?
4. Do the smoke receipt, log and script (final versions) observe what they claim, including the round 3 fixes (inner checkout audited before the enclosing move; no write outside owned scratch)?
5. Are all cited line ranges exact, and is any existing contract test pin broken (compare with the SUMMARY)?
6. Anything missing or over-built?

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
