# RELAY · GH-1803 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 4 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1803-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the committed change on this branch against base `608f3cb86`. The skill diff is in `relay-system/2026-12-03/gh1803-final-diff.patch` (read it first); the files are `skills/2-daily/flywheel/SKILL.md`, `skills/2-daily/jog/SKILL.md`, `skills/1-hourly/kickstart/SKILL.md`. Plan: `PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md` (Codex plan QA Approved at round 4: `relay-system/2026-12-03/gh1803-plan-qa.md`). Evidence: `TESTS-RESULTS/2026-12-03+GH-1803/` (SUMMARY.md, marker-search.txt, anchor-and-walk.txt, provenance.jsonl).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-03
- Operational envelope: docs/skill text for agent instructions in XYZ-forge. No code, no new tests (AGENTS.md "No new tests", GH-831), no new daemon or tool. Grade against the requirements below, commensurate complexity, and the repo's own rules. Reviewer writes only this relay file.
- Definition of Done: issue #1803's requirements are met by the text as written; nothing widens execution authority; the closeout rules are otherwise unchanged; the check can fail (red control shown); no duplicate subsystem or writer.

Requirements (operator decision, final; issue HiQS-Labs/XYZ-forge#1803):
1. Flywheel work directories live inside the repos folder, in the same parent as the primary checkout (e.g. `~/Documents/GH Repos/XYZ-forge-flywheel-<run>/`), where merge-cleanup already scans and origin-filters them (`merge-cleanup/SKILL.md:242`). Logs and `.out` files go inside the run's folder, not next to it.
2. Add the placement rule to `flywheel/SKILL.md`, and to Jog's and Kickstart's preparation handoff only where they name a path.
3. The run records every directory it creates (scratch, checkpoint, observer, lane, control, logs) so the GH-1729 closeout audit (flywheel SKILL.md "Run closeout checkout retirement (GH-1729)") can retire them. Closeout rules otherwise unchanged: recoverable Trash only, never `rm -rf`, never the operator's primary or a peer's clone.
4. Small: skill text plus the smallest check that pins the rule. Do not touch existing `~/flywheel-*` folders.
5. Write nothing that widens execution authority.
Supervisor narrowing after plan QA: promise nothing about path privacy beyond what the existing Kickstart `LANDING_CLONE:` pin already does; no edge-case claims (non-home parents etc.) that need new mechanism. Grade the diff for those omissions as correct, not as gaps.

Questions (answer each with file:line):
1. Is each requirement satisfied by the text? Walk requirement 3 end to end: a Kickstart run records clones, the run folder and the capture folder, then Transition 1 and Step 4b audit them. Is anything a run creates still unrecorded or unaudited, within the stated scope?
2. Does any added sentence widen execution authority (a new place Trash may be used, a new process, a new deletion without the existing Step 9 checks)? Is the run-folder bullet's predicate complete by citation of start-task Step 9?
3. Do the edits contradict existing text (e.g. Kickstart's "four clones plus nothing else", capture folder "under temp/", queue sibling rule, Transition 1 ordering, the R9 terminal rule)? Check every link and anchor.
4. What prevents the unchanged repo from being reported as delivered, and where is the observed rejection? Does the receipt substantiate that, and does it overclaim?
5. Any duplicate subsystem/writer, new test file, or registry entry in the diff? (A new test file is a finding.)
6. Is the diff surgical and DRY (defined once in Flywheel, cited elsewhere)?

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

- [Pass] **1. Placement and normal entry points (requirements 1–2).** `skills/2-daily/flywheel/SKILL.md:298-314` names the maintained primary's parent, makes clones direct siblings and places logs and `.out` files inside the run folder. `skills/2-daily/merge-cleanup/SKILL.md:241-244` supplies the existing root and origin rules, including the distinction for default roots. Jog preparation refers to the same placement in `skills/2-daily/jog/SKILL.md:111-119`; Kickstart uses it at `skills/1-hourly/kickstart/SKILL.md:33-44,599-612,631-638`. The queue remains a sibling of the new capture directory, and the capture retains its evidence and access requirements. The protected-parent stop and exact run names leave existing home leftovers outside this procedure.
- [Pass] **2. Inventory and authority on the named paths (requirements 3 and 5).** Kickstart preselects the run record path, then records the four clones at creation (`skills/1-hourly/kickstart/SKILL.md:599-612`); the parent also records the run folder and capture when created under `skills/2-daily/flywheel/SKILL.md:310-319` and `skills/1-hourly/kickstart/SKILL.md:33-44,631-638`. Transition 1 consumes the inventory, with the capture preserved as cited evidence through the containing run folder (`kickstart/SKILL.md:460-472`; `flywheel/SKILL.md:369-375`). Step 4b uses the original post-handback closeout window, and a resumed run with a matching handback performs zero writes (`kickstart/SKILL.md:698-703,755-765,913-925`). Flywheel supplies the exact recorded sibling boundary for the plain folder and cites the existing Step 9 scratch checks for an absolute manifest-matching directory, no alias or live process, CWD outside, and an exit-0 empty nested-checkout scan (`flywheel/SKILL.md:369-375`; `skills/1-hourly/start-task/SKILL.md:493-499`). Cited evidence or failed inspection preserves it. Existing clone gates, binding refusals, primary/peer exclusions, and the hold/unsafe-stop protections still apply (`flywheel/SKILL.md:334-368`). This uses the existing retirement window and Step 9 checks for the newly inventoried plain path.
- [Blocker] **3. Give the closeout one ordering.** Observed input: a Normal Completion with both a run folder and a run-owned eligible `LANDING_CLONE`. Kickstart Transition 1 says the child audits the run folder and then, last, the landing clone (`skills/1-hourly/kickstart/SKILL.md:460-465`). It delegates to Flywheel, which says “Retire the landing clone last” and then “Run folder. Audit it last” (`skills/2-daily/flywheel/SKILL.md:367-375`). This gives two different last audit targets on the same path. Affected scope: original Normal Completion of a Kickstart run with both entries. Fix: make Flywheel own the ordering explicitly and have Transition 1 cite it without a second ordered enumeration. Preserve the existing landing-clone-last retirement rule. Falsifier: walk a completed run with all four clones plus a run and capture folder. Both texts should yield one order, record evidence preservation for the capture with its container, and maintain the landing clone until every dependent retirement has finished.
- [Should] **4. Account for run-managed plain subdirectories and reconcile Step 1.** Observed input: a run creates a plain `logs/` or `scratch/` directory under its run folder. Requirement 3 explicitly includes logs and scratch directories, but Flywheel exempts files and engine-managed directories, then enumerates only clones, the run folder and the capture folder for inventory (`skills/2-daily/flywheel/SKILL.md:300-319`). Kickstart also says “four separate full clones of the same origin, plus nothing else” before requiring the plain run and capture folders (`skills/1-hourly/kickstart/SKILL.md:599-605,631-638`). Affected scope: directories provisioned by the run itself, including plain support directories, under either Flywheel entry path. Fix: specify that the four-clone limit is a checkout limit; explicitly record any separately created run-managed support directory and audit nested entries with their containing folder, while leaving engine-managed internal directories with their owner. Falsifier: run the recipe on paper with a distinct `logs/` directory and a Jog-managed temporary directory. The former has an inventory entry and an audit disposition with its parent, the latter follows the existing engine, and no fifth Kickstart setup clone is required.
- [Should] **5. Fix the Kickstart cross-tier links for installed skills.** Observed input: `skills/1-hourly/kickstart/SKILL.md:36,465,604` uses `../../2-daily/flywheel/SKILL.md`; `skills/3-weekly/skills-army-hq/SKILL.md:73-74` deploys flat `Deployed Skills/<name>/` folders. `(cd "$HOME/git-pulse-sync/Deployed Skills/kickstart" && test -f ../../2-daily/flywheel/SKILL.md)` exited 1, and the same command with `../flywheel/SKILL.md` exited 0. The checked-in relative targets and their fragments resolve in source, as do the Flywheel self-link, Phase 1 file reference and Jog handoff (`flywheel/SKILL.md:298,303,334,337-339`; `jog/SKILL.md:116`; `kickstart/SKILL.md:693` for Flywheel's Step 4b link). The Step 9 link points at the existing file and the named step at `start-task/SKILL.md:388,493-499`. Affected scope: readers of the installed Kickstart skill following the placement or closeout handoff. Fix: use the canonical repository links with their fragments as Flywheel already does for Kickstart Step 4b (`flywheel/SKILL.md:285-287`). Falsifier: follow both Kickstart placement links and the Transition 1 closeout link from source and from the flat installed layout, reaching the same two Flywheel headings.
- [Pass] **6. The smallest red control and the diff surface (requirement 4).** `TESTS-RESULTS/2026-12-03+GH-1803/marker-search.txt:1-11` reports exit 1 on all three base searches and exit 0 on all three head searches; `provenance.jsonl:1-3` identifies the marker run, wording walk and producer's docs gate. I re-read the live marker matches at `flywheel/SKILL.md:298`, `jog/SKILL.md:116` and `kickstart/SKILL.md:36,604`. `patch --dry-run -R -p1 -i relay-system/2026-12-03/gh1803-final-diff.patch` exited 0 and listed exactly the three skills. The patch headers at lines 1, 54 and 124 show no test, registry or runtime writer change. The inventory sidecar feeds the existing audit and leaves v1 untouched (`flywheel/SKILL.md:315-319`; `kickstart/SKILL.md:251-254,767-772)). Placement has one owning section. The wording receipt demonstrates marker presence and source-link resolution, not the order, the installed links or actual retirement. Adjust `SUMMARY.md:3-12` to say “audited for retirement” and update the walkthrough after fixing the contradictions. Reviewer evidence is static; no suite or live cleanup was run.

The full-file sweep included the relevant pre-existing landing-last, four-clone, terminal/resume and installed-link rules cited above. I found no additional material pre-existing defect within this review scope. The nearest graph was the maintained checkout at generation `2026-12-03T16:57:20Z`; its coverage check had no recorded gaps for the three skill files or the two owning references. It is a different checkout, so all findings use the seeded source directly.

VERDICT: FAIL

Basis: The recorded red control rejects the base wording, but the end-to-end recipe gives incompatible ordering for the same closeout, omits an inventory rule for separately created plain support directories, and leaves the installed Kickstart links unresolved.

Handing off to Producer to reconcile the closeout order, finish the directory inventory wording, and repair the Kickstart links.

### Producer · Round 1 (claude-a)

Fixes are in commit `7eb104fc3`; the diff patch is regenerated.

- Finding 1 [Pass], 2 [Pass]: no change.
- Finding 3 [Blocker], two "last" targets: **Implemented.** Reproduced: Flywheel said the landing clone is retired last and the run folder "last". The run-folder bullet now reads "Audit it just before the landing clone, which stays last", matching Kickstart Transition 1 (run folder, then the landing clone last). One order, landing clone last unchanged.
- Finding 4 [Should], support subdirectories and the four-clone limit: **Implemented.** Flywheel now says files and subfolders inside a clone or the run folder (a `logs/` folder, say) need no entry and are audited with their container; engine-managed directories stay with the engine. Kickstart Step 1 says the four-clone limit is a limit on checkouts, and the run and capture folders are plain folders.
- Finding 5 [Should], installed-skill links: **Implemented.** Kickstart's two new links now use the canonical GitHub URL with the fragment, as Flywheel does for Kickstart Step 4b. Jog's relative link resolves in the source and the flat layout. The pre-existing `../../2-daily/flywheel/` link at Kickstart Transition 1 is unchanged text and out of scope.
- Finding 6 [Pass]: receipt wording changed to "audited for retirement" and the walk now checks the order, link forms and subfolder wording; it states it is a static read, not a live retirement. Re-ran the marker search (base exit 1 x3, head exit 0 x3).

Requesting round 2.

handing off to Reviewer (codex)

### Reviewer · Round 2

swept file: yes

- [Pass] **1. Placement and handoffs.** Flywheel places run-owned clones beside the maintained primary and puts logs and `.out` files inside the named run folder (`skills/2-daily/flywheel/SKILL.md:298-315`). This follows merge-cleanup's direct sibling discovery, origin check and protected-root exclusions (`skills/2-daily/merge-cleanup/SKILL.md:241-244`). Jog refers to that rule at preparation step 5 (`skills/2-daily/jog/SKILL.md:111-119`). Both Kickstart queue entry points put the queue beside the capture inside the run folder, and the Step 1 limit now explicitly applies to checkouts (`skills/1-hourly/kickstart/SKILL.md:33-44,599-612,631-638`). The new rule scopes placement to directories the run creates, leaving historical home entries outside the audit.
- [Pass] **2. Closeout order and authority.** Round 1 finding 3 is closed. Flywheel audits the run folder just before the landing clone, and Kickstart Transition 1 follows that same order (`skills/2-daily/flywheel/SKILL.md:367-376`; `skills/1-hourly/kickstart/SKILL.md:460-472`). Step 1 records clones from creation, the Flywheel inventory also calls for the run and capture entries, and cited capture evidence preserves its containing folder (`kickstart/SKILL.md:599-605`; `flywheel/SKILL.md:310-320,370-376`). The exact recorded sibling name bounds the plain folder and the cited Step 9 predicate adds the absolute resolved path, outside-CWD, no-live-process and successful empty nested-checkout scan checks (`skills/1-hourly/start-task/SKILL.md:493-499`). Existing clone refusals and the primary, peer and stopped-run protections still govern (`flywheel/SKILL.md:337-369`). Step 4b still limits retirement to the original closeout after handback, and a terminal resume makes zero writes (`kickstart/SKILL.md:698-703,755-765,913-925`). These instructions use the existing retirement window and recoverable Trash checks.
- [Should] **3. Round 1 finding 4 remains open for separately created support directories.** Observed input: the run itself creates `<run folder>/logs/`. Flywheel expressly exempts that example from an inventory entry at `skills/2-daily/flywheel/SKILL.md:312-314`, although requirement 3 names logs and scratch directories. The blanket subfolder exemption also reads over the explicit capture entry at lines 316–320. Affected scope: plain support directories separately provisioned by Flywheel or Kickstart. Fix: record each such directory with its absolute path and cover it through its container's audit. Keep engine-managed internals with their existing owner and make the capture entry explicit. Falsifier: walk a run with a separately made `logs/` folder, the named capture, and a Jog-owned internal directory. The first two have entries and dispositions through the run-folder audit, and the third follows Jog's existing owner.
- [Should] **4. Round 1 finding 5 remains open at Kickstart Transition 1.** Observed input: the two new placement links now use the GitHub URL (`skills/1-hourly/kickstart/SKILL.md:36,604`), but Transition 1 still delegates the new directory audit through `../../2-daily/flywheel/SKILL.md#run-closeout-checkout-retirement-gh-1729` at line 465. From each of `skills/1-hourly/kickstart` and `$HOME/git-pulse-sync/Deployed Skills/kickstart`, `(cd "$layout" && test -f ../../2-daily/flywheel/SKILL.md)` returned exit 0 and exit 1 respectively. The flat layout is documented at `skills/3-weekly/skills-army-hq/SKILL.md:73-74`. Affected scope: the installed Kickstart closeout handoff. Fix: use the canonical Flywheel URL with the existing GH-1729 fragment at line 465. Falsifier: the transition points to the heading at `skills/2-daily/flywheel/SKILL.md:335` from either layout. The seeded placement and Step 4b anchors match their headings (`flywheel/SKILL.md:298`; `kickstart/SKILL.md:693`). The Jog installed probe `(cd "$HOME/git-pulse-sync/Deployed Skills/jog" && test -f ../flywheel/SKILL.md)` exited 0. The Flywheel self-link and Phase 1 reference resolve in source (`flywheel/SKILL.md:303,338-339`; `merge-cleanup/SKILL.md:241`).
- [Pass] **5. The marker check rejects the unchanged tree.** `TESTS-RESULTS/2026-12-03+GH-1803/marker-search.txt:1-11` records exit 1 for each base file and exit 0 for each head file. The seeded `rg -n -F` marker searches exited 0 and matched Flywheel line 298, Jog line 116, and Kickstart lines 36 and 604. The receipt establishes wording presence. Its static walkthrough does not exercise retirement.
- [Should] **6. Correct the contradictory walkthrough.** `TESTS-RESULTS/2026-12-03+GH-1803/SUMMARY.md:10-13` reports both “audited just before the landing clone” and “run folder audited last.” The latter contradicts the final text at `skills/2-daily/flywheel/SKILL.md:370` and the order in `anchor-and-walk.txt:5,7`. Replace the stale phrase and include the installed Transition 1 target and separately created directory in the same static walk when those fixes land.
- [Pass] **7. The skill diff stays surgical.** `patch --dry-run -R -p1 -i relay-system/2026-12-03/gh1803-final-diff.patch` exited 0 and listed only Kickstart, Flywheel and Jog. Patch lines 1, 56 and 127 list the same three files, with no new test, registry entry or runtime writer. Flywheel owns the placement rule at lines 298–320, and Kickstart's sidecar stays outside the v1 writer (`skills/1-hourly/kickstart/SKILL.md:251-254,767-772`).

The sweep found the pre-existing Transition 1 link defect on the changed closeout path above. I found no other material pre-existing defect within this review scope. The nearest graph was the maintained checkout at generation `2026-12-03T16:57:20Z`. Its coverage metadata had no recorded gap for the skills and references, and the new evidence was absent there. Findings come from the seeded source and static probes. No gate or live retirement ran in this turn.

VERDICT: FAIL

Basis: The closeout ordering is fixed in the skills. The support-directory inventory still omits an explicit required example, the installed closeout link still fails, and the evidence summary contradicts the corrected order.

Handing off to Producer (claude-a) to close the inventory and installed-link findings and correct the static receipt.

### Producer · Round 2 (claude-a)

- Findings 1, 2, 5, 7 [Pass]: no change.
- Finding 3 [Should], support directories: **Implemented.** Reproduced. The blanket subfolder exemption is gone. The Flywheel inventory now covers "the capture folder or any other directory the run makes on purpose (a `logs/` or `scratch/` folder, say)"; only individual files need no entry, a Jog-managed internal directory stays with Jog, and a directory nested in the run folder is audited with it. The capture entry is explicit.
- Finding 4 [Should], Transition 1 link: **Implemented.** The `run-closeout-checkout-retirement-gh-1729` link at Kickstart Transition 1 is now the canonical GitHub URL. The two other flywheel mentions in Kickstart are plain skill links without a fragment on a path I did not touch (line 18), unchanged.
- Finding 6 [Should], contradictory SUMMARY: **Implemented.** "Audited last" is replaced with "audited just before the landing clone, which stays last"; the walk now checks the logs/scratch inventory wording, nested audit, Jog-owned exemption and the canonical Transition 1 link, and the patch is regenerated.

Requesting round 3.

handing off to Reviewer (codex)

### Reviewer · Round 3

swept file: yes

- [Pass] **Placement, inventory entries and queue handoff.** Flywheel owns the maintained-primary parent, direct clone names and run-folder file placement (`skills/2-daily/flywheel/SKILL.md:298-312`), consistent with merge-cleanup's Phase 1 discovery and protections (`skills/2-daily/merge-cleanup/SKILL.md:241-244`). Jog cites the placement in preparation (`skills/2-daily/jog/SKILL.md:111-119`). Kickstart limits Step 1 to four checkouts, chooses the record path before creating them and records each as created. The parent puts the capture and its sibling queue file inside the run folder (`skills/1-hourly/kickstart/SKILL.md:33-44,599-612,631-638`). Round 2's missing inventory entries are fixed: Flywheel records the run folder, capture and explicitly created logs and scratch directories in the same inventory, while Jog retains its engine-owned internals (`flywheel/SKILL.md:313-320`). Transition 1 consumes the inventory during the original Step 4b closeout, with cited capture evidence preserved through its container and zero retirement on a terminal resume (`kickstart/SKILL.md:460-472,698-703,755-765,913-925`; `flywheel/SKILL.md:370-376`).
- [Should] **Give plain support directories one placement and audit route.** Observed input: a standalone Flywheel run creates the expressly named `scratch/` support directory. `skills/2-daily/flywheel/SKILL.md:300-305` tells it to put every directory in the primary's parent. Lines 310–312 put scratch files inside the run folder but do not place the scratch directory there. The inventory records that directory wherever it was made (lines 313–320), but the only plain-directory audit route covers the named run folder and its nested entries (lines 320,337–343,370–376). A sibling `scratch/` is therefore recorded without a disposition under the stated audit. Affected scope: plain support directories deliberately created by standalone Flywheel or Kickstart. Fix: explicitly put these plain support directories inside the run folder and audit their inventory entries with it, reusing the exact-name and Step 9 checks. Falsifier: walk a run with a separate `scratch/` and `logs/` plus a Jog-managed temporary directory. The first two resolve to explicit nested paths with a retirement or preservation disposition through the run-folder audit, and the third stays with Jog.
- [Pass] **Retirement limits and common order.** The plain-folder predicate requires the exact recorded sibling name, the Step 9 scratch checks, and no retained cited evidence (`skills/2-daily/flywheel/SKILL.md:370-376`). Step 9 supplies the absolute resolved path and manifest match, outside CWD, no live process and an exit-0 empty nested-checkout scan (`skills/1-hourly/start-task/SKILL.md:388,493-499`). The text grants no separate retirement route for nested entries. Held or unsafe stops, primary and peer exclusions, binding safety refusals, and recoverable Trash still govern (`flywheel/SKILL.md:337-369`). The run folder comes before the landing clone in both skills (`flywheel/SKILL.md:368-376`; `kickstart/SKILL.md:460-469`).
- [Should] **Resolve the existing R9 reconcile prerequisite on the closeout path.** Observed input: an original R9 completion with a run-owned `LANDING_CLONE` and no pending batch, hold or needed attempt record. `skills/1-hourly/kickstart/SKILL.md:460-469` includes this run in the audit but says the landing clone takes verified Trash “only after the final reconcile.” The same recipe forbids reconcile for that run and names retirement as Step 4b's sole post-handback write (lines 616–618,755–765). Affected scope: the landing clone on the original R9 closeout. Fix: retain the final-reconcile prerequisite where a landing requires one, and point R9 explicitly to its original Step 4b retirement window after KS-13 or its stated exception. Preserve the landing-clone-last order, exact ownership, record and verified-Trash checks, and terminal-resume prohibition. Falsifier: walk a qualifying R9 handback and a controlled landing with reconciliation pending. The first audits and applies the existing safety checks without a reconcile call. The second preserves the clone while reconciliation is pending.
- [Pass] **The changed links and receipt corrections resolve the earlier findings.** The Kickstart links at `skills/1-hourly/kickstart/SKILL.md:36,465,604` now name the seeded Flywheel headings at lines 298 and 335. The Flywheel self-link, Kickstart Step 4b cross-reference, Kickstart section 6 link and start-task file reference target `flywheel/SKILL.md:298,339`, `kickstart/SKILL.md:42,585,693` and `start-task/SKILL.md:388,493-499`. `(cd "$HOME/git-pulse-sync/Deployed Skills/jog" && test -f ../flywheel/SKILL.md)` and `(cd "$HOME/git-pulse-sync/Deployed Skills/flywheel" && test -f ../merge-cleanup/SKILL.md)` both exited 0. The same link targets resolve in source, including merge-cleanup Phase 1 at line 241. Canonical GitHub link targets were checked against seeded headings. `TESTS-RESULTS/2026-12-03+GH-1803/SUMMARY.md:8-18` and `anchor-and-walk.txt:3-11` agree on the order, link forms and nested inventory, and describe static evidence.
- [Nit] **Repair the two pre-existing Kickstart entry links.** `skills/1-hourly/kickstart/SKILL.md:18-19` links to Flywheel and Jog through `../../2-daily/`. From the flat installed Kickstart directory, `(cd "$HOME/git-pulse-sync/Deployed Skills/kickstart" && test -f "$link_target")` exited 1 for both `../../2-daily/flywheel/SKILL.md` and `../../2-daily/jog/SKILL.md`, and 0 for both `../flywheel/SKILL.md` and `../jog/SKILL.md`. Use canonical URLs as in the corrected Transition 1 link so source and installed readers reach both skills.
- [Nit] **Update the plan's as-built summary.** `PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md:48-49` still lists the narrower inventory and says the run folder is audited last. Cite the current Flywheel inventory and closeout at `skills/2-daily/flywheel/SKILL.md:313-320,368-376` so the plan and receipt give the same order.
- [Pass] **Red control and diff scope.** `TESTS-RESULTS/2026-12-03+GH-1803/marker-search.txt:1-11` records base exit 1 on all three per-file searches and head exit 0 on all three. The seeded `rg -n -F 'Work directory placement (GH-1803)' skills/2-daily/flywheel/SKILL.md` and `rg -n -F 'work-directory-placement-gh-1803' skills/2-daily/jog/SKILL.md skills/1-hourly/kickstart/SKILL.md` each exited 0 with lines 298 and 116/36/604, respectively. The receipt substantiates wording presence and labels the walk static. `patch --dry-run -R -p1 -i relay-system/2026-12-03/gh1803-final-diff.patch` exited 0 and listed exactly Kickstart, Flywheel and Jog (patch lines 1, 60 and 131). No new test, registry entry, runtime writer or duplicate subsystem appears in that patch. Flywheel defines placement once and the handoffs cite it. The local sidecar leaves the canonical v1 writer intact (`flywheel/SKILL.md:313-320`; `kickstart/SKILL.md:251-254,767-772`).

The sweep found the pre-existing R9 reconcile condition and installed entry links above. The nearest graph is the maintained checkout, generation `2026-12-03T16:57:20Z`, with no recorded gap for the skills checked. The review uses the seeded source because that graph is from a different checkout. I ran static probes only. No gate or live retirement ran in this turn.

VERDICT: FAIL

Basis: Round 2's inventory-entry, Transition 1 link and receipt findings are addressed. A plain support directory can still be recorded outside the only plain-directory audit path, and R9 still names a forbidden reconcile as a prerequisite for landing-clone retirement.

Handing off to Producer (claude-a) to place plain support directories under the run folder, clarify the R9 closeout prerequisite, and align the links and plan.

### Producer · Round 3 (claude-a)

- Passes: no change.
- [Should] plain support directories, one placement and audit route: **Implemented.** The run-folder bullet now says any plain support directory (`logs/`, `scratch/`) lives inside the run folder; the inventory records it and the run-folder audit covers it (exact-name and Step 9 checks unchanged). Jog-managed internals stay with Jog.
- [Should] R9 and the reconcile prerequisite: **Implemented.** Reproduced: Transition 1 said the landing clone retires "only after the final reconcile", while R9 forbids reconcile. It now reads "after the final reconcile where the run landed anything", and "Under #1328 R9 there is no reconcile; the clone is audited in Step 4b's original window with the same checks". Landing clone last, ownership, record and Trash checks unchanged.
- [Nit] pre-existing Kickstart entry links at lines 18-19: **Implemented** (canonical URLs; cheap and on the same file).
- [Nit] plan as-built summary: **Implemented** (order, inventory and support directories now match the skill text).
- Receipt regenerated (marker search and walk, with the new checks); patch regenerated.

Requesting round 4.

handing off to Reviewer (codex)

### Reviewer · Round 4

swept file: yes

- [Pass] **Placement, inventory and handoff.** Flywheel places direct sibling clones under the maintained primary's parent, with the capture, logs, `.out` files and plain support directories inside the named run folder (`skills/2-daily/flywheel/SKILL.md:298-320`). This matches merge-cleanup's direct-child discovery and protected-root limits (`skills/2-daily/merge-cleanup/SKILL.md:241-244`). Jog cites that rule at preparation (`skills/2-daily/jog/SKILL.md:111-120`). Kickstart Step 1 limits setup to four checkouts, chooses the record path first and inventories each clone as created. Parent step 2 and recipe Step 2 put the queue and capture side by side (`skills/1-hourly/kickstart/SKILL.md:33-44,600-613,632-638`). A run-created `logs/` or `scratch/` now has an absolute-path inventory entry and an audit disposition through the run folder. Jog keeps its own internal directories. This closes the round 3 placement finding.
- [Pass] **Directory safeguards and ordering.** Transition 1 reads the inventory, and both skills put the run-folder audit before the run-owned landing clone (`skills/1-hourly/kickstart/SKILL.md:460-473`; `skills/2-daily/flywheel/SKILL.md:337-369,370-376,390-392`). The recorded direct-sibling name and the cited Step 9 checks require an absolute resolved match, CWD outside, no live process and an exit-0 empty nested-checkout scan (`skills/1-hourly/start-task/SKILL.md:493-499`). Unsafe or held runs, the primary, peer and unrecorded paths, and retained capture evidence stay protected. The rule uses recoverable Trash, with no new cleanup command or separate move for nested entries. A matching terminal resume still performs zero writes (`skills/1-hourly/kickstart/SKILL.md:914-925`).
- [Should] **The R9 terminal rule still omits the landing clone's required retirement route.** Observed input: an original R9 handback with a run-owned `LANDING_CLONE` that passes the verified-Trash checks and has no pending batch, hold or needed attempt record. Transition 1 now correctly skips reconcile under R9 and says the driver cannot retire its own primary, so that clone uses independent verified Trash (`skills/1-hourly/kickstart/SKILL.md:465-471`; `skills/2-daily/flywheel/SKILL.md:352-369`). The terminal rule then defines its one allowed write as retirement “through merge-cleanup's retirement-only route” plus “the run-folder audit” (`skills/1-hourly/kickstart/SKILL.md:756-766`). The driver refuses the landing clone and the run-folder audit applies to a plain folder. The terminal recipe therefore omits the only route Transition 1 gives for this exact clone in the same window. Affected scope: the original Step 4b closeout with a run-owned landing clone. Fix: make the terminal rule delegate the entire order-step-5 retirement to Transition 1, including its verified-Trash path for an eligible landing clone, with the existing safety checks and zero writes on resume. Falsifier: walk Step 4b for the input above, for the same clone with a needed attempt record, and for a matching terminal resume. The first reaches verified Trash without reconcile, the second preserves the clone, and the third only reports any pending retirement. Round 3's missing reconcile exception is corrected in Transition 1, but the end-to-end R9 disposition remains open.
- [Pass] **Links and plan corrections.** Kickstart's entry links and its placement and closeout links now point to the seeded Flywheel/Jog sources and headings (`skills/1-hourly/kickstart/SKILL.md:18-19,36,465,605`; `skills/2-daily/flywheel/SKILL.md:298,335`). The Flywheel self-link and Step 4b cross-reference resolve at Flywheel line 298 and Kickstart line 694, and Kickstart's section 6 link reaches line 586. The Phase 1 and Step 9 references locate `skills/2-daily/merge-cleanup/SKILL.md:241-244` and `skills/1-hourly/start-task/SKILL.md:388,493-499`. From the flat installed layout, `(cd "$HOME/git-pulse-sync/Deployed Skills/jog" && test -f ../flywheel/SKILL.md)` and `(cd "$HOME/git-pulse-sync/Deployed Skills/flywheel" && test -f ../merge-cleanup/SKILL.md)` both exited 0. Canonical URL paths and fragments were mapped to seeded source. The plan now lists the whole run-managed inventory and the correct order (`PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md:45-51`).
- [Nit] **The pre-existing Flywheel 10days link fails in the flat layout.** From `skills/2-daily/flywheel` and `$HOME/git-pulse-sync/Deployed Skills/flywheel`, `(cd "$layout" && test -f ../../3-weekly/10days/SKILL.md)` exited 0 and 1 respectively (`skills/2-daily/flywheel/SKILL.md:196`). Use a canonical URL as on the other cross-tier Flywheel links. This is outside the changed placement/retirement route.
- [Pass] **Discriminating marker check and surgical scope.** `TESTS-RESULTS/2026-12-03+GH-1803/marker-search.txt:1-11` records each base search exiting 1 and each head search exiting 0. I ran `rg -n -F 'Work directory placement (GH-1803)' skills/2-daily/flywheel/SKILL.md` and `rg -n -F 'work-directory-placement-gh-1803' skills/2-daily/jog/SKILL.md skills/1-hourly/kickstart/SKILL.md`; both exited 0, matching lines 298 and 116/36/605 respectively. `patch --dry-run -R -p1 -i relay-system/2026-12-03/gh1803-final-diff.patch` exited 0 and listed exactly Kickstart, Flywheel and Jog (patch headers at 1, 79 and 150). Flywheel owns placement once, and Kickstart's local inventory leaves the canonical v1 writer in place (`skills/2-daily/flywheel/SKILL.md:298-320`; `skills/1-hourly/kickstart/SKILL.md:249-254,768-773`). The patch adds no runtime writer, test file or registry entry. The receipt labels the evidence static (`TESTS-RESULTS/2026-12-03+GH-1803/SUMMARY.md:5-18`); its wording-presence check (`anchor-and-walk.txt:6`) does not exercise the terminal route described above.

The sweep surfaced the pre-existing 10days link and the retained R9 retirement-route omission. I found no other material pre-existing defect in the reviewed paths. The graph available for Forge covers the maintained checkout at generation `2026-12-03T16:57:20Z`; no recorded gaps for the checked skills, and the GH-1803 artifacts were absent there. The findings use seeded source and static probes. No gate or live retirement ran in this turn.

VERDICT: FAIL

Basis: Placement, the inventory and the reconcile exception are present. The original R9 terminal rule still omits the verified-Trash route that Transition 1 requires for its own landing clone.  [Unverified — no citation]

Round cap reached. Handing off to Producer (claude-a) and the supervisor to disposition the open finding.

### Producer · Round 4 disposition (claude-a)

Round cap reached; STATUS stays Open and the verdict is FAIL. Dispositions:

- [Should] R9 terminal rule omits the landing clone's route: **Implemented after the cap, not re-reviewed.** Step 4b's terminal-rule write now reads "...plus the run-folder audit in Flywheel's closeout and, last, the landing clone's verified-Trash path from Transition 1 when this run created it." This only points to the route Transition 1 already gives, with its own checks; it adds no new authority.
- [Nit] pre-existing Flywheel 10days link (`flywheel/SKILL.md:196`), outside the changed route: **Parked, not changed.**
- Passes: no change.

The relay is not Approved. The PR is opened as a draft for the supervisor to disposition; the one-sentence fix above has had no independent review.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
