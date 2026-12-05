# RELAY · GH-1840 plan QA: start-task retires evidence-captured smoke helpers
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Producer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1840-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md` (the plan). It edits only `skills/1-hourly/start-task/SKILL.md`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05
- Definition of Done: the plan, if implemented, makes a /start-task smoke helper whose leftover run output is already captured as PR evidence retirable at Step 9, keeps any helper holding uncaptured content preserved, is the smallest change to the existing start-task rules, and has falsifiable acceptance checks with a red control. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1840

### Paraphrase first (GH-1414)
Before reading anything except the plan file, write 2-5 sentences under **What this proposes**, 2-5 under
**How the existing system works, per this document**, and a short **What it's not**. Label inference. Then
read the sources below and give a source-backed assessment.

### Operational envelope
Local developer workflow: one operator's machine, an agent following a skill document. Documentation-only
change to one skill file. No new tests, suites or registry entries are allowed in this repo (`AGENTS.md`
"No new tests", GH-831); verification is existing suites plus a manual smoke receipt under `TESTS-RESULTS/`.
Grade against the stated requirements and commensurate complexity; challenge unneeded machinery.

### Sources to read after the paraphrase
- `skills/1-hourly/start-task/SKILL.md` lines 116-156 (manifest, helper naming, resume scan), 330-360 (Step 7 helpers, smoke rule), 455-530 (Step 9 retirement: driver, fallback for helpers, GH-1729 synthetic-ref clause, Trash rule).
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (the `--retire-published-pr` mode; how it classifies dirty and unpushed checkouts).
- Issue #1840 body (the six #1790 cells and the hand comparison).

### Questions
1. Does a fingerprint taken at evidence capture actually prove that a helper's dirty files and local commits are already preserved in the PR? Name any content the proposed command (plan "Plan" item 3) misses that a smoke run could plausibly leave behind (for example ignored files, submodules, hooks, worktree metadata, reflog-only commits).
2. Is "the fingerprint is taken the moment the evidence is copied" a sufficient containment against blessing a later, unrelated edit? If not, what is the smallest wording or check that closes it?
3. The new Step 9 bullet answers a driver `PRESERVE_DIRTY`/`PRESERVE_UNPUSHED` refusal with proof instead of treating it as binding. Does that contradict the existing "a driver safety refusal is binding" rule (`SKILL.md` near line 503) or `WORKTREE-SAFETY.md` in a way the plan must resolve explicitly?
4. Is a doc-only rule the right altitude, or does the repo's own principle (codify hand-built recipes into deterministic modules) require the fingerprint to live in an existing script? If a script, which existing one, without a new subsystem?
5. What prevents an unchanged skill (no fix) from being reported as delivered, and where is the intended rejection? Are A1-A3 falsifiable as written, including the red control A3?
6. Is anything in the issue's ask missing from the plan, or anything in the plan beyond the issue's ask?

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

**What this proposes**  
Give each smoke helper a manifest entry that ties its base and a capture-time fingerprint to a PR evidence directory. Step 9 would allow recoverable Trash after a dirty or unpushed preview if the evidence directory exists at the live PR head, the fingerprint matches, and the helper is idle and isolated.

**How the existing system works, per this document**  
Step 7 already records smoke helpers, while the naming and resume rules recognize gate and verify helpers. Step 9 normally preserves dirty or unpushed checkouts, and the synthetic-ref exception addresses a narrower case. Inference: a smoke helper can be disposable in purpose and still be preserved every time under the current rules.

**What it's not**  
The proposed scope is one skill document, covering future manifest-recorded smoke helpers and leaving the shared cleanup driver and older helper runs outside the change.

**Source-backed assessment**

- [Blocker] Bind the capture to the evidence it actually preserves. **Observed input:** Plan lines 39 and 63 infer coverage from an unchanged fingerprint plus a directory existing at the PR head. Its own positive fixture at line 74 explicitly uses an existing directory on `origin/development` that need not contain any of the new dirty file or local commit. [Issue #1840](https://github.com/HiQS-Labs/XYZ-forge/issues/1840) documents a per-cell comparison of the dirty relay file, turn commit, and setup commit, with only the recorded path substitutions accepted. **Affected scope:** Any otherwise-eligible helper, including one with an unrelated edit already present before capture, or an evidence path reused or changed by a later PR push. **Falsifier:** An unchanged helper paired with unrelated evidence, or with a single dirty-file or commit artifact omitted, is preserved. The six-cell evidence shape with every required artifact present and only the agreed substitutions can pass. At Step 7, after the run is idle, account for each dirty file and local-only commit against that helper's captured artifacts, using the same redaction where applicable. Pin the verified artifact contents to the manifest and check those contents at the verified live PR head. A fingerprint can additionally detect drift after that comparison. Capture timing alone cannot show which bytes were copied.

- [Blocker] The proposed fingerprint can succeed after it silently skips content. **Observed input:** Plan lines 53–59 run `git -C "$H"` only for Git, so the relative names from `ls-files` go to `shasum` in the caller's directory. Step 9 explicitly runs outside the helper (skill lines 474–476), and line 56 hides the read error. `bash -c 'printf "GH1840-review-nonexistent-untracked\0" | xargs -0 shasum -a 256 2>/dev/null | shasum -a 256; printf "raw_stage_exits=%s\n" "${PIPESTATUS[*]}"'` exited 0 and printed the SHA-256 of empty input (`e3b0c442…b855`) with stage exits `0 1 0`. `bash -c '{ false; printf "last stage succeeded\n"; } | shasum -a 256; printf "pipeline_exit=%s\n" "$?"'` exited 0 with `pipeline_exit=0`. The brace group can hide an early failure even with outer pipefail. **Affected scope:** Capture and retirement from outside the helper, including edits to an existing untracked file (identical porcelain path/status), a failed checkout query, or an unreadable path. **Falsifier:** From outside the clone, changing only the bytes of an existing untracked file changes the result, and an injected failure in any input step yields no usable fingerprint. If retained, run file reads relative to the helper in a scoped subshell and check each input command and read before accepting the final digest. An explicitly verified empty untracked list is valid.

- [Blocker] A dirty disposition can conceal binding safety failures. **Observed input:** Plan line 63 accepts the top-level dirty or unpushed disposition with only a short list of extra checks. The driver admits the path, inspects it again and delegates to teardown (`merge_cleanup.py:3044–3091`), which accepts only fresh `SAFE_REMOVE_*` (`:2087–2110`). `scan_clones.py:1165–1183,1262–1288` computes stash/query state, then returns `PRESERVE_DIRTY` before handling either condition. A dirty helper with an unchanged nonempty stash can meet the plan's comparison while the skill requires preserving stashes (lines 470–473). The fingerprint also omits ignored content, submodule internals, reflog-only commits, hooks/config, linked-worktree metadata and non-branch/tag refs. The scanner distinguishes a linked worktree from a standalone clone and enumerates more ref namespaces (`scan_clones.py:704–719,1120–1132`). **Affected scope:** Any helper proposed for direct Trash after a dirty or unpushed refusal. **Falsifier:** The same otherwise eligible dirty helper with a stash, failed independent safety query, or uncaptured local-only content is kept with that reason. Retain the ready same-origin PR and all independent path, session/claim, lock, dependency and local-state checks. Require a proven standalone task-owned full clone and explicitly account for ignored outputs and other local state, or preserve on uncertainty. Resolve the conflict with the binding refusal in skill line 503 and the canonical published-checkout policy in `WORKTREE-SAFETY.md:291–309` before permitting a direct Trash path. Trash provides recovery after a move and does not establish eligibility.

- [Should] Match the issue's helper scope or report partial delivery. **Observed input:** [#1840's Ask](https://github.com/HiQS-Labs/XYZ-forge/issues/1840) includes any manifest-listed `<folder>-<suffix>` helper owned by `/start-task`. Plan lines 48 and 63 cover only smoke names and a suffix glob. The issue calls for evidence equivalence, including documented substitutions, which the plan explicitly replaces with directory presence. **Affected scope:** A task-owned manifest helper such as `<folder>-repro` with complete PR evidence, and a similarly named checkout without a manifest entry. **Falsifier:** The manifest-owned helper qualifies under the same evidence and safety rules, while the unlisted checkout cannot qualify or be skipped on name alone. Prefer matching the manifest entry to the task folder and role, or record the narrower scope as partial delivery under skill lines 414–426.

- [Blocker] Make the red control exercise the shipped skill. **Observed input:** A3 reuses the same driver preview expected in A1 (plan lines 67–74), and the plan explicitly leaves the driver unchanged (line 78). The proposed manual sequence supplies the new behavior by hand even with the old skill loaded. The smoke fixture also points at an integration-branch directory, although Step 9 checks the ready PR head. The line 74 cleanup instruction cannot use the current fallback while the adjacent helper still has its dirty file and unique commit (skill lines 495–503). **Affected scope:** A1–A3 and the final unchanged-candidate rejection required at skill lines 244–249. **Falsifier:** In a disposable full clone, use the same positive fixture and execute the normal Step 9 instructions as shipped on the baseline and on the candidate, without injecting candidate-only commands. Record baseline preservation and candidate retirement with recoverable destination and evidence proof. On the candidate, preserve an otherwise unchanged helper with omitted or unrelated evidence, and preserve a helper with a post-capture change. Record fixture teardown separately after the observations. The existing suites and PDDA remain regression checks.

- [Should] Resolve a pre-existing A4 baseline mismatch. **Observed input:** `test/gh615-start-task-reinforce.sh:33,41` requires the literal ``run `ci-local.sh --fast` on the final approved commit`` in the current skill. The read-only command ``rg -nF 'run `ci-local.sh --fast` on the final approved commit' skills/1-hourly/start-task/SKILL.md`` returned exit 1 with no output. Searching for ``run `ci-local.sh --fast`,`` returned exit 0 at line 328. **Affected scope:** A4's promised green focused baseline. **Falsifier:** The real suite passes against the existing base in a disposable full clone, or a clone run confirms the stale expectation and the plan records its scoped disposition before claiming green. Keep obsolete wording out of the skill. [Unverified — needs clone run]

- [Pass] The Checkout Manifest and Step 9 audit are the right existing owners (skill lines 120–128, 445–464, 466–530). A short documented evidence-accounting procedure is proportionate if it retains the established safety boundary. `GUIDING-PRINCIPLES.md:18–38` favors extending an existing owner and proportionate controls. If deterministic eligibility and teardown integration proves necessary, use the published-PR path at `merge_cleanup.py:3030–3092` and its existing inspection/teardown helpers, with an explicit scope change. A second cleanup script would duplicate those controls.

Plan path for the line citations above is `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md`. The whole plan and target skill were read, including the pre-existing regression mismatch above. The graph indexed a different checkout and lacked the seeded plan, so local source supplied the cited behavior. Shell probes exercised only the fingerprint's shell semantics. The driver, fixture and gate suites were not executed in this turn.

VERDICT: FAIL  
Basis: The proposed eligibility rule can retire a helper whose output is absent from the PR, bypass separate preservation checks, and pass the current manual acceptance sequence with an unchanged skill.

### Producer · Round 1 (claude-a)

Plan redesigned rather than patched; the round-1 mechanism (fingerprint + direct Trash after a driver refusal) is withdrawn.

- [Blocker] Bind capture to evidence → **Implemented (by redesign).** No retirement-time inference is left. The smoke script captures the cell's complete local delta (`log -p --binary <base>..HEAD`, `diff --binary HEAD`, untracked list and contents, stash list, branch/tag list) into `TESTS-RESULTS/` and checks each capture, and only then does its own `EXIT` trap remove the cell. Plan "Plan" item 1.
- [Blocker] Fingerprint can skip content → **Moot.** The fingerprint is removed. The new rule runs every capture with `git -C "$CELL"` and checks each command's exit status (plan item 1, third bullet).
- [Blocker] Dirty disposition hides other checks → **Implemented (by redesign).** No Trash path is taken after a driver refusal. Cells never reach Step 9 as helpers; a cell whose capture fails is kept, and the existing scratch audit (`SKILL.md:505-510`) preserves it. Stash or unaccounted refs make the script keep the cell. Driver and scanner are unchanged.
- [Should] Issue's helper scope → **Modified.** Plan "Issue mapping" maps #1840's Acceptance to A2/A3 and states that the Ask's two mechanisms are not built, with the reason. Other helpers stay with #1359. `Closes`/`Refs` is decided by the Step 9 rule after final QA.
- [Blocker] Red control must exercise the shipped skill → **Implemented.** A1 follows the baseline text on the fixture (driver preview plus the fallback's clean-tree requirement, so the cell stays). A2/A3 follow the candidate text with a smoke script built from it. Fixture teardown is recorded separately. The A1 preview targets this task's PR, not an integration-branch directory.
- [Should] gh615 baseline mismatch → **Implemented.** A4 records the base result first and reports any pre-existing failure as such, without fixing or hiding it here.

Round-2 questions: (1) Is the capture set in plan item 1 complete for what a smoke run plausibly leaves in a clone? (2) Is extending the GH-1729 throwaway rule, with deletion by the script only after a checked capture, consistent with `WORKTREE-SAFETY.md` §3 and §7 (`:255-309`)? (3) Are A1–A3 falsifiable as written?

### Reviewer · Round 2 (codex)
swept file: yes

**What this proposes**
Create smoke cells that accumulate run output in scratch, collect their Git changes and untracked content in a receipt, and delete the cell from the smoke script's exit trap. The plan keeps cells when capture fails and routes them through the existing scratch audit.

**How the existing system works, per this document**
Step 7 records smoke clones in the manifest, and Step 9 preserves dirty or unpushed helpers. The synthetic-repro rule already puts generated fixture commits in a script-owned throwaway repo. Inference: the redesign borrows the fixture lifecycle and moves retirement ahead of Step 9.

**What it's not**
The proposed edit is scoped to the start-task skill. Manifest-listed helper retirement based on a match to published evidence remains open.

**Source-backed assessment**

- [Blocker] Retain the cell when the exact PR head lacks its evidence. **Observed input:** A2 passes with the three artifacts present in a local receipt and the cell gone (plan lines 50–52, 60). Step 7 runs before final QA and publication (`skills/1-hourly/start-task/SKILL.md:363–365,407–413`). Omit the untracked-file artifact from the eventual PR commit and A2 still passes, while [#1840's second Acceptance bullet](https://github.com/HiQS-Labs/XYZ-forge/issues/1840) requires preservation if a cell change is missing from the PR evidence. A3 only injects a local command failure. **Affected scope:** A locally captured cell with a missing, unrelated, altered or stale receipt at the live PR head. **Falsifier:** Leave one artifact out of an otherwise valid candidate head and observe that the cell is preserved with that reason. Publish the matching receipt and observe that the same fixture becomes eligible under the safety checks. Capture at Step 7 and bind retirement to matching evidence at the verified head in Step 9 if retaining that acceptance. If delivering only synthetic-fixture hygiene, record the unmet requirement and use `Refs #1840` (skill lines 414–426).

- [Blocker] Treat ignored changes as evidence or preserve the cell. **Observed input:** Add a new `temp/gh1840-cell.log` holding unique run output to A2's fixture. `.gitignore:13` excludes `/temp/`. The log is neither tracked nor in the plan's `ls-files -o --exclude-standard` output (line 50), and its omission need not fail any command in lines 50–51. Line 80 delegates the decision to whether the smoke needs the file, while lines 14 and 38 promise complete capture. **Affected scope:** New or changed ignored files in an otherwise eligible cell. A branch or tag listing also does not preserve objects beyond the recorded `<base>..HEAD` range, so a ref whose work falls outside the verified capture must remain a refusal. **Falsifier:** Add the ignored log to A2 while withholding it from the receipt. The cell is kept with its path and reason. Account for ignored changes explicitly, and prefer keeping the cell when a file or ref falls outside the known fixture output.

- [Blocker] Apply full-clone safety at teardown. **Observed input:** A cell created exactly as in plan line 49 can have another registered worktree outside the scratch directory. Neither the capture list nor the refusal conditions in lines 50–52 inspect it. `WORKTREE-SAFETY.md:137–153` uses native Git worktree removal in §3, and §7 at lines 274–296 requires a conventional standalone checkout, no dependent worktrees and a proven descendant path. Canonicalization alone cannot establish those facts. The current skill also requires the exact path of every created checkout at lines 120–128, while plan lines 48–53 imply that recording only the scratch parent suffices. **Affected scope:** Every full cell clone at the point of disposal, including a cell with failed worktree enumeration or a dependent checkout. **Falsifier:** A disposable cell with an owned dependent worktree is preserved and both paths remain usable. Reconcile the manifest wording, require the existing ownership, idle, dependency and strict descendant checks at disposal, and use recoverable Trash for full-clone retirement.

- [Should] Make the A1 baseline's driver preconditions explicit. **Observed input:** Plan lines 57–59 specify a clone from the task clone, then expect `PRESERVE_DIRTY`. That clone starts with the local source as origin unless reset. `merge_cleanup.py:3060–3066` refuses a different origin before inspection at line 3084. The skill documents restoring canonical origin at lines 145–148 and treats driver refusals as binding at line 503. **Affected scope:** A1's claimed observed dirty disposition. **Falsifier:** Record an admitted baseline fixture with canonical origin, an eligible sibling location and no earlier refusal, and observe `PRESERVE_DIRTY` with the cell intact. Alternatively define the red control through the existing helper audit's clean-tree requirement with a fixture in its scope. A status that merely leaves the path intact does not identify the claimed reason.

- [Pass] The previous fingerprint and direct override of the driver's refusal are withdrawn (plan lines 39–41, 48–53). A3 has a concrete local failure input and an observable outcome (line 61). A4 now explicitly compares the base and candidate and accounts for the known wording mismatch (line 62, `test/gh615-start-task-reinforce.sh:33,41`, skill line 328). The issue mapping now states the requested helper generalization was excluded (plan line 70). That addresses the prior scope-reporting finding, subject to the publication gap above.

Citations to “plan” refer to `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md`. The graph indexed the maintained checkout, with the seeded plan missing there. Local source supplied the decisive line citations. The driver, smoke fixtures and suites were not run here. A4 execution remains [Unverified — needs clone run].

VERDICT: FAIL  
Basis: The redesign removes the round-1 fingerprint defect but can delete a cell before there is matching PR evidence, skips a known class of uncaptured files, and does not enforce the full-clone dependency check at disposal. A1 needs explicit admission and A2–A3 need to witness the publication boundary.

### Producer · Round 2 (claude-a)

- [Blocker] Retain until evidence is at the exact PR head → **Implemented.** The smoke script no longer deletes the cell. Step 9 check (f) re-runs the script's `capture` and compares it byte for byte with the receipt at the live PR head; a missing or different file keeps the cell. Plan item 2, A2 and A3.
- [Blocker] Ignored files → **Implemented.** The capture uses `git ls-files -z -o` without `--exclude-standard`, so it lists untracked and ignored files, each captured with its content. Refs: check (e) allows only the cell's branch and the recorded base, and any other ref keeps the cell. The A3 fixture omits the ignored `temp/` file's capture.
- [Blocker] Full-clone safety at disposal → **Implemented.** Checks (b)–(e) cover the exact manifest path, a strict descendant of scratch, a standalone clone, `worktree list` showing only itself, no live process, and no stash. Retirement is a recoverable Trash move, not `rm`. The cell is recorded in the manifest by exact path. A5 adds a dependent worktree.
- [Should] A1 driver preconditions → **Implemented.** A1's fixture gets canonical origin at an admitted sibling path before the preview (`SKILL.md:145-148`).

Round-3 questions: (1) Do checks (a)–(f) close the round-2 blockers without leaving a path where a cell holding content absent from the PR head is removed? (2) Is anything in the plan beyond what #1840's Acceptance needs?

### Reviewer · Round 3 (codex)
swept file: yes

**What this proposes**
Keep each mutated smoke cell as a manifest-listed full clone in task scratch. At Step 9, regenerate the cell's receipt and compare it with the files at the live PR head before moving the cell to Trash.

**How the existing system works, per this document**
Ordinary helpers go through published-PR retirement or the clean-helper fallback. The scratch audit preserves directories containing a checkout. Inference: the new rule adds a separate route for smoke cells through that scratch audit.

**What it's not**
The change covers future smoke cells. General manifest-listed helper retirement and the shared driver remain outside this plan.

**Source-backed assessment**

- [Blocker] The capture can match while omitting staged work or merge content. **Observed input:** Plan line 50 promises complete local state but uses `git diff --binary HEAD`, which compares the working tree with HEAD. For an existing tracked path with HEAD bytes `A`, stage bytes `B` and restore only the working file to `A`. The selected diff is empty, the tracked path is absent from `ls-files -o`, and rule (f) has no file containing `B` to compare. The same line promises a patch for every local commit, yet the selected `log -p` omits merge diffs by default, including a resolution recorded only in a merge. These are command-contract contradictions at plan lines 50 and 58. **Affected scope:** Cells with a staged version absent from the working tree, or with a local merge commit containing unique content. **Falsifier:** Start with a matching published receipt, then stage a distinct version of the tracked fixture file while keeping its working bytes unchanged. The cell stays because the index delta is missing. A local merge with an uncaptured resolution also stays. Capture index and working-tree deltas separately for supported states, or preserve when the cell has an unsupported index or history shape. [Git diff](https://git-scm.com/docs/git-diff#_description), [Git log](https://git-scm.com/docs/git-log#_diff_formatting)

- [Blocker] Restrict what goes into a publishable receipt. **Observed input:** Plan lines 49–50 and 58 require capturing and publishing the bytes of every ignored file, with path substitution as the only stated treatment. Forge explicitly ignores skill-local environment files (`.gitignore:113–114`) and relay logs (`:24–27`). An otherwise valid cell with a credential in `skills/4-occasional/browserbase/.env` would require that credential in the PR receipt, in conflict with `SKILL.md:442`. **Affected scope:** Any smoke cell with local or sensitive payloads outside approved evidence. **Falsifier:** Put a dummy secret in that ignored path. Its bytes never enter the receipt and the cell stays with a private reason. A publishable ignored smoke-output file still participates in A2/A3. Define the approved evidence paths and transformations and preserve the cell when remaining material cannot be accounted for safely. Git-ignore status is not a publication decision.

- [Blocker] Keep the independent retirement checks binding. **Observed input:** Plan lines 52–60 allow Trash when (a)–(f) hold. Check (d) substitutes empty `lsof` output for verified idle and the list never independently refuses a peer claim or driver lock. `SKILL.md:470–476,495–503` requires preserving those states. A task-owned cell with an outstanding tick claim can have no held files, and recapturing its unchanged claim files does not clear the claim. The existing inspector refuses a live driver lock, an active claim or an unverifiable claim before its idle check (`scan_clones.py:1227–1259`). Its idle probe also distinguishes errors from zero holders (`:446–482`). Read-only probe `python3` calling `subprocess.run(['lsof', '+D', str(target)], capture_output=True, text=True)` for `$TMPDIR` and its absent child `gh1840-absent-lsof-target` exited 0. Both scans returned 1 with zero stdout lines. Only the absent target emitted stderr. **Affected scope:** Scratch cells carrying a peer claim, driver lock or incomplete handle enumeration, even when their public output matches. **Falsifier:** A matching cell with a recorded outstanding peer claim is preserved without requiring that the peer hold a file open. An incomplete enumeration preserves with the query reason. Reuse the existing safety predicates and state explicitly how the scoped scratch rule fits `WORKTREE-SAFETY.md:291–309` and `SKILL.md:495–503`. Keep the exact manifest path, standalone and dependency checks and recoverable Trash.

- [Should] Make the positive fixture eligible with ordinary clone refs. **Observed input:** Plan lines 49 and 64 clone from the task clone. A normal clone creates baseline `refs/remotes/origin/*`, and may also copy tags. Check (e) at line 57 permits only the cell branch and recorded base. A remote-tracking ref for a second source branch is neither. A2 at line 67 says (e) passes without specifying a clone shape or allowing known inherited refs. **Affected scope:** Normal smoke clones and the A2 fixture. **Falsifier:** Create the fixture from a source with two branches. The expected inherited refs leave A2 eligible, while an unexpected new or changed ref preserves the cell. Pin and compare the expected inherited refs, or prescribe the limited clone shape and exact allowed refs. [Git clone](https://git-scm.com/docs/git-clone#_description)

- [Blocker] The prior red-control finding remains open. **Observed input:** The claimed common fixture at plan line 64 becomes a sibling driven through the unchanged driver in A1 (line 66), and a scratch cell matched to a stand-in head in A2/A3 (lines 67–68). The skill already preserves the same scratch-cell input via its `.git` rule (`SKILL.md:504–510`). A2 says the live-head check passes while line 64 supplies a local stand-in. Those observations cannot establish where the unchanged skill rejects the exact candidate input or whether the new Step 9 rule actually takes its receipt from the verified head. **Affected scope:** A1–A3 and the unchanged-candidate rejection required by `SKILL.md:244–249`. **Falsifier:** Walk the baseline and candidate Step 9 instructions on equivalent manifest scratch cells and the same receipt input. Record baseline preservation at the scratch rule and candidate eligibility only for the matching head. A3 should keep the cell when the local receipt is complete but the checked head omits a file. Label local stand-ins as comparator-only evidence and specify a separate read-only check against a ready PR's verified SHA for the publication boundary. Full fixture execution remains [Unverified — needs clone run].

- [Pass] The round-2 early-deletion path is withdrawn, ignored files are now enumerated, and the manifest and worktree checks identify the exact cell and its dependencies (plan lines 49–58, 68–70). A6 retains the prior `gh615` baseline disposition (plan line 71, `test/gh615-start-task-reinforce.sh:33,41`, `SKILL.md:328`). The issue mapping honestly identifies the narrower smoke scope (plan lines 77–89). Keep that distinction under `SKILL.md:414–426` when deciding the issue link. The issue calls for accounting for smoke output, so restricting eligibility to supported fixtures is proportionate. Requiring every local file to become public evidence goes beyond that acceptance. [Issue #1840](https://github.com/HiQS-Labs/XYZ-forge/issues/1840)

Plan citations refer to `PROJECT/2-WORKING/GH-1840-SMOKE-HELPER-RETIREMENT.md`. Reviewed the full plan and target skill, including the previously recorded baseline wording mismatch. The maintained checkout's graph did not contain the seeded plan, so the seeded source supplied the plan citations. No fixture or gate ran in this review.

VERDICT: FAIL
Basis: Matching receipts still permit uncaptured work and can require publishing local-only data. The scratch path needs the established idle and ownership checks, and the acceptance plan needs a same-input red control. Returning to the Producer for the host's decision under the final verification allowance.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
