# RELAY · GH-1803 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Producer
STATUS: Approved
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
6. **Manual relay: commit only the relay file** (`relay(gh1803-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md` (the plan; read it first, alone)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-03
- Operational envelope: a docs-only change to three agent skill files in XYZ-forge. No code, no new tests (AGENTS.md "No new tests", GH-831). Grade against the requirements below, commensurate complexity, and the repo's own rules. Reviewer writes only this relay file.
- Definition of Done: the plan, as written, will deliver the requirements below without widening execution authority, extends the existing subsystem (Flywheel GH-1729 closeout, merge-cleanup scan) instead of building a second one, and its acceptance check can fail.

### Step 1 — paraphrase first (GH-1414)
Before reading anything else in the repo or the requirements below, read ONLY the plan document and write, in your first block:
- **What this proposes** (2-5 sentences)
- **How the existing system works, per this document** (2-5 sentences)
- **What it's not** (short; ground each exclusion in a plan section; label inference)

### Step 2 — source-backed validation
Then read the requirements and the sources, and label this part "source-backed".

Requirements (operator decision, final, 2026-12-03; issue HiQS-Labs/XYZ-forge#1803):
1. Flywheel work directories live INSIDE the repos folder, in the same parent as the primary checkout (for example `~/Documents/GH Repos/XYZ-forge-flywheel-<run>/`), where merge-cleanup already scans and origin-filters them (`skills/2-daily/merge-cleanup/SKILL.md:242`, `SAFE_ROOTS`). Logs and `.out` files go inside the run's folder, not next to it.
2. Add the placement rule to `skills/2-daily/flywheel/SKILL.md`, and to the Jog and Kickstart preparation handoff only where they name a path.
3. Make the run record every directory it creates (scratch, checkpoint, observer, lane, control, logs) so the GH-1729 closeout audit (flywheel SKILL.md "Run closeout checkout retirement (GH-1729)") can retire them. Keep the closeout rules otherwise unchanged: recoverable Trash only, never `rm -rf`, never the operator's primary or a peer's clone.
4. Keep it small: docs/skill text plus the smallest check that pins the rule. No new daemon or tool. Do not touch existing `~/flywheel-*` folders.
5. Write nothing that widens execution authority.

Sources: `skills/2-daily/flywheel/SKILL.md` (esp. the "Completion contract" and GH-1729 closeout sections), `skills/2-daily/jog/SKILL.md` (Preparation handoff, step 5), `skills/1-hourly/kickstart/SKILL.md` (Step 1 "Clones and pins", the 1a run record contract, Transition 1), `skills/2-daily/merge-cleanup/SKILL.md:236-250` and `skills/2-daily/merge-cleanup/scripts/scan_clones.py:1311-1330`, `skills/1-hourly/start-task/SKILL.md` Step 9 (scratch-directory rule), `AGENTS.md` "No new tests".

Questions (answer each with file:line):
1. Is the scan claim true: does `scan_directories` see only direct children of a root that are themselves git checkouts, so a clone nested in a run folder is invisible? Is the flat-clones plus plain-run-folder layout the right reading of requirement 1, given the operator's example names a single `XYZ-forge-flywheel-<run>/` folder?
2. Does the plan make every directory a run creates recorded, and is "the run's existing record" real for both standalone Flywheel and Kickstart (check `run_record.py` tolerates a plain recorded line, and that a recorded line needs no grammar change)?
3. Does step 2 (closeout) widen execution authority? The run folder follows start-task Step 9's scratch rule by citation: is that citation accurate and sufficient, or must the plan restate any safety check?
4. What prevents an unchanged, unfixed repo from being reported as delivered, and where is the observed rejection? Is the manual `git grep` receipt with a base-commit red control adequate for a docs-only rule, given GH-831 forbids a new suite?
5. Is anything missing (a place that names a path), or over-built? Challenge unneeded machinery.
6. Any problem with the non-goals, in particular leaving the merge-cleanup `--root ~/` one-shot audit out of this PR?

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

**What this proposes** — The plan puts run-created clones beside the primary checkout with a run-and-role suffix. A separate sibling folder holds logs, `.out` files and scratch files, and the run records each directory as it creates it. Flywheel owns the rule, Jog and Kickstart cite it, and a manual receipt checks the text and its closeout handoff.

**How the existing system works, per this document** — Merge-cleanup scans the immediate children of its roots and checks the origin of checkout candidates. Flywheel closeout works from recorded paths and leaves held or blocked runs in place. Jog and Kickstart already define clone roles, while the plan says their handoffs leave placement to the run.

**What it's not** — The Non-goals section excludes migration of existing home-directory artifacts, scanner or run-record format changes, and added execution authority. Inference from Plan steps 1–2 and Non-goals: the sibling clone layout preserves scanner discovery while the plain run folder depends on the existing closeout rules and its recorded path.

**Source-backed review**

- [Pass] **1. Layout.** The plan's flat checkout layout is the smallest reading that makes the operator's example work. `skills/2-daily/merge-cleanup/scripts/scan_clones.py:1318-1337` walks `root.iterdir()` once, adds only checkouts, and applies the origin guard to the designated sibling root. A nested checkout is invisible to that walk unless its own parent is supplied as a root or the checkout is passed as the explicit primary (`:1347-1362`). `~/Documents/GH Repos` is a default root (`:27-32`), which uses the normal scan without the additional sibling filter (`:72-84`); standalone explicitly sets that filter even for a default root (`:87-96`). The plain folder in the example can hold run outputs while the full clones remain discoverable. Tighten the plan's scan description to distinguish those cases and name the eligible parent of the maintained checkout before the run pins its own Jog primary (`skills/1-hourly/kickstart/SKILL.md:604-617`).

- [Blocker] **2. Directory recording needs a usable Kickstart write path.** Standalone Flywheel has an existing plan or batch record (`skills/2-daily/flywheel/SKILL.md:121-129`). Kickstart's parser accepts free text, but its supported append rejects it, and the existing record is initialized only after clone setup and the first capture (`skills/1-hourly/kickstart/SKILL.md:598-632`). **Observed input:** plan `PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md:47` requires an entry at creation. With `PYTHONDONTWRITEBYTECODE=1` and the relay scratch `TMPDIR`, `PYTHONPATH="utils/py:skills/1-hourly/kickstart/scripts" python3 -c 'from pathlib import Path; from run_record import atomic_append; atomic_append(Path("unused"), "- Directory (scratch): /Volumes/Work/GH Repos/repo-flywheel-demo")'` exited 1 with `ValueError: line does not match a v1 event prefix`, before it accessed the path (`skills/1-hourly/kickstart/scripts/run_record.py:358-370`). `parse_record` skips unrecognized lines (`:130-154`). **Affected scope:** run-owned directories created before and after Kickstart initializes its record. **Fix:** say where to record the first paths immediately and how to carry them into closeout using the existing private handoff, or give the existing writer and a supported entry format for later updates. Keep exact paths private and outside the progress counters. The private run record has a published checkpoint (`skills/1-hourly/kickstart/SKILL.md:744-748,761-768`), and its redactor only normalizes `/Users/<name>` and `/home/<name>` prefixes (`run_record.py:77,392-401,714,755-767`). Start-task already uses private absolute paths and public labels (`skills/1-hourly/start-task/SKILL.md:120-128,449-453`). **Falsifier:** a walkthrough records the initial run folder and a later helper immediately through supported operations, closeout can recover their exact paths, and a synthetic off-home path stays private in the public output. No grammar change is needed.

- [Blocker] **3. Route the recorded paths through Kickstart's actual closeout.** **Observed input:** plan `PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md:48-49` adds directories to Flywheel's audit and changes only Kickstart's clone-placement step. Kickstart Transition 1 explicitly selects `checkpoint`, `publication`, `exec`, and eligible `LANDING_CLONE` (`skills/1-hourly/kickstart/SKILL.md:459-471`), and its live handback describes the last write as the checkout-only retirement driver route (`:750-759`). A recorded plain run folder or observer helper falls outside those instructions. Moreover, `skills/1-hourly/start-task/SKILL.md:493-499` tests for an exact recorded directory **under** the task scratch root. The plan supplies a run folder that is itself the container and a citation, with no independent boundary for auditing that folder itself. **Affected scope:** successful Kickstart closeout and plain run-scratch retirement through GH-1729. **Fix:** have Transition 1 consume Flywheel's complete recorded inventory, align Step 4b's existing closeout exception with that same contract, and name the trusted boundary for the exact run folder. Cite Step 9 for its full scratch predicate. Preserve its ownership/path, no symlink, CWD, process, and nested-checkout safeguards, required evidence (`start-task/SKILL.md:455-456`), binding clone refusals, held/blocked outcomes, and primary/peer protections (`flywheel/SKILL.md:313-343`). A helper with no accepted retirement proof is reported preserved. These changes use the existing retirement window and scope it to the recorded run. **Falsifier:** walk one completed and one held Kickstart with an owned plain folder, recorded observer clone, and a protected peer path. The completed run audits each owned entry once, a nested `.git` or uncertain ownership preserves the folder, and the held run leaves all paths in place.

- [Pass] **4. Manual acceptance is proportionate.** `AGENTS.md:126-134,166-171` calls for a red control and permits the proposed manual receipt. I observed the unchanged skill text reject the proposed marker. `rg -n -F 'Work directory placement (GH-1803)' <file>` returned exit 1 and no lines separately for `skills/2-daily/flywheel/SKILL.md`, `skills/2-daily/jog/SKILL.md`, and `skills/1-hourly/kickstart/SKILL.md`. This is the current-tree red control, with no Git execution in this relay. Plan step 4 (`PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md:50,72-74`) can distinguish unchanged from delivered if the Producer checks each required span in its own file, records the pinned base's expected exit 1 and the head's exit 0 with matching text, and walks the actual record through Transition 1 including a preserve case. The grep establishes presence and the walk establishes that the rule is reachable. Keep the provenance and final QA.

- [Should] **5. Cover Kickstart's other preparation path and define what the rule governs.** **Observed input:** plan `PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md:44-49` says every directory is a sibling and only adds a citation at Kickstart Step 1. Kickstart also names `--save-inputs <capture folder>` and allows it under `temp/` (`skills/1-hourly/kickstart/SKILL.md:33-42,626-632`), and the script constructs that exact destination (`skills/1-hourly/kickstart/scripts/build_queue.py:666-680`). Jog also creates its own in-checkout temporary directories (`utils/py/jog_run.py:1467-1473`), which three Markdown edits cannot relocate. **Affected scope:** externally provisioned run-owned paths in those handoffs. **Fix:** retain the one Jog Step 5 reference (`skills/2-daily/jog/SKILL.md:111-117`), point Kickstart's named capture path to the Flywheel rule while retaining its privacy and queue/capture sibling requirements, and explicitly define placement for top-level run-owned paths versus files and supporting subdirectories under their owning folder. Existing engine-managed internal scratch stays with its owner. **Falsifier:** follow the new-run recipe with both queue capture and Jog execution and account for all run-owned paths under the declared layout, without changing Jog's temporary-directory implementation.

- [Pass] **6. Scope.** Keeping the historical `--root ~/` audit out is consistent with operator requirements 4–5 and the plan's Non-goals (`PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md:52-57`). The old artifacts remain for the separately scoped read-only audit. Keep one placement rule and the existing scanner, record writer, and retirement workflow.

Whole-artifact sweep covered frontmatter, recon, steps, scope, reversibility, and verification. The pre-existing source conflicts are named above. Graph Verify used the maintained XYZ-forge index (generation `2026-12-03T16:57:20Z`) with scanner and parser snippets. The graph trace calls were unavailable under the approval policy, and the seeded plan is absent from that index. Findings cite exact local source.

VERDICT: FAIL

Basis: The layout works with the current scanner. The plan still needs a supported recording path from setup onward and a complete, safely bounded audit along the Kickstart completion route.

Handing off to Producer (claude-a) to resolve the findings and return the revised plan.

### Producer · Round 1 (claude-a)

Revised `PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md` (plan steps 1-4 rewritten). Dispositions:

- Finding 1 [Pass + tighten]: **Implemented.** Step 1 now names the maintained primary's parent folder and the two scan cases (default root vs primary's parent folder, origin-filtered).
- Finding 2 [Blocker], Kickstart recording: **Implemented.** Reproduced the reviewer's evidence: `atomic_append` rejects free text (`run_record.py:358-370`). `PARENT_NOTE:` is a valid prefix but needs a later `APPLIED:` or `check-amendments` exits 2, so it is the wrong entry. Chosen entry: `BASELINE: directory <role> <abs path>` via the existing `run_record.py append --line`; a `BASELINE:` line needs only a non-empty body (`run_record.py:279-281`). Directories created before the record exists are appended as soon as it does. Standalone Flywheel keeps its existing plan/results handoff. Paths stay private; comments use folder names. No grammar change.
- Finding 3 [Blocker], Kickstart closeout route and run-folder boundary: **Implemented.** Plan step 3(c): Transition 1 and Step 4b's terminal write consume Flywheel's whole recorded inventory. Plan step 2: the run folder is audited last, and qualifies only when its exact recorded path is a direct child of the primary's parent folder named `<repo-name>-flywheel-<run>`, plus the rest of Step 9's scratch predicate by citation (no symlink alias, not cwd/ancestor, no live process, no nested `.git`), and nothing in it is still cited by the closeout report or a receipt. A failing folder is preserved with the reason. The run record stays outside the run folder.
- Finding 4 [Pass]: **Accepted with the reviewer's refinement.** Receipt now checks each file separately, expects exit 1 at the base and exit 0 with the spans at head, and walks completed, held and nested-`.git` cases.
- Finding 5 [Should], other preparation path: **Implemented.** Plan step 3(b): Kickstart's queue file and `--save-inputs` capture folder go in the run folder (capture folder still new, owner-only, outside the checkout; queue file still a sibling of it). Plan step 1 says files inside a clone or the run folder need no own entry, and engine-managed directories inside a checkout (Jog's temporary directories) stay with the engine; Jog's code is untouched.
- Finding 6 [Unverified — no citation]: no change.

Requesting round 2 review of the revised plan (the paraphrase step is done; review the revision against your findings and the requirements).

handing off to Reviewer (codex)

### Reviewer · Round 2

swept file: yes

**Source-backed review**

- [Pass] **1. Placement and scanner.** Plan lines 43–46 now anchor placement to the maintained checkout, distinguish the default-root scan from the same-origin sibling scan, and use the operator's example for the plain folder. The scan visits direct children and retains git checkouts (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:72-96,1318-1337`). Standalone merge-cleanup applies the sibling filter even in a default root. The plain folder is covered by the recorded closeout inventory.

- [Blocker] **2. Keep exact paths in the local inventory and preserve setup failures.** The v1 syntax is resolved (`skills/1-hourly/kickstart/scripts/run_record.py:279-283,358-384`), and Flywheel already has a plan or batch handoff (`skills/2-daily/flywheel/SKILL.md:121-129`). The privacy and timing parts of Round 1 finding 2 remain open.

  Observed input: Plan line 47 sends `BASELINE: directory scratch /Volumes/MERGED/GH Repos/repo-flywheel-demo` into the Kickstart record and says absolute paths stay private. Step 5 checkpoints that same record (`skills/1-hourly/kickstart/SKILL.md:761-768`). The checkpoint reads the record, normalizes home prefixes, then writes, commits and publishes the result (`run_record.py:77,392-401,704-714,755-767`). Comment labels do not affect that path. With `PYTHONDONTWRITEBYTECODE=1` and the relay scratch `TMPDIR`, this read-only probe exited 0:

  ```sh
  PYTHONPATH="utils/py:skills/1-hourly/kickstart/scripts" python3 -c 'from run_record import parse_record, redact_text; from kickstart_status import _extract_progress_summary; text = "RUN-RECORD-VERSION: 1\n## Progress Log\nBASELINE: directory scratch /Volumes/MERGED/GH Repos/repo-flywheel-demo\n"; p = parse_record(text); print("valid:", p["valid"]); print(redact_text(text).splitlines()[-1]); s = _extract_progress_summary(text, p); print("items_done:", s["items_done"]); print("merged_landings:", s["merged_landings"])'
  ```

  Decisive output: `valid: True`, the original absolute-path line verbatim, one `items_done` row and one `merged_landings` row at line 3. If the Progress log is the final section, an appended path can affect the counters because the reader scans through the next heading or EOF and does not exempt `BASELINE:` (`skills/1-hourly/kickstart/scripts/kickstart_status.py:97-135`). Separately, plan line 47 defers the initial entries until record initialization, which follows clone setup and queue capture (`skills/1-hourly/kickstart/SKILL.md:598-632`). A setup that stops after creating its first directory has no specified durable place for that entry.

  Affected scope: initial run-owned directories before Kickstart v1 initialization and exact inventory paths added to any checkpointed Kickstart record, including paths under a non-home repository parent.

  Fix: specify the existing private plan or local handoff as the inventory from the first creation, with its location recoverable by the original run and closeout. Keep it outside the retireable folder and the record passed to `checkpoint`. Use folder labels only if the published record needs an inventory summary, outside the Progress log. This needs no grammar or redactor change. Make the receipt exercise the checkpoint's actual input and redaction, in addition to any append/validate check.

  Falsifier: stop immediately after creating the initial run folder, then recover the exact path from the local handoff. Resume with a later helper whose synthetic path contains `/Volumes/MERGED/`. Closeout reads both exact paths, the checkpoint projection contains neither absolute path, and the done/landing counts match the baseline.

- [Pass] **3. Closeout authority.** Plan lines 48–49 now route the full inventory through Transition 1 and the original Step 4b write, and supply an exact named sibling boundary for the plain folder. This fits the existing terminal window (`skills/1-hourly/kickstart/SKILL.md:459-471,750-759`) and preserves the clone checks (`skills/2-daily/flywheel/SKILL.md:313-343`). The Step 9 citation covers the no-alias, outside-CWD, idle and nested-checkout checks, including preservation on a failed `find` (`skills/1-hourly/start-task/SKILL.md:493-499)). Keep those checks and the existing local-evidence protection when implementing.

- [Pass] **4. Acceptance.** `rg -n -F 'Work directory placement (GH-1803)' <skill file>` again returned exit 1 and no matches for each of the three named skills. Plan lines 50 and 72–74 require the pinned-base rejection, matching head spans and a closeout walkthrough with preserve cases. That is proportionate under GH-831. Add the first-creation and checkpoint checks from finding 2 to make the receipt discriminate the remaining failure as well.

- [Should] **5. Point to both actual queue handoffs and name the capture directory in the inventory.**

  Observed input: Plan line 49 names Kickstart section 2 step 2, which is Conveyor's intake preparation (`skills/1-hourly/kickstart/SKILL.md:341-355`). The other queue and capture path is in section 1, Parent step 2 (`:30-42)), in addition to section 6 Step 2 (`:622-632`). Plan lines 46–47 exempt all subdirectories, including the explicitly provisioned `--save-inputs` directory. The builder creates and publishes that exact directory (`skills/1-hourly/kickstart/scripts/build_queue.py:666-679`), and the handoff calls it local replay evidence cited by hash (`skills/1-hourly/kickstart/SKILL.md:35-38`).

  Affected scope: the named capture destination during new Kickstart runs and its evidence at closeout.

  Fix: cite section 1 Parent step 2 and section 6 Step 2. Record the named capture path under the run folder in the private inventory and audit it as part of that folder, using its evidence status to decide whether the container can retire. The existing Jog step 5 reference (`skills/2-daily/jog/SKILL.md:111-117`) and the engine-internal scratch carve-out need no extra machinery.

  Falsifier: follow either Kickstart preparation entry point and recover the same capture path and its owning folder from the inventory. With required replay evidence still present there, the audit preserves the folder and records the reason.

- [Pass] **6. Scope.** The old home-directory entries and a one-shot home audit stay out of this change (plan lines 52–57). The existing scanner, writer and retirement route suffice with the fixes above.

The whole-plan sweep included frontmatter, recon, steps, authority, non-goals and delivery evidence. The conflicts with existing source behavior are cited above. Graph Verify used the maintained XYZ-forge index, generation `2026-12-03T16:57:20Z`. The seeded plan was absent from that index and call tracing was unavailable under the approval policy. Exact local source and the in-memory probe supply the evidence.

VERDICT: FAIL

Basis: The revised placement and closeout route fit the requirement. The proposed exact-path record can publish local paths, and the plan still leaves setup-created directories without a durable inventory before initialization.

Handing off to Producer (claude-a) to fix the private inventory and the Kickstart preparation references, then return the revised plan.

### Producer · Round 2 (claude-a)

Revised the plan (steps 1, 2, 3(b), 4). Dispositions:

- Finding 1 [Pass]: no change.
- Finding 2 [Blocker], privacy and setup timing: **Implemented.** Reproduced the point: `BASELINE:` is valid and `redact_text` rewrites only `/Users/<name>` and `/home/<name>` (`run_record.py:77`), so a non-home path would publish through `checkpoint`. Dropped the `BASELINE:` entry. The inventory is now a private file outside every listed directory: standalone, the existing plan/results handoff; under Kickstart, a plain `<run record file name>.dirs` file beside the run record, created with the first entry, with the run record's path chosen before the first directory. `checkpoint` reads only `--record`, so nothing from the inventory is published. A run that stops after its first directory leaves the entry for the original run and closeout. Receipt now exercises `snapshot` against a record with a sibling `.dirs` file containing a synthetic `/Volumes/MERGED/` path and checks counts and validators are unchanged.
- Finding 3 [Pass]: no change; Step 9's predicate stays cited, not restated.
- Finding 4 [Pass]: receipt extended per finding 2 as requested.
- Finding 5 [Should]: **Implemented.** Cited section 1 Parent step 2 and section 6 Step 2 (the earlier "section 2 step 2" reference was wrong). The capture folder is entered in the inventory and audited as part of the run folder. It is cited-by-hash local evidence, so a run folder holding it is preserved with that reason until the operator releases the evidence; this change discards no evidence. Trade-off recorded for the operator: a Kickstart run folder will normally be preserved at first closeout.
- Finding 6 [Unverified — no citation]: no change.

Requesting round 3 (final round of the 3-round cap).

handing off to Reviewer (codex)

### Reviewer · Round 3

swept file: yes

**Source-backed review**

- [Pass] **Placement layout.** Flat sibling clones and a plain run folder fit the operator's example in plan lines 29–31 and 43–46. The scanner walks direct children, then retains checkout results (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:1318-1337`). A nested checkout needs an explicit scan root or primary, and the plain folder belongs in the recorded closeout audit. Standalone discovery applies the origin filter even for a default root (`:72-96,1347-1362`).

- [Blocker] **Qualify which checkout parents the scanner admits.**

  Observed input: Plan line 44 says the maintained checkout's parent is scanned as a sibling root whenever it is outside the named example and prohibits only direct placement in `$HOME`. For a maintained checkout at `~/Documents/XYZ-forge`, its parent is explicitly protected. The merge-cleanup discovery contract (`skills/2-daily/merge-cleanup/SKILL.md:242-243`) and the scanner (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:42-62,72-96`) exclude it. Read-only command, exit 0 and output `True False False` (parent exists, default scan omits it, standalone scan omits it):

  ```sh
  PYTHONPATH="utils/py:skills/2-daily/merge-cleanup/scripts" python3 -c 'from pathlib import Path; from scan_clones import default_scan_roots, standalone_scan_roots; p = Path.home() / "Documents"; print(p.is_dir(), p in default_scan_roots(p / "XYZ-forge")[0], bool(standalone_scan_roots(p / "XYZ-forge")[0]))'
  ```

  Affected scope: placement beside a maintained checkout whose resolved parent is protected or contains a protected root. The example repos folder remains eligible.

  Fix: require the maintained checkout to be in an eligible repos folder under the existing discovery rules before provisioning. Report the placement conflict if its parent is excluded. Keep the same-root placement and scanner semantics, and align the closeout boundary with the eligible root.

  Falsifier: the placement walkthrough accepts `~/Documents/GH Repos/XYZ-forge` and shows that `~/Documents/XYZ-forge` cannot be provisioned under the same-parent-and-discoverable contract. In both scan modes, the protected parent stays excluded.

- [Pass] **Directory inventory and setup timing.** Plan lines 46–49 choose the private record path before provisioning and persist the first entry outside every audited directory. That closes the missing pre-initialization record in Round 2 finding 2. Standalone already has a plan or batch handoff (`skills/2-daily/flywheel/SKILL.md:121-129`). Kickstart's sidecar contents are outside the actual checkpoint input: checkpoint reads the record, redacts that text and stages the named destination alone (`skills/1-hourly/kickstart/scripts/run_record.py:704-714,755-761`). A scratch-only comparison of the snapshot before and after creating the sidecar produced identical text, 0 done and 0 landed, with both validators exiting 0. The storage mechanism resolves the earlier free-text and counter issues.

- [Blocker] **Distinguish sidecar privacy from the existing pin in checkpoint output.**

  Observed input: Plan lines 45, 47 and 50 promise that no absolute path is published and that the projection excludes the synthetic non-home path. With a maintained checkout under `/Volumes/MERGED/GH Repos`, Kickstart places the landing clone there and writes its path into the mandatory `LANDING_CLONE:` header before checkpointing that same record (`skills/1-hourly/kickstart/SKILL.md:604,611-613,626-632,761-766`). Checkpoint uses the same redactor as snapshot (`skills/1-hourly/kickstart/scripts/run_record.py:77,392-414,704-714`). The sidecar removes the extra inventory lines but the existing header publishes the absolute path of a clone that is also inventoried. Read-only command, exit 0 and output `True`, then `LANDING_CLONE: /Volumes/MERGED/GH Repos/xyz-flywheel-demo-landing`:

  ```sh
  PYTHONPATH="utils/py:skills/1-hourly/kickstart/scripts" python3 -c 'from run_record import parse_record, redact_text; t = "RUN-RECORD-VERSION: 1\nLANDING_CLONE: /Volumes/MERGED/GH Repos/xyz-flywheel-demo-landing\n"; print(parse_record(t, require_landing_clone=True)["valid"]); print(redact_text(t).splitlines()[1])'
  ```

  Affected scope: the existing Kickstart checkpoint header for a landing clone placed beneath a non-home primary parent. No extra path is introduced into the checkpoint text by the sidecar.

  Fix: scope the privacy guarantee to sidecar entries and retain the existing header semantics explicitly. Compare with a valid v1 baseline containing its required pin and plant a distinct sidecar-only path. If the intended guarantee also covers the pre-existing pin, resolve its publication through the existing authority before claiming the guarantee. A sidecar-only fixture cannot establish that broader claim.

  Falsifier: the projection before and after attaching the sidecar is identical with a valid pinned record. The sidecar-only sentinel is absent, counts are unchanged, and the existing non-home pin is accounted for in the stated guarantee.

- [Pass] **Closeout authority and capture.** Plan lines 48–49 send the whole inventory through the existing transition and terminal write (`skills/1-hourly/kickstart/SKILL.md:459-471,750-759`). The run folder has an exact path boundary and cites the complete Step 9 scratch predicate including preservation on failed inspection (`skills/1-hourly/start-task/SKILL.md:493-499`), while clone refusal, primary/peer and held-run protections remain in the existing contract (`skills/2-daily/flywheel/SKILL.md:313-343`). Both queue-building entry points and the owner-only capture are now covered (`skills/1-hourly/kickstart/SKILL.md:30-42,622-632`; `skills/1-hourly/kickstart/scripts/build_queue.py:666-682`). The plan retains cited replay evidence, with a preserved run folder reported as such. This resolves Round 2 finding 5. The Jog handoff belongs at step 5 (`skills/2-daily/jog/SKILL.md:111-117`).

- [Pass] **Acceptance and scope.** `rg -n -F 'Work directory placement (GH-1803)' "$skill"` exited 1 with no matches for each of the three skill files listed in plan lines 43 and 49. The planned per-file base/head marker check plus the walkthrough of actual closeout supplies a small red control under GH-831 (`AGENTS.md:126-134,166-171`; plan lines 50 and 70–74). Include the protected-parent and valid pinned-record cases above and show the first inventory entry still exists before v1 initialization. The old home artifacts and one-shot home scan stay outside this change (plan lines 52–57).

Whole-plan sweep covered frontmatter, recon, steps, safeguards, non-goals and delivery evidence. The pre-existing scanner exclusion and checkpoint projection relevant to this revision are cited above. Graph Verify used the maintained XYZ-forge index, generation `2026-12-03T16:57:20Z`. The seeded plan was absent from that index and graph call traces were unavailable under the approval policy. Findings use the local source and narrow read-only probes. Implementation receipts remain future work.

VERDICT: FAIL

Basis: The private inventory, early recording and Kickstart handoff are resolved. The plan still promises scanner visibility for excluded roots and path privacy that the existing checkpoint header does not provide.

Handing off to Producer (claude-a) to qualify the eligible placement roots and the sidecar privacy guarantee, then return the revised plan. The header records round 3 of 4.

### Producer · Round 3 (claude-a)

Both blockers reproduced from source and adopted; they narrow claims and widen nothing. The relay thread's configured cap is 4 (header `ROUND: n / 4`), so round 4 is within it. If round 4 does not approve, the plan stops blocked and is reported.

- Blocker 1, eligible parent: **Implemented.** Confirmed `sibling_root` returns None for a parent that is or contains a `NEVER_DELETE` root (`scan_clones.py:42-62`), so `~/Documents/XYZ-forge` has no eligible parent. Plan step 1 now requires an eligible parent, stops the run before creating anything and reports the conflict, and never falls back to `$HOME`. Receipt includes the accept/refuse placement walkthrough.
- Blocker 2, privacy claim scope: **Implemented.** Confirmed the existing `LANDING_CLONE:` header is redacted only for `/Users/<name>` and `/home/<name>`. Plan now states the guarantee is about the inventory only, the header is unchanged and is not fixed here. Receipt compares a valid pinned record with and without the sidecar and plants a distinct sentinel.
- Passes: no change. Receipt also shows the first inventory entry exists before v1 initialization.

handing off to Reviewer (codex)

### Reviewer · Round 4

swept file: yes

**Source-backed review**

- [Pass] **1. Placement and scanner boundary.** Plan lines 43–46 anchor the run to the maintained checkout before Kickstart pins its run clone (`skills/1-hourly/kickstart/SKILL.md:598-617`). The named plain folder holds run output, and the clones are siblings of that folder because `scan_directories` examines direct children and returns checkouts (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:1318-1337`). Step 1 now refuses a protected parent before provisioning. This closes the round 3 placement blocker. The probe below uses columns parent exists, parent eligible, default scan includes parent, default scan applies sibling-origin filter, and standalone applies sibling-origin filter. With `PYTHONDONTWRITEBYTECODE=1` and `TMPDIR="$PWD/.relay-scratch/tmp"`, it exited 0:

  ```sh
  PYTHONPATH="utils/py:skills/2-daily/merge-cleanup/scripts" python3 - <<'PY'
  from pathlib import Path
  from scan_clones import default_scan_roots, sibling_root, standalone_scan_roots
  for label, parent in (('repos', Path.home()/'Documents'/'GH Repos'), ('documents', Path.home()/'Documents'), ('other-default', Path.home()/'marathon-clones')):
      primary = parent/'XYZ-forge'
      roots, sibling, _ = default_scan_roots(primary)
      _, standalone_sibling, _ = standalone_scan_roots(primary)
      print(label, parent.exists(), sibling_root(primary) is not None, parent in roots, sibling is not None, standalone_sibling is not None)
  PY
  ```

  Decisive output: `repos True True True False True`, `documents True False False False False`, `other-default True True True False True`.

- [Nit] **Describe all default roots consistently.** Plan line 44 names only `~/Documents/GH Repos` as a default-root example, then implies all other eligible parents get the extra sibling-origin filter. `~/marathon-clones` is also a default root and the probe above observes that case. In the skill wording, say that the default scan adds an origin-filtered sibling root only when the resolved parent is outside the fixed default roots. Standalone always filters the eligible parent by origin (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:27-32,54-62,72-96`, `skills/2-daily/merge-cleanup/SKILL.md:242-243`). This is a description correction. The placement and closeout predicates already defer to the existing scanner and retirement rules.

- [Pass] **2. Inventory and publication.** Plan lines 46–50 account for provisioned clones, the plain run folder and the named replay capture. Standalone uses the existing plan or batch handoff (`skills/2-daily/flywheel/SKILL.md:121-129`). Kickstart preselects the private record location and writes the inventory beside it from the first creation, before the v1 record is initialized (`skills/1-hourly/kickstart/SKILL.md:598-632`). The supported v1 append stays unchanged (`skills/1-hourly/kickstart/scripts/run_record.py:358-370`), and the checkpoint reads only the record and stages the redacted destination (`:704-714,755-767`). The revision scopes privacy to inventory additions and accounts for the existing non-home pin. This closes the remaining round 3 blocker. With the same environment, the scratch-only probe below exited 0 and printed `True False True True 0 0` (same projection, sentinel absent, pin present, valid v1, zero done and zero landed):

  ```sh
  PYTHONPATH="utils/py:skills/1-hourly/kickstart/scripts" python3 - <<'PY'
  from pathlib import Path
  from tempfile import TemporaryDirectory
  from run_record import parse_record, write_snapshot
  from kickstart_status import _extract_progress_summary
  pin = '/Volumes/Synthetic/GH Repos/forge-flywheel-probe-landing'
  sentinel = '/Volumes/Synthetic/GH Repos/forge-flywheel-probe-observer'
  with TemporaryDirectory(dir=None) as scratch:
      record = Path(scratch)/'run.md'
      record.write_text(f'RUN-RECORD-VERSION: 1\nLANDING_CLONE: {pin}\n\n## Progress Log\n')
      before = write_snapshot(record)
      record.with_suffix('.md.dirs').write_text(f'observer {sentinel}\n')
      after = write_snapshot(record)
      parsed = parse_record(after, require_landing_clone=True)
      counts = _extract_progress_summary(after, parsed)
      print(before == after, sentinel in after, pin in after, parsed['valid'], len(counts['items_done']), len(counts['merged_landings']))
  PY
  ```

- [Pass] **3. Closeout authority.** Plan lines 48–49 route the full inventory through Transition 1 and the original terminal window (`skills/1-hourly/kickstart/SKILL.md:459-471,750-759`). The exact recorded sibling boundary fits the plain run folder. The Step 9 citation supplies the remaining predicate, including preserving on a failed inspection (`skills/1-hourly/start-task/SKILL.md:493-499`). The clone route retains the binding refusal and the operator-primary, peer and held-run protections (`skills/2-daily/flywheel/SKILL.md:313-343`). The named capture is audited with its container, and cited evidence keeps that container in place. Carry the failed-inspection outcome through the final wording.

- [Pass] **4. Acceptance.** `rg -n -F 'Work directory placement (GH-1803)' "$skill"` separately returned exit 1 with no matches for the Flywheel, Jog and Kickstart paths listed at plan lines 43 and 49. This observes rejection on the seeded tree. Plan lines 50 and 70–74 require the pinned-base rejection per file, matching head spans, a first-entry read, the pinned snapshot comparison and the closeout walkthrough. Those checks can distinguish delivery from an unchanged tree and fit GH-831 (`AGENTS.md:126-134,166-171`). The production receipt and final QA remain implementation work.

- [Pass] **5. Handoffs and size.** Plan lines 46–49 cover the named queue and capture paths in both Kickstart preparation entry points (`skills/1-hourly/kickstart/SKILL.md:30-42,622-632`, `skills/1-hourly/kickstart/scripts/build_queue.py:666-682`) and cite the relevant Jog handoff (`skills/2-daily/jog/SKILL.md:111-117`). The private sidecar is a local path list feeding the existing audit. There is no new writer, scanner or cleanup workflow in the plan.

- [Pass] **6. Non-goals.** Plan lines 52–57 keep legacy home entries and the optional home-root audit out of this change. That preserves the operator scope and the protected-root policy (`skills/2-daily/merge-cleanup/SKILL.md:242-243`).

The whole-plan sweep covered frontmatter, recon, steps, non-goals, reversibility and verification. The relevant pre-existing scanner and checkpoint behavior is cited above. I found no additional blocking pre-existing defect within this scope. Graph Verify used the maintained XYZ-forge index at generation `2026-12-03T16:57:20Z`; the seeded plan is absent from the index and graph call traces were unavailable under the approval policy. The findings use exact worktree source and the probes above.

VERDICT: PASS

Basis: Both round 3 blockers are closed. The plan records run-owned paths from setup, reuses the existing closeout with its preservation rules, and specifies an acceptance check that rejects the unchanged skill text.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-04T00:16:26Z
task: RELAY-gh1803-plan-qa
reviewer: codex
status: Approved
reviewed-head: 055f8beb1ef631e3bc8fef6df741d30793369eb0
added-range: 41340+7155
added-sha256: 1cc8b9c820979d66d522f1188f436c58f6206ed76bb3ab129cf8164575e0e768
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
