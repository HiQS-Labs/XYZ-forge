---
name: review-code-xyz
description: >-
  Meticulous local code review ladder (uncommitted changes, a branch, or files) using /recon and
  /debug-mantra to test each fix and feature against live ground truth, then /workhorse and
  /unstuck to resolve reversible issues without stopping for operator permission. Supports --super
  for staged 4-family clean-room primary + split focused/blind consult review. Reviewing a GitHub
  PR? Use review-pr-xyz (validates the PR's claims first, report-only). Flat multi-model panel?
  Use review-xyz.
metadata:
  argument-hint: "[diff, branch, or file] [--deep | --super] [--no-docker]"
---

# /review-code-xyz — Meticulous Ground-Truth Local Code Review Ladder

`/review-code-xyz` is an empirical code review discipline that treats every proposed change as a
claim requiring firsthand verification. Rather than passively reading a diff and commenting
on style or plausible appearance, `/review-code-xyz` actively maps the system's blast radius, tests
fixes and features against live execution, and uses autonomous problem-resolution ladders to drive
forward movement.

**Which review skill:** local diff or branch → this skill. A GitHub PR →
[`review-pr-xyz`](../review-pr-xyz/SKILL.md), which validates the PR's claims first, reuses this
skill's Phase 1, 2 and 4 definitions, and only reports (it never pushes fixes). Code that has
already merged (one PR or a batch) → [`review-merged-xyz`](../review-merged-xyz/SKILL.md). A multi-model
reviewer panel → [`review-xyz`](../review-xyz/SKILL.md).

It coordinates four specialized disciplines into a cohesive review workflow:
1. **[`/recon`](../../1-hourly/recon/SKILL.md)**: Seam and blast-radius mapping across callers, data
   flows, public contracts, and operational failure paths before forming an opinion.
2. **[`/debug-mantra`](../../1-hourly/debug-mantra/SKILL.md)**: Meticulous ground-truth testing.
   Falsifies symptom-fix patches, executes mutation tests to watch assertions go red, and verifies
   feature acceptance criteria with negative controls and measured evidence.
3. **[`/workhorse`](../workhorse/SKILL.md)**: Governed defect resolution ladder. Triages review
   findings into an atomic priority queue (`[Blocker]`, `[Should]`, `[Nit]`, `[Pass]`) and enforces
   least-mechanism architecture ([`/ponytail`](../../1-hourly/ponytail/SKILL.md)), governance compliance,
   and preservation invariants.
4. **[`/unstuck`](../../1-hourly/unstuck/SKILL.md)**: Autonomous forward movement and anti-hesitation
   engine. Classifies adaptations on the Reversibility Scale (`Easy` vs `Costly` vs `One-way door`):
   **autonomously adapts and tests `Easy` reversible pivots without stopping to prompt the operator**,
   freezes cogs, and applies foundational unblocking moves.

---

## Recite this — verbatim, as the first thing in your first response

> **Review-Code Discipline:**
> 1. **Ingest target & map blast radius (Phase 1 /recon).** Ingest the local diff or branch, map callers, state mutations, contracts, failure paths, and audit adherence to centralized helpers and zero parallel subsystems (DRY).
> 2. **Meticulously test fixes & features (Phase 2 /debug-mantra).** Test every fix against root cause (falsify symptom patches; mutate guards to watch them fail) and verify feature acceptance criteria with measured ground truth and negative controls.
> 3. **Autonomous resolution & anti-hesitation (Phase 3 /workhorse + /unstuck).** If pivots or adaptations are needed, classify reversibility (`Easy`/`Costly`/`One-way door`): autonomously adapt and test `Easy` changes without operator round-trips; freeze cogs and execute foundational unblocking moves.
> 4. **Grade & synthesize verified findings (Phase 4).** Categorize findings (`[Blocker]`, `[Should]`, `[Nit]`, `[Pass]`) with exact `file:line` citations, emit the actionable checklist, and deliver the verdict twice: post the report to the GitHub PR/issue via `gh` **and** render it on-screen with the verified comment URL. Never one without the other.
>
> **Overall Goal:** Every fix and feature verified against live behavior rather than plausible appearance, with reversible issues resolved autonomously and review conclusions grounded in runnable proof.

Then begin work. When `/review-code-xyz` is the active orchestrating skill, this recital
precedes subordinate skill invocations; subordinate skills ([`/recon`](../../1-hourly/recon/SKILL.md),
[`/debug-mantra`](../../1-hourly/debug-mantra/SKILL.md), etc.) are then loaded for their mechanics
without conflicting recitals.

---

## The 5-Phase Review Ladder

```text
Phase 0: Target Intake & Scope Resolution  ──► Local diff, branch or files; isolate refs & context (PRs → review-pr-xyz)
                 │
                 ▼
Phase 1: Seam & Blast Radius Recon (/recon)──► Map callers (Lane A), state (Lane B), contracts (Lane C), tests (Lane D), DRY (Lane E)
                 │
                 ▼
Phase 2: Meticulous Ground-Truth Testing   ──► Fixes: Repro -> trace fail path -> mutate-to-red (falsify)
         (/debug-mantra)                   ──► Features: Measured ground truth -> falsify criteria -> negative controls
                 │
                 ▼
Phase 3: Autonomous Pivot & Resolution     ──► Classify reversibility: Easy (autonomous forward move) vs Costly vs One-way
         (/workhorse + /unstuck)           ──► Self-invoke /unstuck on hesitation tripwires; apply /ponytail root-cause fix
                 │
                 ▼
Phase 4: Graded Findings & PR Actionability──► [Blocker] / [Should] / [Nit] / [Pass] with mandatory file:line citations;
                                               report posted to the GH PR/issue AND rendered on-screen with the verified comment URL
```

---

## Phase 0: Target Intake & Scope Resolution

Resolve the exact target under review: uncommitted working tree changes, staged diffs, branch diffs
against upstream, or targeted files.
```bash
# Review uncommitted changes against HEAD
git diff HEAD

# Review current branch against development baseline
git diff origin/development...HEAD

# Stat changes to size the review blast radius
git diff --stat origin/development...HEAD
```

**Asked to review a GitHub PR?** Stop and hand off to [`review-pr-xyz`](../review-pr-xyz/SKILL.md).
PR review lives there because it adds a claim-validation phase this ladder does not run, and it is
report-only. Pass the caller's flags, `--no-docker` included, through unchanged.

**Scope Invariant:**
- Identify the base: the branch should target the active WIP branch (`development`), not `main` (per orchestrator rails).
- Size the diff: a targeted bug fix should typically be focused (< 500 lines); large architectural diffs require all 5 recon lanes.

---

## Phase 1: Seam & Blast Radius Recon ([`/recon`](../../1-hourly/recon/SKILL.md))

A diff read in isolation is plausible fiction. Code review requires knowing what callers, state,
contracts, and failure modes are touched by the modification.

Run the five recon lanes across the touched symbols:

| Lane | Focus | Review Inquiry & Verification |
|---|---|---|
| **Lane A. Entry & Call Paths** | Callers & Dispatch | Trace callers of all modified functions. Did call signatures, parameter defaults, or return types change? Are callers in other modules updated? Check CLI shims, hook registries, plugin dispatch, and event handlers. For a changed CSS selector, global hook or filter, the callers are everything it matches, including existing records that never opted in; compare one of those before and after (`[Should]` if it changes unannounced). |
| **Lane B. State & Data Flow** | Readers & Writers | What state is mutated? Verify the single-writer invariant. Are SQLite locks, file descriptors, transactions, or cache layers handled? Does this introduce competing write paths or dirty reads? On surfaces touching locks, DB reads, external I/O, or cache invalidation, check for **TOCTOU interleaving** across lock release / state read / external call boundaries (reproduce via a small throwaway interleaving probe in a disposable clone). **Step N+1:** verify whether an active reader, background reconciler, or UI consumer exists for any state or status being written. |
| **Lane C. Contracts & Boundaries** | APIs & Protocols | Do changes alter public APIs, CLI flags, JSON schemas, environment variables, or error codes? Check consumers across sibling modules or external repositories, verify **sibling-endpoint guard parity** across related routes/commands (auth, tenant, rate-limit, idempotency guards), and flag **substring/mock-only tests of external dialects or runtimes** (SQL/DDL, browser, CLI) that never validate against a real parser or runtime. **Step N+1:** verify whether arguments passed into engines/solvers act as constraints or generators to prevent entity duplication. |
| **Lane D. Build, Failure & Tests** | Errors & Coverage | How does this code fail? Trace timeouts, process exits, broken pipes, signal handling (`SIGINT`/`SIGTERM`), and missing input files. What existing test suites cover this seam? **Step N+1:** simulate temporal retry and lease recovery on failure to prevent infinite stuck retry loops. |
| **Lane E. Centralized Helpers & DRY** | Helpers & Anti-Reinvention | Does this change reinvent functionality that already exists in centralized helpers (e.g. `utils/py/`, canonical CLI shims, standard libraries) or duplicate **native framework/runtime capabilities** of the repo's installed framework or runtime? Does it construct a parallel subsystem instead of extending existing modules (violating `GUIDING-PRINCIPLES.md` North Star)? Check for copy-pasted blocks or duplicate helper definitions across the diff. |

### Lane E: Centralized Helpers & Anti-Redundancy (DRY) Audit

The North Star (`GUIDING-PRINCIPLES.md`) requires: *durable, reversible, DRY; extend what exists rather than forking a parallel system.*
A diff that works but reinvents existing wheels introduces long-term tech debt, bugs, performance overhead, and maintenance drag.

Reviewers must audit three anti-redundancy checks:
1. **Centralized Helper Adherence:**
   - Did the diff implement custom logic (e.g. subprocess execution, lock management, path/root resolution, JSON parsing, git mutation guards, or date formatting) where a canonical helper already exists in `utils/py/`, `src/`, or shared runtime modules, or add a custom wrapper layer duplicating **native framework/runtime capabilities** already provided by the repo's installed framework or runtime?
   - Bypassing an established helper or native framework capability in favor of an ad-hoc inline layer is a `[Blocker]`.
2. **Parallel Subsystem / Reinvention Trap:**
   - Does the change build parallel shadow machinery instead of extending established subsystems (e.g. custom telemetry logging instead of `.tick` events, custom runner loops instead of the existing driver)?
   - Standing up a parallel subsystem is an architectural violation and a mandatory `[Blocker]`.
3. **Intra-Diff & Cross-Module Duplication (DRY):**
   - Are there duplicated helper functions or copy-pasted logic across multiple files in the PR?
   - Code duplication that can be extracted cleanly into an existing shared utility is a `[Should]`.

### Step N+1 Downstream Verification

Code review must never stop at the local mutation site. Reviewing only lines changed inside the diff is the primary source of plausible-sounding approval on broken architecture: approving `status = SENDING` without checking whether a background polling worker actually selects and advances it, approving an unhandled `raise` without checking whether a distributed lease manager enters an infinite recovery retry loop, or approving passing arguments into a solver without checking whether the callee treats them as constraints or generators.

Reviewers must enforce the Step N+1 verification invariants defined in [`recon`](../../1-hourly/recon/SKILL.md#step-35--step-n1-downstream-verification-default-vs-deep):

#### 1. Invariant Review Classification (Mandatory on Every Seam)
Reviewers must trace past transparent delegation (forwarding helpers, retry decorators) to the first logical downstream boundary:
- **Consumer Behavior & Progress (Lane B):** Verify at `file:line` that deployed consumers not only exist, but actually select the newly written state/value and advance it toward a terminal state or bounded timeout/recovery path (a UI badge or display-only reader alone does not prove progress). Introducing a stranded or unadvancing non-terminal state without a progress owner is a `[Blocker]`. Justified terminal/audit-only writes must be noted as such.
- **The Retry Hop (Lane D):** Verify at `file:line` how the enclosing caller and temporal retry mechanism behave when an exception is raised or claim held. Introducing an infinite stuck retry loop (e.g. continuous unresolvable retries without backoff/dead-letter) is a `[Blocker]`.
- **Parameter Role Contract (Lane C):** Verify at `file:line` whether arguments passed into existing engines/solvers act as constraints (filtering) or generators (creating candidates). Passing entities under the assumption of constraint when the callee acts as a generator creates duplicate entities and is a `[Blocker]`.
- **Rollout Coexistence & Rollback (Lane C):** When persisted formats, status values, or external contracts change, verify backward/forward coexistence across versions and rollback feasibility per SWE migration policy, including **warm-state deploy, IAM, and service-account upgrade transitions** (existing rows, live traffic, and live SA bindings during rollout, not only fresh-install assumptions). Introducing breaking schema/state or deploy-identity transitions without a stated coexistence or rollback boundary is a `[Blocker]`. When the diff removes or renames a user-facing control, command, flag or endpoint, search the README and runbooks for procedures that use it: a backup, rollback or recovery step left without a working replacement is a `[Blocker]`; other stale instructions are a `[Should]`. Also compare affected user-visible capabilities at base and head: flag a control, action or handler that is removed, disabled, disconnected or newly unreachable, including handler source left with no entry path, and name the lost entry path. Grade `[Should]` by default, higher when demonstrated impact or authorization warrants.

#### 2. Deep Mode Review (`/review-code-xyz --deep`)
When review is invoked with `--deep` or for complex cross-service architectural changes, expand review to transitive call chains ($N+2, N+3$), programmatic dataset validation (e.g. running verification scripts over JSON/CSV catalogs), and distributed failure matrices (worker crash / clock skew). Reserve deep mode for broader transitive analysis, not for finishing an ordinary check hidden behind one wrapper.

For high-scrutiny changes that require multi-stage, 4-family independent review (clean-room Primary
plus split Focused/Blind consults), invoke `--super` — see
[Super Mode: Staged 4-Family Review](#super-mode-staged-4-family-review).

**Evidence Standard:**
- Every consumer, caller, and callee cited in the review must exist at `file:line`.
- Anything unread, unverified, or cut off by budget is recorded under **Unknowns**, never assumed safe.

---

## Phase 2: Meticulous Ground-Truth Testing ([`/debug-mantra`](../../1-hourly/debug-mantra/SKILL.md))

Verified beats plausible. Reviewers must not merely read code; they must test the behavior of
fixes and features against live reality.

**Harness fidelity (fixes and features).** When the changed path runs inside a host the diff does not
control (CMS plugin or theme, iframe, browser extension) or ships untranspiled browser syntax, name
the relevant conditions your harness left out, such as host CSS and scripts, response headers, submit
hooks or the oldest supported browser. Read the host's source where available and test one hostile
condition (e.g. `html, body { height: 100% }`). For hostile input, try nested markup such as `<svg><style>`; a parser-level pass does not prove browser execution or visual QA. Breaking a stated browser support floor is a
`[Blocker]`; with no stated floor, name the versions known to be lost as a `[Should]`. Anything you
could not check is an Unknown, not a `[Pass]`.

### 1. Testing Fixes (Root Cause vs. Symptom-Fix Trap)

When reviewing a bug fix, apply the four debug mantras rigorously:

1. **Mantra 1 — Reproduce reliably:**
   - Verify there is an automated regression test reproducing the original defect.
   - If the regression test is missing, write one or require it before approving, unless the repo
     forbids new tests (XYZ-forge: `AGENTS.md` *No new tests*, GH-831). There, require the existing suite that
     covers it, or a recorded manual repro.
2. **Mantra 2 — Trace the fail path:**
   - Trace from the crash or incorrect output back to the root cause origin.
   - **The Symptom-Fix Trap:** Actively scrutinize whether the fix merely patches symptoms at the
     crash site (e.g. adding `try/except: pass`, defaulting a `None`, coercing types, adding loose
     regexes, or using `|| true`) while leaving the corrupt state producer intact upstream.
     *The crash site is where the invariant was checked; the bug is where it was broken.*
     A fix that masks the crash without preventing the bad state is a `[Blocker]`.
3. **Mantra 3 — Falsify the fix (The Mutation Test):**
   - **"A check that cannot fail is not a check."**
   - Mutate the fix in a disposable environment:
     - Invert the condition (`if not valid` → `if valid`).
     - Comment out the guard or remove the correction.
     - Transpose arguments or return dummy values.
   - Run the test suite: **Did the test turn RED?**
   - If the test still passes when the fix is broken, the test is decorative and reports confidence
     it never earned. This is a mandatory `[Blocker]`.
   - **Bounded Mutation Scope (3–5 high-leverage mutations):** Focus mutations on (1) the core fix/refusal branch, (2) any touched lock or safety guard, and (3) any touched wiring/lifespan registration — bounded to 3–5 surgical mutations rather than exhaustive fuzzing.
   - **Test-Honesty Body Audit (mandatory):** Inspect the body of every new or changed test to confirm it exercises the real seam named in its title rather than mocking or stubbing away the behavior under test; a mocked-out test body is a `[Blocker]`.
   - In a repo that forbids new tests (XYZ-forge: `AGENTS.md` *No new tests*, GH-831), where no existing suite
     covers the fix, a manual red control recorded under `TESTS-RESULTS/` satisfies this mantra. It mutates
     the fix and records the failing result.
4. **Mantra 4 — Cross-reference breadcrumbs & Historical-Invariant Test-Inversion Check:**
   - Walk recent `CHANGELOG.md` entries and git history. Does this fix repeat a previously failed
     pattern or reopen a settled architectural decision?
   - Inspect every modified, weakened, or deleted existing test in the diff: silently inverting or weakening a previously asserted historical invariant without explicit issue/requirement authorization is a `[Blocker]`.

### 2. Testing Features (Acceptance Criteria & Boundary Invariants)

When reviewing a new feature or enhancement:

1. **Measured Ground Truth at Review Time:**
   - Execute the feature's entry points directly. Do not rely on claimed execution logs.
   - Verify outputs, return codes, and side-effects match specifications.
2. **Falsify Acceptance Criteria:**
   - **"An empty input passes every check."** Verify that empty strings, missing files, or zero-byte
     inputs fail loudly rather than passing vacuously through unhandled command substitutions or
     permissive wildcards.
   - Size-check extracted artifacts before asserting correctness over them.
3. **Negative Controls & Boundary Stress:**
   - Test invalid CLI arguments, malformed configuration files, and nonexistent paths.
   - Test concurrency and lock contention (e.g. parallel runs of `./validate.sh` or concurrent database access).
   - Test idempotency and **multi-invocation resume-key stability**: does running the feature twice in succession produce identical, safe results without duplicate records or side effects, and do time- or state-derived resume keys, cursors, and watermarks stay deterministic across sequential invocations rather than resetting on wall-clock timestamps?
   - **Same-session clock advancement:** for time, expiry or scheduling logic, observe the decision, move the
     clock across the boundary *without recreating the owning context*, and observe it again; a stale result
     is a finding (async races: §3).
   - **Populated dependent rows:** for a destructive relational path, rollback or FK-constrained delete,
     exercise the reviewed operation with representative dependent rows on a real engine when one is
     authorized and available; otherwise record it under **Unknowns**. This bullet does not by itself
     start a container: default-on probes are `--super` only ([Super Mode §5](#5-default-on-local-db-probes-stage-1-and-stage-3)),
     under the [Container Safety Rail](#container-safety-rail).

### 3. Asynchronous Callbacks That Mutate State

When the diff touches a state-mutating asynchronous callback or its owner's lifecycle, probe
the callback's lifetime: start the operation, delay its response, replace the owning context,
then deliver the original callback. Verify the obsolete response cannot mutate the replacement,
**even when business identifiers match**.
Also retain a valid same-owner completion case; closing a view is not necessarily replacing its
owner. Inspect the actual callback capture and delivery when generated or registered wiring is
involved: a direct handler call alone does not prove that wiring carries the required identity.

Record which transitions ran through real entry points/runtime and which were modeled. If a busy
lock prevents replacement, record that result; do not silently clear the lock to make the sequence
possible. A separate probe may model lock release or bypass a guard, but must disclose that step
and qualify its result as handler-level evidence. It does not establish an ordinary browser/user
path through the full sequence. Keep reachability unverified unless separately demonstrated;
that limit does not erase an observed handler defect. Report the scope and limits under Surface
Checks Triggered and Unknowns. Use the existing isolation and target-repo test policy; this check
does not require a new browser harness or test suite.

### 4. Fix Deltas & Re-Reviews (New-Behavior Coverage)

Whenever reviewing a fix delta — a re-review, delta verification, post-remediation check, ordinary
relay round-2+ re-review, or restricted final-verification round — do not stop at checking whether
the original finding was fixed. Ask:

**"What new behavior did this fix introduce, and which named test covers it?"**

1. **Enumerate new behaviors in the delta:** List every behavior the fix introduced (e.g., a new
   parameter passthrough, validation or refusal branch, adapter forwarding, guard, or fallback — not
   only the original finding's symptom).
2. **Policy-aware named-test coverage & anti-folding rule:**
   - **Repos where test policy permits or requires named tests:** Every new behavior introduced
     during remediation must be covered by a test **named for that behavior**, not folded into an
     existing test named for something else. A **"0 net-new tests"** (or *"0 net-new test
     functions"*) outcome reached by folding assertions for new behavior into unrelated tests is a
     finding (`[Should]`, or `[Blocker]` when it leaves a security/correctness behavior unguarded
     or fails mutation-to-red), **never** treated as a virtue. Where a target repo requires by-name
     approval for new tests, flag the missing named test so the author requests or lists that
     approval rather than folding.
   - **Repos that forbid new tests** (e.g., XYZ-forge: `AGENTS.md` *No new tests*, GH-831): Require
     coverage by the applicable existing covering suite **or** a cited manual red-control check
     recorded under `TESTS-RESULTS/` (consistent with Phase 2 §1 Mantra 3). Absence of a new named
     test file alone is **not** a finding in a no-new-tests repo, and an unauthorized new test file
     remains a `[Should]`.
3. **Policy-aware mutation-to-red per new behavior:** Consistent with *"A check that cannot fail is
   not a check"* (Phase 2 §1 Mantra 3), deliberately break or mutate each new behavior in the
   disposable clone (bounded to the new behaviors added by the delta; if a delta adds more than the
   3–5 per-pass mutation cap in Phase 2 §1 Mantra 3, partition the new behaviors into batches of
   3–5 and run mutation-to-red across each batch until every new behavior is covered, or record
   any deferred behaviors explicitly under **Unknowns**) and verify the policy-appropriate check
   rejects the break:
   - In **named-test repos**: the test named for that behavior turns **RED**. No failing test →
     `[Blocker]`; failure only inside an unrelated test named for something else → flag as folded
     coverage per rule 2 above.
   - In **no-new-tests repos** (GH-831): the applicable existing covering suite or cited manual red
     control rejects the deliberate break. Missing or non-failing evidence → `[Blocker]`; a valid
     manual red control satisfies this check without requiring a new test file.
4. **Policy-aware non-executing review boundary** (e.g., driven relay worktrees under
   `relay-automation/relay-turn-lib.sh` where running suites or executable fixtures is forbidden):
   Do **not** run forbidden suites. Require Producer-supplied evidence for each new behavior
   matching the target repo's test policy (named test + recorded red-control result where named
   tests are permitted/required; existing covering suite or cited `TESTS-RESULTS/` manual red
   control where new tests are forbidden). Flag missing, unverified, or folded coverage — or emit a
   Form 2 `Clone probe:` when runtime verification is required — rather than approving on unverified
   claims.
5. **Reporting & authority boundary:** Record triggered delta checks and per-behavior results under
   **Surface Checks Triggered** (citing this section) and any unverified behaviors under
   **Unknowns**. Uses existing isolation, mutation bounds, and target-repo test policy; adds no new
   test framework or suite and widens no reviewer write or execution authority.

---

## Phase 3: Autonomous Pivot & Resolution Loop ([`/workhorse`](../workhorse/SKILL.md) + [`/unstuck`](../../1-hourly/unstuck/SKILL.md))

When review or ground-truth testing surfaces failures, gaps, or necessary adaptations, the agent
must avoid constant round-trips to the operator for routine adjustments.

### 1. The Reversibility Decision Matrix

Classify every necessary adaptation or pivot on the repository's shared scale:

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                       REVERSIBILITY CLASSIFICATION                          │
├─────────────────┬──────────────────────────────────┬────────────────────────┤
│ Classification  │ Scope & Characteristics          │ Action & Protocol      │
├─────────────────┼──────────────────────────────────┼────────────────────────┤
│ EASY            │ - Local test assertion fixes     │ AUTONOMOUSLY EXECUTE   │
│                 │ - Edge-case input handling       │ - Do NOT ask operator  │
│                 │ - Defensive parameter checks     │ - Implement & test     │
│                 │ - Fixing a typo or broken regex  │ - Record in ledger     │
│                 │ - /ponytail least-mechanism diff │ - Drive forward move   │
│                 │ - Negative tests, if repo allows │                        │
├─────────────────┼──────────────────────────────────┼────────────────────────┤
│ COSTLY          │ - Re-architecting shared schema  │ PREPARE ROLLBACK & ASK │
│                 │ - Breaking public API contracts  │ - Formulate 2 options  │
│                 │ - Introducing new dependencies   │ - Prove rollback path  │
│                 │ - Major coordination changes     │ - Await confirmation   │
├─────────────────┼──────────────────────────────────┼────────────────────────┤
│ ONE-WAY DOOR    │ - External resource deletion     │ HARD STOP & CONFIRM    │
│                 │ - Publishing secrets / tokens    │ - Name permanent loss  │
│                 │ - Destructive database drops     │ - Require operator OK  │
│                 │ - Upstream force-pushes          │                        │
└─────────────────┴──────────────────────────────────┴────────────────────────┘
```

**Autonomous Action Rail:**
If a change is classified **`Easy`** and directly resolves a review blocker or test failure to allow
forward movement, **execute the adaptation immediately**. Do not stop, narrate hesitation, or prompt
the operator for permission. Document the pivot cleanly in the final report.

### 2. The Unstuck Anti-Hesitation Engine ([`/unstuck`](../../1-hourly/unstuck/SKILL.md))

Self-invoke the [`/unstuck`](../../1-hourly/unstuck/SKILL.md) interrupt when encountering any of the
four autonomous tripwires:
1. **Two-Turn No-Milestone Tripwire:** Catching yourself asking "Should I test X?" or "Would you like
   me to review Y?" across two turns without advancing the review. *Stop asking; execute the test.*
2. **Tool Exit Code Inertia:** A test or command fails during review verification (e.g. exit code 1 or 2),
   and the agent halts or asks what to do. *Trace the failure with `/debug-mantra`, apply the `Easy`
   foundational fix, and re-run.*
3. **Passive Narration Detection:** Typing phrases like "Waiting for...", "Now I will see...", or "Let
   me know how to proceed" while an in-flight review is pending. *Freeze the cogs and act.*
4. **False Completion Detection:** About to report "LGTM" or "Approved" when acceptance tests were
   skipped, unmutated, or unverified. *Reject completion until evidence is collected.*

Tripwires 1-3 fire only when no valid wait covers the affected work; a required failed check or false
completion still fires during a wait. Under an owning workflow, any write or dispatch the moves below
select, including an `Easy` adaptation from the Autonomous Action Rail used for this recovery, follows
the owner check in [`/unstuck`](../../1-hourly/unstuck/SKILL.md). The canonical wait check there governs.

**The Five Unstuck Rungs during Review:**
- *Rung 1: Freeze the cogs.* Do not invent new review frameworks, extra wrappers, or meta-analysis.
- *Rung 2: Re-anchor the finish line.* State the observable deliverable: "Verified review report with
  runnable test receipts emitted."
- *Rung 3: Test the blocker.* Is the finding a genuine goal blocker, required correctness/safety,
  or merely polish/cog? (Park polish; queue blockers).
- *Rung 4: Choose one foundational action.* Apply the **No Bandages / No Painkillers Law**: do not
  silence type checks (`@ts-ignore`, `# noqa`), suppress asserts, or bypass gates. Apply the cleanest
  foundational fix.
- *Rung 5: Act once, verify movement, and return control.* Execute the move (after the owner check when
  it writes or dispatches under an owning workflow), check that the milestone advanced, and return
  control through the owning workflow's own recovery path (see `/unstuck` Rung 5).

### 3. The Workhorse Defect Resolution Ladder ([`/workhorse`](../workhorse/SKILL.md))

When the review process requires remediating discovered defects:
- **Rung 0: Triage:** Deconstruct all issues into an atomic priority queue (`[Blocker]` → `[Should]` → `[Nit]`).
- **Rung 1: Ground Truth:** Capture raw repros and trace fail paths.
- **Rung 2: Least Mechanism ([`/ponytail`](../../1-hourly/ponytail/SKILL.md)):** Use the standard library
  first, extend existing modules, and produce the shortest working diff. Zero code sprawl.
- **Rung 3: Governance Gate:** Check compliance with `AGENTS.md`, `SOP.md`, `GUIDING-PRINCIPLES.md`,
  and frozen twin guards (`test/gh308-frozen-twin-guard.sh`).
- **Rung 5: Preservation Gate:** Prove preservation invariants before applying any destructive edit.
- **Rung 6: Semantic Verification:** Re-run test suites and verify observable outputs.

---

## Phase 4: Graded Findings & PR Actionability

Structure review findings into four standard citation-backed categories. Every finding must cite
exact `file:line` or symbol references.

### 1. Finding Categories

- 🛑 **`[Blocker]`**: Correctness defects, regressions, security/credential leaks, data loss hazards,
  untested error states, symptom patches hiding root causes, tests that pass on broken code,
  **reinventing a parallel subsystem when an established canonical mechanism exists (North Star violation),
  bypassing established centralized helpers in favor of ad-hoc implementations, or Step N+1 downstream defects
  (orphaned state machines without active readers/pollers, infinite stuck retry loops on failure, or parameter
  generator/constraint inversions producing duplicate entities).**
  *Requires resolution before merge/approval.*
- ⚠️ **`[Should]`**: Architectural gaps, missing test coverage / negative controls, non-optimal complexity,
  missing error logging, unhandled edge cases, **or non-DRY duplicate logic / redundant utility functions.**
  *Strongly recommended improvements.* In a repo that forbids new tests (XYZ-forge: `AGENTS.md` *No new tests*, GH-831), a
  missing-coverage finding asks for an existing suite or a recorded manual check, and a new test file in
  the diff is itself a `[Should]`.
- 💡 **`[Nit]`**: Style, documentation, variable naming, minor comment cleanups. *Non-blocking suggestions.*
- ✅ **`[Pass]`**: Confirmed correct execution paths with firsthand citations, verified test results,
  and passing mutation checks.

### 2. Structured Review Report Schema

Every `/review-code-xyz` report follows this structure:

```markdown
## 🛡️ Code Review Report: <Target / PR Title>

**Verdict:** `Approved` | `Changes Requested` | `Comment`
**Target:** `<Branch / Commit / PR #>` | **Diff Size:** `N lines (+A / -B)`
**Review Mode:** `Ground-Truth Verified (/recon + /debug-mantra)`

| Category | Count | Status |
|:---|:---:|:---|
| 🛑 `[Blocker]` | 0 | All clear |
| ⚠️ `[Should]`  | 1 | Action recommended |
| 💡 `[Nit]`     | 2 | Optional polish |
| ✅ `[Pass]`    | 8 | Verified firsthand |

---

### 🗺️ Recon Map & Blast Radius
- **Entry Points & Callers:** `src/entry.py:42`, `utils/cli.py:105` (all callers verified).
- **State & Data Invariants:** Single-writer verified; SQLite lock budget respected.
- **Contracts & Boundaries:** Public API backward-compatible; no breaking schema drift.
- **Centralized Helpers & DRY:** Canonical helpers used; zero parallel subsystems or reinvention detected.
- **Step N+1 Downstream Verification:**
  - Consumer Hop: Active reader/poller verified at `src/worker.py:110` (no orphaned state).
  - Retry Hop: Next-cycle recovery verified at `src/scheduler.py:75` (no infinite stuck retry loop).
  - Parameter Role: Verified argument acts as constraint (no entity duplication).
- **Surface Checks Triggered:**

  | Triggering path or seam | Check (`file:line` in Phase 1 or 2) | Evidence, or why unverified |
  |:---|:---|:---|
  | `test/gh123_regression.py` (existing test modified) | `skills/2-daily/review-code-xyz/SKILL.md:208` | Assertion at `:40` weakened; the issue authorizes it (#123) |

---

### 🔬 Meticulous Testing & Verification Evidence
- **Ground Truth Repro:** Verified regression test `test/gh123_regression.py` fails without fix.
- **Mutation Falsification:** Ran 3–5 bounded high-leverage mutations (e.g. core guard at `src/core.py:88`, lock/wiring seam if touched) + Test-Honesty body audit; verified tests went **RED** (exit code 1) and exercise real seams.
- **Negative Controls:** Tested empty input and invalid flags; verified appropriate errors.
- **Probe environment:** `Docker <image:tag>` | `in-process` | `code-read` | `skipped (<reason>)`
- **Reversible Adaptations Executed:** [Detail any `Easy` autonomous fixes applied during review].

---

### 📋 Detailed Findings & Actionable Checklist

#### 🛑 Blockers
- [ ] `src/auth.py:112` — Token comparison uses non-constant-time equality. `[Blocker]`
- [ ] `src/utils.py:45` — Reinvented git lock parsing instead of calling centralized helper `utils/py/rtl.py`. `[Blocker]`

#### ⚠️ Should Address
- [ ] `src/worker.py:45` — Missing negative control test for timeout event. `[Should]`

#### 💡 Nits & Minor Polish
- [ ] `src/utils.py:15` — Clarify docstring regarding return type. `[Nit]`

#### ✅ Verified Passes
- `src/core.py:88` — Thread-safe atomic update verified with concurrent worker test. `[Pass]`

**Unknowns:** <check not run, why, and whether it gates the merge>
```

**Surface Checks Triggered** records which surface-triggered checks the diff set off, so a reader can tell
"checked" from "never looked". It defines no checks and lists no classes: the triggers live in Phase 1
(Lanes A–E, Step N+1) and Phase 2.
- One row per triggered check: the triggering path or seam, the check (a `file:line` anchor in Phase 1 or 2),
  and the evidence, or why it stays unverified.
- When nothing triggers, print one line instead of the table: `Surface checks triggered: none`.
- When Phase 1 ended the review early (`review-pr-xyz`), print `Surface checks: not run, review ended at Phase 1`
  instead of the section.

**Verdict rule** (local and PR reviews; `review-merged-xyz` keeps its GO / NO-GO). Settle any Unknown
that source, docs or a read-only request can answer, then apply the first match:
- Any open `[Blocker]` → `Changes Requested`.
- Required acceptance evidence is missing, or an Unknown (including an Unverifiable claim) would, if
  it failed, break the core claim, lose data or break a live user path → `Comment`. Right
  after the usual opening sentence, write "Merge gated on:" and the exact check for each.
- Otherwise → `Approved`. Other Unknowns stay listed and do not gate.

A live check that cannot run here (cloud, warehouse, SaaS, browser) goes under `Unknowns` with the
exact read-only command when it can be safely derived, otherwise the procedure, expected result and
responsible owner. Never invent credentials or identifiers.

### 3. Verdict Delivery: Post to GitHub AND Render On-Screen (mandatory — both, every run)

The review ships twice from the same bytes: once into the chat session, once into the GitHub target.
Posting is not an alternative to the on-screen report, is not optional, and is not gated on operator
approval — a review comment is reversible (it can be edited or deleted), so it is pre-authorized
here. Never pause to ask.

1. **Resolve the target before writing the report.** Resolve the branch's open PR with
   `gh pr view --json number,url -q .number`, or use an explicit `--issue <N>` if given. If neither
   resolves, that is the only sanctioned skip — state `NO GH TARGET — report on-screen only` on
   screen and stop there. Nothing else may skip the post. Post to the PR only
   when the reviewed bytes are its pushed head (`git status --porcelain` empty and `HEAD` equal to
   `gh pr view --json headRefOid`). Otherwise the comment would describe code the PR does not
   contain: report on-screen and state `NOT POSTED: local diff differs from the PR head`.
2. **Write the report to a file first.** Emit the full Phase 4 report as clean GitHub-flavored
   markdown to `temp/review-<PR#|issue#>-<YYYYMMDD-HHMM>.md` (create `temp/` if missing; never the
   repo root). If the repo does not already ignore `temp/` (`git check-ignore -q temp/x`), add
   `temp/` to `.git/info/exclude` first so the report can never be committed. The on-screen report and the posted comment must carry the same content.
3. **Post it without asking, with `--body-file`** (never `--body` — shell quoting silently mangles
   multi-line markdown):
   - PR target: `gh pr comment <PR#> --body-file <report.md>`
   - Issue target: `gh issue comment <N> --body-file <report.md>`
   Do not default to `gh pr review --request-changes` / `--approve`: branch protection may reject
   self-approval and a requested-changes gate blocks the merge; a plain comment always succeeds.
4. **Verify the post landed.** `gh pr comment` prints the comment URL on success — capture it. If no
   URL was captured, re-check via `gh pr view <PR#> --json comments` (an issue target:
   `gh issue view <N> --json comments`) and confirm the report's
   heading line is present. An uncaptured URL is an unverified post.
5. **Render on-screen and close the loop.** Print the full report in the chat session, then the
   verification line `Posted: <comment-url>`. If posting failed, print the full report, the exact
   `gh` error, and `NOT POSTED: <reason>` — a failed post is reported, never silently skipped.

- **Linked Issue Checklists:** If the PR closes issues (`Fixes #123`), verify that all requirements
  in the linked issue or PDDA tracking document (`PROJECT/1-INBOX/` or `PROJECT/2-WORKING/`) are
  satisfied and reflected in the checklist before posting.

---

## Super Mode: Staged 4-Family Review

Invoked explicitly with `--super` (or `"super review"`), this is the **single canonical definition**
of the staged 4-family independent review pipeline across XYZ Forge. Both
[`review-pr-xyz --super`](../review-pr-xyz/SKILL.md#super-mode-staged-pr-review-and-slow-path-receipt)
and [`merge-cleanup` Slow Path AI recipe mode](../merge-cleanup/SKILL.md#slow-path-ai-recipe-mode--caller-owned-pre-landing-review--receipt-handoff)
reuse these stages by reference rather than redefining them. Unlike [`review-xyz`](../review-xyz/SKILL.md)
(a flat concurrent multi-model panel) or `--deep` (single-reviewer transitive recon), `--super` enforces
clean-room staged handoffs across four distinct model families.

### 1. Four-Family Seat Independence & Dynamic Resolution (Fail Closed)

Every `--super` run requires **four distinct model-family slots**:
1. **Author / Fixer(s)** — every model family that authored or remediated the change.
2. **Stage 1 Clean-Room Primary** — independent primary reviewer.
3. **Stage 2 Consult Model A (Focused)** — independent consult given Primary's Focus List.
4. **Stage 2 Consult Model B (Blind)** — independent consult given no Focus List.

- **Dynamic model resolution (no hardcoded repo version pins here):** If the target repository
  declares a Slow Path / panel model-pin table (e.g., `docs/qa/slow-path-panel-models.md` referenced
  from its `SOP.md` or governance doc), resolve model families from that repository policy. Otherwise,
  resolve four distinct families dynamically from `~/.xyz/device_config.json` (via
  `relay-automation/resolve-profile.sh` / configured relay profiles).
- **Strict independence rule:** Stage 1 Primary must use a different model family from **every** model
  that authored or fixed the change (if all configured primary families edited the final change, stop
  and escalate to a human). Neither Stage 2 Consult seat may share the Author/Fixer family, the Stage 1
  Primary family, or the other Consult seat's family. If a default consult family collides with an
  author/fixer, substitute an unused distinct family **only** when all four slots remain distinct
  families. **Never** substitute a same-family seat, and **never** approve with an incomplete
  (`< 4`-family) panel.

### 2. The Three Staged Review Phases (Fresh Clean-Room Contexts)

- **Stage 1 — Clean-Room Primary Review:**
  Run in a fresh clean-room context with **no** author conversation history. Inspect the full diff,
  full touched files/contracts, and any repository lint delta or test outputs using Phase 1 (Lanes A–E
  + Step N+1) and Phase 2 (ground-truth execution and mutation-to-red) within a **unified max 2
  review-fix-verify cycles**. Bare "LGTM" is invalid; Primary approval MUST record:
  1. Re-verified scope / eligibility;
  2. Checked invariants plus at least one executed probe or test per hotspot (DB probes:
     [§5](#5-default-on-local-db-probes-stage-1-and-stage-3));
  3. A **Consult Focus List** naming the 1–3 highest-risk files/functions and invariants only,
     **never** probe selection, commands or results.
- **Stage 2 — One-Shot Split 2-Way Consult:**
  Runs **only after Stage 1 passes**, in parallel across two clean-room seats that **never see each
  other's output**. Stage 1 **approval** remains the entry gate. Zero blockers is not approval: when the
  Verdict rule yields `Comment`, Stage 2 does not start. On a route that runs a panel, a clean Stage 1
  approval launches **both** seats and never substitutes for them (the invalid-core-claim early exit and
  human routes are unaffected). Neither seat receives Stage 1 probe selection, commands or output;
  reconcile them only after both seats have sealed. No default Docker probes in Stage 2. The seats:
  - **Model A (Focused):** full diff + full touched files/contracts + Primary's Consult Focus List
    (**Primary verdict withheld**).
  - **Model B (Blind):** full diff + full touched files/contracts with **no** Focus List and **no**
    Primary verdict.
  - **Hard evidence standard:** every blocking finding MUST cite `file:line`, quoted code, and a
    failing test, safe probe output, or concrete contract contradiction.
  - **Reachability before blocking (every seat, Primary included):** a blocking finding that depends on a
    runtime state cites the writer or caller that produces it, the relevant guards and the resulting
    material harm. *Demonstrated* unreachability (no writer, caller, migration or external-writer path,
    and no user-visible failure) is graded `[Should]` as hardening. *Unverified* reachability is not
    unreachability: it stays uncertain under the Verdict rule. A reachable harmful state stays blocking.
  - **Incomplete panel fails closed:** any seat timeout, error, or unavailability makes the panel
    **incomplete** — stop immediately and escalate to a human.
- **Stage 3 — Remediation & Scoped Delta Verification:**
  - If blocking findings exist within the unified 2-cycle cap: in local `review-code-xyz --super`,
    reversible fixes may be applied locally; in report-only callers (`review-pr-xyz --super`), the
    reviewer **never** edits, commits, or pushes and instead hands remediation back to the PR author.
  - Recompute blast radius from the remediation delta; when a fix moves into a shared surface (formatter,
    middleware, helper, base component), trace the affected callers under Phase 1 Lane A.
  - After remediation, re-verify required tests/CI and lint delta at the new revision and run scoped
    delta verification with an independent family different from both author and all fixers (or a full
    Stage 1+2 re-run if edits extend beyond named findings or alter design).
  - **Re-verify 4-family independence after every fix:** if any fixer's family now collides with
    Stage 1 Primary or either Stage 2 Consult seat, re-run the conflicted seat(s) with a genuinely
    independent family — or stop and escalate to a human if four distinct families cannot be
    maintained.
  - **Fix-delta new-behavior coverage:** apply
    [Phase 2 §4 — Fix Deltas & Re-Reviews](#4-fix-deltas--re-reviews-new-behavior-coverage): ask what
    new behavior remediation introduced, verify policy-aware mutation-to-red per new behavior under a
    test named for it (or the target repo's policy equivalent under GH-831), and flag folded coverage
    and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation
    rather than treating them as a virtue.
  - DB probes on the remediation head: [§5](#5-default-on-local-db-probes-stage-1-and-stage-3).
  - Blocking findings close **only** via verified fix + passing probe or named human acceptance.

### 3. Escalation Tripwires (Immediate Stop → Human)

Stop AI review (keeping any active PR hold such as `hold: slow-path` intact) and escalate to a human
immediately if **any** of the following triggers:
1. Stage 1 Primary fails to approve within the unified 2-cycle cap;
2. **Even one** Stage 2 consult raises a substantiated High/Critical finding that remains unresolved,
   disputed, or requires redesign, or post-seal reconciliation would downgrade a consult-raised blocking
   finding of any severity: report both grades; the Primary or orchestrator never overrules it alone;
3. Stage 3 delta verification fails or exceeds the unified 2-cycle cap;
4. Fewer than 4 distinct model families can be maintained (e.g., fixer collides with reviewer without an
   independent replacement), or any panel seat is unavailable or times out.

### 4. Super Mode Report Attribution

Include a **4-Family Seat Attribution** summary in the Phase 4 report naming the participating model
families (Author/Fixer, Stage 1 Primary, Stage 2 Model A Focused, Stage 2 Model B Blind, and Stage 3
Delta if run), confirming 4-family independence, and linking or summarizing Stage 1–3 evidence. The
summary carries the token `Protocol rev: super-v2`.

### 5. Default-On Local DB Probes (Stage 1 and Stage 3)

When the diff touches DB schema or migrations, destructive SQL or FK rollback paths, dialect behavior,
or seed or transaction seams, Stage 1 Primary, and Stage 3 Delta on a remediation head, run ephemeral
DB probes by default under the [Container Safety Rail](#container-safety-rail) instead of stopping at
code reading. `--no-docker` turns this off; the orchestrator states it in every seat packet.

**Degrade.** Record the reason as exactly one of `disabled`, `unavailable`, `unsafe/remote`,
`sandbox-blocked` (includes a caller or repo-policy prohibition and a non-executing boundary),
`image-not-cached`, `timeout`, `OOM/137`, `not applicable`; any other engine or daemon failure is
`unavailable`, with its error. Detail goes after the reason, never as a new reason. A skipped or failed
*environment* is inconclusive: never evidence for or against the change; list the unchecked assertion
under `Unknowns` and let the Verdict rule decide whether it gates. An error returned by the **reviewed
operation** on an engine that was ready with its fixture verified is evidence, not an environment failure.

---

## Operating Rules & Safety Rails

1. **Lead with the line that survives skimming:** State the verdict, critical blocker count, and
   reversibility assessment in the very first sentence.
2. **Verified beats plausible:** Do not praise code or declare it "clean" without running tests,
   inspecting raw artifacts, or tracing execution paths. An unverified claim is an unknown.
3. **A check that cannot fail is not a check:** Always verify that assertions actually guard what they
   claim by witnessing them fail under mutation.
4. **An empty input passes every check:** Guard against vacuous passes by asserting extracted data
   volume and non-empty artifacts before evaluating results.
5. **Throwaway Full-Clone Isolation (GH-564 rail):** Never run mutation-heavy gates or destructive test
   suites in a primary clone whose state matters or in a linked worktree. Use a disposable full clone
   in `/tmp/` when running suites that touch git remotes, configs, or refs. Containers: see
   [Container Safety Rail](#container-safety-rail) below.
6. **Preserve working tree state (GH-527 rail):** Never use `git reset --hard`, `git checkout -- <path>`,
   or tree-wide `git stash` to clean up review experiments.
7. **Frozen Bash twins (GH-308 rail):** Ensure no modifications are made to legacy `.sh` twins under
   `utils/` or `relay-automation/`; all Tier-A runtime logic lives in Python under `utils/py/`.
8. **Builder/Orchestrator Role Split (GH-221 rail):** Claude is the orchestrator and reviewer.
   Autonomous adaptations are restricted to `Easy` reversible fixes and review assertions; do not
   drive headless full-system marathon builds without authorized builder lanes.
9. **The verdict ships twice (pre-authorized):** posting the Phase 4 report to the GitHub PR/issue
   is reversible and pre-authorized — do not pause for operator approval, and do not end a review
   with the report only on-screen when a GitHub target exists. The one sanctioned skip is
   `NO GH TARGET`, stated on screen.

### Container Safety Rail

Applies to every review mode, and to `review-pr-xyz` from its first reproduction. It grants no
execution authority; it only narrows what is already permitted.

1. **Permission, locality, then discovery, in that order.** `--no-docker` means run no `docker` command
   at all. Then require permission from the caller, the seat sandbox and the target repo's policy,
   including a non-executing boundary (Phase 2 §4 rule 4). Then read the endpoint with client-only calls
   (`docker context show` / `inspect`). Check **both** supplied settings: `DOCKER_HOST` when set, and
   `DOCKER_CONTEXT` when set, resolved by that explicit name (`docker context inspect "$DOCKER_CONTEXT"`).
   With neither set, check the current context. Skip as `unsafe/remote` when either setting is not a local
   `unix://` or `npipe://` endpoint (`tcp://`, `ssh://`, unreadable, ambiguous), **or** when the two resolve
   to different local sockets (compare symlink-resolved paths). Do not rely on which one wins. Otherwise
   clear both variables and pin `-H <verified local socket>` (`EP` below) on every later call.
2. **The reviewed change is untrusted.** The protocol never auto-runs anything the reviewed head
   provides (host scripts, CI workflows, `.env*` files, Compose files, Dockerfiles) as setup, probe
   driver or cleanup, including in Phase 1 reproductions. Reviewed SQL runs only inside the networkless
   container (item 4), fed by the reviewer's own `docker exec`. Tests separately authorized under Phase 2 keep
   their existing non-Docker repo policy. Read the engine and major version from the base revision only.
   Never `--privileged`, `--network host`, `--pid host`, device or capability additions, a
   `docker.sock` mount, a bind mount outside the disposable clone, or host environment or `--env-file`
   pass-through.
3. **Cached stock DB images only** (`postgres`, `mariadb`, `mysql`, `redis`) matching the base engine
   major. No pull, no build, no registry lookup. **Trust assumption:** the operator manages the local image
   cache; the adversary controls the PR head, not the local Docker daemon. A tag is not proof: from
   `docker image inspect`, require a `RepoDigests` entry for that official repository name, and confirm
   engine and major from the image's own version variable (`PG_MAJOR`, `MARIADB_VERSION`, `MYSQL_MAJOR`,
   `REDIS_VERSION`). Reject unknown provenance: no such entry, any tag or digest under another repository
   name (local builds and retags), or a missing or mismatched version variable. Launch the inspected ID
   (`sha256:…`) with `--pull never`. Otherwise record `image-not-cached` with a detail: the image to pull
   by hand, `stock provenance unverified`, or `base engine major undeclared` (no image to name until the
   base declares one). Known limit: a local build deliberately tagged under an official name can look
   identical offline; only the trust assumption covers it.
4. **Isolate and bound.** Synthetic per-run credentials and fixture data only. Put `--tmpfs` on every
   volume path the image declares; tmpfs counts against `--memory`. Mount only required source paths,
   `:ro`, never `.git` or secrets. Turn off crash durability settings only when durability is not under
   review. Drop every capability and block privilege gain (`--cap-drop=ALL --security-opt=no-new-privileges`).
   Stock entrypoints then cannot `chown` or switch user, so start as the image's own database user (`AS` in the
   recipe): `postgres`, `redis`, or `mysql` for MySQL and MariaDB. Postgres also needs `PGDATA` in a subfolder of
   its tmpfs path. If an image still does not start, record `unavailable` with its error; never drop a flag to
   make it start. Create no network and no named volume. Run probes one at a time, at most 10 probe scripts and
   30 minutes of Docker time per review run; record what is left as `skipped (timeout: probe budget spent)`. Known
   limit: container writes outside the tmpfs paths have no size cap; the probe budget and removal bound them.
   - **Default, pure SQL:** `--network none` and `docker exec`. Nothing is published. Wait for readiness
     over the container's TCP loopback, so an image's init-time server does not count as ready. Default
     bridge networking allows outbound connections, so **all reviewed or otherwise untrusted SQL**
     (head migrations, seeds, queries) runs only this way.
   - **Exception, reviewer-controlled fixtures and clients only:** when such a host-side client needs a
     URL, replace `--network none` with `-p 127.0.0.1::<port>` on the existing default network. No
     reviewed SQL runs on this path. If reviewed SQL cannot run under `--network none`, do not run it:
     record `skipped (sandbox-blocked: reviewed SQL needs a network)` and list the gap under `Unknowns`.
     Before Docker Engine 28 a localhost publication can be reachable from the local network segment:
     use `docker exec` instead, or record `skipped (unsafe/remote: loopback isolation not guaranteed)`.
5. **One probe is one `bash` script run, and it owns its container.** The reviewer writes the script
   outside the reviewed tree and runs it from a working directory outside it too; every host `python3`
   runs isolated without site packages (`-I -S`), so neither the working directory nor an installed
   `.pth` (an editable install of the checkout) puts reviewed files on the host import path. `python3` and
   `docker` must resolve outside the reviewed tree. Cleanup is registered before creation. Normal exit, error, interruption and
   timeout all end in the same teardown: it drops the recorded ID, or, with no ID, discovers by **both**
   ownership labels. A create that returned no ID and lists nothing is **residual uncertainty**, never
   clean: the daemon may still finish it. **One monotonic deadline** covers create, start, readiness,
   fixture load and probes; each step gets exactly what is left (no floor), and none starts after it.
   Inventory and cleanup run in their own windows, **one shared 30 s deadline per phase** (the start sweep,
   the exit teardown), opened once and spent across all that phase's calls, never 30 s per call. Every
   `docker` call that can block runs under `wd` (stock macOS has no `timeout`); it returns 124 on expiry,
   and killing the client does not stop the container, so the exit trap removes it. Use `CLOCK_MONOTONIC`: stock macOS `time.monotonic()` restarts in every process.

   ```bash
   # EP = checked endpoint; IMG = inspected sha256 ID; RUN = one collision-resistant id per review run
   # BUDGET_S = whole-probe budget (default 300); READY = the image's TCP-loopback readiness command (array)
   # AS = start as the image's database user (array): Postgres (--user postgres -e PGDATA="$DATA_DIR/pgdata"), Redis (--user redis)
   D=(env -u DOCKER_HOST -u DOCKER_CONTEXT docker -H "$EP")
   FIND="${D[*]} ps -a --no-trunc --filter label=xyz.super.review=1 --filter label=xyz.super.run=$RUN"
   T='import subprocess,sys,time
   now = time.clock_gettime(time.CLOCK_MONOTONIC) if hasattr(time, "clock_gettime") else time.monotonic()'
   at() { python3 -I -S -c "$T
   print(now + float(sys.argv[1]))" "$1"; }   # absolute deadline, N seconds from now
   wd() { python3 -I -S -c "$T
   end = float(sys.argv[1])
   rem = end - now
   if rem <= 0: sys.exit(124)   # spent: do not launch the child
   try: sys.exit(subprocess.run(sys.argv[2:], timeout=rem).returncode)   # exact remainder, no floor
   except subprocess.TimeoutExpired: sys.exit(124)" "$@"; }
   CLEAN=0   # cleanup deadline of the current phase; 0 = already spent
   window() { CLEAN=$(at 30) || CLEAN=0; }   # open ONE 30 s window per phase (sweep, teardown)
   tidy() { wd "$CLEAN" "$@"; }   # every inventory and cleanup call shares that window, never the probe budget
   full() { [[ $1 =~ ^[0-9a-f]{64}$ ]]; }   # a cut-off ID is a prefix that can match another container
   ids_of() {  # complete IDs for the given filters, or nothing and a failure; never partial output
     local out id
     out=$(tidy "${D[@]}" ps -aq --no-trunc "$@") || return
     for id in $out; do full "$id" || return 65; done
     printf '%s' "$out"
   }
   drop() {  # exact ID, its anonymous volumes, then proof; non-zero when any step is unproven
     local vols v out left bad=0
     vols=$(tidy "${D[@]}" inspect -f '{{range .Mounts}}{{if eq .Type "volume"}}{{.Name}} {{end}}{{end}}' "$1") || { echo "RESIDUAL? mounts unreadable: $1"; bad=1; }
     tidy "${D[@]}" rm -fv "$1" >/dev/null || { echo "RESIDUAL? rm failed: ${D[*]} rm -fv $1"; bad=1; }
     left=$(tidy "${D[@]}" ps -aq --filter "id=$1") && [ -z "$left" ] || { echo "RESIDUAL? container $1"; bad=1; }
     for v in $vols; do
       if out=$(tidy "${D[@]}" volume inspect "$v" 2>&1); then echo "RESIDUAL volume $v"; bad=1
       else case $out in *"no such volume"*) ;; *) echo "RESIDUAL? volume unverified: $v"; bad=1;; esac; fi
     done
     return $bad
   }
   cid= tried=
   teardown() {
     local ids= id nets
     window
     if full "$cid"; then drop "$cid"   # a timed-out create can leave a cut-off ID: discover instead
     elif [ -n "$tried" ]; then
       ids=$(ids_of --filter label=xyz.super.review=1 --filter "label=xyz.super.run=$RUN" \
         --filter "label=xyz.super.owner=$$") || echo "RESIDUAL? inventory failed (rc=$?): $FIND"
       for id in $ids; do drop "$id"; done
       [ -n "$ids" ] || echo "RESIDUAL? create unresolved for xyz.super.run=$RUN (no ID): $FIND ; then ${D[*]} rm -fv <full 64-character id>"
     fi
     nets=$(tidy "${D[@]}" network ls -q --filter "label=xyz.super.run=$RUN") && [ -z "$nets" ] || echo "RESIDUAL? network for run $RUN"
   }
   sweep() {  # SWEEP = item 6 selector; any failed inventory or drop fails the sweep and says so
     local old json picks id rc=0
     window
     old=$(ids_of --filter label=xyz.super.review=1) || { rc=$?; echo "RESIDUAL? sweep aborted, ps failed (rc=$rc)"; return $rc; }
     [ -n "$old" ] || return 0
     json=$(tidy "${D[@]}" inspect $old) || { rc=$?; echo "RESIDUAL? sweep aborted, inspect failed (rc=$rc)"; return $rc; }
     picks=$(printf '%s' "$json" | python3 -I -S -c "$SWEEP" "$(date +%s)" "$(hostname)") || { rc=$?; echo "RESIDUAL? sweep aborted, selector failed (rc=$rc)"; return $rc; }
     for id in $picks; do drop "$id" || rc=1; done
     return $rc
   }
   trap teardown EXIT; trap 'exit 130' INT; trap 'exit 143' TERM HUP
   sweep || exit $?   # failed inventory or removal: stop with its status before any create; the trap still tears down
   DEADLINE=$(at "$BUDGET_S") || exit
   tried=1
   cid=$(wd "$DEADLINE" "${D[@]}" create --pull never --network none --memory 512m --cpus 1 --pids-limit 256 \
     --cap-drop=ALL --security-opt=no-new-privileges "${AS[@]}" \
     --log-driver local --log-opt max-size=10m --log-opt max-file=2 \
     --tmpfs "$DATA_DIR" --label xyz.super.review=1 --label "xyz.super.run=$RUN" \
     --label "xyz.super.owner=$$" --label "xyz.super.host=$(hostname)" -e "$CRED" "$IMG") || exit
   wd "$DEADLINE" "${D[@]}" start "$cid" >/dev/null || exit
   until wd "$DEADLINE" "${D[@]}" exec "$cid" "${READY[@]}" >/dev/null 2>&1; do
     [ $? -ne 124 ] || exit 124   # budget spent: never ready
     up=$(wd "$DEADLINE" "${D[@]}" inspect -f '{{.State.Running}}' "$cid") || exit
     [ "$up" = true ] || { wd "$DEADLINE" "${D[@]}" logs --tail 5 "$cid" >&2; exit 1; }   # died at startup: show why
     sleep 1
   done
   # fixture load and probes, same budget: wd "$DEADLINE" "${D[@]}" exec -i "$cid" ... ; 124 = timeout
   ```

   Report every `RESIDUAL` line with its IDs or run label and a bounded recovery command
   (`ps -a --no-trunc --filter label=xyz.super.review=1 --filter label=xyz.super.run=<run-id>`, then `rm -fv` with
   the full 64-character ID, never a shortened one). When a
   probe script ran, confirm at the end of the review run that listing is empty (a run that skipped Docker,
   or was refused it, issues no `docker` call, not even this one); an unreadable listing is itself a residual
   disclosure, and an empty one does not clear an unresolved create. `rm -fv` removes only that container's
   anonymous volumes; this is the only volume removal allowed (no `volume rm`, never a named volume).
6. **Sweep only your own proven orphans.** Age alone never proves a container is orphaned. At script start,
   before creating, pass `docker inspect` of the containers labeled `xyz.super.review=1` to the selector
   below and `drop` only the IDs it prints: both ownership labels, over 2 hours old, same host, and the
   owning script process gone. Anything else, including a reused PID, is left in place (name stale ones in
   the report). A failed `ps`, `inspect` or selector aborts the sweep, and a failed or unproven `drop`
   fails it; either prints a `RESIDUAL?` line **and the script exits non-zero before any `create`**. A failed
   inventory is never read as "no orphans", and its output is never used to remove anything. Never run
   `docker system prune` or any other prune.

   ```python
   # argv: <now epoch> <this host>; stdin: `docker inspect` JSON
   import calendar, json, os, sys, time
   now, host = float(sys.argv[1]), sys.argv[2]
   for c in json.load(sys.stdin):
       lb = c["Config"].get("Labels") or {}
       pid = lb.get("xyz.super.owner", "")
       if lb.get("xyz.super.review") != "1" or not lb.get("xyz.super.run"): continue
       if lb.get("xyz.super.host") != host or not pid.isdigit() or int(pid) < 2: continue
       if now - calendar.timegm(time.strptime(c["Created"][:19], "%Y-%m-%dT%H:%M:%S")) <= 7200: continue
       try: os.kill(int(pid), 0)
       except ProcessLookupError: print(c["Id"])
       except PermissionError: pass
   ```
