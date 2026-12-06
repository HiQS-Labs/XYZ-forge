# RELAY · GH1852 replacement combined-diff QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-05.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1852-replacement-combined-diff-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **GH-1852-ADVANCE-COMPLETION.md** (embedded below — read it here).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-05

### Artifact — GH-1852-ADVANCE-COMPLETION.md
```
---
title: "GH-1852: Advance completion and check-in handoff"
status: in-progress
created: 2026-12-05
updated: 2026-12-05
owner: Codex
goal: "Continue an authorized campaign to traceable completion with bounded native continuation."
gh_issue: 1852
---

## Status

| What was just completed | What's next |
|---|---|
| Attested plan and final QA approved; source/manual checks pass | Publish separate stacked PR; merge and deployment remain separate |

## Recon and bet

Base: PR #1850 at 6fb8edff162024a62e469cb37c865c3a4cfaa868, branch feat/gh1848-advance.
This is the verified Forge-owned source of the deployed Advance skill; do not edit that PR.  [Unverified — no citation]
Follow-up issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1852.
Review: https://github.com/HiQS-Labs/XYZ-forge/issues/1848#issuecomment-7449579982.
Advance owns the instruction loop. Handsfree owns bounded same-conversation native scheduling,
with existing caller overrides. Flywheel permits fallback timers only without native event coverage.
Handsfree currently fixes the cadence at ten minutes and its wake returns after one action.
The completion-mode proposal therefore needs an explicit cadence/wake-prompt override, not a second loop.

Easy to revert: instruction-only source changes. Ripples: Advance users and Handsfree callers
(including todo-list); retain the latter's standalone defaults and strict host/owner wait rules.
Bet: explicit instruction contracts reduce repeated operator nudges without broadening authority.
Baseline: repeated Next handbacks in #1848; metric is operator nudges per verified campaign outcome.  [Unverified — no citation]
No before/after numeric or unattended reliability claim without measured real invocations.

## Ordered implementation and verification

1. Update Advance grammar, frontmatter and UI metadata: default/count stay unchanged; explicit
   completion mode removes only step cap. One short goal/criteria/mode anchor, with armed deadline
   and wake budget. Criteria trace to operator text/approval; ordinary clear requests suffice,
   agent/reviewer records do not create authority. Missing/conflicting criteria ask only for the gap.
   Every completion-mode action advances a named criterion; latest steering wins.
2. Extend existing Handsfree caller overrides for requested positive cadence (at least host minimum),
   finite wake cap and caller wake prompt. Preserve standalone 10m/3h defaults, one recurring job,
   capability/readback/cancel checks, and stricter execution-owner rules. No heartbeat carve-out:
   an event-covered wait has no timer; requested periodic reporting limitation is disclosed.
3. Advance supplies the wake prompt that re-enters its loop with remaining state. Budget counts
   handled wakes, coalescing busy ticks; deadline is wall time. Terminal note precedes cancellation
   on every terminal handback; runtime suspension keeps only an existing permitted continuation.
   A late terminal wake does no campaign work. Active work can continue after wake cap, but no
   automatic resumption is promised once continuation is exhausted. Default reports remain material-only;
   explicit every-wake reports are a caller prompt override.
4. Update the Skills Index. Retain manual base/candidate scenario checks with provenance,
   independent final QA and required qualification on the final source commit in a disposable full clone.
   Static/manual instruction review is not a live scheduler or unattended qualification.
5. Open a separate stacked PR targeting feat/gh1848-advance while #1850 remains open; if it merges
   first, use development after verifying ancestry. Never push the predecessor branch or merge.

## Acceptance and boundaries

Default 3, positive counts, zero/negative/ambiguous input, natural-language completion request;
criteria missing/stale/conflicting/operator-only; branch waiting, budget exhausted, native event
coverage, cadence override, caller wake re-entry, late/overlapping/busy ticks, and cancellation.
Red control: parent instructions cannot satisfy the new completion syntax/cadence/terminal-state
checks; record observed omissions before edits, then inspect candidate paths for those contracts.
Use existing skill validation and required repo gates; no new suite/gate/runtime machinery.
Deploy after landing as a separate action. No live PR merge, skill install or scheduler qualification
is authorized here. Source-only review does not establish runtime behavior.

## Review dispositions

Accept GLM 1-9: source correction, separate tracking/stack, explicit cadence and prompt overrides,
material-only reporting default, no duplicate per-wait timer, full terminal/cancel and consumption
contract, traceable criteria, grammar/metadata and honest measurements. Choose fallback-only timers
rather than a cross-workflow heartbeat carve-out. A no-criteria explicit completion request asks
for the missing decision, never silently falls back to three steps.

Rating: 60/45/65/80 (priority/severity/appeal/effort): operator-requested workflow improvement,
moderate instruction ambiguity, useful daily, small document-only implementation.

## Verification status

Plan QA: attested Approved on invocation 3. Invocations 1 and 2 were invalidated
(host evidence write during relay, then review insertion above historical system text).
Their PASS text is not used as approval. Same-thread history retains both failures and
consumed budget; no production edits preceded successful plan QA.
Existing quick_validate.py passed for both skills. Four base-red/candidate-present source
controls and the manual scenario matrix are retained under TESTS-RESULTS/2026-12-05+GH-1852/.
Live model invocation and wake-resumed behavior remain unmeasured.

Final QA: attested Approved on round 3, reviewed source 704f0b5d4a2d52035f2960eb654f78b27b420c8a;
receipt relay-system/2026-12-05/gh1852-final.codex.md. The one concrete source contradiction
was repaired in place: scheduling exhaustion versus terminal campaign handback, including
the final three-hour sentence. Manual cap-1, deadline, standalone and queued-wake walks
record the before/after distinction. No runtime behavior is inferred from that source review.

Documentation qualification on reviewed source 704f0b5d4: PDDA passed with no errors and
110 warnings in existing issue-state coverage, governance and marathon checks. Retained log
and provenance are in TESTS-RESULTS/2026-12-05+GH-1852/. The classifier selects docs/tier 1.
Runtime suites are not required for this document-only route; no runtime suite result is claimed.
Normal pre-push qualification will also run on the exact published head, without bypass.

## Replacement integration (operator directive)

The operator authorized items 1-4: retarget PR #1854 to development, reconcile the
combined delivery, refresh evidence/description/references, then close #1850 as
superseded while retaining its branch. This supersedes the earlier stacked landing
order; no merge or deployment is authorized. Integration base 85b517e96500 is
merged into this branch. Only ledger dump/database conflicted; the existing semantic
resolver kept development and replayed both issue rows through the writer. Ledger
check is clean at generation 3375. Advance, metadata, Handsfree and index bytes
remain identical to e76190f9e; fresh combined-diff QA will assess the new base.
The resolver's routine leaderboard projection is excluded from the task diff as
required by the task-branch view policy.
```
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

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

### Replacement review packet

User explicitly requested retargeting #1854 to development, reconciling current development,
refreshing combined-diff review/checks/description/references, then closing #1850 as superseded
without deleting its branch. No PR merge or deployment.
This is integration QA of the combined replacement against origin/development@85b517e96500,
not a restart of the previous final review budget or a new feature. Previous source QA was
attested Approved on 704f0b5d4; the later publication e76190f9e has identical skill/index bytes.
Read the plan first and paraphrase scope/system/exclusions before source inspection.
Read combined diff and source: skills/2-daily/advance/{SKILL.md,agents/openai.yaml},
skills/1-hourly/handsfree/SKILL.md, ARCHITECTURE.md; retained GH-1848 and GH-1852 manual/source
checks, ledger resolution/parity evidence, and both active task docs.
Review original #1848 acceptance too: execute in-scope authorized next steps (not planning/status),
count meaningful verified transitions, preserve permissions and budgets, native wait checkpoint,  [Unverified — no citation]
truthful source/deployment/runtime limits. Completion mode's extra scope is explicitly operator-approved.
Questions:
1. Does the combined replacement cover the original #1848 baseline and GH-1852 follow-up, with
   no dependence on merging #1850? Original head 6fb8edff is an ancestor; current development is too.
2. Did integration alter the skill/index bytes or inject unrelated runtime changes? Source parity
   is recorded; judge source/behavior contracts against the actual new base and owning workflow.
3. Does semantic ledger replay preserve both issue rows/ratings/open state rather than discard
   development state? Review resolver receipt and reported generation; avoid claiming runtime gates.
4. Any concrete conflict with latest workflow ownership, native-event wait rules, step/check-in
   budgets or authority traceability? No speculative machinery or new tests.
Give whole-file source QA verdict and explicitly whether original #1848 and source-only #1852
acceptance are covered. Live model/scheduler behavior is unmeasured and not required to claim it.
No validate/test suites in review worktree. Append only your new review block above final marker,
preserving all history. Host will not write in this clone while you review. This stage budget 3.

### Reviewer · Round 1

swept file: yes

Scope understood: deliver the original counted Advance skill and the operator-approved
completion/check-in extension together against development; reuse Handsfree and the
owning workflows. No merge, deployment, new runtime machinery or live scheduler
qualification is included. Read the embedded plan before source inspection, both active
plans, the full Advance/Handsfree/metadata/index files and retained manual/integration evidence.
No additional pre-existing source defect was found in that sweep.

- [Unverified — no citation] Original #1848 source acceptance is covered: Advance's Mode and scope preserves
  default three and positive counts; Execute steps 2–4 require lookahead, verified outcomes  [Unverified — no citation]
  and immediate eligible execution. Its Authority and budgets section preserves permission
  and repair limits; Checkpoint and terminal control preserves native continuation.
  Metadata says “execute and verify the next three meaningful steps”. These source files
  deliver the baseline without requiring a separate #1850 merge.
- [Unverified — no citation] Source-only #1852 acceptance is covered: Advance's Mode and scope traces criteria
  to operator authority; lines 98–113 forbid duplicate event-covered timers; lines 118–143
  preserve handled-wake budgets and distinguish scheduling exhaustion from active work;
  lines 154–166 require terminal-before-cancel and disclaim unattended reliability.
  Handsfree lines 125–147 agree with that exhaustion contract. ARCHITECTURE.md:61,82
  describe those interfaces. No model/scheduler execution is inferred.
- [Pass] Retained semantic replay is consistent with current ledger content:
  supersede-ledger-result.json:6–16 records keeping generation 3365 and replaying both
  rows through the writer; releases.sql:3,1129–1130 shows generation 3375, both in-progress
  rows and ratings 80/60/80/90 and 60/45/65/80. This is source/receipt inspection,
  not a fresh ledger integrity gate or proof of unchanged unrelated rows.
- [Should] R1 — Combined integration scope remains unverified. The parity receipt
  (TESTS-RESULTS/2026-12-05+GH-1852/supersede-source-parity.json:2–10) asserts equality
  for four paths and original-head ancestry, but supplies neither the complete combined
  diff nor evidence sufficient to inspect unrelated changes against the new base.
  Required packet question 2 therefore cannot yet be answered for the whole replacement.
  Probe: `gh pr diff 1854 --repo HiQS-Labs/XYZ-forge --color never > "$TMPDIR/combined.diff"`
  → gh exit 1, “error connecting to api.github.com”; output file 0 bytes. Empty output
  was rejected, not treated as an empty diff. Fix: seed a retained combined diff/change
  inventory against 85b517e965002bab422dd7e95579fedb06564024, pinned to the candidate,
  with ancestry and four-path parity commands/results, for the next source review.
  This requests review evidence, not a behavior change or a new gate. Do not rerun
  runtime suites just to satisfy this finding.
- [Nit] R2 — Refresh the live status table: PROJECT/2-WORKING/GH-1852-ADVANCE-COMPLETION.md:15
  still says “Publish separate stacked PR”, while lines 103–106 explicitly supersede
  that order with the replacement to development. Update the near-top next action to
  the replacement handoff; retain the historical plan and receipts.

VERDICT: FAIL
Basis: Both source acceptance sets pass instruction review, but whole combined-diff
integration approval is pending R1 evidence; R2 is a concrete current-state contradiction.
No gate was run or assumed to run later. Publication checks and live PR routing remain
outside this verified source result.  [Unverified — no citation]

Handing off to Producer (claude-a) — seed the pinned combined-diff evidence and refresh
the current status table, then return for integration verification.

### Producer · Replacement round-1 dispositions
R1 accepted: network access was unavailable; a nonempty full combined text diff and complete
name/status inventory are now retained at TESTS-RESULTS/2026-12-05+GH-1852/supersede-combined.diff
and supersede-combined-inventory.json. The JSON pins exact base/candidate and reports actual
ancestry exit codes. The patch includes every tracked path at that candidate; the database is
identified as binary and its semantic resolution/integrity receipt is retained separately.
Review that patch rather than querying the stale remote head. Subsequent delta is this packet,
retained evidence and the R2 status-table correction; no skill/runtime source changed. Local
read-only git diff/show/merge-base commands ARE permitted if useful; network not required.
R2 accepted: near-top table now names the self-contained replacement and predecessor closure.
Review round 2 of 3 requested on this committed source/evidence, preserving prior findings.

### Reviewer · Round 2

swept file: yes

Scope: self-contained GH-1848 baseline plus GH-1852 completion/check-in instructions,
integrated against development, with ledger replay and retained source evidence.
No merge, deployment or live scheduler qualification. Read the embedded plan first,
then the full Advance, metadata, Handsfree, architecture, both task docs, manual
controls/scenarios and combined patch. No additional pre-existing source defect found.

- [Pass] R1 closed. TESTS-RESULTS/2026-12-05+GH-1852/supersede-combined-inventory.json:2–5
  pins base 85b517e965002bab422dd7e95579fedb06564024 and candidate
  e83a6fa351e4609086ae484ca73114d71e9edd1d; lines 6–34 enumerate the complete
  24-path patch and both successful ancestry receipts. The nonempty retained patch
  contains only the two skills/metadata, index, task/review/evidence records and ledger.
  Its releases.sql hunks (supersede-combined.diff:4725–4783) remove only generation
  metadata, adding the two task rows and writer receipts/events, rather than replacing
  unrelated development rows. No unrelated runtime source change appears.
  Independent read-only Python assertions on the patch/inventory and mode=ro SQLite
  query exited 0: "PASS: 24 paths; 441517 bytes; new skill/metadata match patch; SQL
  removes only generation metadata; both database rows retain ratings and in-progress
  status". The initial assertion probe exited 1 because its filter wrongly excluded
  the removed SQL comment beginning "--- generation"; inspection identified this
  probe error and the corrected filter excludes only "--- a/" file headers.
  Ancestry and prior four-path equality remain retained producer receipts, not fresh
  git measurements; no git was run in this turn.
- [Pass] R2 closed: PROJECT/2-WORKING/GH-1852-ADVANCE-COMPLETION.md:15 now says
  "Verify self-contained replacement #1854, then close superseded #1850".
  The later Replacement integration section explicitly supersedes historical stacking.
- [Pass] Original #1848 source acceptance is covered without a separate #1850 merge:
  skills/2-daily/advance/SKILL.md:19–20 preserves three/positive counts; Execute
  requires "Count only verified outcomes" and "execute the next eligible one".
  Authority and budgets preserves existing permissions and owner limits.
  agents/openai.yaml:4 directs execution and verification of three meaningful steps.
- [Unverified — no citation] Source-only #1852 acceptance is covered: Advance's Mode and scope requires
  operator-derived criteria and rejects agent records as authority; Waiting and
  requested check-ins forbids duplicate event-covered timers and supplies bounded
  loop re-entry. Checkpoint and terminal control requires terminal-before-cancel.
  Handsfree SKILL.md:125–142 distinguishes scheduling exhaustion from active caller
  completion and rejects late queued work; its Start overrides preserve the 3-hour
  ceiling and capability/readback checks. These agree with the owning workflow's
  fallback-only timer rule (skills/2-daily/flywheel/SKILL.md:157–167).
  The retained manual-scenarios.md explicitly labels these instruction walkthroughs,
  with live invocation and wake-resumed behavior unmeasured.

VERDICT: PASS
Basis: R1 and R2 resolved; combined replacement covers original #1848 and source-only
#1852 acceptance. Approval is source/integration QA, not publication qualification,
live PR routing verification, deployment or unattended reliability. No phase gate was
configured or run here, and no later gate is assumed.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-06T03:09:52Z
task: RELAY-gh1852-replacement
reviewer: codex
status: Approved
reviewed-head: cfca5dacc9878345a27a3b113296ad67a12b7ae9
added-range: 23599+3592
added-sha256: 0b726d688b5115d46fbd2d7020f077656a67e2e52d66df6ae0d7e8dbbcd374ab
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
