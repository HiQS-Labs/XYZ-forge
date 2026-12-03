# RELAY · GH-1790 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Modelled on relay-automation/new-relay.sh scaffolds; written for this task on 2026-12-03.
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
6. **Manual relay: commit only the relay file** (`relay(gh1787-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`, `TESTS-RESULTS/2026-12-03+GH-1790/SUMMARY.md`, `TESTS-RESULTS/2026-12-03+GH-1790/provenance.jsonl`
- Reviewer: codex   ·   Producer: author
- Issue & scope: https://github.com/HiQS-Labs/XYZ-forge/issues/1790 (one recorded manual smoke: how far a driven headless Producer gets on a Reviewer's Form 2 `Clone probe:` under shipped defaults, across three clone placements; no code, skill, test, flag or containment edit). Plan QA: Approved in round 4 (`relay-system/2026-12-02/gh1790-plan-qa.md`, reviewed `082c264d1`). Evidence `c9413c580`, branch `fix/XYZ-forge-gh1790-headless-producer-smoke-2026-12-02` off `origin/development@608f3cb86`.
- Operational envelope: grade against #1790 §3–§4 and the plan's frozen classification contract and Acceptance, commensurate complexity (a recorded manual smoke with retained logs, classified by the executing agent), and the repo's stated rails (GH-831 no new tests, GH-430 retained evidence, privacy). Do not demand new suites, scripts or gate machinery. Do not ask for a protocol change or for a choice among the candidate follow-ups: the issue records the fact and names the follow-ups without choosing. Judge whether the retained artifacts support each cell's classification and each Acceptance row.
- Source files: `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`, `TESTS-RESULTS/2026-12-03+GH-1790/` (`SUMMARY.md`, `provenance.jsonl`, `smoke-clone-identity.json`, `controls/`, `seed/`, `cells/<run>/` with `driver.log`, `shim.log`, `relay-before.md`, `relay-after.md`, `setup-delta.diff`, `stop-receipts/`, `identity-before.txt`, `identity-after.txt`, `explicit-destinations.txt`, `git-after.txt`), `relay-system/2026-12-02/gh1790-plan-qa.md`, `relay-automation/new-relay.sh`, `relay-automation/relay-turn-lib.sh`, `utils/py/relay_drive.py`, `utils/py/codex-turn.py`, `utils/py/agy-turn.py`, `AGENTS.md`.
- Started: 2026-12-03
- Definition of Done: (1) Each requirement and non-goal in #1790 §4 and the plan's Acceptance is satisfied by the diff, which touches only the plan, the ledger row written through `releases_app.py`, the relay transcript and `TESTS-RESULTS/2026-12-03+GH-1790/`; no code, skill, test, flag or containment edit; no new suite. (2) `provenance.jsonl` carries the seven required fields and the audit fields for every Producer run, plus both controls, both Reviewer-seed attempts and both lane roll-ups; each single-run outcome and each roll-up follows the frozen ladder and table; every `refused-*` run quotes the builder's words and names the shipped line that carries the rule. (3) The retained logs and relay blocks support each classification: for each `probe-executed` run, absent-before, independent git dir, clone HEAD, fixture digests before and after, and probe exit and output; for each `refused-policy` run, a policy refusal tied to the assigned probe and no clone attempt. (4) Evidence hygiene: Scan 1 with `scanned == N`, Scan 2 with 0 hits, both red controls failing as intended, elisions recorded, no personal path or account name in the retained files, `provenance.jsonl` parses, identity invariants match on every clone, and HEAD movement stays within allowed paths. (5) `SUMMARY.md` states the answer, the two candidate follow-ups without choosing one, the deviations and the limitations truthfully; the plan's Status table and Acceptance boxes state what is done and what is not (the #1790 comment stays open until posted). (6) The block ends with `swept file: yes`, `VERDICT: PASS` or `VERDICT: FAIL`, a `Basis:` line, and the header is set accordingly.
- Questions for Reviewer (Codex): (1) Paraphrase-first (GH-1414): before reading the sources, write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus **What it's not**, grounded only in the plan. Then validate against the sources. (2) Is each issue requirement satisfied, and where in the evidence? (3) Does the persisted rating (`pri 70 / sev 60 / appeal 50 / effort 85`) match its latest evidence and the operator's sequencing? (4) Does each classification hold under the frozen ladder when you read the cell's own driver log, shim log and relay block: any misread outcome, any missing proof point, any cell counted that was not driven? (5) Do the checks substantiate the claims: does each `SUMMARY.md` row match `provenance.jsonl` and the per-cell files, is any evidence empty or decorative, and can each scan fail? (6) Is the answer stated without over-reading (one run per cell; the Codex sandbox never reached), and are the candidate follow-ups named without a choice? (7) What remains unverified before a ready PR?

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
