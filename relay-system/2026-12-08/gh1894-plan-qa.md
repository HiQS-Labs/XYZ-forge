# RELAY · GH-1894 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-08.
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
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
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
6. **Manual relay: commit only the relay file** (`relay(gh1894-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/1-INBOX/GH-1894-MERGE-CLEANUP-GROUP-PROPOSALS.md` (the plan). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1894
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-08
- Definition of Done: the plan is grounded in the actual code paths, delivers the issue's acceptance list, extends the existing forecast/group-plan/policy/gate machinery without a parallel path, keeps every existing landing behavior unchanged, and its checks would reject an unbuilt or unsafe candidate.

### Review packet (plan QA, GH-1414 paraphrase-first)

Operational envelope: local developer CLI (`merge_cleanup.py`) run by one operator against one repository; the new `--build` path is an outward-facing write (a pushed branch and a PR), off unless the project opts in. Grade against the stated requirements and commensurate complexity. XYZ-forge forbids new tests (AGENTS.md, GH-831): do not ask for a new suite, test method or registry entry; verification is existing suites plus recorded manual checks.

**Step 1 — before reading any source file**, read ONLY the plan doc above and write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not**. Label inference.

**Step 2 — source-backed assessment.** Then read:
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`: `resolve_merge_policy` ~573, `build_landing_forecast` ~926, `format_landing_forecast` ~978, `gate_unwired_reason` ~1201, `prepare_landing_clone` ~1254, `push_resolved_head` ~1336, `run_check_closers` ~1581, argparse ~3337-3370, the `merging` checkpoint and group-plan block ~3497-3603, `--prs-only` ~3834
- `skills/2-daily/merge-cleanup/scripts/ledger_merge.py`: `ledger_repair_paths` ~551, `_merge_tree` ~731, `_fold` ~769, `_conflict_hubs` ~805, `landing_forecast` ~839
- `skills/2-daily/merge-cleanup/scripts/toposort_prs.py`: `fetch_open_prs` ~30, `toposort_prs` ~85
- `utils/py/gate_receipt.py`: `attempt_admission` ~91, `manual_attempt_start` ~189
- `skills/2-daily/merge-cleanup/SKILL.md`: Project merge policy, GH-1066 grouping guidance (steps 1-8), capability table and CLI options list

Questions:
1. Is the proposal algorithm sound on these inputs: does excluding the B1 path set stop the ledger files from coupling every PR, and does holding conflicting/unknown members then re-folding guarantee every proposed group folds clean against the frozen base? Name any input that would yield a group the build would then refuse.
2. Is `--build` safe as specified: pins re-verified live, creation-only push lease, gate wired and run, attempt accounting satisfied for a `group/<slug>` push (`gate_receipt.attempt_admission`), closers checked on the fold, nothing recorded or pushed on refusal? Name any missing refusal.
3. Does enabling the group checkpoint for a 2-PR queue under `--build` change any existing path (2-PR direct runs, 3+ PR group without `--build`, `--resume`, batch adoption)?
4. Is the policy-key change compatible with the existing fail-closed resolver and with vendored consumers? Is anything in SKILL.md's authority wording (GH-1066 "grants no staging ... authority") left contradicting the opt-in?
5. What prevents an unchanged or partly built candidate from being reported delivered: do smoke cases A-G each have a red control or observed rejection, and do they observe the artifact (origin refs, tree equality, stub call log, hook log) rather than exit codes alone?
6. Is it surgical and DRY: reuse of `_fold`, `toposort_prs`, `run_check_closers`, `gate_unwired_reason`, the batch record; any parallel path or speculative machinery to cut?

Cite file:line. Write findings and VERDICT below; set STATUS: Approved if it passes.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
