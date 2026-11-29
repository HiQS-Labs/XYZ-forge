# RELAY · GH-1714 plan QA: router Not-queued patterns and --save-inputs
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
6. **Manual relay: commit only the relay file** (`relay(gh1714-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Plan review brief, round 1 (GH-1714)

**Goal.** Plan QA for GH-1714 before any code is written. The plan is the issue text, reproduced here because this worktree has no network.

**Operational envelope.** A local developer CLI repository, macOS first. No new suite, gate or Bash script (GH-831, GH-551); verification is a manual receipt with `provenance.jsonl` under `TESTS-RESULTS/`. Machinery must stay commensurate: two small changes to one script and one skill step. The pull request must change no ledger file and nothing may land while Run C (#1695) is live.

**Read, in this order.**

- `skills/1-hourly/kickstart/scripts/build_queue.py`: the module docstring, `load` (line 129), the pattern definitions (lines 86 to 99), `classify_issues` (lines 298 to 337), `render` (line 340) and `main` (lines 385 to 550).
- `skills/1-hourly/kickstart/SKILL.md`: lines 30 to 40, 311 to 316 and 565 to 576.
- `TESTS-RESULTS/2026-11-19+GH-1527/`: `manual-check.md`, `inputs/` and `queue-replay-1.md`, the committed capture and replay of the 2026-11-19 morning.
- `test/gh280-jog-marathon-adapter.sh` around line 171, which copies the router into a fixture.

**Paraphrase first (GH-1414).** Before reading anything else, write 2 to 5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not**.

**The plan (GH-1714).**

1. *Problem.* Each run day the router parks under "Needs the operator" what it cannot classify. On 2026-11-29 that was 30 issues. By title, nine are records and not work: #1609, #1610 and #1611 ("Flywheel arc daily ledger — 2026-11-26 — Prove admission", "… 2026-11-27 — Prove continuation", "… 2026-11-28 — Prove checkpoint recovery"); #1657 ("Flywheel arc — engineering batch — #1653, #1646, #1656, #1664 before the live runs"), #1658 ("Flywheel arc — Run A — accounting, admission, resume and landing (OL-13/10/15/16/17)"), #1659 ("Flywheel arc — Run B — raw-goal-to-delivery qualification with measured supervision (OL-18/19)"), #1695 ("Flywheel arc — Day 6 — Run C: OL-13 / OL-16 / OL-17 live qualification on XYZ-forge"); #1634 ("Merge sequence 2026-11-26: #1629, #1632, #1628") and #1616 ("High-value automation fix candidates"). `OUT_OF_SCOPE` knows `arc:`, `plan:`, `research:`, `spike:`, `umbrella:`, `radar` and `daily goals`, and none of these. The router can replay from saved inputs but cannot save them; the 2026-11-19 inputs were captured by hand.
2. *Change 1.* A `--save-inputs <folder>` flag. After the live fetch it writes `pr_minder.json`, `pr_meta.json` and `issues.json` in the shapes the three replay flags read, plus `replay.json` with the scalar arguments a replay needs (`as_of`, `since_days`, `owner`, `repo_slug`, the other-session and needs-operator lists, the daily-goals number) and `daily_goals.json` when a daily-goals issue scoped the run. It refuses in offline replay.
3. *Change 2.* Three title shapes are added to `OUT_OF_SCOPE`: `^flywheel arc (?:daily ledger\b|—)`, `^merge sequence \d{4}-\d{2}-\d{2}\b` and `\bfix candidates$`. The order of the closed list does not change.
4. *Change 3.* The two Kickstart commands that print the queue pass `--save-inputs <receipt folder>`, and the router line numbers cited in that file are updated.
5. *Acceptance.* **A1** The committed 2026-11-19 inputs replay with the new router byte-identically to the committed `queue-replay-1.md`. **A2** A live run with `--save-inputs` writes the files, and a replay from that folder reproduces the live queue byte for byte. **A3** The same inputs replayed with the base router and with the new router move the record issues from "Needs the operator" to "Not queued"; the exact count comes from this replay. **A4** Red controls: a title that only mentions a ledger ("jog: sync the daily ledger after landing") stays parked; #1592, parked because it is held after #1580, stays parked; one changed input changes the replayed output. **A5** `test/gh280-jog-marathon-adapter.sh` passes in a disposable clone. **A6** Smoke: the Kickstart command read once from its entry point, without and with `--daily-goals`.
6. *Non-goals.* No change to the order of the closed list, to the fail-closed rules or to the queue's execution order. No model. No ledger change in the pull request.

**Questions.**

1. **The three shapes.** Is each precise enough? Cite a title, from the committed 2026-11-19 inputs or from the list above, that a shape would misfile: a work item moved to "Not queued", or a record left parked. Is `^flywheel arc (?:daily ledger\b|—)` too broad, since any later issue titled "Flywheel arc — <work>" would be filed as not queued? If so, give a narrower shape and the title that proves it narrower.
2. **Order of the closed list.** Buckets E, F, G and H are tested before `OUT_OF_SCOPE`. A record whose title carries a file extension would still land in a bucket. Is leaving the order unchanged right for this change, or is it a defect the plan must fix? Cite a title either way.
3. **`--save-inputs`.** Is the set of saved files complete for a byte-identical replay? Name any input that would make a replay differ from the live run. Is refusing in offline replay the right behavior?
4. **Read-only.** The docstring says the router "writes nothing but `--out`". With the new flag, is anything else written, and is the Kickstart text's read-only claim still true where it matters?
5. **Acceptance.** Does each check observe the outcome rather than the execution? Can each red control fail? Is A3 sound, given that the base router can be run from `git show <base>:…` on the same inputs?
6. **Blast radius.** `gh280` copies the router into a fixture: does the change break anything that suite pins? Do the Kickstart line citations matter to any check?
7. **Scope.** For a change of this size, is anything missing, or anything over-built?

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
