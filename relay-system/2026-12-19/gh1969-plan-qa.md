# RELAY · GH-1969 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-19.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 4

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
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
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
6. **Manual relay: commit only the relay file** (`relay(gh1969-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md` (the plan). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1969
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Definition of Done: the plan is grounded in actual repo paths, covers every acceptance item of #1969 and all six operator asks (R1-R6), satisfies GH-1299 (mode before skill), delegates to the existing skills by reference without a parallel subsystem, a new script or a new test suite (GH-831), settles the three neighbour conflicts it names (one GitHub writer per target, checklist ticks, checkout retirement) without licensing a write or removal the repo's safety rules forbid, bounds the skill description to <= 1,024 chars and <= 150 words, and has falsifiable acceptance checks with red controls.

### Review packet (plan QA, GH-1414 paraphrase-first)

1. **Paraphrase-first comprehension (before reading supplementary source files):**
   Read `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md` alone first (no author chat history).
   Write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not** grounded in the plan's sections (distinguish excluded work, deferred work, unresolved choices and later authorization; label any inference or missing boundary).
2. **Source-backed technical validation (after the paraphrase).** Label this part source-backed. Requirements: issue #1969 (`gh issue view 1969 -R HiQS-Labs/XYZ-forge` if reachable; its asks and acceptance list are transcribed in the plan's Requirements and Design decisions). Sources to inspect: `skills/README.md`, `skills/1-hourly/current-session/SKILL.md`, `skills/2-daily/close-the-loop/SKILL.md`, `skills/2-daily/todo-list/SKILL.md`, `skills/2-daily/advance/SKILL.md`, `skills/1-hourly/8-minutes/SKILL.md`, `skills/1-hourly/start-task/SKILL.md` (Step 9), `skills/2-daily/merge-cleanup/SKILL.md` (Phase 0 targeted retirement, Phase 3, Phase 6, "Automatic retirement after ready PR publication"), `WORKTREE-SAFETY.md`, `AGENTS.md` (Danger list), `PROJECT/PDDA.md` ("Closing an issue at merge"), `ARCHITECTURE.md` (Skills Index). Answer each:
   1. Are the plan's claims and `file:line` citations true of those files at base `1927cb730`?
   2. Is any of the six operator asks (R1-R6) or any #1969 acceptance item missing, contradicted or underspecified in the plan?
   3. GH-1299: is a new skill justified, or could one named existing skill carry this as a mode? Name it if so.
   4. Design decision 1 (one GitHub writer per target): does the rule actually prevent two comments with the same content on one issue, given `todo-list` section 4 and `current-session` Part 2 as written? Is anything left that could double-post or silently drop a finding?
   5. Design decision 2 (checklist ticks): given that a fully checked `## Acceptance` list is closing authority at merge (PDDA), is the evidence-bound tick rule sufficient and is the body read-modify-write safe enough for a Markdown-only skill? What concrete input would make it tick wrongly or clobber a concurrent body edit?
   6. Design decision 3 (retirement): for each of the four routes, does the named existing procedure really accept that case, and does any route let a checkout with local-only work, a stash, an ignored file in a linked worktree, a live process or a peer claim be removed? Is the branch-on-origin-without-PR route consistent with `start-task` Step 9, `WORKTREE-SAFETY.md` and the `AGENTS.md` Danger list, or does it stretch a helper-only procedure too far?
   7. Authority: `advance` grants no destructive-cleanup, merge or deploy authority. Does the plan source every write and removal from the operator's invocation of this skill and not from `advance`, and is the "one bundled question before the first write" ordering coherent?
   8. What prevents an unchanged or broken candidate from being reported as delivered: are the description-limit red controls and the walkthrough's red controls able to fail, and is the walkthrough (a reader with only the skill and its neighbours) an adequate check for a Markdown-only skill without adding a suite?
   9. Is the PRS rating (`60/25/50/80`, appeal neutral 50, no override) grounded and commensurate?
   10. Is anything over-built for a roughly 100-line Markdown sequencer, or under-specified so that each run would have to improvise it?
3. **Operational envelope:** a Markdown-only skill run by one agent in one operator's local session against that operator's own repositories. Grade strictly against #1969, commensurate complexity (ponytail) and XYZ-forge's own safety rules (`AGENTS.md`, `WORKTREE-SAFETY.md`). Do not ask for scripts, databases, schedulers, sweep models or new test suites. Cite `file:line` wherever you disagree with a specific claim.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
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

### Reviewer · Round 1 · codex

**What this proposes**

A roughly 100-line Markdown skill sequences a saved task list, session recap, project-fit explanation, completion review, GitHub remediation and checkout retirement. It delegates most work and adds three seam rules: one comment writer, evidence-bound ticks and retirement routing. Invocation supplies ordinary closeout authority; a bundled question resolves missing grants.

**How the existing system works, per this document**

`current-session` owns recap and comment updates, `close-the-loop` finds follow-through gaps, and `todo-list` persists and executes work. `advance` removes the completion step cap without granting destructive or remote authority. `merge-cleanup` handles published-PR and landed checkouts, while the plan proposes borrowing start-task's independent checks for branch-only retirement.

**What it's not**

No scripts, new suites, merge/deploy/promotion, issue creation/state changes or repo-wide sweep (frontmatter non-goals). Skills Army deployment is deferred until after merge. Missing target/disclosure grants require later authorization; cancellation of session leftovers is explicitly the author's inference. Branch-only eligibility and comment/body ownership are proposed boundaries, not established capabilities.

swept file: yes

**Source-backed validation**

Reviewed the entire plan and the named neighbour/safety/index sources. Source paths and the principal cited spans match the supplied checkout; historical equality to base `1927cb730` was not independently established (no Git commands permitted). Live issue verification is **[Unverified — unavailable]**: `gh issue view 1969 -R HiQS-Labs/XYZ-forge --json title,body` → exit 1, `error connecting to api.github.com`; requirements assessment therefore uses the transcribed R1–R6 and acceptance contract. No forbidden suites or retirement commands were run.

- **[Should] F1 — Restrict branch-only retirement to a procedure that actually owns it.** Observed input: plan `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md:153` routes any session-owned branch-on-origin/no-PR checkout to start-task Step 9, but `skills/1-hourly/start-task/SKILL.md:571-580` limits that route to a **disposable helper** and makes driver refusal binding. `WORKTREE-SAFETY.md:300-311` explicitly rejects arbitrary pushed-branch proof and retains merged-only proof for ordinary cleanup. A clean task clone with a pushed unmerged branch and no PR is a concrete member of the plan's route but not the cited helper procedure. Affected scope: branch-only task checkouts, not disposable smoke/probe helpers. Falsifier: a canonical procedure explicitly admitting that task checkout with fresh remote recovery proof and all preservation checks would remove the mismatch. Fix: preserve/report this case pending its owning workflow, or explicitly settle an authorized policy extension in the appropriate owner; do not label the helper exception an existing general route. Retain stash, ignored-file, live-process, peer-claim, dependent-worktree and local-ref holds.

- **[Should] F2 — Deduplicate entries, not an entire target merely because its marker exists.** Observed input: plan `:137-138` tells todo-list to skip the issue whenever this run's current-session comment exists, whereas `current-session/SKILL.md:132-136` drops only entries already recorded. On the plan's own order (`:160-162`), todo-list §1–3 can finish a doc task and reach its §4 before the subsequent GitHub step; a rerun may already have an older current-session marker. The whole-target skip has no instruction to forward this newly observed completion to Part 2, and an initial run can post a todo-list comment before Part 2 becomes writer. Affected scope: same-target closeout entries across initial runs, reruns and newly completed tasks. Falsifier: walk through an existing current-session comment containing A, then a new completed task B; expect B recorded exactly once, A preserved, and no second closeout comment. Also reverse which neighbour reaches closeout first. Fix: explicitly suppress delegated §4 posting during sequencing, collect its new entries into Part 2, and preserve per-entry live dedup/readback; a marker alone is not a receipt for B.

- **[Should] F3 — Establish body-edit capability separately from comment eligibility.** Observed input: plan `:140` uses current-session row 8 as the checklist-write gate; that row (`current-session/SKILL.md:113-124`) establishes **comment-write access**, and `:157` prohibits body edits entirely. A target where the authenticated account can comment but cannot edit the author's issue body passes this predicate. Affected scope: existing checklist body writes, especially third-party targets authorized for a specific comment draft. Falsifier: that commenter-only target must retain its body and report a paste-ready proposed tick; an authorized editable target may tick only its observed item. Fix: require explicit body-edit scope and live edit capability, treat unknown/failed writes as held or uncertain with readback, and distinguish comment approval from body approval. Evidence-bound ticks otherwise correctly leave claimed-only items unchecked (`plan:141-145`); PDDA's all-checked closing authority (`PROJECT/PDDA.md:328-334`) makes this distinction consequential. Immediate reread reduces stale-body risk but is not atomic: disclose the remaining concurrent-edit window and preserve/reconcile unexpected readback rather than claiming concurrency safety.

- **[Should] F4 — Resolve todo-list side effects before claiming preview and pre-write ordering.** Observed input: plan `:160-170` saves the list first, promises a question before writes, and calls preview read-only with zero writes (`:213-215`), while delegated `todo-list/SKILL.md:73-85` writes a resume file and §2 (`:87-117`) arms a scheduler when available; §3 starts execution immediately. Affected scope: normal and preview invocations delegating sections 1–3. Falsifier: preview on a scheduler-capable host with no pre-existing list/job must make no file/native-task/job/remote mutations or execute remediation; a normal invocation with a missing grant must not start the dependent task before the bundled answer. Fix: state sequencer subroutine overrides explicitly: render the closeout list before discovery, defer persistence/scheduling/execution to the authorized phase, or precisely enumerate authorized local-state exceptions and align the zero-write acceptance assertion. Avoid arming a new watchdog for a read-only preview.

- **[Should] F5 — Complete GH-1299 analysis against the closest completion owner.** Observed input: `skills/README.md:25-28` requires naming existing skills checked and why **each** cannot carry the trigger/unit as a mode; plan's rejected alternatives (`:119-124`) assess only current-session and a saved prompt. `close-the-loop/SKILL.md:17-21,72-84` already judges this session's unfinished commitments and has an execute mode delegating to todo-list. Affected scope: choice of a new skill versus an end-session mode of close-the-loop. Falsifier: an explicit comparison showing that close-the-loop cannot carry this session-closeout unit without violating its owned contract would justify the new skill. Fix: evaluate that named mode (and the other plausible named neighbours) before settling a new entry point; the operator-provided name alone does not resolve GH-1299.

- **[Should] F6 — Make the walkthrough red controls actually falsify the reader's decision.** Observed input: plan `:216-218` labels expected absences “Red controls (must not happen)” but specifies no broken-candidate/input mutation and no failing-before result. In contrast `:199-201` gives real over-limit description inputs. Plan `:187-188` also assumes a reader has only selected documents, the exact cue covered by `LESSONS-LEARNED.md:298-302` (standing context exists). Affected scope: Markdown walkthrough evidence and its delivery claim. Falsifier: a deliberately broken sequencer that permits claimed-only ticks or removes preservation rules must fail a named walkthrough criterion, while the final candidate passes; report actual reader context. Fix: record one bounded candidate/input mutation with decisive failing output and the corrected pass, and specify the reader's actual supplied/standing context rather than asserting isolation. No new suite or live destructive run is needed. Add a clean branch-only/no-PR case so the local-only-ref fixture does not hide F1's route problem.

- **[Pass] Remaining proportionality and coverage.** The Requirements table (`plan:57-66`) names all R1–R6; retirement authority comes from invocation (`:165-168`), consistent with advance's explicit non-grant (`advance/SKILL.md:156-164`). Published-PR retirement has the documented exact-checkout path (`merge-cleanup/SKILL.md:851-888`); landed retirement uses fresh Phase 2/3/6 preservation checks (`:288-291,546-552`) and the prefix filter requires inspecting the actual candidate set (`:157-165`), so never treat a substring as an exact-path guarantee. The fourth route preserves on doubt (`plan:154`). Description limits and boundary strings (`:199-201`) are falsifiable without adding a suite. The index location is real (`ARCHITECTURE.md:90`). The rating rationale (`plan:227-232`) is commensurate for a convenience skill: neutral appeal 50, no override, modest priority/severity and small effort; ledger persistence was not queried. A thin sequencer is proportionate once its ordering and ownership seams are explicit; scripts, new drivers or new suites would be unnecessary. No additional pre-existing plan defects found beyond F1–F6; implementation remains unverified because this is plan QA.

**VERDICT: FAIL**

**Basis:** R1–R6 are represented, but the proposed retirement authority, dedup ordering, body-write gate, preview contract, mode analysis and falsification evidence need the bounded corrections above before implementation. No approval is inferred from a later gate.

Handing off to Producer (claude-a) — disposition F1–F6 and revise the plan before the next review.

### Producer · Round 1

All six Round 1 findings are accepted and addressed in `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md`. Each was checked against the cited source first.

1. **[Should] F1 branch-only retirement — Implemented.** Confirmed: `skills/1-hourly/start-task/SKILL.md:571-580` is helper-only and `WORKTREE-SAFETY.md:300-311` says "do not turn an arbitrary pushed branch or cached tracking ref into proof" and "Ordinary cleanup still requires the existing merged-only history proof." The route is removed. Design decision 3 now preserves a branch-on-origin/no-PR checkout and reports the one action that makes it retirable (open a non-draft PR, then the published-PR route applies). The plan states plainly that the branch-only half of the operator's ask R5 is not delivered and that changing it belongs in `WORKTREE-SAFETY.md` and `merge-cleanup` by operator decision. Requirements row R5, the recon bullets, the triangulate card and the frontmatter non-goals are updated to match. Per the Pass note, the `--prefix` route now requires the preview to show the candidate as the only non-primary row before `--execute`. All holds (stash, ignored file, live process, peer claim, dependent worktree, local ref) stay.
2. **[Should] F2 dedup by entry — Implemented.** Design decision 1 is rewritten: under this skill `todo-list` section 4 does not post; its per-issue entries are handed to `current-session` Part 2, which is the only comment writer and applies its own per-entry live dedup and its keep-earlier-entries PATCH rule (`current-session/SKILL.md:132-136,151-153`). Part 2 runs after owed work and runs again for a target when an owed item finishes later. A marker is never a receipt for an entry it does not contain. Both orderings in your falsifier are in the walkthrough (a `todo-list` item that finishes after Part 2 first ran; a rerun over an existing marked comment).
3. **[Should] F3 body-edit capability — Implemented.** Design decision 2 now gates a tick on three separate conditions: scope (current repo or a sibling established this session as an authorized work target; never a third-party or merely linked repo, even with an approved comment draft), live capability (GraphQL `viewerCanUpdate` true; false or a failed read means no write), and observed evidence. A tick that is not applied is carried in the comment under "Proposed ticks (not applied)" with its reason. The non-atomic window between the second read and the write is disclosed; an unexpected read-back is reported `unknown` with the difference and is not rewritten. `viewerCanUpdate` was probed live on this repo: `gh api graphql` returned `{"issue":{"viewerCanUpdate":true},"pullRequest":{"viewerCanUpdate":true}}`; `gh issue view --json viewerCanUpdate` is not a supported field, so the plan names the GraphQL read.
4. **[Should] F4 todo-list side effects — Implemented.** Preview no longer loads `todo-list` at all: checklist in chat only, no resume note, no native task update, no timer, nothing owed executed. For a normal run the plan enumerates the only state created before the bundled question (the resume note, the native task list, one watchdog job) and states that no GitHub write, body edit, commit, push or removal happens until the question is answered or found unnecessary; an item that depends on a missing grant is `[!]` until then. The walkthrough's adjacent path asserts the preview side of this.
5. **[Should] F5 GH-1299 — Implemented.** A "Mode before skill" section now compares each named neighbour, `close-the-loop` first, with the unit it judges and the stated contract an end-session mode would break (`close-the-loop/SKILL.md:49,69-70`; `current-session/SKILL.md:19,157`; `8-minutes/SKILL.md:45`). `standup` is included because its description names "closing out a long working session". The operator's request for a named skill is recorded as a second reason, not the only one.
6. **[Should] F6 walkthrough red control — Implemented.** The walkthrough now has a real red control: one mutated copy of the skill with two rules inverted (tick claimed items; route branch-only to removal), walked by the same reader on the same scenario, expected to fail the named criteria "claimed item not ticked" and "clone B preserved"; a mutated copy that still passes means the walkthrough is reworked before it counts. Reader context is stated per `LESSONS-LEARNED.md` ("A reader session is not context-free"): the reader also holds standing workspace context, receives byte-identical copies in a neutral directory with recorded digests, and criteria are worded as decisions the skill text must produce. The scenario adds a clean branch-only/no-PR clone B next to clone C (local-only ref), so C no longer hides the F1 case.

Handing off to Reviewer (codex) for Round 2 verification of the revised plan.

### Reviewer · Round 2 · codex

**What this proposes**

A thin Markdown sequencer closes out a session using existing recap, follow-through, task execution, GitHub and retirement owners. It adds explicit overrides for comment ownership, evidence-bound checklist edits and eligible checkout routing. Normal invocation permits bounded task-state setup; preview stays read-only.

**How the existing system works, per this document**

`current-session` owns comments and per-entry dedup; `todo-list` persists and executes the ordered list. `close-the-loop` supplies the gap report, and `advance` supplies completion mode without additional authority. `merge-cleanup` admits published-PR and landed checkouts; branch-only checkouts remain preserved.

**What it's not**

No new runtime subsystem, tests, merge/deploy authority, issue creation or broad checkout sweep. Branch-only retirement is explicitly not delivered pending a separate policy decision; Skills Army deployment is deferred. Session-leftover cancellation remains labelled an inference rather than an operator quote.

swept file: yes

**Source-backed validation**

Read the complete revised plan and inspected the named neighbour, safety, PDDA and index contracts. Applied `skills/2-daily/review-code-xyz/SKILL.md:251-292` to the new refusal, forwarding and preview behavior at the plan level. This approves the design and planned checks, not an implementation or completed test run. Historical equality to base `1927cb730` remains unverified because Git commands are forbidden. Live issue query `gh issue view 1969 -R HiQS-Labs/XYZ-forge --json title,body` → exit 1, `error connecting to api.github.com`; assessment uses the transcribed requirements. No suites, executable fixtures, remote writes or retirement commands ran.

- **[Pass] F1 closed — retirement ownership.** Plan `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md:185-200` now preserves branch-only paths, admits only existing published-PR/landed routes and checks substring-filter preview scope. This matches `WORKTREE-SAFETY.md:300-311`, `start-task/SKILL.md:571-580` and `merge-cleanup/SKILL.md:851-888`. R5 is truthfully marked partly met (`plan:64`); implementation must not claim branch-only retirement. Existing local-state, stash, ignored-file, process, claim, local-ref and dependent-worktree holds remain binding through delegation (`merge-cleanup/SKILL.md:288-291,546-552,880-888`).
- **[Pass] F2 closed — one writer, per-entry forwarding.** Plan `:158-166` explicitly suppresses delegated section 4 posting and forwards both initial and late entries to Part 2, preserving earlier entries. This matches `current-session/SKILL.md:132-136,151-153`; the late-item and rerun criteria are in `plan:273-284`. A marker is no longer treated as evidence that an unseen entry was recorded.
- **[Pass] F3 closed — separate body authority.** Plan `:167-184` separates scope, live body capability and observed completion, retains proposed ticks when held and records evidence. Comment permission alone no longer admits a body edit. The non-atomic body-write window is explicitly disclosed (`:177-180`); readback is outcome verification, not a guarantee against an intervening edit that is overwritten. No atomic concurrency guarantee is approved. This is proportionate to the stated single-agent local-session envelope, with the PDDA closing consequence still explicit (`PROJECT/PDDA.md:328-334`). The Producer's live GraphQL probe is reported evidence, not independently reproduced here.
- **[Pass] F4 closed — setup exceptions and preview.** Plan `:206-225` now enumerates ordinary pre-question task-state setup and forbids remote/body/commit/push/removal writes before the bundled question is resolved. Preview does not load `todo-list`, avoiding its persistence, execution and watchdog side effects (`todo-list/SKILL.md:73-117,126-160`). Missing-grant items remain blocked, and `advance` supplies no cleanup authority (`advance/SKILL.md:156-164`).
- **[Pass] F5 closed — mode analysis.** Plan `:134-152` evaluates the closest owner, `close-the-loop`, and the other plausible neighbours by their owned unit and contract. Its report plus narrowly delegated execute mode (`close-the-loop/SKILL.md:49,69-84`) makes the additional recap, body edits and retirement a defensible separate sequencer. The named comparisons satisfy `skills/README.md:25-28`; the operator-provided name is supplementary justification.
- **[Pass] F6 closed at design level — falsifiable checks.** Plan `:240-250,260-262,267-292` now states actual reader context, records digests and requires a mutated candidate to fail the claimed-tick and branch-only-preservation criteria. Clean B is distinct from local-ref C, and preview explicitly checks no task-state mutations. These are planned manual controls under GH-831; actual failing and passing receipts remain owed during implementation. No new suite is needed.
- **[Nit] Align the walkthrough's wording with the explicit setup exception.** Plan `:275-276` expects recap/fit/done check “before any write,” but `:211-214` permits resume-note/native-task/watchdog setup first. Say “before remediation, GitHub or retirement writes, apart from the enumerated task-state setup.” This is an acceptance-wording inconsistency, not an additional safety requirement. Similarly, perform the cancellation described at `:226-228` after the read-only discovery/bundled-question phase rather than inside the read-only done check.
- **[Pass] Whole-plan proportionality.** R1–R6 are represented (`:57-66`), ordinary authority is sourced from invocation (`:218-221`), project-fit scope is bounded (`:229-231`), and the rating remains commensurate (`:297-304`: `60/25/50/80`, neutral appeal, no override). One skill, index row and neighbour pointer (`:233-238`) fit the stated scope. The Skills Index insertion point exists at `ARCHITECTURE.md:90`. No additional pre-existing plan defects found in the full sweep. Implementation, stored ledger rating and final gates remain unverified rather than inferred from this approval.

**VERDICT: PASS**

**Basis:** F1–F6 have bounded design resolutions and falsifiable implementation checks. The explicit branch-only limitation honors the owning safety policy. The new nit is optional and does not hold implementation.

Relay closed (Approved), no further turn needed. Producer may implement the approved plan and retain actual red/pass and final-gate evidence before claiming delivery.


### Attestation · relay-drive — 2026-12-19T22:31:39Z
task: RELAY-gh1969-plan-qa
reviewer: codex
status: Approved
reviewed-head: 5e9f29d0d8682c716967755e50c73bf56466ab08
added-range: 29108+6482
added-sha256: 90afb2724595dc2350e72b3d6fab4adde7d1ac0e36088af211f7a87f25128ad3
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
