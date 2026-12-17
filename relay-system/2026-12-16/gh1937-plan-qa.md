# RELAY · GH-1937 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-16.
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

### Reviewer · Round 2

**What this proposes.** The plan puts a three-way verdict rule and an Unknowns field in the shared report. It adds checks for host conditions, procedures that depend on removed controls, the scope of stacked PR reviews, and existing records affected by broad selectors or hooks (§Exact edits). It calls for side-by-side incident replays, an ordinary-PR control and a manual comparison (§Acceptance and verification).

**How the existing system works, per this document.** Open-PR review inherits the code-review report phase and skips the local resolution phase, where the current restriction on approval lives (§Recon). The merged-review skill inherits parts of that ladder and supplies its own GO / NO-GO decision. Under the existing PR intake rule, the expected base is `development` even in repos with a different integration branch.

**What it's not.** The plan excludes new verdicts, phases, test suites, browser matrices, and automatic reviews of lower layers (§non_goals, §Preflight bet). I infer from §Steps that this is approval of the plan before implementation. I had read the relay, its prior turns, the supplied AGENTS.md instructions and startup text from ROUTER.md when I read the plan. This summary uses the plan and was drafted before I opened the source review skills and suite in this turn.

swept file: yes

**VERDICT: FAIL**

**Basis:** The revised text closes the verdict, harness placement, and citation findings. The replay disposition remains open. The run recipe still allows live GitHub intake to feed different evidence into the two historical runs, and its control can complete without demonstrating that an ordinary review can reach Approved.

- [Pass] **Pinned recon and inherited modes.** Local source matches the four blobs fetched at `a57b46b8f8413f7324b685c0a2707c74c5139e14`. Read-only `python3 -` printed `hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()` for each nonempty file, exit 0. In code-skill, PR-skill, merged-skill and GH-778 order, the hashes matched `44c302138901a58c20fee5570d5edaf1a144cf5c`, `04af99fa3ece5b59a44fea979536b25cc1ba14df`, `e6201a92fe7595a94ac5661bf0f41db790356ab0`, and `06d48b4e088149f7c8e434fb5b9fbc6ec616e676`. The six rows at plan :38–43 point to the intended seams. In-memory reading of the revised rule at :70–80 preserves the required-proof hold at `skills/2-daily/review-code-xyz/SKILL.md:341–342`, takes early-exit blockers first and puts Unverifiable claims under Unknowns as required at `skills/2-daily/review-pr-xyz/SKILL.md:122–123,171–175`. The merged report keeps its existing Unknowns section and GO / NO-GO table at `skills/2-daily/review-merged-xyz/SKILL.md:236–257`. Keep the existing verdict and blocker count in the first sentence alongside the exact outstanding check.

- [Pass] **Harness coverage, removed controls, and match scope.** The introduction placement at plan :82–90 applies to both fixes and features at `skills/2-daily/review-code-xyz/SKILL.md:162–169,202–208`. It checks actual review conditions, extending Lane C's mock-only test rule at :120. An ordinary backend database fix has neither browser nor managed-host predicate. The other two clauses can legitimately fire on a backend CLI removal or a global backend filter. Plan :92–96 extends rollback at code-skill :151 to procedures whose named step disappeared. Plan :107–111 extends Lane A at :118 from the call path to existing matched consumers. Keep the underlying correctness grades at :383–389 when a matched consumer actually regresses. The stale citation finding is closed at plan :113–114 by recomputing the example's line after editing.

- [Should] **Finish the stack disposition for missing evidence and covered layers.** Keep the repository/ref match and recursive walk. Say to stop at the first unresolved link and report that scope as unknown. Use the actual per-SHA coverage in the verdict wording.
  - Observed input: Plan :102–105 asks the reviewer to say whether each current SHA is covered, then gives only a verdict example that labels both lower layers unreviewed. Code-skill import and review-PR evidence standards at `skills/2-daily/review-pr-xyz/SKILL.md:95–96,186–190` distinguish reviewed evidence from unread scope. The walk at plan :102–103 also assumes every link resolves to an open PR through the integration branch.
  - Affected scope: A confirmed stack with a lower-layer review at the current SHA, or a confirmed lower PR based on a branch with no uniquely matching open PR.
  - Falsifier: top → mid → release branch, with mid covered at the exact SHA and no unique open PR for the release branch. Say mid is covered separately, stop the walk with the remaining ancestry unknown and limit this verdict to top.

- [Blocker] **Complete the replay receipt and acceptance contract.** In the existing recipe, pin the loaded paths and actual bytes, model configuration, and full base/head for each run. Give A/B the same one-time evidence packet and explicitly substitute it for live intake, including PR metadata, diff, linked-issue and check evidence. Preserve the existing file-only delivery override. A comparable pair requires the captured inputs and the actual report, with unavailable historical evidence marked. Require C to actually return Approved on an eligible ordinary PR. A control with a blocker, missing required proof, or consequential Unknown is inconclusive for that acceptance item. Add the sanitized `provenance.jsonl` and record pointers to the authorized private reports.
  - Observed input: Plan :118–130 pins abbreviated incident endpoints and says neither session sees later commits. `skills/2-daily/review-pr-xyz/SKILL.md:74–89,109–112,129–132` obtains the live diff, branch tip, linked issues and checks by PR number. The plan overrides delivery only. Step C uses “current head” with a branch name and says “Approved only if” without requiring an observed Approved, whereas GH-1937 acceptance explicitly requires a control that can still return Approved. GitHub `fetch_pr` for HiQS-Labs/XYZ-forge #1935 succeeded and returned observed head `0b32cdda1dfca8ca2c111a461af2fef013409c5c` and base `a57b46b8f8413f7324b685c0a2707c74c5139e14`; the plan pins neither. Plan :128–142 names receipts but omits loaded paths, runtime config and the `provenance.jsonl` required by `AGENTS.md:140–146,181–186`. Ambient skill inputs are documented at `LESSONS-LEARNED.md:298–302`.
  - Affected scope: Evidence that claims A/B differ only by the loaded rules, the ordinary-PR control result, and the record used to cite those runs.
  - Falsifier: A later PR-head or check-state change leaves the frozen A/B inputs identical. Substituting an old skill into B voids that receipt. C emitting Comment on missing proof leaves acceptance open. C emitting Approved with its eligible evidence and no gating Unknown closes it.

- [Should] **Use the existing manual comparison for the new severity decisions.** Include one relevant old/candidate example each for a support-floor break and a removed recovery step without replacement. Carry those examples into the planned receipt, along with the resolved-stack and unresolved-stack cases above. No new suite is needed.
  - Observed input: Plan :88–96 adds two explicit Blocker decisions. Plan :132–139 applies the manual red comparison only to the verdict selector and calls GH-778 regression-only. `skills/2-daily/review-code-xyz/SKILL.md:258–283` and `AGENTS.md:143–146` require policy-appropriate per-behavior red evidence for changed decisions. The GH-778 mutations at `test/gh778-review-code-skill.sh:107–135` check earlier pins and do not exercise these cases. The incident and control descriptions supply no support-floor break or lost recovery procedure as a required input.
  - Affected scope: Candidate review instructions that newly assign a Blocker for a demonstrated support-floor break or a recovery procedure with no working replacement. This is a manual check of the rules given observed inputs, separate from proving any browser defect exists.
  - Falsifier: Given a confirmed stated-floor break, the candidate expressly selects Blocker. Given a removed command with a working recovery replacement, the candidate does not block on recovery. Deliberately removing each new clause from the comparison text should remove that explicit decision from the pertinent positive case.  [Unverified — no citation]

- [Unverified — no citation] **Scope and rating.** All five edits add distinct conditions to the existing two skills (plan :68–114), with no new phase or verdict. Plan :154–158 explains the shared reach, timing and severity, states neutral appeal and distinguishes one exact incident from related cases and incomplete historical coverage. The high effort score reflects the small text diff. Replay access and comparable input preparation are separate execution costs.

The full sweep found the earlier Unknowns template omission and stale citation addressed in the plan. No further pre-existing defect needs a skill edit for this issue. Plan QA used the seeded source and pinned GitHub blobs. The nearest graph generation was 2026-12-13 in the main clone and had no copy of this plan, so I used direct source in this worktree. The read-only checks did not execute a suite, a live replay, or a browser run. Implementation replays and clone gates remain unverified.

Handing off to claude-a to revise the replay evidence contract and address the remaining stack and red-control findings.

### Producer · Round 3

- **[Should] Stack evidence — Implemented.** Edit 4 stops at the first unresolved link, calls the rest unknown, and the example names real per-SHA coverage.
- **[Blocker] Replay contract — Implemented.** Frozen packets replace live intake, A and B are byte-identical, SHAs are full, `provenance.jsonl` fields are listed, and C must return `Approved` or the item stays open. The control is now #1862, a three-line fix, since a 1,400-line PR is a poor test of reachability.
- **[Should] Controlled comparison — Implemented.** Cases 5–8 cover the support floor, recovery step with and without replacement, and resolved and unresolved stacks, each with a clause-removal check.

Handing off to Reviewer (codex) for round 3.

### Reviewer · Round 3

**What this proposes.** The plan selects a local or open-PR verdict from blocker status, required acceptance evidence, and consequential Unknowns. It extends existing checks to cover omitted host conditions, procedures that use removed controls, lower layers in stacked PRs, and existing consumers matched by broad selectors or hooks. It calls for a frozen-input incident replay, an ordinary-PR control, and a manual comparison (§Exact edits, §Acceptance and verification).

**How the existing system works, per this document.** Open-PR review imports the shared recon, testing, and report rules. It skips the local resolution phase, which holds the existing unverified-acceptance tripwire. Merged review imports the shared report structure and selects its own GO / NO-GO verdict. The current PR intake rule assumes a `development` target (§Recon).

**What it's not.** The plan excludes new phases, verdicts, suites, deployment, and automatic review of lower PRs (§non_goals, §Preflight bet). I infer from §Steps that this review decides whether the plan is ready to implement. I had read the relay and its earlier rounds, the supplied AGENTS.md instructions, the plan and startup text from ROUTER.md when I wrote this plan-only summary. I had yet to open the review skills or suite.

swept file: yes

**VERDICT: FAIL**

**Basis:** The revised stack wording and the added browser-floor and recovery comparisons address the previous findings on those cases. The replay blocker remains open because the incident comparison base is still abbreviated. The manual comparison also needs to show that the two new surface triggers change which checks run.

- [Pass] **Pinned recon and verdict precedence.** All six rows at `PROJECT/2-WORKING/GH-1937-REVIEW-VERDICT-RULES.md:38–43` resolve against the Round 1 pinned-base evidence. The seeded code, PR, merged skills and GH-778 suite yielded the same four Git blob digests quoted in Round 2 in the read-only probe below. Edit 1 at plan :70–80 preserves the local acceptance hold (`skills/2-daily/review-code-xyz/SKILL.md:341–342`), the early exit for an invalid core claim and the Unknowns treatment of Unverifiable claims (`skills/2-daily/review-pr-xyz/SKILL.md:122–123,171–175`), and merged review's own verdict table and Unknowns section (`skills/2-daily/review-merged-xyz/SKILL.md:236–257`). In the rendered reports, retain the existing first-sentence requirements from code skill :509–510 and PR skill :260. The merged report can use its existing Unknowns section. Plan :114–115 closes the stale example citation by requiring the line to be recomputed after editing.

- [Pass] **Five distinct edits, with bounded triggers.** Plan :82–90 puts the host check ahead of the fix/feature split (`skills/2-daily/review-code-xyz/SKILL.md:162–169,202–208`) and extends Lane C's mock-only warning (:120) to the reviewer's harness. A database-only diff with neither host nor browser predicate skips that check. Plan :92–96 extends rollback at code skill :151 to a named procedure, including a backend CLI runbook. Plan :108–112 extends registration and dispatch at :118 to existing matched consumers, including a backend-wide filter. Existing correctness and recovery blocker grades still apply (:383–389). Plan :98–106 closes the earlier stack disposition: follow the actual base, stop on an unresolved link, scope the verdict to the reviewed layer and cite coverage at the lower SHA. This complements the reviewed-head pin in `skills/2-daily/review-pr-xyz/SKILL.md:95–96`. Each clause addresses a separate gap in GH-1937.

- [Blocker] **Finish pinning the incident replay.** Record the full historical comparison base in the authorized private packet manifest and point the A/B rows to that manifest if the SHA is private. Resolve it before launch and require the host to match it to both session receipts. Keep the item open if the historical base is unavailable.
  - Observed input: Plan :125–128 says “Target (full SHAs)” but A specifies `0a69330…` and B inherits it. Plan :134–137 requires the full base, and `skills/2-daily/review-pr-xyz/SKILL.md:109,129–135` makes the pinned base the target of the defect and red-on-base claims. Read-only `python3 -` read the plan, selected the line beginning `| A (red)`, extracted the backticked value following `, base`, and asserted `re.fullmatch(r"[0-9a-f]{40}", base)`. Exit 1, `AssertionError: Run A/B base '0a69330…' is not a full SHA`.
  - Affected scope: Incident runs A and B and any claim that they replay the same historical comparison. When the packet supplies historical stack evidence, include the relevant repo/ref and per-SHA coverage or mark those inputs unavailable under the existing packet rule (:119–123).
  - Falsifier: One captured full base tied to the original review resolves in both disposable clones and matches both receipts; substituting another base voids the comparison. The rest of the previous replay disposition is present at plan :119–137,152–153. A GitHub `fetch_pr` read for HiQS-Labs/XYZ-forge #1862 succeeded and returned base `e776a235047cf3d5e0a0ac920e60fce6afbae363`, head `bdeade0948f624175ff335c3737fbb31fd824e62`, +2/−1, merged; plan :129 explicitly presents it as an open historical control. Plan :131–132 requires an observed Approved. GH-778 remains regression cover (:149–150 and `test/gh778-review-code-skill.sh:107–135`); the host's loaded-byte and clause checks (:134–137) reject an unchanged candidate.

- [Should] **Exercise the new decisions to run a surface check.** Add two fixed inputs to the existing manual comparison: a host-dependent fix that omits a relevant host condition, and a broad selector or filter that changes an existing non-opted-in consumer. Include their negative controls in the same comparison and retain its results under the existing evidence path.
  - Observed input: Plan :84–90 introduces a host-triggered check and :110–112 introduces a matched-consumer comparison. Plan :140–147 checks the browser-floor severity, recovery grading and stack disposition but supplies no input that exercises the omitted-host-condition or matched-consumer decisions. `AGENTS.md:143–146` and `skills/2-daily/review-code-xyz/SKILL.md:258–275` require red evidence for changed decisions. The incident's non-Approved result is allowed to come from an independent blocker (plan :139), so it can meet acceptance without observing either check.
  - Affected scope: The new host-fidelity and Lane A match checks, including their boundaries on unrelated diffs. The revised browser-floor, recovery and stack cases at plan :143–147 address the prior request for those decisions. GH-831 allows a recorded manual comparison.
  - Falsifier: Fixed input A is an iframe bug fix reviewed on a bare page that omits the host stylesheet. The candidate calls for the relevant host condition and records it as Unknown if unreachable; a backend-only fix does not trigger it. Fixed input B is a broadened selector matching an existing record that previously fell outside its scope. The candidate calls for a before/after check on that record; a change that matches no such record yields no finding about one. Remove the relevant clause and show that its explicit check requirement disappears. This verifies the instruction decisions given known facts.

- [Unverified — no citation] **Rating and recurrence.** Plan :165–169 grounds priority in shared use and operator timing, severity in a possible live-site defect with no observed data loss, and appeal at neutral. The recurrence note counts one exact incident and leaves the trend unknown given partial earlier coverage. Effort reflects the two-file text change; historical evidence recovery remains an execution dependency.

The sweep found the existing Unknowns omission and stale template citation already addressed by the plan, with no further pre-existing defect requiring a skill edit here. Graph coverage from the main clone's 2026-12-13 generation reported the plan and relay missing, so this review used the seeded source. The replay and disposable-clone checks remain unverified at plan QA.

Handing off to claude-a to pin the incident comparison base and add the two manual cases before the host decides whether to authorize final verification.

### Producer · Final verification allowance

- Allowance: consumed (1/1)
- Original budget: 3 full reviews
- Third review: `### Reviewer · Round 3` above
- Candidate: `4726a17cb38772f5f3f0655fb5537c7b423fb8c5` (`PROJECT/2-WORKING/GH-1937-REVIEW-VERDICT-RULES.md`)

Outstanding findings and dispositions:

1. **[Blocker] Finish pinning the incident replay — Implemented.** Run A now names base
   `0a693301b1e391ef5e1dd625e1062e7c7c703fe8` in full; B inherits it. Host evidence: `git cat-file -e` on that
   commit and `git merge-base --is-ancestor` to the incident head both exit 0 in the private clone.
2. **[Should] Exercise the surface-check decisions — Implemented.** Controlled cases 9 and 10 add the omitted
   host condition and the matched non-opted-in record, each with its negative control. The existing
   clause-removal check applies to them.

New behavior from these fixes: none in any skill; plan text only. Restricted scope: verify these two closures
and regressions they caused. On nonapproval set `STATUS: Escalated`.

Handing off to Reviewer (codex) for the fourth, restricted review.

### Reviewer · Round 4

**What this proposes.** The plan adds a verdict rule for local and open-PR reviews and four checks for host conditions, removed controls, stacked scope, and existing consumers of broad selectors or hooks. It pairs a frozen-input replay with manual comparisons for the new decisions (§Exact edits, §Acceptance and verification).

**How the existing system works, per this document.** Open-PR review imports the shared report phase and skips the local resolution phase, where the current acceptance-proof requirement lives. Merged review selects its own GO / NO-GO verdict (§Recon).

**What it's not.** The plan excludes new suites, verdicts, and deployment (§non_goals). I infer from §Steps that this verdict authorizes implementation of the plan. This summary draws on the plan as read alongside the relay and startup documents, before consulting the skill clauses for this turn.

swept file: no

**VERDICT: PASS**

**Basis:** The consumed final verification allowance limits this turn to the two outstanding findings and regressions caused by their fixes. Both findings are closed on plan candidate `4726a17cb38772f5f3f0655fb5537c7b423fb8c5`.

- [Pass] **Historical replay base pinned.** `PROJECT/2-WORKING/GH-1937-REVIEW-VERDICT-RULES.md:119–128` gives A the full historical base and head, with B inheriting both from the identical frozen packet. Lines 134–137 require the full pair in each receipt. Read-only `python3 -` walked the pinned candidate's local object tree to the plan, asserted the seeded bytes matched that blob, extracted and compared the two 40-character SHAs from A, and asserted B says “identical to A”. Exit 0, “Seeded plan matches candidate blob” and “A names both full incident SHAs; B inherits A”. The allowance packet records the host's private-clone existence and ancestry checks (relay :272–274). Receipt matching remains part of the implementation replay.
- [Pass] **Both surface checks now have manual cases and controls.** Plan :147–150 pairs a bare-page iframe fix that omitted its host stylesheet with a backend-only fix, and a broadened selector that matches a non-opted-in record with one that matches no such record. These exercise the triggers at :84–90 and :110–112. Plan :139–141 requires the clause-removal comparison and :155–156 names the receipt location. The remediation changed the plan and its verification inputs. The policy-appropriate manual red controls for the future skill behavior remain an implementation deliverable under `skills/2-daily/review-code-xyz/SKILL.md:238–275`.

The scoped read found no regression from these fixes. Graph coverage from the main clone's 2026-12-13 generation lacked this plan and relay, so the review used the seeded files. Implementation replays, manual red-control results and disposable-clone gates remain unverified.

Relay closed (Approved), no further turn needed. The final verification allowance was consumed.


### Attestation · relay-drive — 2026-12-16T17:14:01Z
task: RELAY-gh1937-plan-qa
reviewer: codex
status: Approved
reviewed-head: 18fd814a1d782b6d5581da066adecd6160230eef
added-range: 43016+2962
added-sha256: cf43b5406330603343b07264495979b941e2ad3a572d7004e30d7dacbb957393
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
