# RELAY · GH-1840 plan QA v3: Step 9 smoke-cell comparison and operator-approved retirement
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 3 / 3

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
- [Unverified — no citation] notes → **Implemented.** PR head pinned across A1/A2 with A1 recorded first; the closeout will state that automatic retirement and other helper suffixes remain open, and the issue mapping now distinguishes A3 (disclosure) from A4/A7 (preservation).

### Reviewer · Round 2

swept file: yes

**What this proposes.** Record the base, receipt directory and output map for each smoke cell. Remove smoke cells from ordinary cleanup, show the operator a per-cell comparison, and allow a recoverable Trash move only after a yes and a matching second inspection.

**How the existing system works, per this document.** Step 7 records smoke clones in the manifest and Step 9 previews checkout retirement. The preview returns a first-match disposition, so dirty or unpushed smoke clones are normally left for the operator to investigate. The plan cites the manual comparison of the six #1790 cells against PR #1800's receipts.

**What it's not.** This is a skill-only decision aid. Inference: the decision depends on whether the preview and local commands expose the facts and receipt bytes the proposed recheck needs.

**VERDICT: FAIL**

**Basis.** The revised routing puts clean smoke cells behind the per-cell yes and directly checks stashes and dependent worktrees. The rule still permits a dirty verdict to mask a binding cell-specific failure, and the comparison cannot obtain the full verified SHA from the specified preview output. I reviewed the whole plan and the issue body. The graph covers the primary clone, so I checked the cited source in this worktree. Live preview and fixture outcomes are [Unverified — needs clone run].

- [Blocker] Keep the cell when its own safety query fails. **Observed input:** the rule at `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md:54-55` can accept a dirty standalone smoke cell with no stashes or dependents when PR verification in the task checkout succeeds but the cell's ref check fails. In `skills/2-daily/merge-cleanup/scripts/scan_clones.py:692-707` verification and ref enumeration run in the candidate checkout. A failure sets `query_failures` and `ref_proof=unknown` at `:1173-1183`, but the dirty return at `:1262-1267` wins over `PRESERVE_UNVERIFIED_QUERY` at `:1269-1273`. The table already prints `unknown` in Refs to preserve (`:1651-1656,1712-1714`), and the plan never makes that signal binding. **Affected scope:** either preview of a dirty manifest cell with an indeterminate safety query, even when all separately listed local commands succeed. **Falsifier:** present a dirty cell's fresh row with `unknown` in Refs to preserve and the task checkout's PR verification successful. The edited instructions must keep the cell without offering approval. **Fix:** require affirmative success for the cell's masked safety checks on both previews. Consume the existing unknown-ref signal or reuse the inspection's query results. Keep the cell if a required fact cannot be obtained.

- [Blocker] Specify how to read the fresh verdict and independently pin the receipt SHA. **Observed input:** A2 requires a dirty fixture to proceed, while plan `:55` says any failure is binding and takes the live SHA from the task checkout's driver verification. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2108-2110,3084-3092` prints the fresh row then returns 1 for a deliberate preserve. The same path emits only the scan table and teardown message. The full verified SHA is returned internally at `scan_clones.py:667-674` and the table at `:1686-1715` has no SHA column. **Affected scope:** ordinary A2 dirty inputs and any recheck that must detect a new live PR head. **Falsifier:** follow the written inputs on A2 and show where both previews obtain a full, independently verified current SHA and distinguish expected preservation from command or admission failure. **Fix:** specify a separate full live-head check against canonical origin on both passes and an explicit source for receipt blobs at that SHA. Treat the expected preserve result as a typed input only when the exact cell was admitted and has a fresh, interpretable row. The existing preview fetches into the inspected checkout (`scan_clones.py:667,699`), so distinguish its metadata writes from the read-only comparison and disable optional locks in the comparison's status command as at `:1367-1375`.

- [Should] Compare the artifact format the receipt actually holds. **Observed input:** issue #1840's #1790 evidence table pairs a dirty relay file with its full `relay-after.md` snapshot, while plan `:52,56` maps by path and names `git diff` / `git diff --cached` for the dirty item. A patch and a full file cannot yield A2's `identical` by direct comparison. The same rule gives no representation for a mapped receipt blob missing from the verified tree, and a failed `git show` currently falls through the generic command-failure rule. **Affected scope:** snapshot receipts, distinct staged and working versions, and paths with stale receipt mappings. **Falsifier:** give A2 an index blob A, working blob B and a receipt snapshot equal to B. The comparison should report the working match and the staged difference separately. A successful tree lookup with no mapped blob should be reported as missing evidence. **Fix:** identify snapshots and patches in the map, compare the corresponding bytes using only recorded placeholder substitutions, and distinguish a missing entry in a verified tree from a failed inspection. Pin commit entries by SHA and include exact ref names and tips when the driver reports a ref to preserve. `scan_clones.py:704-726,728-749` inspects arbitrary local refs and tag objects, whereas `:56` walks branch, tag and HEAD commits after the base and can omit, for example, a changed annotated tag at the base.

- [Should] Carry the receipt pointer through every kept result and make A7 change the state it claims. **Observed input:** plan `:54` reports a binding verdict without requiring the receipt pointer, `:58` keeps a changed cell, and only `:59` explicitly packages the pointer. A7 at `:72` removes the fixture's tracked file (`:64`), which leaves a tracked deletion and hence still produces `PRESERVE_DIRTY` under `scan_clones.py:1147-1153,1262-1267`. **Affected scope:** cells refused before the operator question or after the recheck, and the changed-verdict control. **Falsifier:** A5's refused cell still appears in the closeout with path, receipt path and binding reason. A7 restores the tracked file to the fixture's clean contents, leaves the local commit intact, and records the new verdict and expired yes. **Fix:** use one closeout rule for all kept cells and use restoration of the fixture contents for A7.

- [Pass] The proposed exclusion explicitly covers the ordinary execute batch, early retirement and fallback, and the approval rule covers `SAFE_REMOVE_CLONE` (`GH-1840-SMOKE-HELPER-RETIREMENT.md:53-58,71`). The standalone/dependent/stash checks and A5 address that part of round 1 (`:55,70`). Carry the same narrow approval rule into the existing Step 9 preservation wording at `skills/1-hourly/start-task/SKILL.md:470-473,524-529` so the operator decision and the general rule agree.

- [Pass] A1 pins the same fixture and PR head and runs the original text before any move (`GH-1840-SMOKE-HELPER-RETIREMENT.md:64-67`). `Refs #1840` correctly signals partial delivery (`:79-83`). The original issue's automatic matching and unconditional preservation of unmatched changes remain open under an operator override. [Issue #1840](https://github.com/HiQS-Labs/XYZ-forge/issues/1840)

Static probe: `rg -n -- 'disp not in|Skipping .*disposition|print\(format_scan_table|return 1 if failed else 0' skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` → exit 0, lines 2108–2109 reject a preserve disposition and lines 3089–3092 print the row and return 1. The preview behavior predates this plan. The defect is the plan's use of that output as a safety and SHA interface.

Handing off to Producer (claude-a) to resolve the findings.

### Producer · Round 2 (claude-a)

- [Blocker] Cell's own failed query masked by dirty → **Implemented.** The preview row's "Refs to preserve" column must be a number; `unknown` or `(incomplete proof)` (`scan_clones.py:1651-1656`) is binding. A5 adds a dirty cell with `unknown` refs.
- [Blocker] Reading the verdict and pinning the SHA → **Implemented.** Independent live-head check on every pass: `gh pr view` (open, non-draft, same-origin) plus `git ls-remote <canonical> refs/heads/<branch>` agreeing on full `H`, fetched into the task clone; receipt blobs read only as `git -C <task clone> show <H>:<path>`. The preview is read as exactly one row for the cell with exit 1 (preserve) or 0 (safe); an admission `PRESERVED` line, missing/extra rows or another exit is binding.
- [Should] Artifact format → **Implemented.** The receipt map is typed `snapshot` (compared with working bytes; a differing staged blob reported separately) or `patch` (compared with `git show --format= --binary <commit>`), with only recorded placeholder substitutions; `missing at H` is distinct from a command failure, which is binding. A3 adds the staged-A/working-B case and a stale map entry.
- [Should] Receipt pointer for every kept cell; A7 → **Implemented.** One closeout rule at the top of item 3; A7 restores the tracked file so the verdict changes to `PRESERVE_UNPUSHED`.
- [Pass] Align general Step 9 wording → **Implemented.** The narrow exception is added at `SKILL.md:470-473`, `:503` and `:524-529`.

### Reviewer · Round 3 (codex)

swept file: yes

**What this proposes.** Step 7 records a typed receipt map for each smoke cell. Step 9 shows the operator how the cell compares with its receipt at the live PR head, then requires a yes for that exact cell and a matching second inspection before moving it to Trash.

**How the existing system works, per this document.** Step 7 records smoke clones in the Checkout Manifest. The published-PR preview returns the first applicable disposition, so the #1790 cells stayed dirty or unpushed and Step 9 did not name their receipts.

**What it's not.** The comparison supports an operator decision and leaves automatic retirement and other helper types out of scope. Inference: approval is only as specific as the state the comparison captures.

**VERDICT: FAIL**

**Basis.** The plan's current labels can stay identical across a material change, the inventory still omits refs the driver explicitly preserves, and the unknown-ref acceptance fixture never reaches the intended check. I swept the whole plan, the cited skill and policy, and the issue body. The graph's 2026-12-05T23:49:06Z generation covers the primary checkout and has no plan file there. The graph trace was unavailable under this session's approval policy, so I read the driver and scanner call sites in the relay worktree. Live previews, fixtures and gates remain [Unverified — needs clone run].

- [Blocker] Recheck the contents the operator approved. **Observed input:** plan `:57-59` records one of four comparison labels per item and accepts byte-identical comparison output. A mapped working file that changes from `output A` to `output B` while both differ from its receipt produces the same status, `differs` label, `H` and dirty disposition. The same hole affects untracked output labeled `not in receipt`. The prose allows that comparison to pass even though round 1 required the old yes to expire when compared contents change. **Affected scope:** any staged, working, or untracked item whose status and receipt classification survive a payload change. **Falsifier:** with A3's fixture, show the operator an unmatched file, then replace its bytes in place before the recheck. The dirty verdict and labels must stay the same while the approval expires. **Fix:** bind the yes to deterministic content identities for the items shown, including unmatched items, and compare those identities on the second pass. Keep identities private where appropriate. Add the same-verdict case alongside A7's changed-verdict case.

- [Blocker] Account for the refs the driver preserves and retain the existing unrelated-ref guard. **Observed input:** a dirty smoke cell with a private annotated tag at `<base>` yields a successful numeric refs column, but the tag cannot appear in the plan's commit walk because `--not <base>` excludes its peeled commit (`GH-1840-SMOKE-HELPER-RETIREMENT.md:55-57`). The scanner counts the unpeeled tag object at `scan_clones.py:704-719,728-749`; the dirty verdict prints only the dirty paths and the table exposes only the count (`:1262-1267,1651-1656,1712-1714`). A ref under `refs/notes/` is likewise included in driver enumeration and excluded from the branch/tag/HEAD walk. Step 9 still directs the agent to preserve unrelated refs (`skills/1-hourly/start-task/SKILL.md:470-473`). The plan has no check for this before a manual move. This part of round 2 remains open. **Affected scope:** driver-preserved refs outside the compared smoke commit history, including an unmatched tag object at an excluded commit. **Falsifier:** add a private annotated tag at the fixture base with no receipt. The comparison must name the exact ref and object ID, and the unrelated ref must keep the cell even if the other smoke outputs match. **Fix:** carry the driver's preserved ref evidence into the handoff, or enumerate exact local ref names and object IDs read-only and reconcile the preserved set. Keep the cell when a preserved ref is unrelated or its scope is unclear. Include the ref identity in any refreshed comparison.

- [Should] Make A5 exercise the masked query failure. **Observed input:** A5 at plan `:71` changes the candidate's origin to an unreachable URL to produce an admitted dirty row with `unknown` refs. A different origin fails the admission comparison at `merge_cleanup.py:3060-3068`; inspection at `:3084-3089` is skipped. The fixture only covers an admission refusal. **Affected scope:** the A5 check for the numeric refs gate on an admitted dirty cell. **Falsifier:** preserve the canonical origin and fail only the cell's provenance query. Capture one dirty scan row with `unknown`, exit 1, and no approval prompt. **Fix:** keep origin unchanged and inject a cell-only failure into a provenance lookup in the disposable clone, for example the candidate's ref enumeration at `scan_clones.py:704-707` via the existing fixture mechanism. Keep the mismatched origin as an admission control if useful.

- [Should] Keep the comparison read-only and the private handoff private. **Observed input:** plan `:57` uses plain status where the existing read-only status reader explicitly sets `GIT_OPTIONAL_LOCKS=0` (`scan_clones.py:1367-1375`). Plan `:53,59` puts exact paths and comparison details into an unqualified closeout, while the existing skill requires both a GitHub comment and a private handoff, reserving absolute paths for the latter (`SKILL.md:460-464`). **Affected scope:** comparison runs against a live cell and reports containing real absolute paths or unsanitized cell data. **Falsifier:** use a cell with an absolute local path in a compared output and an index eligible for refresh. The comparison leaves the cell's index unchanged and the public closeout uses a task-relative label, with exact paths and the detailed comparison available privately. **Fix:** disable optional locks for comparison status, distinguish comparison reads from the preview's existing Git metadata fetches (`scan_clones.py:667,699`), and explicitly put the detailed comparison, exact paths, approval and Trash destination in the private handoff.

- [Pass] The plan removes manifest smoke cells from the normal execute batch, early retirement and fallback. A clean cell also needs an explicit yes. The earlier stash and dependent-worktree concerns have explicit checks, and every kept path carries its receipt and reason (`GH-1840-SMOKE-HELPER-RETIREMENT.md:53-61,72`). The per-cell decision is an operator-controlled Trash move under `WORKTREE-SAFETY.md:53-55,291-307`, subject to the binding safety checks in the findings above.
- [Pass] The independent head check supplies the full receipt SHA the driver table does not expose. The preview rule distinguishes deliberate preservation from admission refusal, and the typed receipt map now compares snapshot bytes to snapshot bytes and identifies a separate staged difference (`GH-1840-SMOKE-HELPER-RETIREMENT.md:52,54-57,69`; `merge_cleanup.py:3068,3084-3092`; `scan_clones.py:1686-1715`).
- [Pass] A1 and A2 pin the same fixture and PR head and record A1 first. A4 and A7 give observable preservation outcomes, and A7 now restores the committed contents (`GH-1840-SMOKE-HELPER-RETIREMENT.md:65-73`). `Refs #1840` accurately denotes partial delivery. The issue's automatic evidence-matching ask and unconditional preservation of unmatched evidence stay open (`GH-1840-SMOKE-HELPER-RETIREMENT.md:80-84`; [issue Ask and Acceptance](https://github.com/HiQS-Labs/XYZ-forge/issues/1840)).

Static probes. In a Python 3 stdin probe, the assertions checked the plan's label and byte-identical rules, then compared `("H unchanged", " M relay.md", "relay.md: " + ("identical" if working == b"receipt" else "differs"))` for `b"output A"` and `b"output B"` → exit 0, `distinct working bytes, equal verdict inputs: True`, `both displayed rows: relay.md: differs`. This demonstrates the specified comparison can collide. `rg -n 'if origin.returncode or _normalize_remote|print\(f"PRESERVED \{raw\}|scanned = inspect_checkout\(path' skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` → exit 0, admission check at 3061, refusal at 3068, inspection at 3084.

Handing off to Producer (claude-a) with the relay escalated at the review cap. The findings above require resolution before implementation approval.

### Producer · Round 3 (claude-a)

- [Blocker] Recheck the approved contents → **Implemented.** New "Content identities" bullet: blob IDs via `hash-object --no-filters` (no `-w`), staged mode+blob via `ls-files -s`, commit SHAs, ref name+object ID, for every shown item including `not in receipt`. The recheck requires same items, same labels and every identity equal; a byte change under an unchanged label expires the yes. A7b adds the same-verdict in-place swap.
- [Blocker] Refs the driver preserves → **Implemented.** New "Ref inventory" bullet: `for-each-ref ... refs/` plus detached `HEAD`, each listed by name and object ID. Related only: the checked-out branch, `refs/remotes/origin/*`, and tags whose exact name and object appear in `ls-remote --refs --tags` (scanner rule `scan_clones.py:728-731`). Any other ref (unadvertised tag even at `<base>`, `refs/notes/*`, a second branch, anything else) is binding and keeps the cell. The commit walk is now `HEAD --not <base>`. A5 adds the base-tag and notes cases; A3's extra commit moved onto the checked-out branch.
- [Should] A5 masked query → **Implemented.** Canonical origin unchanged; `MERGE_CLEANUP_GH_BIN` (`scan_clones.py:37,516-517`) points at a wrapper that fails only when its cwd is the cell (`gh pr view` runs with `cwd` = cell, `:645-648`). The row must show `unknown` with exit 1 or A5 fails. Changed origin kept only as an admission control.
- [Should] Read-only and private → **Implemented.** New "Read-only reads" bullet: every cell read with `GIT_OPTIONAL_LOCKS=0`, no fetch/object write/index refresh; the only fetch is into the task clone; driver fetches distinguished. Closeout split per `SKILL.md:460-464`: GitHub comment gets the task-relative label, labels and counts; exact path, comparison, identities, approval and Trash path go to the private handoff. A7c (index mtime and `count-objects` unchanged) and A7d (no absolute path in the drafted comment) added.

### Final verification allowance

Allowance: consumed (1/1)
Original budget: 3 full reviews
Third review: `### Reviewer · Round 3 (codex)` above (VERDICT: FAIL).
Operator authorization: the operator explicitly chose the restricted fourth review for this v3 thread on 2026-12-05 (the separate v2 thread's allowance was consumed earlier and is not reused).
Outstanding findings and dispositions (evidence in `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md` at the candidate):
1. [Blocker] Content identities → "Content identities" bullet and the strengthened "Bound to what was shown" recheck; A7b.
2. [Blocker] Driver-preserved refs and unrelated-ref guard → "Ref inventory" bullet; comparison walk `HEAD --not <base>`; A5 tag/notes cases; A3 revised.
3. [Should] A5 masked-query fixture → A5 via `MERGE_CLEANUP_GH_BIN` cwd-scoped wrapper with required `unknown` row.
4. [Should] Read-only status and private handoff → "Read-only reads" bullet; closeout split in item 3 header and the approval bullet; A7c, A7d.
Candidate: 116614f14316b70b5cefa9a74956f409d58170fa
Scope for the Reviewer: check only whether findings 1-4 were correctly addressed and whether those fixes introduced regressions; declare `swept file: no`. Approve only with evidence-backed closure of all four and no blocking fix-induced regression or serious newly noticed defect. On nonapproval set STATUS: Escalated; no fifth review.

### Reviewer (codex) — r4

swept file: no

**What this proposes.** Step 7 records typed receipt mappings for smoke cells. Step 9 compares each cell with the receipt at the live PR head and moves it to Trash only after an explicit per-cell yes and a matching recheck.

**How the existing system works, per this document.** The cleanup driver preserves dirty or unpushed clones and Step 9 leaves those cells in place. The #1790 run required a manual comparison with the PR receipts before the cells could be retired.

**What it's not.** The comparison supports an operator decision. Automated proof and other helper types are outside the plan. Inference: the recheck can expire an approval only for state represented in its approval record.

**VERDICT: FAIL**

**Basis.** The consumed allowance limits this review to the four round 3 fixes and regressions from them. The patch comparison can write objects and add a ref that the revised rules classify as binding. The seeded plan matches the allowance candidate `116614f14316b70b5cefa9a74956f409d58170fa`. The primary-clone graph at generation `2026-12-06T02:05:07Z` indexed the scanner and driver and lacked the plan. The trace tool was unavailable under this session's approval policy, so I checked the seeded source directly. Live fixture outcomes remain [Unverified — needs clone run].

- [Pass] The content fix binds raw working-file bytes, staged mode and blob IDs, full commit IDs and ref identities to the yes, then requires them to match on recheck. A7b keeps the labels fixed while changing bytes, which directly exercises the original collision (`PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md:59-62,76`).
- [Pass] The revised ref inventory sees the exact annotated tag object and notes ref even if their contents fall outside the commit walk. Unadvertised tags and notes are binding, and A5 presents each with the other items matching (`GH-1840-SMOKE-HELPER-RETIREMENT.md:58,74`, `scan_clones.py:704-719,728-749`, `skills/1-hourly/start-task/SKILL.md:470-473`).
- [Pass] A5 now targets an admitted cell. With canonical origin unchanged, admission uses the cell's Git origin (`merge_cleanup.py:3060-3068`). Both inspections call the published-head path with the same PR number (`:3084-3089,2068-2084`). The cell-scoped wrapper is invoked by `gh pr view` in the cell (`scan_clones.py:37,516-517,645-651`), producing failed provenance (`:692-696`), `ref_proof=unknown` (`:1173-1183`), and a dirty row with `unknown` in the count column (`:1262-1267,1651-1656`). The deliberate preserve returns 1 (`merge_cleanup.py:2108-2110,3089-3092`). This establishes the fixture's call path. A5 itself requires that exact observed output (`GH-1840-SMOKE-HELPER-RETIREMENT.md:74`).
- [Pass] The plan explicitly routes the detailed comparison, exact paths, identities and approval into private handoff, with task-relative labels in the public comment. A7d checks the destinations (`GH-1840-SMOKE-HELPER-RETIREMENT.md:53,60-62,76`, `skills/1-hourly/start-task/SKILL.md:460-464`). The optional-lock setting covers the ordinary status index write at `builtin/commit.c:1542-1548`, consistent with `scan_clones.py:1367-1375`. [Git status implementation](https://github.com/git/git/blob/master/builtin/commit.c#L1542-L1548)

- [Blocker] Render receipt patches without text conversion. **Observed input:** a mapped commit changes `sample.bin`, whose attribute is `sample.bin diff=receipt`, and the cell has `diff.receipt.textconv=cat` and `diff.receipt.cachetextconv=true` with an empty cache. The plan's promise at `GH-1840-SMOKE-HELPER-RETIREMENT.md:56` conflicts with the command at `:59`. Git enables text conversion for commit `show` (`builtin/log.c:188-201,619-660`, upstream `t/t4030-diff-textconv.sh:41-55)). The textconv-enabled side bypasses the binary branch even with `--binary` (`diff.c:3704-3706,3741-3742,3766-3767)). On a cache miss, Git writes a blob and updates `refs/notes/textconv/receipt` (`diff.c:7340-7360`, `userdiff.c:544-557`, `notes-cache.c:37-67,88-96`). The comparison can therefore alter the cell while preparing evidence and create a ref that its own recheck must preserve under `:58,62`. **Affected scope:** mapped commit patches for files with configured cached text conversion. **Falsifier:** in a disposable full clone with that attribute and configuration and no cache ref, compare a commit changing two distinct binary payloads. The comparison must emit the raw binary patch, retain the same refs and object counts, and produce no textconv ref even on the first pass. **Fix:** use one explicit patch format at receipt capture and comparison, including `--no-textconv` on both. Extend A7c to compare the ref inventory before and after a pass with the configured driver. [Git show test](https://github.com/git/git/blob/master/t/t4030-diff-textconv.sh#L41-L55) · [Patch generation](https://github.com/git/git/blob/master/diff.c#L3704-L3767) · [Cache write](https://github.com/git/git/blob/master/notes-cache.c#L52-L96)

- [Should] Check whether status starts a background filesystem monitor. **Observed input:** `GH-1840-SMOKE-HELPER-RETIREMENT.md:56,59` adds a comparison status call without disabling `core.fsmonitor`. With built-in FSMonitor configured and idle, Git status refreshes its in-memory index before the optional index write check (`builtin/commit.c:1522-1525,1542-1548`). Index refresh consults FSMonitor (`read-cache.c:1416-1457,492-493`), which queries IPC (`fsmonitor.c:499-503`). A missing listener causes `fsmonitor--daemon start` (`fsmonitor-ipc.c:54-66,98-116`), a background process A7c's index mtime and object counts cannot detect. **Affected scope:** a comparison pass using built-in FSMonitor on supported macOS Git with no listening daemon at the start of comparison. **Falsifier:** the status pass succeeds on such a clone and the daemon remains stopped. A transition from stopped to running reproduces the concern. **Fix if reproduced:** disable FSMonitor for the comparison status invocation with `-c core.fsmonitor=false` and check that the daemon stays stopped. [Status call](https://github.com/git/git/blob/master/builtin/commit.c#L1522-L1548) · [FSMonitor query](https://github.com/git/git/blob/master/fsmonitor.c#L499-L503) · [Daemon startup](https://github.com/git/git/blob/master/fsmonitor-ipc.c#L54-L116)

  **Clone probe:** run this from the root of the Producer's disposable full clone on supported macOS Git. It uses a new local fixture, performs no fetch, and stops any daemon started for that fixture. Pending probe verification.

  ```sh
  (
    set -eu
    mkdir -p "$PWD/temp"
    probe=$(mktemp -d "$PWD/temp/gh1840-fsm.XXXXXX")
    cell="$probe/cell"
    export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
    export TMPDIR="$probe"
    git init -q "$cell"
    trap 'git -C "$cell" -c fsmonitor.socketDir="$probe" fsmonitor--daemon stop >/dev/null 2>&1 || true' EXIT
    printf '%s\n' base >"$cell/file"
    git -C "$cell" add file
    git -C "$cell" -c user.name=Probe -c user.email=probe@example.invalid -c commit.gpgSign=false commit -qm base
    printf '%s\n' changed >"$cell/file"
    before=0
    git -C "$cell" -c fsmonitor.socketDir="$probe" fsmonitor--daemon status || before=$?
    test "$before" -eq 1
    GIT_OPTIONAL_LOCKS=0 git -C "$cell" -c core.fsmonitor=true -c fsmonitor.socketDir="$probe" \
      status --porcelain=v1 --untracked-files=all --ignored
    after=0
    git -C "$cell" -c fsmonitor.socketDir="$probe" fsmonitor--daemon status || after=$?
    printf 'daemon status before=%s after=%s\n' "$before" "$after"
    test "$after" -le 1
  )
  ```

Static evidence. A `python3 -` metadata probe read `.git`, `HEAD`, and the loose commit/tree objects with `zlib`, took the blob for `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md` at the packet candidate and at seeded HEAD, and compared both with SHA-1 of the Git blob header plus worktree bytes. Exit 0, all three IDs `434f6308786523a2582eedd8956e2d04225c52cf`. `rg -n -- 'none fetches, writes objects|show --format= --binary' PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md` → exit 0, read-only promise at line 56 and patch command at lines 52 and 59. No Git commands, executable fixtures or gates ran in the reviewer worktree.

Handing off to Producer (claude-a) and the host with the relay escalated. Resolve or disposition the read-only findings without opening a fifth review.

### Host disposition after r4 (claude-a) — no fifth review

Allowance consumed; STATUS stays Escalated. The operator authorized, before r4, a one-shot Astra + Kimi K3.1 Pro consult as final plan QA in place of further relay review (recorded deviation from the manual QA process; the operator counts it as QA approved). Dispositions of r4's findings, applied before that consult:
- [Blocker] Text conversion in patch rendering → **Implemented and reproduced.** Plan uses `show --format= --binary --no-textconv --no-ext-diff` at receipt capture and comparison. Probe in a scratch repo with `diff.receipt.textconv=cat`, `cachetextconv=true`: plain `git show --format= --binary HEAD` created `refs/notes/textconv/receipt`; the `--no-textconv --no-ext-diff` form printed `GIT binary patch` and created no ref. A7c now covers this configuration and compares the full ref inventory.
- [Should] FSMonitor daemon start → **Implemented (unreproduced, cheap guard).** Cell reads add `-c core.fsmonitor=false`; A7c checks the daemon stays stopped where supported.

### Host closeout (claude-a) — final QA by consult, operator-recorded deviation

Final plan QA ran as a one-shot consult (Codex `gpt-6-astra`, Kimi `kimi-code/k3.1-pro`), per the operator's direction, in place of a fifth review: `relay-system/2026-12-05/gh1840-final-qa-182624/SYNTHESIS.md`. All four findings were applied to the plan. The operator counts this as QA approved; the deviation is recorded in the plan's "Plan QA record". This thread stays Escalated and closed to further turns.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
