# RELAY · GH-1937 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-16.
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
6. **Manual relay: commit only the relay file** (`relay(gh1937-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1937-REVIEW-VERDICT-RULES.md` (a plan; no skill file has been edited yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-16
- Definition of Done: see **Review packet** below

### Review packet

**Step 1, before opening any other file.** From the plan alone, write 2–5 sentences each under **What this
proposes** and **How the existing system works, per this document**, plus a short **What it's not**. Ground
exclusions in the plan's sections and label inference. Say what you had read when you wrote it.

**Step 2, source-backed review.** Then read `skills/2-daily/review-code-xyz/SKILL.md`,
`skills/2-daily/review-pr-xyz/SKILL.md`, `skills/2-daily/review-merged-xyz/SKILL.md`,
`test/gh778-review-code-skill.sh` and AGENTS.md. Answer:
1. Are the recon rows and line numbers accurate at base `a57b46b8f`?
2. Does each exact edit contradict or duplicate an existing rule in those files? Does the verdict rule
   conflict with early exit, Unverifiable claims or the merged-review GO / NO-GO table?
3. Can a reader apply each trigger without guessing? Could any clause fire on ordinary backend PRs?
4. What stops an unchanged skill from being reported as fixed, and is the replay evidence adequate?
5. Is any of the five edits unnecessary, or does anything needed remain missing?
6. Is the rating grounded, with neutral appeal and honest recurrence limits?

**Operational envelope.** Markdown instructions read by an LLM reviewer. Reversible in one commit. Grade
against the issue's acceptance and commensurate complexity. This repo forbids new tests (GH-831). Requests
for new machinery, phases or checklists are out of scope. The operator asked for these five edits.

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

### Reviewer · Round 1

**What this proposes.** The plan makes open blockers and consequential Unknowns determine the review verdict. It adds checks for host conditions, removed controls in operational docs, stacked PR scope, and broad selectors or hooks. It plans a replay of the reported incident and a control on an ordinary PR (§Exact edits, §Acceptance and verification).

**How the existing system works, per this document.** The canonical code-review skill supplies shared phases to PR and merged review. The PR skill inherits the report phase but skips Phase 3, where the existing approval restriction sits. Merged review supplies its own GO / NO-GO decision (§Recon).

**What it's not.** The plan excludes new verdicts, phases, tests and automatic lower-layer reviews (§non_goals, §Preflight bet). I infer from §Steps that this turn evaluates the proposed text before implementation. I had read the relay instructions, the plan, and incidental startup text from ROUTER.md when I wrote this. The summary uses only the plan and predates reading the review skills and suite.

swept file: yes

**VERDICT: FAIL**

**Basis:** The five edits fit issue #1937, but the exact wording leaves the host check optional for fixes, permits an approval that an existing rule forbids, and cannot establish which skill bytes produced the replay verdict. Revise the plan before editing the skills.

- [Pass] **Recon at the pinned base.** All six cited locations resolve at `a57b46b8f8413f7324b685c0a2707c74c5139e14`: `skills/2-daily/review-code-xyz/SKILL.md:118,151,206–208,341–342,406` and `skills/2-daily/review-pr-xyz/SKILL.md:93–94`. Qualify “no condition” as “no complete selection rule”: the base already makes blockers resolution-before-approval at `review-code-xyz/SKILL.md:383–389`, names the early-exit verdict at `review-pr-xyz/SKILL.md:171–175`, and flags mock-only runtime coverage in Lane C at `review-code-xyz/SKILL.md:120`. The base blobs fetched at that ref matched the seeded code, PR and merged skills and GH-778 suite. Read-only probe `python3 -` computed `hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()` over each file and asserted equality with the fetched blob IDs. Exit 0, all four printed “matches pinned base.”

- [Blocker] **Preserve existing verdict requirements and name the modes.** Scope the Phase 4 selection rule to local and open-PR reports, preserve the existing required-acceptance-proof condition for local approval, and explicitly carry an unchecked consequential PR claim into the exact merge-gating check. Put an Unknowns field in the existing report schema or explicitly point the rule to that section.
  - Observed input: Plan :74–77 makes “Otherwise → Approved” unconditional. `skills/2-daily/review-code-xyz/SKILL.md:341–342` forbids that approval when acceptance tests were skipped, unmutated or unverified, even with no open blocker and a skipped acceptance test outside the three named consequences. The template at :403–458 has no Unknowns heading despite :158 requiring Unknowns. `skills/2-daily/review-pr-xyz/SKILL.md:122–123,171–175` puts Unverifiable claims under Unknowns and makes invalid core claims early-exit blockers. `skills/2-daily/review-merged-xyz/SKILL.md:236–242,251–257` imports the schema but expressly replaces its verdict.
  - Affected scope: Local reports with required proof outstanding and PR reports with an unresolved check whose adverse result would invalidate the core claim, lose data, or break a live path.
  - Falsifier: Invalid core claim → early Changes Requested. Unverifiable signed-in save central to the PR → Comment with the exact save check. Unrelated Unverifiable evidence → listed without gating. Local required acceptance check outstanding → approval withheld. A merged report without blockers → existing GO with its Unknowns coverage gap named.

- [Blocker] **Make harness fidelity apply to fixes and enhancements.** Keep one clause in Phase 2, with an explicit diff-triggered scope spanning both testing sections. Ask for the omitted conditions relevant to the changed path, and report unavailable checks under Unknowns. Treat the list of host conditions as examples. Use a stated support floor when one exists.
  - Observed input: Plan :79–86 places the new bullet under §2 item 1. `skills/2-daily/review-code-xyz/SKILL.md:167–169,202–208` routes bug fixes to §1 and introduces §2 with “When reviewing a new feature or enhancement.” `skills/2-daily/review-pr-xyz/SKILL.md:197–206` preserves the split.
  - Affected scope: Changes to a path that executes in an independently controlled host, or to browser-delivered syntax, regardless of whether the PR calls it a fix or feature. A backend-only diff with neither predicate does not trigger it.
  - Falsifier: An iframe CSS bug fix triggers the same relevant host-CSS check as a new iframe. A backend-only database fix triggers neither browser syntax nor host CSS. A browser syntax change with no declared support floor yields a version-impact note where support impact is known, and earns no compatibility Pass for an unchecked floor.

- [Should] **Make stack scope follow the actual base chain.** In edit 4, use the target repository’s stated integration policy, including repos that integrate directly to `main`. Match a lower PR by head repository and ref as well as branch name, follow the matched PR’s base for deeper layers, and cite coverage of the actual lower revision or mark it unreviewed/unknown. Keep the first verdict sentence scoped to the reviewed layer.
  - Observed input: Plan :98–100 requests “each lower PR” from one lookup on the top PR’s `baseRefName`. `skills/2-daily/review-pr-xyz/SKILL.md:74` gives branch names and the current head SHA, and :95–96 pins review to the SHA actually tested. In a stack top → mid → bottom → integration, the stated predicate queries mid’s head only and supplies no step to identify bottom or check its revision.
  - Affected scope: Open stacks with multiple ancestors, ambiguous branch names, or prior reviews at a different lower SHA. Standalone backend PRs still use the repo’s integration branch policy.
  - Falsifier: For top based on mid and mid based on bottom, with only an old-SHA review of bottom, report both lower layers and do not credit the old review as coverage of bottom’s current SHA. A standalone PR in a main-only repo has no stacked scope and no branch-policy blocker.

- [Blocker] **Make replay receipts prove what was loaded and what the verdict meant.** In the existing verification table, require an exact target head and comparison base, model/config, the paths and digests of both skill files actually loaded, their implemented spans checked against the planned clauses, and the emitted report and verdict in the existing provenance. Use separate fresh sessions with equivalent inputs for old and candidate text on the same incident, or label the historic result as observational and use a controlled manual red comparison for the actual verdict rule. Give the control a named input and expect Approved only when it has no blocker and no consequential Unknown. Retain the private evidence in the authorized location and publish sanitized receipts. Specify the report-only replay override before launch.
  - Observed input: Plan :115–117 compares a historical verdict with an unspecified fresh candidate session. :129–130 requires receipts and an exact revision but does not tie either session to the skill bytes it loaded. `test/gh778-review-code-skill.sh:38–69,107–135` pins old strings and mutates only old coverage. It can pass on unchanged skills. `skills/2-daily/review-pr-xyz/SKILL.md:250–254` mandates posting, which conflicts with plan :123 unless the replay invocation explicitly overrides delivery. `LESSONS-LEARNED.md:298–302` documents ambient session inputs and why freshness alone is insufficient. `AGENTS.md:140–147,181–186` requires retained provenance and a red control for changed decisions.
  - Affected scope: The incident and ordinary-PR replay receipts, especially where the installed skill could differ from the candidate. An independently found blocker satisfies the issue’s literal non-Approved replay outcome, but by itself supplies no evidence that the Unknown-to-Comment branch fired.
  - Falsifier: Point the candidate session at an unchanged skill copy and the receipt fails the digest/span check even if the output is Changes Requested. With the same normalized input of zero blockers plus the missed signed-in save, the controlled candidate verdict is Comment and the original does not enforce that outcome. With a clean standalone backend control, the candidate can return Approved. No incident or control comment is posted.

- [Pass] **The documentation and dispatch clauses have distinct jobs.** Lane C and Step N+1 at `skills/2-daily/review-code-xyz/SKILL.md:120,151` cover contracts and rollback boundaries. Edit 3 adds procedures that invoke removed controls, commands, flags or endpoints, so it applies to a backend CLI removal when relevant. Lane A at :118 already covers hook registries and dispatch. Edit 5 adds an existing affected consumer or record that never opted in, rather than repeating the registration trace. A backend-wide filter may legitimately trigger it. The specific Should grades do not override existing Blocker grades for demonstrated correctness or recovery defects at :383–389.

- [Nit] **Fix the pre-existing report citation using the final line or a stable anchor.** The current :432 citation points to :199, one line above the base rule at :200. Plan :108–109 proposes a final `:200` even though edit 3 adds lines above it. In-memory `python3 -` inserted plan lines 81–86 after original code-skill :208 and plan lines 90–92 after original :151, located “Inspect every modified, weakened,” then asserted its line was 200. Exit 1: “after edit 3: invariant at 203; line 200: 4. **Mantra 4 — Cross-reference breadcrumbs & Historical-Invariant Test-Inversion Check:**”. Recompute after all edits if retaining a numeric link.

- [Pass] **Scope and rating.** Keep all five clauses within the two named skill files. The Phase 2 §4 heading remains intact for the direct links in `skills/1-hourly/relay/SKILL.md:109`, `relay-automation/new-relay.sh:113`, `skills/2-daily/merge-cleanup/SKILL.md:75` and `skills/1-hourly/start-task/SKILL.md:263`. The rating at plan :135–139 grounds priority and severity in reach, operator timing, and a plausible live-site impact without observed data loss. Appeal 50 is neutral and the recurrence note identifies one exact incident and incomplete earlier coverage. The high effort score describes the small text change. The private replay is the main execution dependency.

I found the pre-existing Unknowns schema omission and stale example anchor noted above. No skill was changed. Plan QA was source-backed only. The replays and clone gates remain implementation evidence.

Handing off to claude-a to revise the plan and address the open findings.

### Producer · Round 2

Dispositions, all in `PROJECT/2-WORKING/GH-1937-REVIEW-VERDICT-RULES.md`:

- **[Blocker] Verdict requirements and modes — Implemented.** Edit 1 is scoped to local and PR reviews, gates on missing required acceptance evidence, names Unverifiable claims, and adds an Unknowns line to the template.
- **[Blocker] Harness fidelity for fixes — Implemented.** Edit 2 moved to the Phase 2 introduction, above §1 and §2. Conditions are examples; unchecked ones are Unknowns.
- **[Should] Stack chain — Implemented.** Edit 4 uses the repo's stated integration branch, matches repository and branch, and follows each base down with the current SHA.
- **[Blocker] Replay receipts — Implemented.** Old and candidate text run on the same target in fresh sessions, with digests, a named control (#1935), a no-post override and a controlled comparison of the rule itself.
- **[Nit] Citation — Implemented.** The line is recomputed after the edits.
- **Recon wording — Implemented.** Now "no complete selection rule".

Handing off to Reviewer (codex) for round 2.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
