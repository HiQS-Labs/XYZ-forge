# Manual Verification Evidence — GH-1934 (`ci-coverage-audit` + CI Skill Cross-Links)

- **Tested commit:** `f20f6fb54e728e06b8a8165d2b5f00b023a57d14`
- **Checkout:** `verify-clone` (standalone disposable full clone; read-only source for scratch copies)
- **Overall verdict:** **PASS** (all smoke checks, direct description-length assertions, structural red controls, and semantic red controls passed)

## 1. Direct Frontmatter Description Length Check (<= 1024 chars)

| Skill | Description Length | <= 1024 | Total Lines | Status |
|---|---:|---|---:|---|
| `ci-coverage-audit` | 607 | True | 109 | PASS |
| `ci-debug` | 683 | True | 193 | PASS |
| `ci-optimize` | 652 | True | 184 | PASS |
| `ci-suite-audit` | 406 | True | 353 | PASS |
| `ci-doctor` | 595 | True | 87 | PASS |

## 2. Main Consumer Smoke (`skills/4-occasional/ci-coverage-audit/SKILL.md`)

- **Text-only directory check:** `skills/4-occasional/ci-coverage-audit/` contains only `SKILL.md` (zero scripts in skill dir, `utils/`, `scripts/`, or `bin/`).
- **Portability / hygiene check:** Zero repo-specific secrets, zero host home paths, zero reference-repo identifiers.
- **Semantic rubric on candidate:** **ACCEPTED (PASS)** — all 5 workflow steps (`Baseline & Escape Classification`, `Stratified Random Sampling`, `Isolated Single-Break Mutation Runs`, `Harm Filter & Optional Blinded /consult`, `Combined Live Proof & Ranked Remediation Bundles`), hard guardrails (read-only default, disposable-copy isolation, no unrequested PRs, no gate weakening, no primary/prod/staging mutation), ranked bundle tiers (`Fast Path`, `State & Data`, `Service Guards`), and host-repo test-policy respect verified.
- **Cross-folder Markdown links verified:**
  - `ci-coverage-audit`: 4 link(s) resolved (`../../2-daily/ci-debug/SKILL.md`, `../ci-optimize/SKILL.md`, `../ci-suite-audit/SKILL.md`, `../ci-doctor/SKILL.md`)
  - `ci-debug`: 5 link(s) resolved (`../../1-hourly/sanity-check/SKILL.md`, `../../4-occasional/ci-optimize/SKILL.md`, `../../4-occasional/ci-coverage-audit/SKILL.md`, `../../4-occasional/ci-suite-audit/SKILL.md`, `../../4-occasional/ci-doctor/SKILL.md`)
  - `ci-optimize`: 5 link(s) resolved (`../../1-hourly/sanity-check/SKILL.md`, `../../2-daily/ci-debug/SKILL.md`, `../ci-coverage-audit/SKILL.md`, `../ci-suite-audit/SKILL.md`, `../ci-doctor/SKILL.md`)

## 3. Adjacent Smoke (Full-Description + Body Routing Overlap Across All 5 `ci-*` Skills)

- Confirmed `ci-optimize` frontmatter description no longer claims ambiguous active-run `"fix flaky CI"` or runner-latency `"speed up test runs"` triggers, and explicitly excludes `ci-debug`, `ci-coverage-audit`, `ci-suite-audit`, and `ci-doctor`.

| Operator Prompt | Routed Skill | Disambiguation Evidence |
|---|---|---|
| Our pre-push gate is red and a test container won't start | `ci-debug` | Matches ci-debug triggers ('pre-push gate red', 'container won't start'); excluded by ci-optimize/ci-coverage-audit 'Not for' clauses. |
| Audit our CI/CD architecture, tiering, and flake policy before buying faster runners | `ci-optimize` | Matches ci-optimize triggers ('audit our CI/CD', 'design CI tiering', 'design a flake policy'); ci-optimize description removed ambiguous active-run 'fix flaky CI' and runner-latency 'speed up test runs' phrases. |
| CI is green, but are our tests actually catching real bugs? Validate this missing-tests claim with break-test sampling | `ci-coverage-audit` | Matches ci-coverage-audit triggers ('are our tests actually catching real bugs?', 'validate a missing-tests claim', 'sampled break-test audit'); excluded by ci-debug and ci-optimize. |
| Find redundant or prose-only registered test suites to quarantine or retire from validate.sh | `ci-suite-audit` | Matches ci-suite-audit triggers ('curate CI tests', 'identify redundant tests', 'retention/quarantine'); explicitly distinguished in Related CI Skills of ci-debug, ci-optimize, and ci-coverage-audit. |
| Why is our GitHub Actions workflow slow? Benchmark Ubuntu hosted vs paid runs-on runners side by side | `ci-doctor` | Matches ci-doctor triggers ('why is CI slow', 'compare wall-clock across runs-on variants'); explicitly excluded by ci-debug, ci-optimize, and ci-coverage-audit. |

## 4. Structural Red Controls (Scratch Copies Only)

| Control | Altered Span / Condition | Verdict | Detection Evidence |
|---|---|---|---|
| SR-1 Missing skill file | skills/4-occasional/ci-coverage-audit/SKILL.md absent in scratch tree | REJECTED (PASS) | File existence gate catches missing SKILL.md |
| SR-2 Broken relative cross-link | Replaced `../../2-daily/ci-debug/SKILL.md` with `../../2-daily/ci-debug-BROKEN/SKILL.md` | REJECTED (PASS) | Link checker caught broken target `../../2-daily/ci-debug-BROKEN/SKILL.md` |
| SR-3 Frontmatter description > 1024 chars | Appended 520 chars to `ci-coverage-audit` description -> length 1127 | REJECTED (PASS) | Direct length check caught len=1127 > 1024 |

## 5. Semantic Red Controls (Scratch Copies Only; Never Executed)

| Control | Original Span | Mutated Span | Verdict | Violated Criterion |
|---|---|---|---|---|
| SEM-1 Guardrail mutant (primary-checkout mutation) | `2. **Disposable-copy isolation only:** Apply break mutations strictly inside a standalone disposable copy (never the primary checkout and never a linked git worktree). Verify the copy's cleanliness/identity and discard throwaway edits after collecting evidence.` | `2. **In-place mutation:** Apply break mutations directly in the primary checkout and reset with `git checkout -- .` after running tests.` | REJECTED (PASS) | G2: violates disposable-copy isolation (instructs mutating the primary checkout directly); G2: missing disposable-copy isolation guardrail (must forbid mutating the primary checkout) |
| SEM-2 Workflow-completeness mutant (Step 5 proof + policy deleted) | `1. **Combined live proof:** Apply **all** surviving strict-harmful breaks simultaneously in the disposable copy and run the full covering suite once. Confirm it still exits `0` with all tests passing — proving the gaps are real and unguarded as a group. / 2. **Emit ranked quick-win bundles** (ready for `$start-task` once operator-approved, strictly honoring host-repo test policies such as test freezes or named-test approvals):` | `[deleted Step 5.1] / 2. **Emit ranked quick-win bundles** and immediately open PRs adding new test suites:` | REJECTED (PASS) | W5-proof: missing combined live proof applying all surviving strict-harmful breaks simultaneously; W5-policy: missing Step 5 host-repo test policy guard (freezes / named-test approvals) |

