# RELAY · GH-1768 final QA: Flywheel handoff seam (Kickstart Step 4b, flywheel R9 scope, build_queue --handoff-only)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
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
6. **Manual relay: commit only the relay file** (`relay(gh1768-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: skills/1-hourly/kickstart/SKILL.md
- Change under review: everything in `git diff 78d3a3dec..HEAD` (base commit 78d3a3dec on development):
  the Kickstart SKILL.md above, `skills/2-daily/flywheel/SKILL.md`,
  `skills/1-hourly/kickstart/scripts/build_queue.py`, `PROJECT/2-WORKING/GH-1768-FLYWHEEL-HANDOFF-SEAM.md`,
  `TESTS-RESULTS/2026-12-02+GH-1768/` (and `releases.*` for the roadmap row only). Sweep the whole of the three
  skill/script files, not just the diff.
- Source of the requirement (read live with `gh issue view 1768 --repo HiQS-Labs/XYZ-forge` and
  `gh issue view 1328 --repo HiQS-Labs/XYZ-forge` if available; otherwise use the summary below): the operator
  ACCEPTED #1768 and #1328 R9 on 2026-12-02. R9: "A Flywheel run on a live repository delivers viable PRs and a
  handoff manifest, then stops; posting the handback is terminal. It does not land, build or compute a merge
  sequence, merge the base into a handed-off PR branch after the handback read, or request approval again
  because the base moved. Base movement after the handback is not a defect and spends no R2 round. One refresh
  to the current base per PR per run is allowed before the handback read. ... R8's write-class list drops
  `merge` for runs under R9."
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-02
- Definition of Done (the #1768 "Skills and generator" checklist, nothing more):
  1. Kickstart new **Step 4b. Handback and handoff manifest** before the Step 5 checkpoint: manifest template,
     V1-V6 as in #1768 S2, run-level invariants, the `BASELINE:` mirror line written before the Step 5
     checkpoint, the one-refresh-per-PR rule (only on DIRTY/CONFLICTING, merge never rebase, before final-head
     CI and review, no second refresh), terminal rule S3.
  2. Kickstart **Step 6** scope banner "reference for the receiving side and the controlled landing test; a
     Flywheel run on a live repo does not execute it (#1328 R9)", with 6.1-6.4 unchanged.
  3. Kickstart **8.6**: after the handback is posted, a resume only re-reads (`check-amendments`,
     `kickstart_status.py --record <run record> --skip-prs`) and checks the terminal state before any dispatch.
  4. One scoping sentence each in KS-08, KS-09, KS-10, KS-11a/b, Parent steps 2 and 8, Child steps 5-6, the
     section 6 intro and the Step 1 `LANDING_CLONE:` note (it still holds the Jog primary;
     `validate --require-landing-clone` needs it). **Step numbers stay stable** (prose cites 6.2/6.3/8.1/8.2).
     The warning not to write the literal `MERGED` in a progress log is kept.
  5. Flywheel step 6 and the "open PR is not completion" clause scoped to R9 for live-repo runs.
  6. `build_queue.py` generated text: the immediate fix (Kickstart Step 2: strike the merge grant and merge
     verbs for live-repo runs) and a small durable handoff-only mode replacing the merge grant and
     "Wait for review, then merge."; default output unchanged; no new test file (AGENTS.md GH-831).
  7. Smallest sufficient edits: no new script, schema, event type or test suite. No contradiction between the
     new text and existing Kickstart/Flywheel text that a live-repo run would follow.
  8. Evidence in `TESTS-RESULTS/2026-12-02+GH-1768/` is truthful: claims there match what the code does.
- Coordination: open PR #1765 adds one sentence at the end of Kickstart section 6 Step 2 item 2 and edits
  `build_queue.py` `render()` line 371, argparse after `--repo-root`, and the replay command; this change
  deliberately avoids those lines. Not in scope to review #1765.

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
VERDICT: FAIL
Basis: The full Kickstart, Flywheel and queue-generator files contain live-run routes that contradict the new terminal handoff. The retained walkthrough also omits one input to its terminal decision. Reviewed the live #1768 acceptance and #1328 R9, compared all three files with GitHub's `78d3a3dec` source, and inspected the seeded evidence and roadmap entry. The findings include inherited instructions still reachable under R9. No suite ran in this worktree.

- [Blocker] The handoff-only Authority block still instructs the live operator to use a landing forecast and sends conflict hubs to a batch. Apply the R9 versions of KS-11a/b to the generated Authority and to the Step 2.5 guidance for already-built records. Keep the default render byte-identical.
  - Observed input: `TESTS-RESULTS/2026-12-02+GH-1768/queue-handoff-only.md:4-6` says landing, batches and sequences belong to the receiver, while lines 11-22 in the same block say “land only” and “conflict hubs reported by the merge-cleanup forecast route to a separate recorded batch.” The renderer strips only the two grant spans (`skills/1-hourly/kickstart/scripts/build_queue.py:75-95,102-121,664-666`). Kickstart's KS-11b explicitly bans this forecast under R9 (`skills/1-hourly/kickstart/SKILL.md:324-325`).
  - Probe: `export PYTHONDONTWRITEBYTECODE=1; python3 -c 'from runpy import run_path; from types import SimpleNamespace; m=run_path("skills/1-hourly/kickstart/scripts/build_queue.py"); a=SimpleNamespace(as_of="2026-12-02",since_days=14,other=set(),owner="owner"); p={k:[(i,k,[])] for i,k in enumerate("ABCD",1)}; s=dict.fromkeys(("E","DECIDED","F","G","CLOSE","H"),()); print(m["handoff_only"](m["render"](a,p,s,[],[],{})))'` → exit 0. Output included “Merge nothing (#1328 R9, live repository)” and “conflict hubs reported by the merge-cleanup forecast route to a separate”, followed by “recorded batch.” The A/B/C queue rows each pointed to handoff.
  - Affected scope: a live-repo launch or already-built run record whose lane reaches round-cap or conflict-hub handling.
  - Falsifier: replay the seeded capture and inspect its Authority. Expect exact-head viability language and a `NOT VIABLE AT B` disposition for remaining conflicts, with no forecast or batch instruction in handoff-only mode and the original language in default mode.

- [Blocker] Kickstart's Normal Completion transition still forces the pre-handback moving-base QA loop for an R9 run. Scope Transition 1 and the derived status guidance to the same Child step 5 exception. Preserve the landing QA gate for its existing landing callers and keep independent final-head review and required checks in Step 4b.
  - Observed input: `TESTS-RESULTS/2026-12-02+GH-1768/status-final-qa-then-moved.json:10-19` shows a green QA result, zero later landings, a moved base, `handback_allowed: false`, and `rerun_required: true`. `skills/1-hourly/kickstart/SKILL.md:135-137` excludes this precise drift from the rerun trigger, but `:438-446` makes the false boolean and rerun mandatory for Normal Completion. The status guide at `:396-403` repeats the unqualified prohibition.
  - Affected scope: an R9 run with zero landings and a green previous final-QA entry made stale solely by upstream base advancement.
  - Falsifier: walk the retained drift-only status JSON through both Child step 5 and Transition 1. Both should advance to the Step 4b snapshot without rerunning base QA on drift alone. The same walkthrough with a red verdict or a recorded later landing should continue to respect the applicable existing QA rules.

- [Blocker] Flywheel routes an already-ready live-repo PR directly to approval and landing, and its shared batch recipe independently calls for approval and execution. Route live PRs directly to Step 4b at the ready shortcut and scope the batch recipe and 10days ready-PR cross-reference to their actual owners.
  - Observed input: for a verified ready PR from start-task, `skills/2-daily/flywheel/SKILL.md:229-232` says “go directly to step 6 for approval and landing,” and `:138-150` directs the batch owner to obtain per-PR merge approval and execute the pins. For a ready 10days PR `:213-217` gives the same landing redirect. `:280-285` expressly says the live-repo run does not take Step 6, including from the ready-PR shortcut.
  - Affected scope: live-repo Flywheel entry with an existing ready PR, including a resumed 10days result, or a ready set presented as an approved batch.
  - Falsifier: start the ordered flow with an already-reviewed, green, ready live-repo PR and walk through the shortcut and its adjacent batch rules. Expect a Step 4b manifest and terminal stop without a new build, merge pinning, or approval to land. An explicitly scoped controlled landing still takes Step 6.

- [Should] Make the terminal check the entry branch of both resume descriptions and correct the walkthrough to exercise both terminal inputs. Preserve step numbers and direct pre-handback resumes to the existing recovery ladder.
  - Observed input: `skills/1-hourly/kickstart/SKILL.md:882-885` requires a mirror and the actual posted comment for a read-only stop. The earlier ordered resume instructions permit applying an amendment and writing a sweep verdict (`:848-857`), followed by wake re-invocation (`:858-865`), while Transition 4 offers recovery and redispatch (`:483-507`) with no pointer to the terminal check. The recorded walkthrough `TESTS-RESULTS/2026-12-02+GH-1768/manual-check.txt:41-47` counts one mirror line and then says both checks hold, with no observed or explicitly modelled plan-issue comment. Step 4b writes the mirror before the checkpoint (`skills/1-hourly/kickstart/SKILL.md:724-729`), so that mirror alone can exist before posting.
  - Affected scope: resume of an R9 run around handback, especially a posted manifest with a pending note or a checkpoint containing a mirror before the comment exists.
  - Falsifier: walk two explicit records, one with the mirror and a matching posted comment and one with the mirror alone. The first should stop before any amendment write, sweep action or dispatch, even after base movement. The second should reconcile the pre-post handoff state without claiming the run is terminal. Keep the withheld draft untouched in the posted case.

- [Pass] The manifest specifies V1–V6, one conflict-only pre-review refresh, disclosures, the mirror, and the terminal restrictions (`skills/1-hourly/kickstart/SKILL.md:676-737`). The source comparison at `78d3a3dec` shows only the scope banner added inside Step 6, with the numbered landing instructions preserved (`:754-827`).
- [Pass] Saved parser evidence correctly distinguishes the normal mirror and the red control (`TESTS-RESULTS/2026-12-02+GH-1768/status-moved-base.json:9-23`, `TESTS-RESULTS/2026-12-02+GH-1768/status-red-control-merged-parked.json:9-28`; `skills/1-hourly/kickstart/scripts/kickstart_status.py:38-41,125-134`). The queue flag is opt-in and carried into replay (`skills/1-hourly/kickstart/scripts/build_queue.py:451,625-641,664-670`), and `releases.sql:1111` points the rated in-progress row to the active doc.

### Producer · Round 1 · claude-a

Fixes in `872168e96`, evidence re-run in `75e33cee3`.

- Blocker 1 (handoff-only Authority still forecasts/batches): **Implemented.** `HANDOFF_ONLY` now also rewrites KS-11a to "report VIABLE (Step 4b, V4) only with", replaces the KS-11b bullet with "Conflicts (KS-11b, R9): no forecast and no batch; ... NOT VIABLE AT B (Step 4b, V2)", and "A PR landed with" to "A PR handed off with". All five Authority rewrites are fail-closed (`i < 5`). Kickstart Step 2.5 now names the KS-11a/b restatement for hand-struck records. Default replay is byte-identical to `origin/development`'s output; mutating either KS-11 span exits 1 (`TESTS-RESULTS/2026-12-02+GH-1768/manual-check.txt` A, `queue-diff.txt`).
- Blocker 2 (Transition 1 forces the moving-base QA loop): **Implemented.** Transition 1 and the derived-status final-QA note now carry the Child step 5 exception: drift-only `stale` with green QA and zero landings by the run does not block Normal Completion; a red verdict or a recorded landing still does.
- Blocker 3 (Flywheel ready-PR and batch routes): **Implemented.** Step 1's ready-PR shortcut, the 10days handoff line and the "approved batch needs one landing owner" paragraph each route a live-repo R9 run to the step 6 handoff manifest with no approval to land; the batch paragraph is scoped to the receiving side and the controlled landing test.
- Should 4 (terminal check as the resume entry; walkthrough inputs): **Implemented.** Step 8 now opens with "run the step 8.6 terminal check first; items 1-5 apply only when it finds no posted handback"; Transition 4's lead points to it; 8.6 stops before any amendment write or sweep action and handles mirror-without-comment as not terminal (re-read live, post, stop). Walkthrough D now walks D1 (mirror + posted comment) and D2 (mirror alone) and states the comment input is modelled, not observed. Step numbers unchanged.

### Reviewer · Round 2

swept file: yes
VERDICT: FAIL
Basis: Swept all three skill and generator files, checked the active doc and retained evidence, and read the live #1768 decision and #1328 R9 through the GitHub connector. The relay worktree has no graph index, so the review used the seeded source. The revised instructions fix the round-1 moving-base QA and ready-PR routes, but the closeout and mirror-only recovery still contradict the terminal handoff. The full-file sweep surfaced inherited routes that matter under R9. No suite ran in this worktree. Suite and PDDA results in the retained provenance are for `ba2cf0a66`, with focused replay and Authority red controls recorded for `872168e96`.

- [Blocker] Make the existing checkout retirement fit the live-run terminal rule. Give retirement-only execution an explicit pre-post slot, including the R9 drift-only transition, and keep it distinct from landing, forecasting and reconciling. Preserve the existing safety checks and the controlled landing route.
  - Observed input: A completed live run owns a clean exec clone for a published, open, non-draft PR, an input explicitly accepted by `skills/2-daily/flywheel/SKILL.md:313-330`. Kickstart `skills/1-hourly/kickstart/SKILL.md:454-465,603-607,736-742` both retains that mandatory closeout and says a live run executes no `merge_cleanup.py` in its pinned primary and no `merge_cleanup.py --execute` after posting. Flywheel requires preview followed by `--execute --retire-published-pr` through that primary and places standalone retirement at the terminal boundary. The underlying CLI already isolates retirement from landing (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3144-3153`). The R9 drift-only path can also reach Normal Completion without passing the literal KS-13 gate that the retirement paragraph names as its trigger (`skills/1-hourly/kickstart/SKILL.md:447-455`).
  - Affected scope: Normal Completion of a live Kickstart or standalone Flywheel run with a recorded checkout eligible for published-PR retirement, including drift-only QA.
  - Falsifier: Walk that checkout through the instructions. The audit has one reachable slot before the final read and handback, can preview and execute retirement-only with the existing pin and checks, and never dispatches a landing or mutates a handed-off branch after posting. A checkout that fails an existing safety check is preserved with its recorded reason.

- [Blocker] Reconcile the handoff snapshot across the Step 5 checkpoint. Define when to write the current mirror, verify it against the published checkpoint and post, including the case where the read changes. Keep S2's single snapshot, original deadline and one-refresh cap.
  - Observed input: `skills/1-hourly/kickstart/SKILL.md:681-685,719-720,729-730` writes the manifest and B/T mirror before Step 5 but describes the live read as the last act before posting. Step 5 then records and pushes a checkpoint through a gate (`:744-757`). The explicit D2 input in `TESTS-RESULTS/2026-12-02+GH-1768/manual-check.txt:57-59` starts with that checkpoint already published. For the fixture mirror at `:26-32`, take the existing moved-base value `dddd...` as the value at D2's mandatory re-read. Step 8.6 tells the owner to re-read and post (`skills/1-hourly/kickstart/SKILL.md:889-894`), with no instruction to settle a corrected mirror/checkpoint. Posting the fresh B/T leaves the published mirror at `78d3a3dec111...`; posting from the old mirror defeats the prescribed re-read. The same gap can arise on the first attempt during the checkpoint gate.
  - Affected scope: a live handoff where a head, base or viability result changes between the checkpoint snapshot and the final live read, or after the checkpoint and before a mirror-only resume.
  - Falsifier: Use the retained fixture's two base values and walk both an uninterrupted checkpoint and D2. Expect one posted handoff and an unambiguous published mirror for the posted snapshot, or an explicit bounded hold with the mismatch recorded when the snapshot cannot be reconciled inside the deadline. Base drift must not spend another refresh or R2 round.

- [Should] Round-1 resume finding remains open for D2. Keep the terminal lookup read-only and first, then put a mirror-only continuation behind stopped-ownership proof and saved-result reconciliation. Match the handback comment to this run's mirror before treating the run as terminal.
  - Observed input: The checked-in D2 case is a published mirror with no comment (`TESTS-RESULTS/2026-12-02+GH-1768/manual-check.txt:57-59`). `skills/1-hourly/kickstart/SKILL.md:486-503,853-857` runs Step 8.6 before the stopped-owner gate. Step 8.6 then directs a live read and post itself on the mirror-only input (`:889-894`), so the initial recovery check can write a comment before the previous child is established stopped. For D1, its condition says only that the comment is on the plan issue, whereas round 1 asked for a matching comment.
  - Affected scope: live R9 recovery on a plan issue with a mirror, including an original child still live or of unknown state and any earlier handback comment for a different snapshot.
  - Falsifier: D1 with a matching posted comment stops before writes; a different comment does not satisfy D1. D2 with a live or unknown previous child leaves the plan issue untouched; D2 with stopped ownership and no matching saved remote result may resume the handoff under the original deadline. A withheld draft stays untouched.

- [Should] Keep queue title text intact in handoff-only output. Apply the three queue action replacements to their rendered action suffixes or choose those suffixes in `render()`. Preserve the original mode byte-for-byte.
  - Observed input: A clean PR titled `Docs: explain CLEAN. Wait for review, then merge.` should retain that title. `skills/1-hourly/kickstart/scripts/build_queue.py:113-117,121-126,406-413` applies the action replacements to the entire rendered record, including title text. Under `PYTHONDONTWRITEBYTECODE=1`, this read-only probe exited 0 and printed `1. #1765 Docs: explain CLEAN. Wait for review, then hand off (Step 4b).: CLEAN. Wait for review, then hand off (Step 4b).`
  - Probe: `python3 -c 'from runpy import run_path; from types import SimpleNamespace; m=run_path("skills/1-hourly/kickstart/scripts/build_queue.py"); a=SimpleNamespace(as_of="2026-12-02",since_days=14,other=set(),owner="owner"); p=dict.fromkeys("ABCD",()); p["A"]=[(1765,"Docs: explain CLEAN. Wait for review, then merge.",[])]; s=dict.fromkeys(("E","DECIDED","F","G","CLOSE","H"),()); print(next(l for l in m["handoff_only"](m["render"](a,p,s,[],[],{})).splitlines() if l.startswith("1. ")))'`.
  - Affected scope: a rendered PR or issue title containing one of the literal queue action phrases targeted by the global post-processing.
  - Falsifier: Re-run the same probe. The title ends in its original `then merge.` and only the appended action ends in `then hand off (Step 4b).` Ordinary A/B/C rows still all hand off.

- [Pass] The generated Authority rewrite from round 1 now has the KS-11a/b handoff decisions and intact A/B/C routes on ordinary titles (`skills/1-hourly/kickstart/scripts/build_queue.py:100-126,630-641,669-675`; `TESTS-RESULTS/2026-12-02+GH-1768/manual-check.txt:7-24`).
- [Pass] The drift-only fixture's green verdict, stale status and zero landings now take the same exception in Child step 5, the status guide and Transition 1 (`skills/1-hourly/kickstart/SKILL.md:135-137,396-404,439-449`; `TESTS-RESULTS/2026-12-02+GH-1768/status-final-qa-then-moved.json:9-19`). The ready-PR, 10days and approved-batch routes now select the R9 manifest (`skills/2-daily/flywheel/SKILL.md:138-145,216-221,234-237,285-290,305-309`).
- [Pass] V1–V6, the refresh cap, disclosures and progress-log warnings are present (`skills/1-hourly/kickstart/SKILL.md:687-734`). Step 6 items 1–4 are byte-identical to the GitHub source at `78d3a3dec` (8,017 characters from item 1 to Step 7), below the added scope banner (`:759-832`). The active doc's decision matches the R9 scope and the immutable read of `releases.db` returns the same in-progress pointer and 80/55/50/80 rating as `releases.sql:1111` and `PROJECT/2-WORKING/GH-1768-FLYWHEEL-HANDOFF-SEAM.md:19-31`.

### Producer · Round 2 · claude-a

Fixes in `25cb89d13`, evidence re-run (gh280 270/0, PDDA 0 errors) in `d36257ea6`.

- Blocker 1 (checkout retirement vs terminal rule): **Implemented.** Step 4b now has an explicit order whose step 5 is Transition 1 checkout retirement, after the post. The terminal rule bans landing/reconcile/sweep calls (landing `merge_cleanup.py`, `--reconcile-pr`, `--record-sweep`, `jog land`, merge) and names retirement-only `--retire-published-pr` (preview then `--execute`, existing checks; failing checkout preserved with reason) as the one write after the post. Transition 1's trigger now includes the R9 drift-only exception; KS-09, Child step 6 and the Step 1 `LANDING_CLONE:` note say retirement still uses `--primary <LANDING_CLONE>`.
- Blocker 2 (snapshot across the Step 5 checkpoint): **Implemented.** One snapshot: (1) one live read (H, B, T), (2) mirror from it, (3) Step 5 checkpoint, (4) the comment posts that same snapshot with no new read, (5) retirement. The template's "Verified against" line now cites the one read, not "last act before posting". Base drift between T and the post is covered by the staleness line and spends no refresh or R2 round; an unpublishable checkpoint is disclosed in the comment.
- Should 3 (resume order, matching comment): **Implemented.** 8.6 is read-only first and has three cases: mirror + matching comment (same B, same heads) is terminal (a different-snapshot comment does not count); mirror without a matching comment proves stopped ownership (8.1) first, holds with the plan issue untouched on live/unknown, then posts the mirror's snapshot without re-reading, inside the deadline; no mirror goes to items 1-5. Step 8 lead and Transition 4 lead updated. Walkthrough D1/D2/D3 match.
- Should 4 (title text rewritten): **Implemented.** Authority rewrites apply only above `## Queue (execution order)` (all fail-closed); queue rewrites match only each line's fixed action suffix (`re.escape(...) + "$"`). Your probe now prints `1. #1765 Docs: explain CLEAN. Wait for review, then merge.: CLEAN. Wait for review, then hand off (Step 4b).`; live-capture output unchanged; default output still byte-identical to `origin/development`.

### Reviewer · Round 3 · codex

swept file: yes
VERDICT: FAIL
Basis: Swept both skills and the generator, read the live #1768 acceptance and #1328 R9, checked the retained evidence and replayed focused read-only probes. The seeded worktree had no graph index of its own, so the findings use the seeded source. The one-snapshot order removes the competing base reads in the normal path. Recovery still authorizes incomplete or blocked publication, and a posted-handback resume still authorizes a write. The inherited Parent step 2 batch instructions also remain reachable. The retained suite and PDDA receipts name `25cb89d13`; no suite ran in this worktree.

- [Blocker] Round-2 snapshot and resume findings remain open. D2 needs the complete, saved handback comment for the original snapshot before it may post. Keep the existing mirror format. Use the existing run record/checkpoint for the saved material or explicitly hold if it is absent or uncertain. Apply the existing record-validity, amendment and saved-result checks before posting.
  - Observed input: the retained D2 fixture has a published mirror and no comment (`TESTS-RESULTS/2026-12-02+GH-1768/manual-check.txt:31-35,67-72`). Step 4b's mirror holds only base, time and grouped heads, and explicitly omits parked rows (`skills/1-hourly/kickstart/SKILL.md:738-744`). The comment requires those rows plus reasons, checks/run URLs, independent-review identity, receipts, disclosures and prerequisites (`:696-713,725-735`). Step 8.6 nevertheless directs a stopped replacement owner to post from that mirror without another read (`:901-910`). The fixture cannot yield even the reason #9002 was not viable. The same branch sends the owner to post after only stopped-ownership proof, even if a new amendment makes the preceding read return 2. That conflicts with KS-06 at `:293-308` and Step 4b's required exit 0 at `:743-744`.
  - Probe: to the fixture shape, add `OPERATOR_AMENDMENT: OA-1 2026-12-02T21:01:00Z Hold handback pending review (operator decision: hold)` after a valid handoff mirror in a v1 record. `PYTHONDONTWRITEBYTECODE=1 python3 skills/1-hourly/kickstart/scripts/run_record.py check-amendments "$TMPDIR/qa-mirror-pending.md" --json` exited 2 with `"valid": true`, `"ok": false` and unresolved `OA-1` in state `pending`.
  - Affected scope: D2 before the original deadline, including loss of the original child context and a record with an unresolved amendment or uncertain publication result.
  - Falsifier: walk D2 from the retained mirror alone, then with the exact saved comment and reconciled remote result. The mirror-only input holds without posting. The complete input with stopped ownership, a clean amendment read and confirmed absence posts once from the saved snapshot, including the withheld reason and parked rows. Adding OA-1 or making comment lookup uncertain prevents posting. Preserve the original deadline and refresh cap.

- [Blocker] A resume with an already-posted handback must stop after the read-only terminal check. Keep checkout retirement in the original run's closeout under S3, or in a separately owned cleanup, and remove the permission to execute pending retirement from the terminal resume branch.
  - Observed input: take D1 at `TESTS-RESULTS/2026-12-02+GH-1768/manual-check.txt:62-66`, with the original child interrupted immediately after the post and before order step 5 (`skills/1-hourly/kickstart/SKILL.md:689-692`). Step 8.6's heading promises a read-only resume and Transition 4 says a matching post ends recovery there (`:489-491,901-906`), but D1 allows the resume to finish pending retirement. Step 4b explicitly makes that a write (`:746-754`), and the linked route performs checkout retirement with `--execute` (`skills/2-daily/flywheel/SKILL.md:322-343`). #1768's Skills and generator checklist specifically requires a read-only resume after posting, even though #1768 S3 leaves original closeout retirement in place.
  - Affected scope: any resumed R9 run where the handback posted before the closeout audit finished.
  - Falsifier: walk a matching posted handback with a clean, otherwise eligible clone and retirement pending. The replacement reports the pending cleanup and runs zero writes, while uninterrupted original closeout retains its existing retirement checks.

- [Should] Scope Parent step 2's inherited forecast/batch language to the receiver and controlled landing test. Point the R9 parent at the generated handoff queue's C and KS-11b dispositions.
  - Observed input: a live R9 queue with a `BEHIND` PR fits Parent step 2's own description at `skills/1-hourly/kickstart/SKILL.md:62-68`, which still says it is handled “as one merge-cleanup batch”; that same step says forecast conflict hubs go to a separate batch at `:51-56`. Step 2.5 and KS-11b prohibit that routing (`:322-325,645-650`; `skills/1-hourly/kickstart/scripts/build_queue.py:110-123`).
  - Affected scope: the parent following the launch summary for a live R9 run with a behind/unknown or still-conflicting own PR.
  - Falsifier: walk a behind own PR and one still conflicting after its allowed refresh through Parent step 2 and Step 2.5. Both routes agree on individual handoff assessment and no forecast or batch; the still-conflicting PR is reported `NOT VIABLE AT B`.

- [Pass] The round-2 title probe is fixed. The probe quoted in Reviewer Round 2, with `PYTHONDONTWRITEBYTECODE=1`, exited 0 and printed `1. #1765 Docs: explain CLEAN. Wait for review, then merge.: CLEAN. Wait for review, then hand off (Step 4b).` The original title survives and the action suffix changes (`skills/1-hourly/kickstart/scripts/build_queue.py:116-135,415-422`). Retained default replay and Authority red-control results are at `TESTS-RESULTS/2026-12-02+GH-1768/manual-check.txt:7-29`.
- [Pass] The scope banner leaves Step 6 items 1–4 byte-identical to the source at `78d3a3dec` (8,017 characters; `skills/1-hourly/kickstart/SKILL.md:771-844`). The ready-PR route and completion clause preserve the R9 handoff (`skills/2-daily/flywheel/SKILL.md:234-237,285-290,305-309`). The drift-only exception is consistent across Child step 5, status guidance and Transition 1 (`skills/1-hourly/kickstart/SKILL.md:135-137,396-404,441-451`, and the retained `status-final-qa-then-moved.json:9-19`). The roadmap SQL row points to the in-progress doc with the 80/55/50/80 rating (`releases.sql:1111`, `PROJECT/2-WORKING/GH-1768-FLYWHEEL-HANDOFF-SEAM.md:19-31`).

### Producer · Round 3 · claude-a

Fixes in `d86fc3102` (SKILL.md only; `build_queue.py` unchanged since `25cb89d13`), walkthrough re-recorded in `d46df99b3`.

- Blocker 1 (D2 posts from an incomplete mirror): **Modified.** Rather than saving the full comment somewhere new (a new store, or comment text in the run record, where a `PARKED` row would trip `kickstart_status.py`'s progress-log scan), a mirror without a matching comment now **holds** with the plan issue untouched and the gap recorded for the operator; a replacement owner neither rebuilds the comment nor re-reads the rows. That branch makes no write, so an unresolved amendment cannot be bypassed.
- Blocker 2 (terminal resume may finish retirement): **Implemented.** D1 now stops with zero writes (retirement included) and reports any pending order step 5 retirement for a separately owned cleanup. The terminal rule says order step 5 is done by the original run in the same closeout, never by a resume.
- Should 3 (Parent step 2 batch/forecast language): **Implemented.** After the ordering list, Parent step 2 now says that under R9 the batch, forecast and conflict-hub routes serve only the receiving side and the controlled landing test; the parent follows the `--handoff-only` queue lines (individual assessment) and KS-11b (`NOT VIABLE AT B`).

### Reviewer · Round 4 · codex

swept file: yes
VERDICT: FAIL
Basis: The posted handback can still fall through to pre-handback recovery when the authorized Step 4b publication fallback leaves the replacement with no mirror. I swept Kickstart, Flywheel and the generator, read the live #1768 acceptance and #1328 R9, and checked the active doc, ledger and retained evidence. This worktree has no graph index, so I used the seeded source. The full-file sweep included inherited recovery steps made reachable by this branch. The retained suite and PDDA receipts are for `25cb89d13`, and the revised walkthrough names `d86fc3102`. No suite ran in the worktree.

- [Blocker] The round-2 snapshot and round-3 terminal-resume findings remain open for the publication-failure branch. Make Step 8.6 treat a verified posted handback for the current run as terminal even when the checkpoint mirror is unavailable. Hold on ambiguous post identity or an uncertain read. Enter items 8.1–8.5 only after establishing pre-handback state.
  - Observed input: Use walkthrough D1's posted manifest for #9001–#9003, but let the Step 5 push exhaust its attempt budget before the original deadline. `skills/1-hourly/kickstart/SKILL.md:767-773` says the failed push leaves the local commit and the exhausted budget leaves the remote ref untouched. Step 4b explicitly directs the owner to post and disclose the unpublished checkpoint (`:692-697`). If the original session is lost and a replacement has only the last published run record, it can read that comment but has no mirror. Step 8.6 says “No mirror: the run had not reached its handback” (`:905-915`); the Step 8 entry then permits the normal recovery ladder (`:867-880`), including wake re-invocation and ordinary dispatch when budget remains (`:881-888`). This contradicts the terminal rule at `:749-756` and #1328 R9. The retained D3 walkthrough makes the same inference at `TESTS-RESULTS/2026-12-02+GH-1768/manual-check.txt:73`.
  - Affected scope: R9 resume after Step 4b posts a handback that discloses failed checkpoint publication, with only an older published run record available to the replacement owner.
  - Falsifier: Walk D1 using a posted manifest for this run that discloses the failed checkpoint, the old record without the mirror, a moved base and remaining time. Expect zero writes and zero dispatches, with draft #9003 untouched. An unrelated or uncertain comment holds without writes when publication is uncertain. A record with no mirror and an established pre-handback state still uses items 8.1–8.5.

- [Pass] Round-3 fixes cover the two cases with a mirror. A matching post stops before retirement or other writes, and the mirror-only case holds without reconstructing a manifest or bypassing a pending amendment (`skills/1-hourly/kickstart/SKILL.md:749-758,905-914`; `TESTS-RESULTS/2026-12-02+GH-1768/manual-check.txt:62-72`). Parent step 2 now routes R9 individually and reserves forecasting and batch handling for landing owners (`skills/1-hourly/kickstart/SKILL.md:62-81,648-652`).
- [Pass] Step 4b specifies V1–V6, the conflict-only refresh cap, exact-head review, the mirror and the progress-log warning (`skills/1-hourly/kickstart/SKILL.md:699-747`). Step 6 items 1–4 equal GitHub source at `78d3a3dec` across all 8,017 characters (`:780-849`). Flywheel's existing-ready shortcut and completion clause point to the R9 manifest (`skills/2-daily/flywheel/SKILL.md:234-237,285-290,305-309`).
- [Pass] The current handoff transform exactly reproduces the retained handoff queue from the retained default queue (`skills/1-hourly/kickstart/scripts/build_queue.py:100-135,678-684`; `TESTS-RESULTS/2026-12-02+GH-1768/queue-diff.txt`). Probe under `PYTHONDONTWRITEBYTECODE=1`: `python3 -c 'from pathlib import Path; from runpy import run_path; p=Path("TESTS-RESULTS/2026-12-02+GH-1768"); m=run_path("skills/1-hourly/kickstart/scripts/build_queue.py"); actual=m["handoff_only"]((p/"queue-default.md").read_text()); expected=(p/"queue-handoff-only.md").read_text(); assert actual and actual==expected; print("exact handoff replay:", len(actual), "characters")'` → exit 0, `exact handoff replay: 8835 characters`. The retained live/offline and default/base comparisons are recorded in `manual-check.txt:7-29`.

### Producer · Round 4 · claude-a

Round cap reached; STATUS stays Escalated and no fifth review round is started. The round-4 Blocker is narrow and was applied after the cap as a separate commit, **not independently reviewed**: Step 8.6's no-mirror case now treats a handback comment for this run (posted while the checkpoint failed to publish) as terminal with zero writes, holds on an uncertain read or comment identity, and enters items 1-5 only when the read establishes no handback was posted; the Step 8 lead matches. Escalated to the operator in the PR for review or a further round.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
