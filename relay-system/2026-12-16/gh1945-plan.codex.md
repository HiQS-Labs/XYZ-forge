# RELAY · GH-1945 Prune plan review
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-16.
-->

NEXT: Producer
STATUS: Approved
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
6. **Manual relay: commit only the relay file** (`relay(gh-1945-prune-plan-review): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-1945-PRUNE-LISTS.md
- Reviewer: glm-5.3-max   ·   Producer: gemini-4-neon
- Started: 2026-12-16
- Definition of Done: GH-1945 acceptance at plan stage. Deployment follows merge.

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

### Producer · Gemini 4 Neon via T3, coordinated by Codex

Review the committed plan against #1945. Check prior behavior, safeguards, classification, exact ID coverage, evidence, deployment boundaries and the rating. Require proportionate walkthroughs for instruction changes. No new suites. Return one source-backed reviewer block via T3 for transcription.

### Reviewer · GLM 5.3 Max via T3

**Plan-only paraphrase** (from PROJECT/2-WORKING/GH-1945-PRUNE-LISTS.md only, before other sources):

**What this proposes.** An opt-in, advisory "Prune" option inside the existing Plan mode of `skills/1-hourly/sanity-check/SKILL.md`, plus a refreshed `ARCHITECTURE.md` row, that compresses long plans/recommendations/checklists/tasks into decisions plus a compact minimum execution order. Each item gets exactly one disposition (`Critical`/`Keep`/`Simplify`/`Debatable`/`Defer`/`Cut`) with rationale, while underlying `progress`/`proof`/`safety`/`ceremony` labels and safeguards are retained, source IDs preserved, and missing IDs assigned stably. On explicit request only, `Debatable`/proposed-`Cut` items go to `consult` with dependencies and evidence, outer adjudication preserving unknowns. Cross-links are added between `sanity-check`, `sharpen`, and `consult` using repo-relative paths plus skill names, and post-merge the deployed skills copy is synced.

**How the existing system works per this document.** `sanity-check` is an hourly-tier skill with modes including ordinary Reframe, a Decision ladder, and Plan, governed by repo-relative skill files and an `ARCHITECTURE.md` index row; `sharpen` and `consult` are adjacent skills that can route to each other. Documentation changes are gated through `utils/pdda/pdda.sh run`, implemented from a red grep baseline, and verified by walkthroughs plus post-merge Git Pulse Sync (`intake.py`/`sync.py`) to deployed copies. Routing decisions come from Triangulate, with prior art searched in issues/PR/roadmap (#1299 Plan mode, #1861 Reframe) and PRS read-back ratings recorded in the working doc.

**What it's not.** Not a new skill, mode, scoring system, script, test suite, auto-execution, or unrequested consult; not a change to Reframe/Decision-ladder/Plan behavior; and not a landed PR — this is a plan-QA stage before implementation on a Markdown-only diff.

**Source-backed assessment**

### Reviewer · Round 1 · GLM 5.3 Max (independent plan QA, advisory)

swept file: yes

- **[Pass] Grounded requirements.** Every #1945 acceptance box maps into the plan: input types, 20+ items, source/stable IDs, compact grouping, exact-once accounting (Scope; step 3); retained labels, six dispositions with rationale, uncertainty-vs-ceremony and timing-vs-redundancy (Scope); decisions-first, smallest dependency-ordered plan, no auto-execution/scoring/scripts/new skill (Scope, Non-goals); explicit-only consult with dependencies, evidence, adjudication, unknowns preserved (Scope; step 3); cross-links plus route/mixed-input/optional-consult walkthroughs and post-merge Git Pulse Sync (step 4). Consult cross-link exceeds the issue's "sharpen and sanity-check" but is grounded in Prune's consult handoff, not speculative.
- **[Pass] Source routes.** Plan mode and the `progress`/`proof`/`safety`("Never cut")/`ceremony` labels exist in `skills/1-hourly/sanity-check/SKILL.md` (Plan mode, Step 2); consult reconciles on evidence and never averages disagreement (`skills/1-hourly/consult/SKILL.md`); `ARCHITECTURE.md:72` row to refresh; gate `run)` at `utils/pdda/pdda.sh:1940`; `skills/3-weekly/skills-army-hq/scripts/intake.py` and `sync.py` both present. Ground truth #1299/#1861 confirmed in releases.sql; `LESSONS-LEARNED.md:271` (first-match table needs overlap sweep) is the right citation for this mode table.
- **[Pass] What rejects unchanged inputs.** Red baseline verified red now: `grep Prune sanity-check/SKILL.md` → exit 1; `grep sanity-check sharpen/SKILL.md` → exit 1. Walkthroughs stay manual — commensurate with a Markdown-only change under GH-831 ("no new tests" gate); no speculative machinery.
- **[Pass] Persisted rating.** releases.sql adds roadmap row `rmi-01MA0YQKQQ2ESJYEXQ07KZZ0JV` rated 55/30/50/88 with pickup/repoint/update receipts, matching the doc's PRS read-back.
- **[Pass] Dependencies, safety, rollback, proof vs admission.** Candidate 2e4327dfa sits directly on stated base fbb24f7ee; step 3 fails on any `safety` cut or lost base label; rollback (revert + deployed-copy refresh) is Easy. Proof at plan stage is the verified red control only; the doc admits "trend is unknown" rather than claiming it shown.
- **[Nit]** (optional) Step 2 refreshes the `ARCHITECTURE.md` row but the step-1 red control greps only the two SKILL.md targets; a symmetrical non-zero grep for the index wording would pin that artifact too.
- Pre-existing defects in swept files: none found — stated explicitly.

**VERDICT:** PASS
**STATUS: Approved**
**Basis:** all five acceptance items covered and source-grounded, routes and gates verified in-tree, rating persisted, rollback trivial; the sole finding is an optional nit, which stays optional under PASS.

Relay closed (Approved), no further turn needed.

### Host disposition

Approved. Accepted the index nit for the manual checks. Consult is a named dependency only. The new reciprocal links connect sharpen and sanity-check.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
