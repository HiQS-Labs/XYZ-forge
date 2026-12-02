# RELAY · GH-1768 final QA: Flywheel handoff seam (Kickstart Step 4b, flywheel R9 scope, build_queue --handoff-only)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 4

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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
