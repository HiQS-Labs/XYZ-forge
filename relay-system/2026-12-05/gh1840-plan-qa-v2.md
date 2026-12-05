# RELAY · GH-1840 plan QA v2: driver evidence mode retires captured smoke cells
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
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
6. **Manual relay: commit only the relay file** (`relay(gh1840-plan-qa-v2): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md` (plan v2). It changes `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (new `--write-evidence` mode and an `--evidence` check inside `--retire-published-pr`) and `skills/1-hourly/start-task/SKILL.md` (naming, Step 7, Step 9).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05
- Supersedes: `relay-system/2026-12-05/gh1840-plan-qa.md` (plan v1, skill-prose capture; three FAIL rounds). The operator chose this driver re-plan; this is a fresh plan review, round 1 of 3. Read v1's round-3 findings: each must be closed or made inapplicable by v2.
- Definition of Done: the plan, if implemented, lets the published-PR retirement driver retire a smoke cell clone only when its full local-only state (local commits, index, working tree including untracked files) is reproduced byte-for-byte by a receipt at the live PR head; keeps every existing scanner safety verdict (lock, claim, idle, query failure, stash, linked worktree, unsafe root) binding; never publishes ignored files; leaves the driver unchanged when `--evidence` is not passed; is the smallest change to existing code; and has falsifiable acceptance checks with a same-input red control. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1840

### Paraphrase first (GH-1414)
Before reading anything except the plan file, write 2-5 sentences under **What this proposes**, 2-5 under
**How the existing system works, per this document**, and a short **What it's not**. Label inference. Then
read the sources below and give a source-backed assessment.

### Operational envelope
Local developer workflow: one operator's machine. A change to a shared, protected cleanup driver that
moves clones to Trash, plus one skill file. No new tests, suites or registry entries are allowed in this
repo (`AGENTS.md` "No new tests", GH-831); verification is existing suites plus a manual smoke against a
real PR head recorded under `TESTS-RESULTS/`. Grade against the stated requirements and commensurate
complexity; challenge unneeded machinery.

### Sources to read after the paraphrase
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` lines 2068-2175 (`refresh_for_teardown`, `teardown_checkout`), 3030-3098 (`retire_published_checkouts`), 3100-3130 (parser).
- `skills/2-daily/merge-cleanup/scripts/scan_clones.py` lines 446-500 (idle probe), 636-780 (`published_pr_head`, `classify_local_refs`), 1073-1310 (`inspect_checkout` and the disposition chain), 1367-1382 (`checkout_status`).
- `skills/1-hourly/start-task/SKILL.md` lines 116-156, 330-341, 466-522.
- `relay-system/2026-12-05/gh1840-plan-qa.md` round-3 Reviewer block (the v1 findings).
- Issue #1840 body.

### Questions
1. Does the four-file rendering (plan item 1) capture every local-only state a smoke cell can hold that its refusals do not already cover? Name any concrete state (a value, a command) that renders identically while holding different content.
2. Does applying the evidence check only to a fresh `PRESERVE_DIRTY`/`PRESERVE_UNPUSHED` verdict, plus the re-applied fields in item 3 step 2, keep every scanner safety predicate binding? Name any predicate the dirty early return skips that the plan does not re-apply.
3. Is "not reachable from any `refs/remotes/*`" the right local-only boundary, given `published_pr_head` fetches into `FETCH_HEAD` and remote-tracking refs can move?
4. Is redaction by literal placeholder substitution safe as a match rule (could it make two different contents compare equal in a way that loses real work)?
5. Are A1-A8 falsifiable against a real PR head, and is A1 a true same-input red control?
6. Anything in the issue's ask missing, or anything built beyond it?

Flag anything wrong, missing, incorrectly scoped, or over/under-engineered, citing file:line.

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
