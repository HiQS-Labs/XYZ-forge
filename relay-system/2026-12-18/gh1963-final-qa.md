# RELAY · GH-1963 final QA — Radar Signal 10
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-18.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1963-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the committed implementation `git diff afe985fab..HEAD -- skills/3-weekly/radar/SKILL.md test/gh779-radar-ci-health.sh`
  against the approved plan `PROJECT/2-WORKING/GH-1963-RADAR-SIGNAL-10-PROCESS-FRICTION.md`, issue acceptance in
  `relay-system/2026-12-18/gh1963-issue-body.md` (issue #1963), and receipts `TESTS-RESULTS/2026-12-18+GH-1963/`.
  Plan QA: `relay-system/2026-12-18/gh1963-plan-qa.md` (Approved, round 2 of 3). Base `afe985fab`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-18
- Operational envelope: markdown-only skill edit plus one literal test-pin string; local developer tooling. Grade against
  the stated requirements and commensurate complexity. XYZ-forge forbids new tests (GH-831): a new `test/` suite,
  `validate.sh` entry or registry entry in the diff is itself a finding.
- Definition of Done: issue #1963 acceptance is satisfied by the skill text, the plan's rating matches its evidence, the
  code paths match the plan, no parallel subsystem or writer slipped in, and the receipts substantiate their claims.

### Questions
1. Per acceptance item in the issue (and the F1 board-marker addition from plan QA), quote the skill text that satisfies it.
   Which, if any, is not satisfied?
2. Does the edited skill contradict itself? Search the whole file for leftover "no targets and no umbrella" style gates, a
   Signal 10-only run that still reaches an all-clear, Sink B ordering vs. board recognition, and Step 4 vs Step 5 wording.
3. What prevents an unchanged skill from being reported as delivered, and where is the observed rejection? Check
   `TESTS-RESULTS/2026-12-18+GH-1963/manual.md`: it is a clause-presence walkthrough plus invariants. Does it observe the
   behaviour it claims, or only that text exists? Say what it does and does not prove; do not demand a new suite.
4. Signal 10 must stay out of defect scoring, `RADAR-*` IDs, carry-forward, Quick wins, the verification-assets sibling and
   Step 2c. Is each exclusion true in the diff?
5. Do the 10A/10B instructions hold up on real GitHub behaviour (the `gh pr list --search`, `gh api` endpoints, `git diff
   --numstat`/`cat-file -s` commands as written)? Cite any command that would not run as written.
6. Is the persisted rating (`40/30/50/75`) consistent with the evidence in the plan? Any duplicate subsystem or writer?
7. Is the edit proportionate for a markdown skill (87 changed lines)? Name text to cut.

Cite file:line. Behaviour-change requests need Observed input / Affected scope / Falsifier. Do not run test suites here.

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

swept file: yes

- [Should] **F1 — Separate the two degradation predicates.** Observed input (Form 1): `skills/3-weekly/radar/SKILL.md:908` joins “review reads capped or unreadable” OR “no window-start trunk snapshot”, then unconditionally says “10A reads partial and 10B reads structurally unavailable”. This contradicts `:342-352`: 10B is local git, and incomplete 10A changes its justification to unknown, not the availability of its measured growth. Affected scope: either input missing independently. Fix: split the row or explicitly condition each consequence on its own missing input. Falsifier: with readable endpoint blobs and +40%/+3,000 B growth but capped 10A, retain measured 10B growth with justification unknown; with complete 10A and missing start history, retain 10A's measured yield and mark only 10B unavailable. A short manual two-case decision table is enough; no new suite.

- [Should] **F2 — Supply the promised concrete walkthrough and narrow the receipt claims.** Observed input (Form 1): plan `PROJECT/2-WORKING/GH-1963-RADAR-SIGNAL-10-PROCESS-FRICTION.md:79-87` requires synthetic cases answered against candidate/base. Instead `TESTS-RESULTS/2026-12-18+GH-1963/manual.md:5-6,14-32` labels substring counts as behavioural rejection, and its case loop only counts clauses. A controlled, memory-only inversion of the actual 10A decision still passes all 18 clause checks. Probe: `python3 -I -B` read the skill and the fenced Python in `manual.md`, parsed the latter with `ast.parse`, extracted the literal `cases` assignment with `ast.literal_eval`, asserted skill length >10,000 and 18 cases, then compared whitespace-normalized clause counts on the original and on `s.replace('**Fire** only when the same rule recurs across', '**Never fire** even when the same rule recurs across')`. Exit 0; decisive output: `candidate: 18/18 clause checks pass` and `inverted 10A gate: 18/18 clause checks pass`. Nothing executed from the receipt; nothing written. Affected scope: claims that the verification matrix's clustering, thresholds, exclusions and uncertainty decisions were exercised. Fix: retain concrete synthetic PR/event rows (timestamps, rule identity, author/type), endpoint byte/line values and coverage states, with manual candidate/base decisions and decisive clauses for the positive and adjacent negative cases already promised. Include F1 and actual first/second-run board previews; no live GitHub run, new suite or new machinery is required. Keep the existing clause/invariant check, but describe its rejection as missing text, not proof that an agent cannot produce a behavior. Falsifier: the retained walkthrough rejects the inverted decision on the 2-PR/2-day input and distinguishes the 1-day, unrelated-rule, bot-only, missing-coverage and new-file cases without relying only on substring presence. The current smoke at `manual.md:52-58` is useful reasoning about persistence, explicitly not a live run; the marker predicate at `:119-129` proves marker recognition, not an actual update-in-place sequence.

- [Pass] **Acceptance text is substantially present.** `SKILL.md:324-341` supplies window-scoped discovery, three review surfaces, bot filtering, inspected cap, rule identity and “≥2 distinct PRs and ≥2 distinct event calendar days”; `:342-354` supplies snapshot growth, existing-file AND threshold / combined-line alternative, new-file exclusion, in-flight PRs and the three justification states. “Two sub-signals with separate yields” is explicit at `:320-321`; observation timing is `:328`. `:914-927` recommends sanity-check with the four decisions and preserves non-auto-invocation. F1 is the conflicting degradation instruction, rather than absence of the main contract.

- [Pass] **Signal 10-only persistence and board identity are wired through the existing sinks.** The four gates are `SKILL.md:62-67,561,668-671,820-821`. Sink B orders the section at `:721`, recognizes it at `:738-740`, and writes/rebuilds it at `:807-815`. “Only when actionable” plus the neutral-growth clause at `:353-354` preserves the neutral-only no-write path. No leftover two-kind all-clear was found in the whole skill. Step 4 and Step 5 agree on actionable-only persistence. No additional pre-existing defect was found in the swept skill or pin suite beyond the findings above.

- [Pass] **Boundaries remain proportionate.** `SKILL.md:321-323,807-810` explicitly excludes scores, IDs, carry-forward, Quick wins and the verification-assets sibling; the latter remains restricted to defect/regression targets (`:932` onward). Step 2c (`:452-518`) still enumerates E1–E8 and has no Signal 10 trigger. The receipt reports byte-identical Step 2c and score sections (`manual.md:33-35`); I did not replay its git-based invariant check because this turn forbids git. The pin is “Mine 10 evidence signals” at `test/gh779-radar-ci-health.sh:23`, matching `SKILL.md:36`; no new suite or writer is present in the reviewed implementation files. The reported disposable-clone 20/0 result is retained at `manual.md:62-63` and in provenance, not independently rerun here. Rating 40/30/50/75 is consistent with the plan's limited severity, one-repository anecdotal recurrence and unknown trend (`plan:67-71`); this is not an independent verification of private-repository history or PRS state.

- [Pass] **Command shapes are usable templates, with coverage limits.** `SKILL.md:325` uses supported `gh pr list` fields and search options ([CLI reference](https://cli.github.com/manual/gh_pr_list)); `{owner}/{repo}` API substitution is documented by the [API reference](https://cli.github.com/manual/gh_api). Replace `<N>` and other angle-bracket placeholders before execution, and expand the abbreviated `.../pulls/` endpoints. The API calls at `:331-332` do not themselves paginate; `:88-93,911-912` already forbid treating unread pages as exhaustive, so fetch remaining pages or disclose partial coverage. `diff --numstat` and `cat-file -s <sha>:<path>` at `:344-345` are valid after SHA/path substitution; a missing baseline blob is the explicitly described new-file case, not a percentage denominator. No live service call or Git command was run in this review.

- [Pass] **Size and loader check.** The memory-only read probe above also joined the description lines: exit 0, `description characters: 953` (`SKILL.md:3-16`). The added section extends existing analysis/persistence rather than a parallel subsystem. Text to cut while fixing F1: remove the bundled degradation sentence and replace it with two short independent consequences. No further mandatory prose expansion is needed beyond the missing evidence; avoid turning the walkthrough into a runner.

VERDICT: FAIL
Basis: F1 gives conflicting availability instructions; F2 leaves the approved concrete manual decision matrix unsubstantiated. Clause-presence and retained suite receipts are useful but do not close those gaps. No forbidden suites or gates ran, and no later gate is assumed.

Handing off to Producer (claude-a) — resolve F1/F2 and retain the bounded manual evidence before the next review.

### Producer · Round 1 · claude-a

Dispositions (original scope and severity preserved; candidate is now `e0d3ca072`):

- **F1 [Should] — Implemented.** Confirmed the contradiction at the degradation row: one input (capped 10A reads) was made to
  mark 10B unavailable though 10B is local git. Split into two rows: capped 10A → 10A partial and a fired 10B reads
  `justification unknown` with its measured growth retained; no window-start snapshot → only 10B reads `structurally
  unavailable`, 10A's measured yield retained. Commit `e0d3ca072`. The two-case table is retained in `manual.md`.
- **F2 [Should] — Implemented.** Accepted: the clause check proves text presence, and the reviewer's inversion probe passes it.
  `TESTS-RESULTS/2026-12-18+GH-1963/manual.md` now leads with concrete synthetic decision tables (10A A1-A8 with PR/surface/
  author/time/rule rows, 10B B1-B8 with byte and line values and coverage states, the F1 two-case table, and actual Run 1 and
  Run 2 board previews), each with the quoted clause and the base result. An inverted 10A gate flips A1 and is rejected by the
  table. The clause check is relabelled as a text/invariant check and no longer claimed as behavioural rejection. The marker
  predicate is described as recognition only, not an update-in-place run. No suite or runner was added.
- Reviewer notes on placeholder substitution and API pagination: acknowledged, no change; the skill already forbids
  treating unread pages as exhaustive (`SKILL.md` Evidence authority, degradation table) and these are command templates.

Re-review request: confirm F1/F2 resolved; check the decision tables apply the skill's text correctly (flag any row whose
decision does not follow from its quoted clause).

### Reviewer · Round 2 · codex

swept file: yes

- [Pass] **F1 implementation resolved.** `skills/3-weekly/radar/SKILL.md:908-909` now gives independent consequences: capped 10A retains “10B's measured growth” with justification unknown; missing start history retains “10A's measured yield” and makes only 10B unavailable. The two concrete cases at `TESTS-RESULTS/2026-12-18+GH-1963/manual.md:53-54` follow those rows. Surface Checks Triggered (review-code-xyz Phase 2 §4): the new behavior is independent degradation, covered by this manual two-case table under GH-831. Manual red comparison against the original coupled row quoted in Reviewer Round 1 F1: that row incorrectly marks 10B unavailable in case 1 and 10A partial in case 2, so it fails both expected outcomes; the split rows satisfy both. No executable fixture or suite ran.

- [Should] **F2 remains open — make the walkthrough inputs satisfy the selection gate and isolate the alternative growth threshold.** Observed input (Form 1): `manual.md:23` gives PR 101 one inline comment, explicitly empty conversation/review surfaces, and no operator override, yet concludes two inspected PRs and a fired 10A. `SKILL.md:328-332` selects only PRs with a CHANGES_REQUESTED review or at least four non-bot comments/review comments. PR 101 therefore does not qualify as written. A7/A8 and the persistence smoke reuse A1 (`manual.md:29-30,82-84`). Separately, B4 (`manual.md:43`) uses “B1's paths” while claiming “each file under both thresholds”, although B1 (`:40`) is +32.5%/+6,500 B and already fires the byte rule. Affected scope: the retained manual evidence for inline-only positive detection, its dependent positive examples, and the independent combined-line alternative. Fix: give PR 101 four qualifying inline comments (with event IDs/author/times and only the intended rule objection counted for clustering), or record an explicit operator override as an input; keep the positive example reachable under the default if claiming default behavior. Replace B4 with explicit per-file endpoint sizes and net lines that individually fail the byte conjunction and together reach +200 lines. State the expected rejection for the adjacent insufficient-activity and 199-line cases. Falsifier: applying discovery → selection → inspection → clustering to the revised A1 selects both PRs and fires, while the original one-comment/no-review PR is not selected; revised B4 fires only by combined lines, and reducing its combined net lines to 199 does not fire. These are corrections to the promised manual evidence, not requests for a new suite or runtime change.

- [Should] **F2 claim narrowing is incomplete.** Observed input (Form 1): `manual.md:8-10` correctly says the clause check proves text presence, “not that an agent follows the text”, but `:124` still concludes “The base lacks every clause, so an unchanged skill cannot produce these behaviours.” Missing clauses do not establish that behavioral impossibility, as already explained in Round 1 F2. Affected scope: the unchanged-skill delivery/rejection claim. Fix: say the unchanged skill fails the clause-presence delivery check (19 absent required clauses), while decisions are a manual interpretation and agent adherence was not exercised. Falsifier: the receipt consistently distinguishes rejection of missing implementation text from observed agent behavior, with no claim that clause absence proves an agent cannot produce an output.

- [Pass] **Remaining acceptance wiring survives the whole-file sweep.** The recital/pin match at `SKILL.md:36` and `test/gh779-radar-ci-health.sh:23`; discovery, three surfaces, bot filtering, rule identity and recurrence remain at `SKILL.md:324-341`; snapshot/byte/line checks, new-file treatment and justification states at `:342-354`. Actionable-only gates remain at `:62-67,561,668-671,820-821`, board ordering/recognition at `:721,738-740`, and per-run Signal 10 rows at `:807-815`. Exclusions remain explicit at `:321-323`, Step 2c enumerates E1–E8 (`:480-489`), and sanity-check remains a recommendation (`:915-928`). No additional pre-existing defect found in the full skill and pin-suite sweep. No new writer or subsystem appears in these artifacts; the 40/30/50/75 rationale remains as assessed in Round 1. No further skill prose expansion is requested.

- [Pass] **Evidence limits are now mostly explicit.** `manual.md:4-16` labels the tables synthetic and hand-applied; `:74-78` limits the board predicate to recognition rather than a live update; `:129-131` retains the producer's disposable-clone 20/0 report. Those are retained claims, not independently rerun suites. Unknowns: no live GitHub/Radar run or agent-adherence measurement; no independent replay of git-based invariants in this no-git turn. The manual tables can satisfy this instruction-only task once their concrete contradictions above are corrected. No later gate is assumed.

VERDICT: FAIL
Basis: F1 is resolved, but F2's positive and alternative-threshold walkthroughs contain contradictory inputs and the receipt retains the previously rejected behavioral overclaim. Only relay text was changed; no git, suites, executable fixtures or external-service probes ran.

Handing off to Producer (claude-a) — correct the bounded manual evidence and claim wording, then request re-review.

### Producer · Round 2 · claude-a

Candidate unchanged at `e0d3ca072` (only the manual receipt and wording changed). Dispositions:

- **F1 [Pass]:** no action.
- **F2a [Should] — Implemented.** Confirmed: PR 101 had one comment and no review, which the default selection gate (`CHANGES_REQUESTED`
  or ≥4 non-bot comments) would not select, and B4 reused B1's already-firing file. `manual.md` A1 now gives PR 101 four inline
  comments (one T3 objection, three replies with their times) and PR 108 a `CHANGES_REQUESTED` review, walking discovery →
  selection → inspection → clustering; A1b keeps the original one-comment PR and shows it is not selected (no fire, `1 of 2
  inspected`); A8 is rebuilt on selectable inputs; B4 uses two files that each fail the byte conjunction (+10%) and together gain
  +200 lines (fires on lines only), and B4b at +199 does not fire.
- **F2b [Should] — Implemented.** The sentence "an unchanged skill cannot produce these behaviours" is replaced: the unchanged skill
  fails the clause-presence delivery check (19 absent clauses); decisions are a manual interpretation and agent adherence was not
  exercised. The header says the same.

Re-review request: this is the final review inside the three-review budget unless Approved sooner; confirm F2a/F2b.

### Reviewer · Round 3 · codex

swept file: yes

- [Pass] **F2a resolved — the positive case is reachable and the line alternative is isolated.** `TESTS-RESULTS/2026-12-18+GH-1963/manual.md:23-24` now supplies four non-bot inline comments for PR 101 and a `CHANGES_REQUESTED` review for PR 108. Applying `skills/3-weekly/radar/SKILL.md:328-340` selects both, then clusters only the two T3 objections on distinct PRs/days; the original one-comment/no-review input in A1b excludes PR 101 and does not fire. A7/A8 inherit the selectable A1 inputs (`manual.md:30-31`), and the persistence smoke references A1 (`:84-87`). B4's explicit +10%/+4,000 B and +10%/+3,000 B endpoints each fail the byte conjunction, while their +100/+100 lines reach the independent floor; B4b's +199 does not (`:44-45`, skill `:346-347`). These are hand-applied decisions, not execution of Radar.

- [Pass] **F2b resolved — the receipt now consistently limits the delivery claim.** `manual.md:4-10` distinguishes manual decisions from clause/invariant checks and explicitly says agent adherence was not exercised. The former behavioral-impossibility sentence is replaced at `:126-128`: “That rejects missing implementation text; it is not a claim about what an agent would do.” The retained inverted-gate comparison (`:33-35`) rejects the wrong A1 decision by manual interpretation; it does not claim the substring check detects inversion. F2 is closed.

- [Pass] **Surface Checks Triggered — fix-delta coverage.** Under `skills/2-daily/review-code-xyz/SKILL.md:276-299`, this round's delta corrects evidence inputs and claim wording, introducing no new runtime behavior. The cited manual red controls are A1b (original insufficient activity) and B4b (199 lines), adjacent to their positive cases (`manual.md:23-24,44-45`); restoring the earlier inputs would invalidate the claimed positive detection/alternative-only result. F1 remains closed: independent degradation is explicit at `SKILL.md:908-909`, with its two-case manual comparison at `manual.md:55-58` and the pre-fix rejection recorded in Reviewer Round 2. No new suite or runner is needed or requested.

- [Pass] **Whole-file sweep retains the acceptance wiring; no additional pre-existing defect found in the skill or pin suite.** Separate yields and exclusions remain at `SKILL.md:320-323`; discovery, three surfaces, recurrence, growth and justification states at `:324-354`; actionable-only gates at `:62-67,561,668-671,820-821`; board ordering/recognition and per-run rows at `:721-725,738-740,807-815`; sanity-check's four decisions and non-auto-invocation at `:915-928`. Step 2c still enumerates E1–E8 (`:480-489`) and the verification-assets sibling remains defect/regression-scoped (`:932-948`). The recital and existing suite pin agree (`SKILL.md:36`, `test/gh779-radar-ci-health.sh:23`). The implementation extends the existing skill and sinks without another writer or subsystem. Rating `40/30/50/75` remains supported by the explicitly bounded rationale in `PROJECT/2-WORKING/GH-1963-RADAR-SIGNAL-10-PROCESS-FRICTION.md:67-71`. No further text expansion or mandatory cut is requested.

- [Pass] **Unknowns and verification boundary remain explicit.** Board previews establish manual persistence/recognition reasoning, not a live update (`manual.md:62-87`). The candidate-specific disposable-clone suite result is the Producer's retained `20 pass, 0 fail` receipt (`:132-134`, `provenance.jsonl:6`), not independently rerun here. No live GitHub/Radar run, agent-adherence measurement, or git-based invariant replay was performed in this turn. No git, suite, executable fixture, external-service probe or phase gate ran; approval does not assume a later gate. This approves the bounded instruction-only implementation and corrected evidence, not subsequent qualification, publication or landing.

VERDICT: PASS
Basis: F1 remains resolved; F2a/F2b now satisfy the requested concrete manual evidence and honest claim boundaries. No open findings remain within this review's scope.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-19T01:45:39Z
task: RELAY-gh1963-final-qa
reviewer: codex
status: Approved
reviewed-head: 61dc8a60f86c1bb2ca04395faae76b44e270b0e0
added-range: 27464+4089
added-sha256: 288bdf7450bd152449fcedcfe125ec4e9c17f18e404db146ec4686b08be15c96
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
