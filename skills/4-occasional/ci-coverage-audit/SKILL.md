---
name: ci-coverage-audit
description: >-
  Audit whether a green test suite actually catches real bugs using stratified
  break-test mutation sampling, recent escape classification, harm filtering,
  combined live proof, and ranked remediation bundles. Use when an operator asks
  "are our tests actually catching real bugs?", "audit test coverage gaps",
  "validate a missing-tests claim", or "run a sampled break-test audit". Read-only
  by default (mutations run only in disposable copies). Not for failing/red CI runs
  (ci-debug), pipeline architecture (ci-optimize), pruning overgrown suites
  (ci-suite-audit), or wall-clock runner benchmarking (ci-doctor).
---

# ci-coverage-audit — Green-Suite Break-Test & Blind-Spot Audit

Answers one question with falsifiable evidence: **our CI is green, so what share of real production breaks go completely unnoticed, and which blind spots actually matter?**

Line coverage alone proves execution, not detection. This skill validates test effectiveness empirically — separating real behavioral blind spots from cosmetic noise, fake-contract drift, and folded-test counts.

---

## Hard Guardrails

1. **Read-only audit by default:** Produces a dated report and ranked remediation bundles. Never opens unrequested PRs, never weakens gates, and never mutates the primary checkout, staging, or production.
2. **Disposable-copy isolation only:** Apply break mutations strictly inside a standalone disposable copy (never the primary checkout and never a linked git worktree). Verify the copy's cleanliness/identity and discard throwaway edits after collecting evidence.
3. **Honest denominators (no cherry-picking):** Draw production decision points randomly across strata with a fixed seed and an explicit denominator (`k/N` + confidence band). Never assert exact missing-test counts without stating the points-per-test assumption and sampling error.
4. **Respect host-repo test policy:** Emit ranked remediation bundles ready for `$start-task`, **without** bypassing the target repo's own test policy (e.g., test freezes or named-test approval gates).
5. **Text-only skill:** Keep this skill instruction-only. Any one-off sampling harness written during an audit lives inside that run's scratch/evidence folder — never under `utils/`, `scripts/`, or `bin/`.

---

## The 5-Step Audit Workflow

### Step 1 — Baseline & Escape Classification

Establish the current test footprint and diagnose why recent bugs escaped:

1. **Inventory suites & policy:** Record test file/function counts, runtime cost, line/branch coverage (if available), and the repository's own test-addition policy (freezes, named-test approvals, or mandatory per-feature rules).
2. **Classify recent escaped bugs** (e.g., last 30 days of diagnosed defects) into three buckets:
   - **Class A — Missing test:** No test exercised the failing in-repo behavior or edge input.
   - **Class B — Existing test/fake agreed with the bug:** A test ran, but asserted the wrong contract, pinned a stale fake/mock, or skipped real-schema verification.
   - **Class C — Infra / env / deploy:** Runtime, vendor outage, or deployment configuration outside unit/integration reach.
   - Report undiagnosed defects and never-built features separately; never fold them into Class A.

### Step 2 — Stratified Random Sampling

Build a defensible, repeatable sample of real production decision points:

1. **Define the population:** Enumerate production decision points across subsystems (guards, branches, state writes, external side-effect calls; exclude pure logging/formatting) plus uncalled routes, handlers, and scheduled jobs.
2. **Stratify and sample with a fixed seed:** Partition by major subsystem (e.g., core app, worker/service, ETL/pipelines) and draw a fixed-seed random sample (`n` of `N` per stratum). Record the exact seed, exclusion rules, and raw sample table (CSV/TSV) so findings can be audited or relabeled.
3. **Compute honest bands:** Report each stratum's silent-pass rate with a confidence interval (e.g., 95% Wilson/binomial interval) and explicitly list uncalled entry points alongside sampled lines.

### Step 3 — Isolated Single-Break Mutation Runs

Test whether the green suite detects each sampled break individually:

1. **Provision a disposable copy and measure the unmutated baseline:** Check out the pinned base commit SHA in a standalone disposable copy (never the primary checkout or a linked worktree) and run the exact covering suite **unmutated** under the same command and environment. Confirm a nonempty green baseline before injecting any break; if the unmutated baseline fails, stop and record the audit as blocked/inconclusive rather than blaming mutations.
2. **Mutate one point at a time:** Inject a single controlled harmful break (disable a guard, flip a condition, or drop a state-writing/side-effect call). Confirm the mutation actually landed before running tests.
3. **Run the covering suite and attribute outcomes:** Classify each sampled point as `caught` (**only** when a new failure or assertion diagnostic not present in the unmutated baseline is attributable to the injected mutation), `silent-pass` (suite exits `0` with nonempty executed tests), or `inconclusive`/`unrunnable` (setup/collection/syntax error, timeout, or unrelated failure). Report inconclusive counts explicitly and state how they affect the denominator; restore the disposable copy cleanly between runs.
4. **Split silent passes:** Distinguish lines **executed by tests that still passed** (weak assertions) from lines **never executed by any test** (coverage gap).

### Step 4 — Harm Filter & Optional Blinded `/consult`

Separate consequential blind spots from harmless noise:

1. **Apply a strict harm filter** to all `silent-pass` items. Keep only breaks that cause real damage with no second guard protecting the path:
   - Wrong stored, published, or displayed business/financial data.
   - Wrong external action (send, charge, webhook, mutation) or broken auth/tenant boundary.
   - Silently lost job/sync failure status or corrupted watermark/cursor.
   - Silently dropped safety warning or concurrency guard.
   - Drop cosmetic defaults, log wording, dead/unreachable code, and paths protected by a verified outer guard.
2. **Optional blinded `/consult`:** For high-stakes audits or contested claims, send the raw surviving list (stripped of author-identifying framing) to a cross-model `/consult` check to stress-test strict vs. broad consequence labels and eliminate second-guarded false positives. Record any dropped items and disclose blinding leaks or unexecuted advisor checks.

### Step 5 — Combined Live Proof & Ranked Remediation Bundles

Prove the surviving blind spots together and package actionable next steps:

1. **Combined live proof (honest outcome + interaction check):** Apply **all** surviving strict-harmful breaks simultaneously in the disposable copy and run the full covering suite once. Record the **actual** exit code and test tally (`exit 0`, non-zero failure, timeout, or unavailable) without forcing green or dropping survivors; if the combined run fails or is unavailable, downgrade the verdict honestly (`PARTIALLY VALIDATED`, `REFUTED`, or `INCONCLUSIVE`). Before claiming jointly harmful blind spots, verify that each intended break and harmful path remains reachable and active together (e.g., an earlier guard mutation does not mask or short-circuit a later mutated side-effect path), and disclose any cancellation or interaction limits.
2. **Emit ranked quick-win bundles** (ready for `$start-task` once operator-approved, strictly honoring host-repo test policies such as test freezes or named-test approvals):
   - **Fast Path:** Highest-leverage, low-effort behavior guards and uncalled routes/jobs.
   - **State & Data:** Wrong stored/published data, watermark/cursor integrity, silent job-status loss, and Class B fake-vs-real-schema drift.
   - **Service Guards:** External side-effect boundaries, concurrency/single-flight locks, and auth/tenant or safety-mode checks.
3. **Name explicit non-targets ("Do Not Test"):** Deprecated scripts, log prose, CSS trivia, redundant second guards, and bulk splitting of already-effective tests.

---

## Report Contract

Write the audit report to the run's scratch/evidence path (never mutating tracked product files) with:
- **Verdict:** `VALIDATED` / `PARTIALLY VALIDATED` / `REFUTED` / `INCONCLUSIVE` + target ref and exact 40-char base SHA.
- **Baseline & Escape Tally:** Unmutated baseline command/tally on the disposable copy, suite metrics, host test policy, and Class A / B / C counts.
- **Sampled Silent-Pass Table:** Per-stratum `n/N`, `caught` / `silent-pass` / `inconclusive` counts (with denominator treatment), strict harmful count, and 95% confidence band.
- **Combined Live Proof:** Exact break list (`file:line` + mutation), full-suite command, actual exit code and test tally (preserving non-zero/timeout/unavailable outcomes), and any mutation-interaction/masking caveats.
- **Ranked Bundles:** `Fast Path`, `State & Data`, `Service Guards`, plus `Do Not Test`.
- **Limits:** Mutation types excluded, judgment boundaries, points-per-test uncertainty, and any consult caveats.

---

## Related CI Skills

| Skill | When to use | Unit of analysis |
|---|---|---|
| **[ci-debug](../../2-daily/ci-debug/SKILL.md)** | **CI is red:** diagnose & fix failing pipelines, pre-push gates, or flaky/contended runs. | Failing CI run or gate |
| **[ci-optimize](../ci-optimize/SKILL.md)** | **CI pipeline architecture:** audit & harden gate structure, tiering, flake baselines, receipts, and runtime cost. | Entire CI/CD pipeline |
| **ci-coverage-audit** *(this skill)* | **CI is green, but are tests catching real breaks?:** sampled break-test blind-spot audit & ranked bundles. | Sampled production decisions |
| **[ci-suite-audit](../ci-suite-audit/SKILL.md)** | **Prune overgrown suites:** curate slow, flaky, redundant, or prose-only suites *out* of a registry. | One registered test suite |
| **[ci-doctor](../ci-doctor/SKILL.md)** | **CI is slow (runner wall-clock):** diagnose workflow bottlenecks and benchmark `runs-on` variants. | Actions workflow / runner |

In a flat installed collection, resolve sibling skills by name (`ci-debug`, `ci-optimize`, `ci-suite-audit`, `ci-doctor`).
