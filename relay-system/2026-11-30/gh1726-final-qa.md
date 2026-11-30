# RELAY · GH-1726 final QA (merged-aware scratch pruning + gh388 temp leak)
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
6. **Manual relay: commit only the relay file** (`relay(gh1726-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the implementation diff `git diff e71aacd0d..HEAD` on this branch: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `skills/2-daily/merge-cleanup/scripts/scan_clones.py`, `test/gh388-run-log-durability.sh`, plus evidence under `TESTS-RESULTS/2026-11-30+GH-1726/` and the approved plan `PROJECT/2-WORKING/GH-1726-SCRATCH-PRUNE-AND-RTL-WT-LEAKS.md` (plan QA: `relay-system/2026-11-30/gh1726-plan-qa.md`, Approved in round 4).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: the plan's `## Acceptance` list (issues #1726 and #1578) is met by the code as committed, and the evidence substantiates it.

### Operational envelope
Local developer CLI (merge_cleanup.py) and a bash test suite in XYZ-forge. Grade against the stated requirements and commensurate complexity; challenge unneeded machinery. Repo rule GH-831 (AGENTS.md "No new tests"): no new test file, no `validate.sh` entry, no new gate machinery; verification is the existing suites plus manual evidence under `TESTS-RESULTS/` (the fixture script there is manual evidence, not a registered test). Plan QA is settled: do not reopen Round 1-4 plan decisions unless the code contradicts the approved plan. Zero SKILL.md edits is a requirement.

### Files to read
- `git diff e71aacd0d..HEAD -- skills test`
- `TESTS-RESULTS/2026-11-30+GH-1726/` (`README.md`, `smoke.md`, `provenance.jsonl`, both fixture logs, `manual_fixture_gh1726.py`, `gh388_leak_check.sh`, `gh388-leak-base-red-candidate-green.log`)
- Context: `merge_cleanup.py` `_scratch_keep_reason`, `_unpublished_reason`, `_remove_own_scratch`, `_prune_merged_children`, `prune_retained_scratch`, `_release_landed_scratch`, `prepare_landing_clone`, `_land_prs_loop` (`reconciled_prs`, `finally`), the `--reconcile-pr` branch of `main()`; `scan_clones.py` `canonical_github_slug`, `published_pr_head`.

### Questions (cite file:line)
1. Is each plan Acceptance bullet satisfied by the code as written (merged fast path with every listed condition; #1578 keep incl. verify-clone sibling witness and direct-deleter path; dry run prunes nothing; gh388 outer dir empty; zero SKILL.md edits)?
2. Do the actual code paths match the plan, and did a duplicate subsystem or second writer slip in? Is `canonical_github_slug` an unchanged extraction in `published_pr_head` (same regex, same behaviour)?
3. Is `_release_landed_scratch` a behaviour-preserving extraction apart from verify-first ordering?
4. What prevents the unchanged base from being reported as delivered, and where is the observed rejection for (i) merged pruning, (ii) #1578 keep, (iii) the temp leak? Read `fixture-base-red.log` vs `fixture-candidate-green.log` and the gh388 log. Do the controls substantiate the claims, or is any control vacuous (passes for the wrong reason)?
5. Could the new keep rule newly strand a clone in a normal clean landing (a published repair judged unpublished), or newly delete one it should keep? Trace the exit-3 release and the clean-run `_remove_own_scratch(workdir)`.
6. Is anything over/under-engineered relative to the plan, or a new test file / registry entry in the diff (a finding under GH-831)? The rating rationale and per-issue acceptance: do both #1726 and #1578 get satisfied?

Reply with `**VERDICT: PASS**` or `**VERDICT: FAIL**` plus Basis; any `[Blocker]`/`[Should]` requesting a behaviour change must carry Observed input / Affected scope / Falsifier. Include `swept file: yes|no`.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
