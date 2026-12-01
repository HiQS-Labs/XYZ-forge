# RELAY · GH-1738 final QA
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
6. **Manual relay: commit only the relay file** (`relay(gh1738-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1738-STALE-ISSUES-SWEEP.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: the built skill satisfies https://github.com/HiQS-Labs/XYZ-forge/issues/1738 as
  scoped by the Approved plan, its code paths match the plan, no duplicate subsystem or writer slipped
  in, the stored rating matches the evidence, and the smoke receipts substantiate the claims.

## Review packet (from the Producer)

Operational envelope: a local developer CLI skill in XYZ-forge. Grade against the issue's requirements,
the Approved plan (plan QA: `relay-system/2026-11-30/gh1738-plan-qa.md`, Approved at round 4), commensurate
complexity (Tier 0 script meant to stay around 100 lines, stdlib plus `gh`/`git`) and the repo's own rules:
AGENTS.md "No new tests" (GH-831; a new test file, `validate.sh` TESTS entry or registry entry is a finding;
verification is existing suites or manual checks under `TESTS-RESULTS/` with `provenance.jsonl`), the North
Star (extend what exists, DRY) and `skills/README.md` (tier contract, "mode before skill"). Do not request
speculative layers.

Operator decisions (do not reopen without concrete evidence): standalone skill in `skills/3-weekly/`;
Tier 2 closes directly with an evidence comment at high or medium confidence after reading base-branch code;
merge-sequence, ledger, roadmap, ballot and umbrella issues are report-only (the TRACKER exception was
dropped on 2026-11-30). Out of scope: PR template changes, `Closes`/`Refs` wording in other skills.
The receipts under `TESTS-RESULTS/2026-11-30+GH-1738/` keep source-repo issue titles/bodies out on purpose
(raw responses stayed local); `cases.sh`, `replay.sh` and `fake-gh` there are recorded manual-check commands
in the same style as earlier receipts, not a suite, and are not wired into any runner.

Review the committed diff against `origin/development` (`git diff origin/development...HEAD` if a ref is
present, else the files below). Read in full: `skills/3-weekly/stale-issues/SKILL.md`,
`skills/3-weekly/stale-issues/scripts/stale_issues.py`, the `ARCHITECTURE.md` row, the plan
`PROJECT/2-WORKING/GH-1738-STALE-ISSUES-SWEEP.md`, and `TESTS-RESULTS/2026-11-30+GH-1738/` (`SUMMARY.md`,
`smoke-output.txt`, `replay-output.txt`, `provenance.jsonl`, `cases.sh`, `replay.sh`, `fake-gh`).
You may run narrow read-only probes (for example `python3 -I` against the script's regexes with
`PYTHONDONTWRITEBYTECODE=1`); you have no network, so smoke results are the Producer's recorded evidence,
which you should check for internal consistency, not re-run.

Questions (cite file:line):
1. Is each requirement of #1738 satisfied (Tier 0 signals and buckets, Tier 1 Haiku max 3 read-only,
   Tier 2 re-check + close with evidence + one summary issue, the guards: re-list open PRs before closing,
   never close umbrella/ledger/ballot, idempotent rerun)? Name any gap, and say whether it is a deliberate,
   documented deviation in the Approved plan.
2. Do the code paths match the plan? In particular the bucket order, repo-identity refusal (exit 2),
   the fatal open-PR cap (exit 3), `--only` skipping non-OPEN issues, `content_sha` and the marker, and
   that the script has no write verb.
3. Probe the script's matching for over- or under-matching that could lead to a wrong close (reference
   boundaries, closing keywords, `ghN` branches, same-repo qualified refs). Falsifier required for any
   behaviour-change request.
4. Does the SKILL.md Tier 1/Tier 2 text say what the plan requires (leave-open rules for both T1 and T2,
   the fail-closed pre-close re-check, `-R <repo>` on every write, medium effort, summary contents)? Any
   instruction that could cause a close without reading base-branch code?
5. What prevents an unfixed or empty-evidence candidate from being reported as delivered, and where is the
   observed rejection? Do the receipts (red controls, replay variants, the incomplete case on the live
   issue) substantiate that, and are `provenance.jsonl` claims consistent with `smoke-output.txt` and
   `replay-output.txt`?
6. Is the stored rating (rated 40/25/50/70, appeal neutral 50) consistent with the plan's rationale?
7. Is the diff surgical and DRY: no duplicate subsystem or second writer, no new test/registry/gate
   machinery, no accidental files, nothing under `utils/py`?

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
