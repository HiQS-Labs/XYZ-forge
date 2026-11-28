# RELAY · GH-1662 fixes QA: post-approval changes on #1674
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-28.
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
6. **Manual relay: commit only the relay file** (`relay(gh1662-fixes-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/gh1662-fixes-qa-scripts.diff** — the read-only path that
  `relay-drive.sh --artifact-file relay-system/2026-11-28/gh1662-fixes-qa-scripts.diff` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude
- Started: 2026-11-28
- Definition of Done: the changes made **after** Codex's final QA approval of GH-1662 (round 3 at `ddc0c1336`) are correct, minimal and honestly described. PR #1674 closes #1662; contract is on #1661; plan is `PROJECT/2-WORKING/GH-1662-MERGE-CLEANUP-STANDALONE.md` (see its "Rebase onto the moved base" and "Review fixes after opening #1674" sections). Head under review: `414bb1adb`.

### Operational envelope and non-goals
- Review **only what changed after `ddc0c1336`**; the approved code is not re-reviewed except where these changes touch it. The change set is `relay-system/2026-11-28/gh1662-fixes-qa-scripts.diff` (read it at `.relay-artifacts/gh1662-fixes-qa-scripts.diff`), in three parts: (1) commit `0a4ee7dca`, the fixes for seven CodeRabbit findings on #1674; (2) commit `d2ddfdf15`, a rework of control A16; (3) the combined diff of merge `ef83f4930`, the conflict resolution against the GH-1656 local-merge rung (row A17). Read the changed files in full in the worktree; you cannot run git.
- Not under review: GH-1656's own code (a separate PR, reviewed there), the 17 other PRs merged in from `development`, ledger files, and the committed `runs/` outputs.
- XYZ-forge forbids new tests (GH-831). Grade against the repo's own threat model and reject speculative machinery. Non-goals unchanged from the plan: no overlay change, no policy key, no inference from a missing file, no Forge-mode default change.
- Evidence: `TESTS-RESULTS/2026-11-27+GH-1662/provenance.jsonl` (rows A16 failed at `0a4ee7dca` then passed at `d2ddfdf15`; rows A17, A18, A19; A13 suite rows), `run_controls.py`, `runs/`. Existing suites passed in a disposable clone (phase B 52, phase C 111, gh645 8, gh674 6, gh436 240).

### Questions (answer each; cite `file:line`)
1. **Stacked rule (CodeRabbit F1).** `toposort_prs(prs, integration)` skips the stacked-parent edge when a PR's base is the integration branch. Is the rule right for same-repo feature stacks, a promotion PR (`development` to `main`), a fork PR whose head name equals the integration branch, and a PR whose base equals the integration branch but whose parent head is also an open PR head? Are all four call sites in `merge_cleanup.py` passing `args.integration_branch`, and is `effective_sequence` default (`None`) safe for any caller left out?
2. **Ledger-gate guard (F2).** The standalone landing-tree guard refuses a clone containing an overlay marker. Is it evaluated on every landing clone before the skip, including a marker added by an earlier queued PR? Any path where the gate is skipped, or where the refusal leaves a clone, workdir or exit code inconsistent (`keep_workdir`, `return 2`)?
3. **B1 dry-run preview (F3).** The preview now records a same-repo parent head before its `continue`. This path is **not exercised** by any control. Trace it: can it mark a parent as landing when it will be handed off, so a stacked child previews as landable when it is not?
4. **Dry-run forecast (F7).** A dry run now reports dependents of a checks-failing PR as "would NOT land". This is shared with Forge mode. Does it change any exit code, any `--execute` behaviour, or any caller of the forecast, and do the existing suites' stubs still hold?
5. **GH-1656 reconciliation (A17).** Is the resolution of the conflict in the dry-run `Would merge` block right: Forge mode identical to `development`'s rung message, standalone-only message when the rung's push would be refused? Any behaviour that differs from `development` in Forge mode?
6. **Controls honesty.** Does the A16 rework discriminate (each mutant fails on its own named assertion), and are the stated limits in the plan and the PR body complete? The failed A16 row at `0a4ee7dca` was kept on purpose.
7. **Docs.** Are the `qualification` object shapes and the exact-equality precondition in `STANDALONE.md` correct against `resolve_merge_policy` and the script?

Output: graded findings (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`) with `file:line`, the required `swept file: yes|no` line, `VERDICT:` and `Basis:`. Behaviour-change requests need `Observed input:`, `Affected scope:`, `Falsifier:` (GH-681).

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
