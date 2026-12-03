# RELAY · GH-1787 plan QA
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
6. **Manual relay: commit only the relay file** (`relay(gh1787-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1787-RECEIPT-FRESHNESS.md` (the plan; no skill text written yet). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1787 (the plan's "Observed problem" and "Plan" carry its asks).
- Reviewer: codex   ·   Producer: author
- Started: 2026-12-02
- Operational envelope: a review skill used from a developer CLI on a single repository; documentation only; surgical, DRY, commensurate. Repo rule AGENTS.md "No new tests" (GH-831): no new suite, no registry entry, no new pin (`test/gh778-review-code-skill.sh` is EXEMPT); verification is a recorded manual check under `TESTS-RESULTS/`. Grade against the stated requirements, not speculative machinery. Surfaces touched: one Markdown skill file. No tests, runtime, locks, deploys, cursors or wrapper layers change, so none of the surface-triggered checks (TOCTOU, warm-state, test honesty, resume keys, native capability) applies; say so if you disagree.
- Source files to read: `skills/2-daily/review-pr-xyz/SKILL.md` (whole file; the claim table is at 106-126, Phase 4 at 158-184), `utils/py/relay_attest.py` (33-38, 474-529), `utils/py/hosted_lane_publish.py` (50-56), `test/gh306-registry-bidirectional.sh` (55-66), `relay-system/2026-11-23/gh1587-final-qa-v2.md` (160-170), `TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl` (line 5), `AGENTS.md` ("No new tests", "Verified beats plausible").
- Definition of Done (grade the plan against these):
  1. A review-pr-xyz report says when a cited run does not cover the reviewed head (`Invalid — stale`) and when a receipt does not show what its label says, using the existing verdict words.
  2. The freshness rule is sound: ancestor first, then a whole-tree diff minus an explicit exclusion list; a missing or non-ancestor SHA is `Unverifiable`, never `Valid`.
  3. It extends the existing Evidence claim row in one file. No new row, verdict word, script, gate or pin.
  4. Falsifiable verification exists, including an observed rejection of the unchanged candidate on #1588's SHAs.
- Questions:
  1. First, under **What this proposes** / **How the existing system works, per this document** (2-5 sentences each, plus **What it's not**), paraphrase the plan from the plan document alone before reading any source. Then answer the rest as source-backed.
  2. Are the plan's file:line anchors and its four witnessed commands true at this checkout? Run the four commands. Cite what you observe.
  3. Is the freshness rule sound as written? What does a whole-tree diff minus the excluded paths still miss (environment, flags, untracked inputs), and is the plan honest about that? Is `Invalid — stale` under the existing Invalid verdict the right shape, or does the Ladder (line 55) or Early exit (122-126) need an edit the plan omits?
  4. Is the exclusion list right? `candidate_ok()` excludes only `relay-system/`, the relay file and two phase records; the plan also excludes `TESTS-RESULTS/`, `PROJECT/` and the ledger and view files. Does that hide a change a reviewer must see, and is "list changes under `PROJECT/` and `TESTS-RESULTS/`, they do not make a receipt stale" enough?
  5. Is the provenance rule usable? What fields must a receipt carry for a reviewer to apply it, and does any existing producer fail to write them? The plan says "no producer change is needed" because a missing field degrades to `Unverifiable`. Is that a defensible reading of the lesson "ship a gate's producer with the gate"?
  6. What prevents the unchanged candidate (the skill as it is today) from being reported as delivered, and where is the observed rejection? Is the base-text-versus-new-text reading on #1588 a sufficient red control?
  7. Is the plan surgical and DRY? Flag any needless machinery, and say whether the Phase 4 example row and the early-exit sentence earn their lines. Is anything in issue #1787 missing from the plan?
  8. Are the ratings grounded (`pri 75 / sev 60 / appeal 50 / effort 90`), the recurrence claim supported by the two windows, and appeal neutral?

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
