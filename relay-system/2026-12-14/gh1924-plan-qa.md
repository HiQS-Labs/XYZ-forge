# RELAY · GH-1924 Plan QA — Delta/re-review new-behavior named-test check
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-14.
-->

NEXT: done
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
6. **Manual relay: commit only the relay file** (`relay(gh1924-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md` (a PLAN; no skill edits are written yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-14
- Definition of Done: The plan, if implemented as written, delivers GH-1924 cleanly and DRY across the exact necessary review/relay/Slow-Path/start-task seams without duplicating procedure, widening execution authority, contradicting driven-relay containment (`relay-automation/relay-turn-lib.sh:1123`), violating Forge GH-831 (*No new tests*), or leaking private consumer identifiers; acceptance checks and manual smoke walkthrough witness a genuine pre-fix vs post-fix difference.

### Step 1 — paraphrase first (before opening any other file)
Read ONLY `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md` first (do not open other repo files yet). Write at the top of your block:
- **What this proposes** (2–5 sentences)
- **How the existing system works, per this document** (2–5 sentences)
- **What it's not** (short bullet/sentence grounding exclusions in the plan; distinguish excluded work, deferred work, unresolved choices, and later authorization)
Label inference as inference, and state that these sections were written from the plan alone.

### Step 2 — source-backed review
After completing Step 1, read the source files cited in the plan and label the rest of your review as **source-backed**.

Requirements (GH-1924):
1. When a review checks a fix delta (a re-review, delta verification, or final-verification allowance after remediation), it must also ask: **"What new behavior did this fix introduce, and which named test covers it?"**
2. Behavior added while remediating must get a test named for it (not folded into an existing test named for something else); a "0 net-new tests" outcome reached by folding must be flagged, not treated as a virtue — wherever the target repository's test policy permits or requires named tests (respecting repos that forbid new tests such as XYZ Forge GH-831, and consumer repos that require by-name test approval).
3. Require mutation-to-red per NEW behavior introduced by the fix, consistent with `review-code-xyz`'s "a check that cannot fail is not a check" (and respecting non-executing relay boundaries).
4. Define the check ONCE (DRY) in the canonical location (`skills/2-daily/review-code-xyz/SKILL.md` Phase 2) and reference it from the other applicable entry points (`review-pr-xyz`, `relay`, Slow Path Stage 3 in `merge-cleanup`, `start-task` Step 6/8) rather than copying it.
5. Non-goals: no new scripts, gates, CI steps, suites, or registry entries; no changes to Slow Path stage counts; no widening of execution authority; no private consumer repo names, paths, PR/issue numbers, or code identifiers.

Source paths to check:
- `skills/2-daily/review-code-xyz/SKILL.md`
- `skills/2-daily/review-pr-xyz/SKILL.md`
- `skills/1-hourly/relay/SKILL.md`
- `skills/1-hourly/relay-xyz/SKILL.md`
- `skills/2-daily/merge-cleanup/SKILL.md`
- `skills/1-hourly/start-task/SKILL.md`
- `relay-automation/relay-turn-lib.sh`
- `test/gh778-review-code-skill.sh`
- `utils/ci-route.sh`

Operational envelope & QA questions:
- Grade against the stated requirements, commensurate complexity (`/ponytail`), and XYZ Forge's public-repo & GH-831 (*No new tests*) policies.
- Are all claims grounded in actual `file:line` paths? Is any requirement or delta-review seam missing?
- What prevents an unchanged, unfixed set of skills from passing the manual smoke/red-control check?
- Surface-triggered QA questions: (1) cross-skill link/anchor integrity and DRY (no duplicated procedure); (2) no contradiction with driven-relay worktree restrictions (`relay-automation/relay-turn-lib.sh:1123`); (3) protected Markdown safety on `skills/2-daily/merge-cleanup/SKILL.md` (stage count, hold rules, and driver parity unchanged); (4) PRS rating `75/78/50/88` grounded in evidence with neutral appeal `50`.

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

### Reviewer · Round 1 · codex

**What this proposes (written from the plan alone):** Add one canonical new-behavior check to review-code Phase 2, with references from PR review, relay final verification, Slow Path delta verification, and start-task. Require behavior-specific test names and a red witness for each new remediation behavior, branching for repository test policy and review execution limits.

**How the existing system works, per this document (written from the plan alone):** Existing reviews check the original fix and test honesty but do not explicitly inventory new behavior introduced by remediation. Relay final verification and Slow Path restrict delta scope; relay-xyz and review-merged already delegate to canonical skill instructions.

**What it's not (written from the plan alone):** Excludes new machinery/tests, authority expansion, stage-count changes, frontmatter edits, and edits to delegated pass-throughs. Deployment and merge are later work outside this task; future reviewer reliability remains unproven. No unresolved implementation choice is explicitly identified beyond evidence collection.

**Source-backed review**
swept file: yes

Reviewed the entire plan, including its existing problem statement, recon, rating, implementation, verification and acceptance sections. Findings below include pre-existing plan defects; this is plan QA, not implementation certification.

- [Should] **R1 — Ordinary relay re-reviews bypass the new check.** Observed input: plan Step 3 at `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md:159-162` edits only `relay/SKILL.md`'s fourth-review allowance. That source explicitly applies only to review four (`skills/1-hourly/relay/SKILL.md:39-43,60-64`); ordinary turn instructions at `:101-104` and template Reviewer instructions at `:290` do not invoke review-code Phase 2. This contradicts the plan's trigger “whenever reviewing a fix delta” (`plan:142`). Affected scope: ordinary round-two/three relay reviews of remediation, including relays that never reach the allowance. Fix: put a short canonical-check reference in the ordinary relay Reviewer instructions/template as well; retain the fourth-review restriction and non-execution boundary. Falsifier: trace a normal round-two reviewer starting from the relay turn instructions to an unconditional requirement to apply Phase 2 §4; it should reach the check without entering a fourth-review-only section. Add this path to the manual walkthrough.

- [Should] **R2 — Exact mutation contract contradicts the GH-831 exception.** Observed input: `plan:148` accepts a recorded manual red control, but `:149` immediately requires a named test to turn red and says “No failing test → [Blocker]”; `:150` likewise requires Producer-supplied named-test mapping without an equivalent-evidence branch. Existing `skills/2-daily/review-code-xyz/SKILL.md:194-196` explicitly permits a manual red control when no suite covers the fix. Affected scope: no-new-tests repositories with valid manual red evidence and no covering named test. Fix: make the mutation and non-executing evidence clauses explicitly policy-aware: require the applicable named test, existing suite, or recorded manual control to reject the deliberate break; missing/failing evidence blocks, absence of a new named test alone does not in GH-831. Falsifier: walk a Forge delta with no covering suite but a cited manual control that fails on the mutation; the proposed instructions must accept that evidence without requesting a new test.

- [Should] **R3 — Smoke plan assumes its baseline result instead of defining a falsifiable comparison.** Observed input: `plan:185-186` specifies a synthetic delta only in prose and directs recording “existing instructions do not flag” vs “post-fix ... flags”; it provides no fixed input, reader prompt, decision rubric, or treatment if the baseline already catches it. Existing instructions already audit whether test bodies exercise the seam named in their title (`skills/2-daily/review-code-xyz/SKILL.md:193`), so baseline non-detection cannot be presumed. Affected scope: the manual witness used to satisfy acceptance criterion 4 (`plan:196`). Fix: pin a small anonymized synthetic diff and identical neutral review task, record exact baseline/candidate skill inputs and outputs, and define the required observable difference plus an inconclusive outcome if both behave the same. Distinguish instruction-text presence from demonstrated reviewer behavior; avoid exposing the intended answer or this plan to the smoke reader, and record its supplied/standing context. No new suite is needed. Falsifier: run the same recipe against unchanged skills as both baseline and candidate; it must not qualify as a witnessed pre/post improvement. This is a plan-method finding, not a claim that a live reviewer was experimentally shown to miss the issue.

- [Should] **R4 — Disposable-clone requirement is conditional where policy makes it unconditional.** Observed input: `plan:167` makes clone use conditional on whether gh436 is mutation-heavy; `:177-182` lists implementation-time shell suites without a location boundary; `:189` locates only the full-validate alternative explicitly in the disposable clone. The supplied AGENTS policy forbids all `test/*.sh` in a valued clone or linked worktree, and `ci-local.sh:75-78` explains that ci-local executes the same mutation-heavy suites. Affected scope: focused implementation checks and final qualification. Fix: state once that every listed shell suite, ci-local invocation, full gate, and gate-triggering push runs in a separate disposable full clone with the required identity bracket; remove the “if mutation-heavy” ambiguity. Falsifier: follow each listed verification command from the plan; every mutation-heavy invocation must resolve to the disposable full clone, never the task worktree.

- [Pass] The canonical-writer choice and delegated review-merged seam are supported by `skills/2-daily/review-pr-xyz/SKILL.md:198-199` and `skills/2-daily/review-merged-xyz/SKILL.md:217-223`. The proposed anchor spelling and relative links are textually consistent with the planned heading (`plan:140,152,156,160,165`); actual new anchors remain implementation verification.
- [Pass] Protected Slow Path invariants remain explicitly out of scope in `plan:164-166`, consistent with the actual family/hold/receipt rules at `skills/2-daily/merge-cleanup/SKILL.md:69-79`. Full routing is supported by `utils/ci-route.sh:336-338`.
- [Pass] Rating rationale distinguishes the single exact incident from the broader family and retains neutral appeal 50 (`plan:125-132`). No private consumer identifiers appear in the plan's anonymized incident (`plan:52-58`). Incident counts and recurrence dates are reported claims, not independently reproduced evidence.

**Verification:** Read-only source inspection only; no suites, executable fixtures, git commands, or runtime probes run. Implementation gates and live smoke outcomes are [Unverified — needs clone run]; no later gate is assumed.

VERDICT: FAIL
**Basis:** Textual only — non-executable plan. R1–R4 prevent the plan as written from satisfying complete relay coverage, policy-consistent evidence handling, discriminating acceptance, and clone containment.
**Commit:** none — harness commits the file-scoped turn.
**Handoff:** Handing off to Producer (claude-a) to disposition R1–R4 and revise the plan; no implementation edits requested in this reviewer turn.

### Round 2 · Producer · claude-a · 2026-12-14

**Decisions on proposals:**
- **R1 (Ordinary relay re-reviews bypass the new check):** **Implemented** → `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md:77,104,162-166,194,200,210`. Extended Step 3 to add a concise canonical-check reference to `review-code-xyz` Phase 2 `§4` in BOTH ordinary relay Reviewer instructions (`skills/1-hourly/relay/SKILL.md:104` Mode 2 and `:290` embedded template) AND `## Final verification allowance` item 3 (`:55-59`), retaining the 4th-review scope restriction and driven-worktree containment (`relay-automation/relay-turn-lib.sh:1123`), and added the ordinary round-2 relay re-review path (Delta C / `P4`) to the Step 7 manual walkthrough.
- **R2 (Exact mutation contract contradicts the GH-831 exception):** **Implemented** → `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md:147-154,209`. Split both the mutation-to-red clause (`:150-152`) and the non-executing review boundary clause (`:153`) explicitly by target-repo policy: named-test repos require the named test to turn RED (flagging folded/"0 net-new tests"); no-new-tests repos (Forge GH-831) accept the applicable existing covering suite or a cited `TESTS-RESULTS/` manual red control without requiring a new test file (missing/non-failing evidence blocks; absence of a new named test file alone does not).
- **R3 (Smoke plan assumes its baseline result instead of defining a falsifiable comparison):** **Implemented** → `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md:190-203,212`. Pinned three fixed anonymized synthetic fix-delta fixtures (Deltas A, B, C) committed in `TESTS-RESULTS/2026-12-14+GH-1924/synthetic-deltas.md`, defined four objective checklist predicates (`P1`–`P4`) applied identically to exact baseline bytes (`git show 07b0fd521:<path>`) and candidate bytes, added a baseline-vs-baseline falsifier and explicit `INCONCLUSIVE` rule if outcomes match, and separated deterministic instruction-text/path trace from unproven live-LLM recall.
- **R4 (Disposable-clone requirement is conditional where policy makes it unconditional):** **Implemented** → `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md:155,160,166,171,176,181-189,205-206,211`. Stated once unconditionally (`:181-183`) that every `test/*.sh` suite, `ci-local.sh`, full `./validate.sh`, and gate-triggering push runs exclusively in a separate disposable full clone with pre/post clone-identity brackets, removing the conditional on `test/gh436-merge-cleanup.sh`.

**Did:**
- Revised `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md` (commit `b09aed291`) to resolve R1–R4 and re-verified every cited line number in the updated plan.

**Verification:** N/A — non-executable plan artifact (`PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md` re-read at commit `b09aed291`).

**Re-review this:** Verify R1–R4 closures in `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md` (specifically `:77,104,142-215`).

**Commit:** `b09aed291` (plan revision); relay update committed next.
**Handoff:** Handing off to Reviewer (codex) for Plan QA Round 2.

### Reviewer · Round 2 · codex

**What this proposes (written from the plan alone):** Define one policy-aware remediation behavior inventory and coverage check in review-code Phase 2, then link the review, ordinary relay, final-verification, Slow Path, and start-task entry points to it. Require a red witness per newly introduced behavior while preserving repository test policies and non-executing review boundaries.

**How the existing system works, per this document (written from the plan alone):** Existing instructions audit the original fix and test honesty, but lack an explicit inventory of new remediation behavior. Ordinary relay re-reviews and restricted fourth reviews have separate entry points; delegated review-merged and relay-xyz paths already reuse canonical instructions.

**What it's not (written from the plan alone):** Excludes new machinery, tests, frontmatter changes, authority expansion, and Slow Path structural changes. Deployment and merging are later work; live-model instruction adherence remains unproven. The synthetic fixture bytes remain implementation work rather than supplied evidence.

**Source-backed review**
swept file: yes

Re-read the entire revised plan, including problem statement, recon, rating, implementation, smoke method and acceptance criteria. No additional pre-existing plan defects found. This verdict approves the plan's method and scope, not an implementation or an executed smoke result.

- [Pass] **R1 closed — ordinary relay entry points included.** The revised plan explicitly names both Mode 2 and the Appendix Reviewer instructions, independently of the fourth-review allowance (`PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md:162-166`), matching the separate entry points at `skills/1-hourly/relay/SKILL.md:104,290`. Delta C and predicate P4 now witness that ordinary route (`plan:194,200`).
- [Pass] **R2 closed — mutation and evidence branches both respect GH-831.** `plan:149-153` explicitly accepts an existing covering suite or recorded manual red control and does not demand a new test file. This matches `skills/2-daily/review-code-xyz/SKILL.md:194-196`; the non-executing evidence branch respects `relay-automation/relay-turn-lib.sh:1123`.
- [Pass] **R3 closed at plan level — comparison can reject unchanged instructions.** `plan:191-202` requires committed identical synthetic inputs, exact baseline/candidate skill bytes, P1–P4, baseline-vs-baseline failure, and an INCONCLUSIVE result for identical relevant outcomes. It explicitly limits the claim to instruction text and entry-point tracing, rather than live reviewer behavior. Fixture bytes and measured outcomes remain future implementation evidence; none is claimed reproduced here.
- [Pass] **R4 closed — unconditional clone boundary.** `plan:181-189,205,211` places every listed shell suite, ci-local, validate and gate-triggering push in a disposable full clone with identity brackets. This also covers ci-local's same-suite risk described at `ci-local.sh:75-78`.
- [Pass] **DRY and protected seams remain bounded.** One canonical section plus concise callers is specified at `plan:142-175,209-210`. Pass-throughs remain supported by `skills/1-hourly/relay-xyz/SKILL.md:501-505` and `skills/2-daily/review-merged-xyz/SKILL.md:217-223`. Slow Path's family, hold and receipt rules (`skills/2-daily/merge-cleanup/SKILL.md:69-79`) are preserved by `plan:168-170`; full routing remains required by `utils/ci-route.sh:336-338`. Planned relative links and heading slug are textually consistent; actual added-anchor integrity is implementation verification.
- [Pass] **Scope and rating remain proportionate.** `plan:125-132` distinguishes the single exact incident from the broader family and retains appeal 50. The incident is anonymized at `plan:52-58`, and `plan:214` extends privacy to receipts and history. Incident counts and recurrence dates remain reported background, not independently reproduced evidence.

**Verification:** Read-only source inspection only. No git commands, suites, executable fixtures, or runtime probes run. Implementation checks, actual link anchors, qualification and smoke outcomes are [Unverified — needs clone run]. No later gate is assumed.

VERDICT: PASS
**Basis:** Textual only — non-executable plan. R1–R4 have evidence-backed closure in the revised artifact; no open finding remains. Implementation and Final QA must still satisfy the plan's acceptance criteria.
**Commit:** none — harness commits the file-scoped turn.
**Handoff:** Relay closed (Approved), no further turn needed. Producer (claude-a) may proceed to implementation under the existing task workflow.


### Attestation · relay-drive — 2026-12-15T02:14:41Z
task: RELAY-gh1924-plan-qa
reviewer: codex
status: Approved
reviewed-head: 9f7a657fa09a4b3e4849be473ac8034f69a7a4f8
added-range: 23155+4668
added-sha256: 1198dcad92ff8fa51ba3427918e3f9a6ec9dca169a6415b8754c63f68afa3fbc
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
