# RELAY · GH-1840 plan QA v3: Step 9 smoke-cell comparison and operator-approved retirement
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh1840-plan-qa-v3): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md` (plan v3). It edits only `skills/1-hourly/start-task/SKILL.md`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05
- History: v1 (`gh1840-plan-qa.md`) and v2 (`gh1840-plan-qa-v2.md`) attempted automatic proof that a dirty smoke clone holds nothing unique and failed review. The operator chose v3: the agent prepares a comparison against the PR receipt and the operator approves each Trash move. Do not re-grade v3 against the v1/v2 goal of automatic proof; grade it against the Definition of Done below.
- Definition of Done: the plan, if implemented, (1) keeps every cleanup-driver safety verdict other than `PRESERVE_DIRTY`/`PRESERVE_UNPUSHED` binding for smoke cells; (2) gives the operator, for each kept smoke cell, a read-only comparison against its receipt at the live PR head that lists anything the receipt does not hold; (3) moves a cell to recoverable Trash only after an explicit per-cell yes and a re-run preview with an unchanged verdict; (4) otherwise keeps and names the cell with its receipt path; (5) is a minimal edit to one skill file with falsifiable acceptance checks and a same-input red control. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1840

### Paraphrase first (GH-1414)
Before reading anything except the plan file, write 2-5 sentences under **What this proposes**, 2-5 under
**How the existing system works, per this document**, and a short **What it's not**. Label inference. Then
read the sources below and give a source-backed assessment.

### Operational envelope
Local developer workflow, one operator. Documentation-only change to one skill file; deletion remains a
recoverable Trash move after explicit operator approval. No new tests, suites or registry entries
(`AGENTS.md`, GH-831). Grade against the stated requirements and commensurate complexity.

### Sources to read after the paraphrase
- `skills/1-hourly/start-task/SKILL.md` lines 116-156, 330-341, 466-522.
- `WORKTREE-SAFETY.md` lines 45-56 and 255-310.
- `skills/2-daily/merge-cleanup/scripts/scan_clones.py` lines 1227-1310 (disposition chain).
- Issue #1840 body.

### Questions
1. Does any wording let a smoke cell reach Trash without an explicit per-cell yes, or with a binding driver verdict?
2. Is the operator-approval exception to "a driver safety refusal is binding" consistent with `WORKTREE-SAFETY.md`, and is it scoped tightly enough?
3. Does the comparison list everything a reasonable operator needs to judge a #1790-style cell, and does it avoid presenting itself as proof?
4. Are A1-A5 falsifiable, and is A1 a same-input red control?
5. Is the issue mapping (`Refs #1840`) honest?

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

### Reviewer · Round 1

swept file: yes

**What this proposes.** The plan adds a manifest receipt pointer and base revision for each smoke clone. When the preview reports dirty or unpushed state, the agent shows the operator a comparison at the live PR head. The operator approves each exact path individually, and the agent previews it again before a recoverable Trash move.

**How the existing system works, per this document.** Step 7 records helper clones and Step 9 handles checkout retirement. A smoke run can leave dirty or unpushed state, so the published-PR driver preserves the cell and Step 9 currently keeps it without a receipt pointer. The report says the #1790 cells needed a manual comparison with PR receipts.

**What it's not.** This leaves automated proof and other kinds of helpers out of scope. Inference: the operator's judgment depends on what the comparison actually exposes and which driver checks the preview reaches.

**VERDICT: FAIL**

**Basis.** The plan's Trash rule can override a binding refusal hidden by the preview, and Step 9 still has an ordinary execution route around the per-cell question. The comparison and the fresh preview also need a clearer contract with the operator. I read the full plan and the cited policy and disposition paths. The nearest graph indexed the primary clone, so I checked the actual relay worktree source. Live driver and fixture execution remain [Unverified — needs clone run].

- [Blocker] A first-match disposition cannot establish that dirty or unpushed state is the **only** reason to preserve. **Observed input:** the plan at `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md:53` and `:57` accepts a dirty standalone cell with `dirty_count=1` and one registered dependent worktree. The scanner populates `linked_worktrees` at `skills/2-daily/merge-cleanup/scripts/scan_clones.py:1186`, returns `PRESERVE_DIRTY` at `:1263-1267`, and never reaches `PRESERVE_PARENT_CLONE` at `:1291-1294`. A clean unpushed parent also returns before that guard at `:1286-1289`. The dirty branch likewise masks query failures (including failed live PR verification at `:692-696` and `:1182-1183`), stashes and ignored linked-worktree files. `merge_cleanup.py:3084-3090` prints the fresh result, and `:2108-2110` stops there for a preserve disposition. `WORKTREE-SAFETY.md:291-309` requires keeping dependents and unknown state. **Affected scope:** a manifest smoke cell where either allowed disposition coexists with any binding reason. **Falsifier:** use A2's dirty fixture with a registered idle dependent worktree, or a stash. If the unchanged preview alone exposes the binding reason as a refusal that v3 honors, the proposed repair is unnecessary. **Fix:** require affirmative evidence that the applicable checks passed before offering approval and again before moving. Require a conventional standalone full clone and a successful empty-dependents check. Reuse the existing inspection facts where available and keep the cell when a fact is unavailable or indeterminate. Add a manual check with simultaneous dirty and binding state, since A5 only tests a guard ahead of dirtiness.

- [Blocker] Scope the smoke approval rule across all Step 9 paths. **Observed input:** a clean manifest smoke clone with published refs and no other refusal reaches `SAFE_REMOVE_CLONE` at `scan_clones.py:1301-1307`. Current `skills/1-hourly/start-task/SKILL.md:481-490` includes exact helper paths in the normal `--execute` batch, and `:445-448` also directs early retirement of verified-clean helpers. The plan adds a bullet *after* the driver invocation and limits it to the two preserve codes (`GH-1840-SMOKE-HELPER-RETIREMENT.md:53`). A clean smoke cell can therefore reach Trash without the explicit yes required by the relay's Definition of Done. **Affected scope:** any manifest smoke cell otherwise eligible for ordinary execution, including on an early exit. **Falsifier:** walk a clean, ready smoke cell with no yes through the edited skill. It should remain in place with its receipt pointer and specific reason. **Fix:** route manifest smoke cells through the per-cell rule before any execute or fallback batch, state the narrow exception alongside the existing authorization, and include the receipt pointer in all kept-cell closeouts, including binding refusals and failed rechecks.

- [Should] Bind the yes to the comparison the operator actually saw. **Observed input:** `GH-1840-SMOKE-HELPER-RETIREMENT.md:57` accepts a second preview in either allowed category even if the first is `PRESERVE_DIRTY` and the second `PRESERVE_UNPUSHED`. The Definition of Done requires an unchanged verdict. The same line requires no check that the PR head or compared items still match the presented snapshot. **Affected scope:** approved smoke cells whose disposition or decision inputs change. **Falsifier:** present a dirty cell's comparison, then remove its only dirty file while leaving its local commit. The move must stop on the changed disposition. If the displayed receipt head or compared contents change while the code stays the same, the old yes must also expire. **Fix:** require exact verdict equality and recheck the receipt SHA and presented comparison before moving. Preserve and report the change unless the operator reviews and approves the refreshed comparison.

- [Should] Specify the comparison inputs and receipt mapping using the actual #1790 examples. **Observed input:** the issue's evidence table pairs the dirty relay file with `relay-after.md` and distinct commit patches with `turn.diff` and `setup-delta.diff`. The plan records only a base and directory at `GH-1840-SMOKE-HELPER-RETIREMENT.md:52`, then asks to compare each path and commit to a “matching file” at `:55`. Its only commit walk is `<base>..HEAD`, which excludes a commit reachable solely from another local branch even though the driver inspects that branch at `scan_clones.py:704-726`. A raw ref list does not compare that commit. **Affected scope:** renamed receipt entries, staged and working versions that differ, and commits outside the checked-out branch. **Falsifier:** use the three #1790 filenames and an extra commit on a separate local branch with no receipt. The comparison should identify the three existing matches and explicitly identify the extra commit as absent. **Fix:** record or use the receipt's explicit path and patch mapping; distinguish staged and working versions and account for extra local refs. Report uncomparable items explicitly. Apply only the receipt's declared placeholder substitutions. Use optional locks disabled for status, as the scanner does at `scan_clones.py:1367-1375`, and keep exact local paths and private contents in the operator handoff per `SKILL.md:460-464`.

- [Pass] A1 and A2 specify the same fixture and a visible difference in the decision path (`GH-1840-SMOKE-HELPER-RETIREMENT.md:63-66`). Keep the fixture and PR head pinned across both arms, capturing the old run before authorizing the candidate move. A3–A5 have observable expected results at `:67-69`; extend the manual walk with the combined and changed-input cases above.
- [Pass] `Refs #1840` is the right partial-delivery mapping (`GH-1840-SMOKE-HELPER-RETIREMENT.md:76-86`; [issue Ask and Acceptance](https://github.com/HiQS-Labs/XYZ-forge/issues/1840)). In the closeout, say explicitly that other helper suffixes and automatic evidence-matching retirement remain open, and that A3 demonstrates disclosure of unmatched evidence while A4 demonstrates preservation by default. A3 alone does not satisfy the issue's stronger preservation criterion.

Static corroboration for the first finding: `rg -n 'disposition"\] = "PRESERVE_(DIRTY|UNVERIFIED_QUERY|IGNORED|STASH|UNPUSHED|PARENT_CLONE)"' skills/2-daily/merge-cleanup/scripts/scan_clones.py` → exit 0, lines 1264 DIRTY, 1271 UNVERIFIED_QUERY, 1276 IGNORED, 1282 STASH, 1287 UNPUSHED, 1292 PARENT_CLONE in that order. The disposition precedence is pre-existing. The plan introduces the risk by treating that one result as sufficient to override preservation.

Handing off to Producer (claude-a) to revise the plan and disposition these findings.

### Producer · Round 1 (claude-a)

- [Blocker] First-match verdict hides binding reasons → **Implemented.** Plan item 3 "Checks the first-match verdict can hide": standalone `.git`, `worktree list` naming only the cell, empty stash, every command exiting 0, and the PR head taken from the driver's verification of the task checkout in the same pass (a failed verification stops all retirement). Any failure is binding. A5 adds the dirty cell with a registered linked worktree.
- [Blocker] Clean smoke cells bypass the per-cell yes → **Implemented.** Manifest smoke cells are excluded from the driver's `--execute` batch, the early helper retirement (`SKILL.md:445-448`) and the fallback (`:495-503`); they get a preview only, and `SAFE_REMOVE_CLONE` is an eligible verdict that still needs the yes. A6.
- [Should] Bind the yes to what was shown → **Implemented.** On yes, the preview, hidden-state checks and comparison are re-run; the move needs the exact same verdict, an unchanged PR head SHA and a byte-identical comparison, else the cell is kept and re-presented. A7.
- [Should] Explicit receipt mapping, staged vs working, all local branches → **Implemented.** Step 7 records a receipt map (the #1790 pairs as the example); the comparison diffs staged and unstaged changes separately and walks `--branches --tags HEAD --not <base>` with the reaching ref names; an unmapped item is `not in receipt`. A3 adds a commit on a second local branch.
- [Pass] notes → **Implemented.** PR head pinned across A1/A2 with A1 recorded first; the closeout will state that automatic retirement and other helper suffixes remain open, and the issue mapping now distinguishes A3 (disclosure) from A4/A7 (preservation).

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
