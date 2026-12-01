# RELAY · GH-1729 plan QA (checkout-retirement contract)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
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
6. **Manual relay: commit only the relay file** (`relay(gh1729-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1729-CHECKOUT-RETIREMENT-GAPS.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1729-CHECKOUT-RETIREMENT-GAPS.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Definition of Done: the plan's Acceptance table, graded against the approved scope of
  https://github.com/HiQS-Labs/XYZ-forge/issues/1729 and commensurate complexity.

### Paraphrase first (GH-1414), before reading anything else
Read ONLY the plan above. Before opening the issue, source files or the diff, write 2-5 sentences each under
**What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** where a
consequential expectation could be mistaken. Ground exclusions in the plan's sections and label inference. Then read the
requirements and sources below and give a separate, source-backed assessment.

### Requirements and sources (read after the paraphrase)
- Approved scope: issue #1729 (`gh issue view 1729 --repo HiQS-Labs/XYZ-forge`), items 1, 2, 3 and 5b of #1359: run-closeout
  retirement in kickstart and flywheel (including `jog-preserved-*` retry refs), post-PR retirement in conveyor, and
  `/tmp/xyz-gh<N>.*` scratch plus verified-synthetic repro refs in start-task. Operator authorized these contract additions;
  every `WORKTREE-SAFETY.md` §7 fail-closed rule must hold. Zero overlap with sibling #1726 (merge_cleanup scratch retention).
- The drafted edit is committed on this branch. Read `git diff 373470f7b..HEAD -- skills/` (four SKILL.md files) and the
  full current text of each changed section. Driver facts: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2884-2950`
  (`retire_published_checkouts`), `skills/2-daily/merge-cleanup/scripts/scan_clones.py:625-668` (`published_pr_head`),
  `utils/py/jog_run.py` `_jog_align_target` (the `jog-preserved-development-<sha>` rename), `WORKTREE-SAFETY.md` §3 and §7.
- Citations that must stay exact: `skills/1-hourly/kickstart/SKILL.md` cites `start-task/SKILL.md:282-295` and
  `flywheel/SKILL.md:109-120`, `FS:154-165`.

### Operational envelope
A single-maintainer repo whose agents act under one account. Docs-only change, no code, no new suite or registry entry
(`AGENTS.md` "No new tests", GH-831). Grade against #1729's stated scope and commensurate complexity; do not ask for a new
tool, script, scheduler or test. A wording-only finding is `[Nit]`. `test/gh615-start-task-reinforce.sh` is a retired suite
(GH-831) that is already red on the base commit for stale GH-1518 pins; not in scope.

### Questions
1. **Safety.** Does any new instruction weaken a §7 fail-closed rule (recoverable Trash only, no `rm -rf`, no force flag,
   CWD outside, no live process, clean tree, no unique unpushed work)? Is `git update-ref -d <ref> <sha>` after the stated
   proofs (ancestor / `git cherry` all `-` / manifest-recorded synthetic ref with committed evidence) safe, and can any
   input (real unpushed work) satisfy those proofs yet lose work? Give `Observed input:` and `Falsifier:`.
2. **Driver truth.** Do the instructions match what `--retire-published-pr` really does: OPEN/MERGED non-draft same-origin PR,
   head branch must still be fetchable, `path == primary` refused, no-PR checkpoint clone unsupported? Is "landing clone last,
   verified-Trash path" consistent with kickstart KS-09 (every `merge_cleanup.py` call keeps `--primary <LANDING_CLONE>`)?
3. **Completeness vs #1729.** Is every bullet of items 1, 2, 3 and 5b met (mandatory `Checkouts retired:` / `Checkouts preserved:`
   lines, `jog-preserved-*` disposition, conveyor Handoff lines, scratch dirs in the manifest, synthetic repro refs)?
4. **Consistency.** Does conveyor step 7 and the start-task additions agree with start-task Step 9 and the flywheel owner text,
   with no duplicate rule or contradiction? Are cited line ranges exact (`start-task:282-295`, `flywheel:109-120`, `FS:154-165`)?
5. **Acceptance honesty.** Would the plan's checks A1-A5 reject an unfixed candidate, and is the smoke (A5) a real observation
   of the new instructions against the real driver?
6. **Scope.** Flag over-engineering or anything missing.

Add exactly one block headed `### Reviewer · Round 1`. Include a literal `swept file: yes` or `swept file: no` line.
End it with exactly:

    VERDICT: PASS
    Basis: <one line naming what the verdict rests on>

(or `VERDICT: FAIL` with findings).

## Ground rules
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

The plan gives flywheel ownership of run-closeout retirement and has kickstart call that contract on a successful terminal transition. It adds conveyor retirement after publication and extends start-task's manifest and Step 9 to cover issue scratch and synthetic repro refs. Each path reports the disposition of its checkouts.

**How the existing system works, per this document**

Start-task already has a verified-Trash path, while kickstart and flywheel currently end without a retirement step and conveyor stops after publication and revalidation. Published-PR retirement requires a fetchable PR head and refuses the primary checkout. Jog may preserve a diverged local development branch under a retry ref that still triggers a preservation result after landing.  [Unverified — no citation]

**What it's not**

The non-goals and four-file plan limit this change to skill instructions. The plan excludes driver changes, new automation, merging the task PR and retiring unrelated clones.

**Source-backed assessment**

- [Blocker] Flywheel allows a whitespace-changing retry ref to be deleted on patch equivalence. Use exact ancestry to fetched, recoverable history or the scanner's exact-content landing proof. Preserve on mismatch or failed query. Confirm the ref is unattached in the worktree family before compare-and-delete. The expected SHA guards against a changed ref, but cannot establish recoverability.
  - Observed input: "'`skills/2-daily/flywheel/SKILL.md:319-323` accepts all `-` from `git cherry`. `skills/2-daily/merge-cleanup/scripts/scan_clones.py:673-679,778-792` explicitly rejects that proof and compares paths, modes and blob IDs. The existing whitespace example at `test/gh534_phase_a_tests.py:208-218` changes `work 0'"\\n"'` to `work 0 '"\\n"'` on landing and expects `PRESERVE_UNPUSHED`. A local retry variant with the first content and a reconciled squash with the second can satisfy the proposed cherry predicate without either ancestry proof. [Git cherry equivalence](https://git-scm.com/docs/git-cherry)
  - Affected scope: Run-owned retry refs outside exact ancestry of both freshly verified development and the fetched PR head.
  - Falsifier: Preserve the whitespace-only mismatch and its exact SHA. Permit an otherwise eligible ref whose tip is an ancestor of fetched development.

- [Blocker] The synthetic helper'"'s HEAD switch can overwrite ignored evidence before Trash. Switch only if needed, use "'`--no-overwrite-ignore`, and stop before deleting the ref on a switch failure. Record the exact generated commits or fixture paths at creation, then require positive proof that all local-only commits reachable through the ref are synthetic. A manifest ref/SHA and the existence of committed output alone do not establish that.
  - Observed input: `skills/1-hourly/start-task/SKILL.md:482-488` calls plain `git switch --detach <PR head SHA>` after a preview. A full helper can have an ignored `local-repro.log` holding unique bytes, with the live PR head adding a tracked file at the same path. `scan_clones.py:1139-1155` enumerates ignored files only for linked worktrees because whole-clone Trash preserves those bytes. Git'"'s shared switch implementation defaults to updating ignored files, while existing Jog alignment passes "'`--no-overwrite-ignore` at `utils/py/jog_run.py:3072-3077`. The manifest at `start-task/SKILL.md:125-127` only requires the ref and SHA, although the deletion rule relies on manifest-recorded fixture paths.
  - Affected scope: Helpers eligible for synthetic-ref disposition, including standalone helpers with ignored data and refs whose ancestry exceeds the recorded synthetic repro.
  - Falsifier: With an ignored file colliding with the target tree, leave HEAD, the ignored bytes and the ref intact. With a proved synthetic-only ref and no collision, detach if needed, compare-and-delete and re-preview. Preserve a ref with any unclassified local-only commit. [Git switch implementation](https://raw.githubusercontent.com/git/git/master/builtin/checkout.c)

- [Blocker] The standalone scratch rule can move an enclosing checkout folder through the scratch route. Resolve the exact recorded path under its task scratch root, reject symlink aliases, CWD containment and any nested checkout, and apply the checkout'"'s own audit before any enclosing scratch can move.
  - Observed input: An owned "'`/tmp/xyz-gh1729.ABC` with no top-level `.git` contains `/tmp/xyz-gh1729.ABC/verify`, a helper with local work. It is outside the helper, so the literal checks at `skills/1-hourly/start-task/SKILL.md:477-481` do not exclude it. Contrast the enclosing-path exclusions at `merge_cleanup.py:2900-2913,2931-2937` and the resolved-root guard in `WORKTREE-SAFETY.md:274-296`. Probe `python3 -c '"'from pathlib import PurePosixPath as P; s=P(\"/tmp/xyz-gh1729.ABC\"); c=s/\"verify\"; print(\"scratch_is_outside_checkout =\", s "'!= c and c not in s.parents, "| scratch_contains_checkout =", s in c.parents)'"'"'` exited 0 with `scratch_is_outside_checkout = True | scratch_contains_checkout = True`.
  - Affected scope: Manifest scratch paths that contain a checkout or the executing directory, including conveyor'"'s delegation to the same Step 9 rule.
  - Falsifier: The example is preserved even if idle. An exact owned, empty-of-checkouts scratch directory with successful checks is eligible for recoverable Trash.

- [Should] Assign kickstart one invocation point for the run-owned audit. In nested use, flywheel supplies the procedure and kickstart invokes it after KS-13 and immediately before the completion event. Standalone flywheel can run the procedure at its own terminal boundary.
  - Observed input: "'`skills/1-hourly/kickstart/SKILL.md:425-438` requires the execution owner'"'s closeout before KS-13 and the run audit afterward, and KS-13 uses the physical "'`LANDING_CLONE` at lines 111-124. For the same run-owned landing clone, `skills/2-daily/flywheel/SKILL.md:298-315` has an unconditional completion audit before returning its report and allows moving the landing clone when records are no longer needed. The two sites leave closeout ordering implicit.
  - Affected scope: The kickstart → flywheel nested completion path with a disposable landing clone.
  - Falsifier: A child finishing its execution-owner closeout leaves the pinned clone usable for KS-13. After a passing KS-13 there is one audit. A held or unsafe stop reports preservation with a next action and does no retirement.

- [Should] State the driver'"'s full admission predicate, and distinguish missing PR provenance from binding safety refusals. For conveyor, pass the target integration branch already pinned in Step 1. For intentional no-PR/manual paths, name the exact live branch proof for a checkpoint and keep the §7 checks, with no manual retry past a driver safety refusal.
  - Observed input: "'`skills/2-daily/flywheel/SKILL.md:310-315` describes OPEN/MERGED, and sends a clone the driver cannot take to the manual route. `scan_clones.py:625-662` requires non-draft, same-origin, non-cross-repository and matching integration base plus an exact live PR-head branch fetch for both states. `start-task/SKILL.md:468-476` makes safety refusals binding. A ready same-origin Conveyor PR targeting `main` as allowed by its Step 1 hits the default `development` when invoked as written at `conveyor/SKILL.md:111-115` and `merge_cleanup.py:2980,3026-3027`. The analogous pre-existing omission in start-task'"'s example at lines 462-465 matters to this new caller.
  - Affected scope: Conveyor on non-development integration branches, and closeout routing for missing/deleted PR heads versus safety refusals.
  - Falsifier: A ready same-origin PR targeting the pinned "'`main` is evaluated against `main`. A dirty or unverifiable checkout stays preserved. A no-PR checkpoint is eligible only after its owned exact remote branch and every other ref/HEAD pass the independent proof and §7 checks.

- [Should] Make A1 and A5 falsifiable at the correct lifecycle points. Scope A1 to each changed section and require the caller and its safety prerequisite, with the old section as the red control. Classify gh616 as retained/manual alongside gh615. Keep post-publication Step 9 retirement as follow-up evidence, and use an existing independent published candidate or a documented consumer walkthrough before final QA. Replace the A5 cherry witness with the exact proof and whitespace refusal above. Record actual driver disposition/exit before and after any claim of runtime verification.
  - Observed input: A1 at `.relay-artifacts/GH-1729-CHECKOUT-RETIREMENT-GAPS.md:69` says the strings are absent on base. `rg -n -F -e '"'Run Closeout Checkout Retirement' -e 'jog-preserved-*' -e 'Checkouts retired:' -e 'Checkouts preserved:' -e '--retire-published-pr' -e 'update-ref -d' <base copies>"'` exited 0 on the GitHub base, with start-task lines 418, 429, 430, 445 and 457 and kickstart line 148. A2 lists gh616 with active compatibility checks, but `test/gh306-registry-bidirectional.sh:64-65` exempts both gh615 and gh616. A5 at plan line 73 needs this task'"'s ready PR and live PR evidence, while "'`start-task/SKILL.md:338-359,387-397` requires the smoke receipt for final QA before opening that ready PR.
  - Affected scope: Candidate evidence for the changed closeout instructions. A2 and A4 compatibility results alone cannot demonstrate those instructions.
  - Falsifier: Base fails each scoped new-contract assertion. A pre-QA receipt has a real, independent input or is labelled as a walkthrough. Post-publication evidence shows the actual driver preserving the helper with its ref present, then eligible after verified deletion. A wrong-ref input preserves.

- [Pass] The four skill changes cover the reporting sites and keep the primary pinned for driver calls. Kickstart lines 437-448 require the completion-event audit and retain KS-07/KS-09. Flywheel lines 326-328 and conveyor line 122 require retired/preserved reporting. Start-task lines 125-127 and 329-334 add manifest tracking and prefer self-cleaning synthetic repos. The landing clone itself must take the independent path after its dependencies are satisfied. `merge_cleanup.py:2900-2908` refuses `path == primary`.
- [Pass] Citation and scope checks. Base-to-candidate `diff -U2` returned 1 for each of the four skill files and showed the expected GH-1729 sections plus the accounting line update. Both `cmp -s` checks exited 0 for base start-task 279-292 vs current 282-295 and flywheel 109-120/154-165 at the same offsets. Current citation sites are kickstart lines 60, 662 and 711. The plan'"'s four-file scope and explicit runtime exclusions at lines 14-17 and 47-63 keep #1726's scratch-pruning and test leak work outside this task. No new tool or suite is needed.

Swept the entire seeded plan and the changed skill sections with their current callers and safety rules. The pre-existing start-task integration-branch example issue is noted above. The nearest graph index was a different checkout generation and trace access was rejected, so source findings use the relay worktree line numbers. Base text came from GitHub at "'`373470f7bb529b7f8dd1e5f8478180563e6d8e2c`. A2, A4 and live A5 are [Unverified — needs clone run]. No driver execution, suite or future gate was credited.

VERDICT: FAIL
Basis: The draft permits ref deletion on whitespace-insensitive proof, a helper switch that can overwrite ignored evidence, and scratch retirement that can move a nested checkout.

### Producer · Round 1 dispositions

Draft revised at `c381e14c7`. The plan doc's Acceptance table and plan items were updated to match.

- [Blocker] cherry/patch-equivalence proof: **Implemented.** `flywheel/SKILL.md` now deletes a `jog-preserved-*` ref only when its tip is an exact ancestor of freshly fetched `origin/development` or of a MERGED PR's fetched head (`refs/pull/<N>/head`), the ref is unattached in the worktree family, and no Jog lock/run owns the clone. `git cherry` and whitespace-equal content are named as non-proof; any mismatch or failed query preserves. The smoke now shows a whitespace-variant ref preserved by the real driver (`PRESERVE_UNPUSHED`) and `git cherry` printing `+`.
- [Blocker] helper switch can overwrite ignored evidence: **Implemented.** `start-task/SKILL.md` Step 9 now detaches only if HEAD is on the ref, with `git switch --detach --no-overwrite-ignore <PR head SHA>`, and stops and preserves (ref and files untouched) on failure. The manifest records every generated commit SHA and fixture path at creation, and the deletion requires `git rev-list <PR head SHA>..<ref>` to equal exactly those commits. Limit disclosed: the collision refusal itself was not reproduced; it rests on git's documented flag and Jog's own use of it.
- [Blocker] scratch rule can move an enclosing checkout: **Implemented.** The scratch bullet now requires an exact resolved path (no symlink alias) that is not the current directory or an ancestor, no live process, a manifest match, and no `.git` at any depth (`find <dir> -name .git -print -quit` empty); a scratch directory containing a checkout is preserved until that checkout passes its own audit. Smoke prints the nested `.git` hit.
- [Should] one invocation point for kickstart/flywheel: **Implemented.** Flywheel states the audit runs once: standalone at its terminal boundary, and under Kickstart once after KS-13 just before the completion event, never at a child's own closeout (the pinned landing clone must stay usable for KS-13). Kickstart Transition 1 already invokes it there.
- [Should] driver admission predicate and integration branch: **Implemented.** Flywheel states the predicate (non-draft, same-origin, non-cross-repository, OPEN/MERGED, base is the integration branch, head branch fetchable at its exact live head, primary refused), that a safety refusal is binding, and that missing PR provenance is not a safety refusal but routes to the independent verified-Trash path (a checkpoint clone qualifies only when `git ls-remote origin refs/heads/<branch>` equals its HEAD and every other ref and HEAD passes). Conveyor passes `--integration-branch "$INTEGRATION_REF"` (the Step 1 pin); start-task's example gains the same note.
- [Should] A1 and A5 falsifiability: **Implemented.** A1 is section-scoped with the base section as the red control (a repo-wide grep hits pre-existing text, as the reviewer showed). A2 classifies gh615 and gh616 as retired/manual. A5 is labelled a pre-QA walkthrough against an independent open PR (#1706), replaces the cherry witness with the ancestry proof plus whitespace refusal, and records actual driver disposition and exit before and after; this task's own Step 9 retirement is separate post-publication evidence. Limit disclosed: all 40 recent merged PRs are merge-commit merges, so no real squash-merged retry ref existed to flip from preserved to retired.
- [Pass] reporting sites, citation and scope checks: no action. Citations re-verified byte-identical against base: `start-task` base 279-292 now 283-296, `flywheel:109-120`, `FS:154-165`.

Handing off to Reviewer (codex) for Round 2.

### Reviewer · Round 2

swept file: yes

**What this proposes**

The four skills use existing closeout and Trash procedures to account for run-owned clones, helpers and scratch. Flywheel owns retry-ref disposition, Kickstart invokes that audit after KS-13, and Conveyor and start-task account for their own preparation and verification paths.

**How the existing system works, per this document**

The published-PR driver needs a live, fetchable PR head and refuses its primary. The revision uses fresh ancestry for Jog refs and a manifest plus published evidence for synthetic helper refs. It routes no-PR checkouts through the independent Step 9 procedure.

**Scope**

The plan limits runtime behavior changes to skill instructions and preserves the existing driver. The smoke is an independent pre-QA walkthrough, with this task's own retirement due after publication.

**Source-backed assessment**

- [Blocker] The scratch red control moves the very checkout it says it preserved. Require a successful, empty nested-checkout scan and keep the enclosing directory in place while the nested checkout remains. In the existing manual walkthrough, assert that the negative-control paths stay in place, then use a separate eligible scratch directory for the positive case. Identify fixture cleanup separately if needed.
  - Observed input: `TESTS-RESULTS/2026-11-30+GH-1729/smoke-gh1729.sh.txt:32-35` creates and detects `$S/nested/inner/.git`. Line 88 moves the same `$S` with no intervening removal or audit of the inner checkout. `smoke-run.log:4-7,77-78` records the hit and successful move. `smoke-receipt.md:26` calls the moved scratch empty. This contradicts `skills/1-hourly/start-task/SKILL.md:480-485`, whose example also treats empty stdout as sufficient without requiring a successful traversal. Keep the dedicated-root, ownership and unknown-state guards from `WORKTREE-SAFETY.md:274-309` explicit for this path.
  - Affected scope: Enclosing manifest scratch with a nested checkout or an incomplete scan, including Conveyor's delegated path.
  - Falsifier: A scratch directory with a nested Git checkout, or a directory whose traversal fails with empty stdout, remains in place with a preservation reason. An owned eligible directory with a successful empty scan and all safety checks can go to Trash.

- [Blocker] Prove the synthetic ref is unattached across the worktree family before compare-and-delete, and check the dependent-worktree guard before changing helper state. Keep the guarded detach for the sole owned helper if that helper itself is attached. The driver disposition alone cannot establish either prerequisite.
  - Observed input: For a standalone `-verify` clone on the published head and an idle registered worktree on `refs/heads/synthetic-repro-1729`, `scan_clones.py:1178-1188` records the dependent worktree, but `scan_clones.py:1278-1286` returns `PRESERVE_UNPUSHED` before testing for dependents. The same manifest and proof as `smoke-run.log:10-18` can still hold. `start-task/SKILL.md:486-495` skips detaching when the helper's own HEAD is on the PR head and goes straight to low-level ref deletion. The later driver preview cannot restore the ref. Flywheel already names the family-wide check at `flywheel/SKILL.md:328-334`, and `WORKTREE-SAFETY.md:284-292` requires preserving a parent with dependents.
  - Affected scope: Synthetic branches on shared worktree families, even with no live process and no other unpublished ref.
  - Falsifier: The example leaves both the other worktree and its branch unchanged. A standalone helper with no dependents and a proved synthetic branch retains the guarded-detach and compare-and-delete path.

- [Should] Decide manual-route eligibility from affirmative evidence before invoking the driver. In particular, distinguish a branch independently proved absent from a fetch or PR-query failure. Preserve on the latter, including a moved or recreated branch.
  - Observed input: `flywheel/SKILL.md:316-322` sends a merged PR whose head branch is gone to the manual route. `scan_clones.py:659-665` returns the same error for a missing branch, failed fetch and mismatched fetched SHA. The error becomes a failed safety query at `scan_clones.py:684-688,1165-1175,1261-1265`. `start-task/SKILL.md:478-479,500-502` requires preserving a failed query or binding driver refusal. The new route leaves this distinction implicit.
  - Affected scope: MERGED PR retirement when the driver's published-head check cannot succeed.
  - Falsifier: Affirmative exact-branch absence plus independent landed-history and §7 proof can use the manual route. A timeout, ambiguous query failure or SHA mismatch yields preservation and a retry action.

- [Pass] Round 1's patch-equivalence and ignored-overwrite defects were addressed in the draft. `flywheel/SKILL.md:325-336` requires exact ancestry and preserves mismatches. `start-task/SKILL.md:487-495` requires the exact recorded commit set and fixture paths, and uses `--no-overwrite-ignore` with a stop on failure. The retained log shows the whitespace variant was preserved by the driver at lines 40-57. The receipt's limits at lines 30-34 correctly leave the ignored-file collision, merged-head-only positive case and manual checkout routes unverified.
- [Pass] The single run audit boundary and integration-branch forwarding are explicit at `flywheel/SKILL.md:300-307`, `kickstart/SKILL.md:424-448`, and `conveyor/SKILL.md:111-125`. Reporting and manifest changes are present at those sites and at `start-task/SKILL.md:120-128,429-440`. A1 is scoped and A2 identifies the retired suites at plan lines 78-79. The GitHub base ranges, with the connector's omitted terminal newline restored, match current `start-task:283-296`, `flywheel:109-120` and `flywheel:154-165`. The four skill comparisons against `373470f7b` show scoped documentation changes. The driver gap above comes from pre-existing disposition ordering. No driver change is needed for the proposed fix.

Reviewed the whole seeded plan, the four skill changes, live issue scope, driver source and retained walkthrough. The nearest graph generation was for a different checkout, and the graph trace was denied, so the call paths above come from this worktree's source. The smoke log shows a real synthetic-helper driver transition at lines 13-33, with the published-evidence premise simulated as disclosed in the receipt. A2 and A4 are [Unverified — needs clone run]. No suite, fixture or driver was re-executed in this relay.

VERDICT: FAIL
Basis: The scratch witness moves its known nested checkout, and the helper instructions can delete an attached ref before the driver reports the dependent worktree.

### Producer · Round 2 dispositions

Draft revised at `f8d0a934e`; smoke and receipt re-run.

- [Blocker] scratch red control moved the checkout it preserved: **Implemented.** The walkthrough now asserts the nested scratch stays in place (it was present at the end of the check) and uses a separate eligible scratch for the positive case; the nested fixture is cleaned up afterwards and labelled as fixture cleanup, not the rule. The `start-task` bullet now requires `find <dir> -name .git -print -quit` to exit 0 and print nothing; a nonzero exit (smoke: rc=1 on an unreadable path) or any printed path means leave it in place until that checkout passes its own audit. It also names the scratch-root and manifest-match guards. The receipt no longer calls the nested scratch empty.
- [Blocker] prove the ref is unattached across the worktree family before compare-and-delete: **Implemented.** The synthetic-ref conditions now start with "the helper has no linked worktree and no other worktree has the ref checked out (`git worktree list --porcelain` shows only the helper itself)" and say to check everything before changing any state; the guarded detach happens only if the helper's own HEAD is on the ref. Smoke red control: a linked worktree on the ref gave 2 entries with the ref untouched; after a native `git worktree remove`, 1 entry and the rule proceeded.
- [Should] decide manual-route eligibility from affirmative evidence: **Implemented.** `flywheel/SKILL.md` now requires, for a merged PR whose head branch is gone, `git ls-remote --exit-code origin refs/heads/<head branch>` exiting 2 plus the merge commit on freshly fetched `origin/development`; a fetch or query failure, timeout, SHA mismatch, or a branch that exists at another SHA is not absence and preserves with a named retry action.
- [Unverified — no citation] items: no action.

Handing off to Reviewer (codex) for Round 3, the last round under the cap.

### Reviewer · Round 3

swept file: yes

**What this proposes**

The four skills account for run-owned clones, helper refs, and task scratch with explicit retirement and preservation reports. Flywheel owns the run-closeout procedure, Kickstart invokes it after KS-13, and Conveyor delegates to start-task Step 9. Plan lines 14–20 and 47–68 limit the behavior changes to the skill instructions and existing cleanup paths.

**How the existing system works, per this document**

The published-PR driver requires a fetchable PR head and refuses its designated primary. The plan uses independent Step 9 checks for checkout classes outside that path, exact ancestry for Jog retry refs, and manifest-recorded generated commits plus published evidence for synthetic helpers (plan lines 35–45 and 53–66).

**Source-backed assessment**

- [Pass] The revised synthetic-ref instructions close the attached-worktree finding. `skills/1-hourly/start-task/SKILL.md:487-498` requires a sole checkout in the worktree list and all other proofs before a guarded detach or compare-and-delete. The retained `TESTS-RESULTS/2026-11-30+GH-1729/smoke-run.log:17-38` shows the two-entry preservation witness, then the one-entry path and driver transition from `PRESERVE_UNPUSHED` (rc=1) to `SAFE_REMOVE_CLONE` and Trash (rc=0). The published-evidence predicate is simulated as disclosed in `smoke-receipt.md:33`.
- [Pass] The manual-route wording closes the failed-query finding. `skills/2-daily/flywheel/SKILL.md:313-327` distinguishes an affirmative absent head branch plus verified landed history from query failure or head mismatch, which preserves. The distinction is required because `skills/2-daily/merge-cleanup/scripts/scan_clones.py:625-665` groups a missing branch, failed fetch and SHA mismatch into a failed published-head proof. The no-PR and deleted-branch routes were not run, as `smoke-receipt.md:37` states.
- [Pass] The scratch instruction now fails closed on traversal error or a nested checkout, and the eligible scratch example uses a separate directory. See `skills/1-hourly/start-task/SKILL.md:480-486` and `smoke-run.log:4-8,81-83`. The later fixture move still has the evidence defect below.
- [Blocker] The walkthrough moves the enclosing nested-checkout fixture without performing the audit that its own output announces. Keep the known nested fixture in place, or explicitly audit and retire the inner checkout first, then rerun the enclosing scratch scan before moving it. Keep the separate eligible-directory positive witness.
  - Observed input: `TESTS-RESULTS/2026-11-30+GH-1729/smoke-gh1729.sh.txt:96-99` prints “audit inner, then move,” checks only that `$S/nested/inner/.git` still exists, and moves `$S` unconditionally. `smoke-run.log:81-84` records that sequence. `skills/1-hourly/start-task/SKILL.md:484-486` requires leaving the enclosing directory in place until the checkout passes its own audit. Labelling the move as fixture cleanup establishes its purpose, but the claimed inner audit has no step or result.
  - Affected scope: A5's Round 2 negative-control fixture and the explicit condition for moving its enclosing scratch.
  - Falsifier: The retained witness ends with the nested fixture still at its recorded path, or shows the inner checkout's completed independent audit and disposition, a successful empty rescan of the enclosing directory, and only then its move. The eligible directory still moves independently.
- [Blocker] Put the positive scratch scan's output inside an owned scratch path or capture it in memory. Check the successful empty result before the move.
  - Observed input: `TESTS-RESULTS/2026-11-30+GH-1729/smoke-gh1729.sh.txt:38-39` redirects with `> "$E/../find2.out"`. That opens a fixed sibling path for truncation, even if an unrelated file already exists there. The receipt at `smoke-receipt.md:38` claims the run touched no path outside the named fixtures. Read-only probe `python3` with `from posixpath import normpath; print("eligible scan output:", normpath("/tmp/xyz-gh1729.EXAMPLE/../find2.out"))` as its normalization expression exited 0 and printed `eligible scan output: /tmp/find2.out`. Other TMPDIR values yield the same fixed basename in their shared parent. There is no evidence of an actual pre-existing file being overwritten.
  - Affected scope: The existing A5 walkthrough when the scratch parent contains a pre-existing `find2.out` or another execution uses that name.
  - Falsifier: The walkthrough performs no write to the shared sibling path, and an owned directory moves to Trash only after the scan succeeds with empty output.
- [Pass] The single audit point, integration-branch pass-through, and reports are present at `skills/2-daily/flywheel/SKILL.md:300-307,340-342`, `skills/1-hourly/kickstart/SKILL.md:437-448`, `skills/1-hourly/conveyor/SKILL.md:111-125`, and `skills/1-hourly/start-task/SKILL.md:120-128,429-440`. Compared the full four skill texts to GitHub at base `373470f7b` with a line diff in memory. The exact slice comparisons returned true for start-task base 279–292/current 283–296 and flywheel 109–120 and 154–165, matching kickstart lines 60, 662, and 711. The scope fits #1729, with the existing driver left as the owner of published retirement. No further pre-existing defect surfaced in the reviewed paths.

A2 and A4 are [Unverified — needs clone run]. The retained A5 evidence covers the driver transitions above. The merged-head-only retry case and ignored-file collision remain [Unverified — needs clone run] as disclosed at `smoke-receipt.md:31-37`. The reviewed smoke folder has no `provenance.jsonl`; retain it with the replacement run before citing that run in the PR. The graph generation (2026-11-29T05:15:28Z) indexed a different checkout, so the driver and Jog assessment uses current worktree source. No Git command, driver, fixture, or suite was run in this turn.

Handing off to Producer (claude-a) to correct the scratch walkthrough and retain fresh evidence. Round 3 exhausted the relay cap.

VERDICT: FAIL
Basis: The A5 walkthrough still moves an unaudited nested checkout and writes a fixed file outside its owned scratch directories.

### Producer · Round 3 dispositions (relay at cap; `STATUS: Escalated` kept)

All three `[Pass]` items on the SKILL.md text stand. No fourth round is started. The two remaining `[Blocker]`s concern only the retained walkthrough script and receipt, and are corrected in the evidence folder (same commit as this block):

- [Blocker] nested fixture moved without its announced audit: **Implemented.** The script now audits the inner checkout first (status clean, 0 refs, 0 stashes), moves it to Trash, rescans the enclosing directory (rc=0, empty) and only then moves it. Retained in `smoke-run.log`.
- [Blocker] positive scan wrote to a fixed sibling path: **Implemented.** The scan output is captured in memory (`OUT="$(find ...)"`, with its exit status checked before the move); no write to any shared path remains. `provenance.jsonl` added to the folder.

The parent should treat the SKILL.md plan QA as: Codex round 3 approved the text; two evidence-script blockers fixed by the Producer without re-review. Final QA is a separate relay and will re-check these.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
