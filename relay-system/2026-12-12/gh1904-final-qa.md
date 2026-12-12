# RELAY · GH-1904 final QA: merge-cleanup --plan mode (Delivery 1)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 1 / 6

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
6. **Manual relay: commit only the relay file** (`relay(gh1904-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the implementation on this branch, `git diff ff8605c61..HEAD` — `skills/2-daily/merge-cleanup/scripts/merge_plan.py` (new), `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`group_proposal`, `_plan_detail`, `_plan_repair_history`, `build_plan`, `run_plan`, the `--plan` flags, refusal and dispatch), `skills/2-daily/merge-prepare/SKILL.md` (new), the `--plan` section, capability row and CLI list in `skills/2-daily/merge-cleanup/SKILL.md`, one `ARCHITECTURE.md` line, and the receipts in `TESTS-RESULTS/2026-12-12+GH-1904/`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the implementation matches the approved plan and its evidence supports the claims. See "Review brief".

### Review brief

**Step 1, before reading anything else (paraphrase first).** From `PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md`
alone, write 2–5 sentences each under **What this proposes** and **How the existing system works, per this
document**, and a short **What it's not**. Label anything inferred. Only then read the code.

**Step 2, source-backed review.** The plan was approved in `relay-system/2026-12-12/gh1904-plan-qa.md`
(four reviews; read its Producer dispositions for the decisions already settled, and do not reopen an
accepted disposition without new evidence). Grade the code against the plan's "Plan", "Verdict rules",
"CI rule" and "Verification" sections.

**Operational envelope.** A read-only operator CLI mode run once a day on two repositories. It prints one
document and writes nothing. Grade against the plan and commensurate complexity. This repo forbids new test
files and suites (`AGENTS.md`, GH-831): a new `test/` file or `validate.sh` entry in the diff would be a
finding; the manual checks under `TESTS-RESULTS/2026-12-12+GH-1904/` are the intended evidence
(`check_gh1904.py`, `gh_stub.py`, `check-output.txt` 58/58, `provenance.jsonl`, `README.md`). You may read
them and run narrow read-only probes; do not run suites in the relay worktree.

**Questions.**
1. Does the code implement each plan step and each verdict rule exactly? Name any rule the code gets wrong,
   with the concrete input (a PR row and detail) and the state it would print.
2. What stops an unfixed or do-nothing implementation from passing `check_gh1904.py`? For each plan row
   V1–V12, cite the assertion that would fail, or name the row with no real witness.
3. Is `--propose-groups` behaviour unchanged by the `group_proposal` extraction (compare the old body at
   `ff8605c61` with the new helper plus caller)? Name any path where output, exit code or side effect differs.
4. Does `--plan` write anything persistent or reach a writer path (selection file, batch record, issue,
   comment, `.tick/`)? Trace from the dispatch in `main()`.
5. `run_plan` swaps `sys.stdout` for `sys.stderr` while building the plan. Is there a path that leaves
   stdout swapped, prints a diagnostic to the real stdout, or loses the document?
6. `choose_pins`: can it loop forever, pin a PR ahead of its hard prerequisite in the consumer's order, or
   drop a pin that is safe? Give the input.
7. `review_facts`: bot detection is by login list, and a reviewer's decisive review is the last
   APPROVED or CHANGES_REQUESTED in GitHub's order. Name a realistic input this gets wrong.
8. Do the two `SKILL.md` files say anything the code does not do, or contradict each other?
9. Is there a duplicate of something that already exists, or anything beyond Delivery 1?

Cite `file:line` for every claim about the code.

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
