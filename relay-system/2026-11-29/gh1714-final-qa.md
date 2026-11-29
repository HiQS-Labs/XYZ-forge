# RELAY · GH-1714 final QA: router Not-queued shapes and --save-inputs
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-29.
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
6. **Manual relay: commit only the relay file** (`relay(gh1714-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Final review brief, round 1 (GH-1714)

**Goal.** Final QA of the implementation of GH-1714 on its committed diff. Evidence only is not enough here: the router's behaviour changes, so grade the behaviour.

**Operational envelope.** A local developer CLI repository. No new suite, gate or Bash script (GH-831, GH-551); verification is a manual receipt with `provenance.jsonl` under `TESTS-RESULTS/`. Machinery must stay commensurate. The pull request changes no ledger file, and nothing lands while Run C (#1695) is live.

**Read, in this order.**

- The diff against the integration base: `git diff b82a45bd5...HEAD -- skills/1-hourly/kickstart/`.
- `TESTS-RESULTS/2026-11-29+GH-1714/`: `SUMMARY.md`, `manual-check.md`, `a1-a2.txt`, `a3-a6.txt`, `capture-hashes.json`, and the three scripts.
- `relay-system/2026-11-29/gh1714-plan-qa.md`: the plan review, three rounds, and the override note after the cap.
- Base router for comparison: `git show b82a45bd5:skills/1-hourly/kickstart/scripts/build_queue.py`.

**Paraphrase first (GH-1414).** Before reading anything else, write 2 to 5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not**.

**What was planned (revision 4, on the issue).** (1) `--save-inputs DIR`: after a live run's last fetch it writes `pr_minder.json`, `pr_meta.json` and `issues.json` as fetched, `replay.json` with the arguments and the ready replay command, and, when a daily-goals issue scoped the run, `daily_goals.json` and `lookups.json`, an ordered log of every extra issue lookup with the row returned or null. Refused before any fetch or write with a replay flag, on a non-empty folder, and when `--out` is DIR or lies inside it. (2) `--lookups-json`: replay-only; hands each logged row back at the step that asked for it; refused live; a replay needing a lookup the log lacks exits. (3) Three shapes added to `OUT_OF_SCOPE`, order unchanged: a dated `Flywheel arc daily ledger`, a `Flywheel arc` engineering-batch, `Run <letter>` or `Day <n> Run <letter>:` record; `Merge sequence <date>: #N, #N`; the exact title `High-value automation fix candidates`. (4) Kickstart's two queue commands pass `--save-inputs`; router line citations recomputed. **Non-goals:** no change to the order of the closed list, the fail-closed rules or queue order; no ledger change.

**The finding open at the plan cap.** A merged one-row-per-number capture cannot replay a run in which the selection lookup and the safety lookup of one issue returned different rows. The build answers it with the ordered lookup log.

**Questions.**

1. **Match to the plan.** Does each of the four changes do exactly what the plan says? Cite any divergence with `file:line`.
2. **The open finding, on the real entry point.** Re-run or re-read A4's two scripted fixtures (`gh1714_evidence_a3.py`, `scripted()`): mixed lookups, and changed state between lookups. Is each replay byte-identical with the log, and different with one row per number? Is the finding closed?
3. **Old replay path.** Without `--lookups-json`, is an offline replay exactly as on the base router? The two guards changed from `offline_replay` to `offline_replay and not args.lookups_json`: name any input where that changes an old-style replay.
4. **Receipts.** Does each number in `SUMMARY.md` follow from `a1-a2.txt`, `a3-a6.txt` and `capture-hashes.json`? Can each red control fail? Invert or mutate one and report what you saw.
5. **Text.** Is the router docstring truthful now (the read-only claim, the file list, how to replay)? Is every router line citation in `skills/1-hourly/kickstart/SKILL.md` correct after the shift? Is the documented resume behaviour untouched?
6. **Scope and privacy.** Any change outside the two files and the evidence? Any key, machine path, login, private repository name or personal name in committed files?

Tag each finding `[Blocker]`, `[Should]`, `[Nit]` or `[Pass]` with a `file:line` citation. A finding that asks for a behaviour change needs `Observed input:`, `Affected scope:` and `Falsifier:` lines. End with `STATUS: Approved` or `STATUS: Changes requested`, and one `CONFIDENCE:` line.

## Setup
- Artifact under review: _<fill in the repo-relative path(s) the turn reviews>_
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-29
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
