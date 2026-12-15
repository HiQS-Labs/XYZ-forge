# Manual Verification Evidence — GH-1934 (`ci-coverage-audit` + CI Skill Cross-Links)

- **Tested commit:** `d41861b43135c59a2cf2b3623dab30e8a75c8298`
- **Checkout:** `verify-clone` (standalone disposable full clone; read-only source for scratch copies)
- **Overall verdict:** **PASS** (direct description-length checks, main/adjacent routing smoke, 3 structural red controls, and 5 semantic red controls including Final QA Round 1 F1–F3 falsifiers all passed)

## 1. Direct Frontmatter Description Length Check (<= 1024 chars)

| Skill | Description Length | <= 1024 | Total Lines | Status |
|---|---:|---|---:|---|
| `ci-coverage-audit` | 607 | True | 109 | PASS |
| `ci-debug` | 683 | True | 193 | PASS |
| `ci-optimize` | 652 | True | 184 | PASS |
| `ci-suite-audit` | 406 | True | 353 | PASS |
| `ci-doctor` | 595 | True | 87 | PASS |

## 2. Main Consumer Smoke (`ci-coverage-audit/SKILL.md` and `ci-debug/SKILL.md`)

- **Text-only directory check:** `skills/4-occasional/ci-coverage-audit/` contains only `SKILL.md` (zero scripts in skill dir, `utils/`, `scripts/`, or `bin/`).
- **Portability / hygiene check:** Zero repo-specific secrets, zero host home paths, zero reference-repo identifiers.
- **Semantic rubric on candidates:** **ACCEPTED (PASS)** — `ci-coverage-audit/SKILL.md` satisfies all 5 workflow steps, Hard Guardrails 1–5, measured unmutated baseline & causal failure attribution (F1), honest combined-run outcome preservation & mutation-interaction/masking check (F2), host-repo test-policy respect, and ranked bundle tiers (`Fast Path`, `State & Data`, `Service Guards`). `ci-debug/SKILL.md:87` satisfies controlled serial-pass attribution aligned with `ci-optimize` Principle 4 (F3).
- **Cross-folder Markdown links verified:**
  - `ci-coverage-audit`: 4 link(s) resolved (`../../2-daily/ci-debug/SKILL.md`, `../ci-optimize/SKILL.md`, `../ci-suite-audit/SKILL.md`, `../ci-doctor/SKILL.md`)
  - `ci-debug`: 5 link(s) resolved (`../../1-hourly/sanity-check/SKILL.md`, `../../4-occasional/ci-optimize/SKILL.md`, `../../4-occasional/ci-coverage-audit/SKILL.md`, `../../4-occasional/ci-suite-audit/SKILL.md`, `../../4-occasional/ci-doctor/SKILL.md`)
  - `ci-optimize`: 5 link(s) resolved (`../../1-hourly/sanity-check/SKILL.md`, `../../2-daily/ci-debug/SKILL.md`, `../ci-coverage-audit/SKILL.md`, `../ci-suite-audit/SKILL.md`, `../ci-doctor/SKILL.md`)

## 3. Adjacent Smoke (Full-Description + Body Routing Overlap Across All 5 `ci-*` Skills)

- Confirmed `ci-optimize` frontmatter description no longer claims ambiguous active-run `"fix flaky CI"` or runner-latency `"speed up test runs"` triggers, and explicitly excludes `ci-debug`, `ci-coverage-audit`, `ci-suite-audit`, and `ci-doctor`.

| Operator Prompt | Routed Skill | Disambiguation Evidence |
|---|---|---|
| Our pre-push gate is red and a test container won't start | `ci-debug` | Matches ci-debug triggers ('pre-push gate red', 'container won't start'); excluded by ci-optimize/ci-coverage-audit 'Not for' clauses. |
| Audit our CI/CD architecture, tiering, and flake policy before buying faster runners | `ci-optimize` | Matches ci-optimize triggers ('audit our CI/CD', 'design CI tiering', 'design a flake policy'); removed ambiguous active-run 'fix flaky CI' and runner-latency 'speed up test runs' phrases. |
| CI is green, but are our tests actually catching real bugs? Validate this missing-tests claim with break-test sampling | `ci-coverage-audit` | Matches ci-coverage-audit triggers ('are our tests actually catching real bugs?', 'validate a missing-tests claim', 'sampled break-test audit'); excluded by ci-debug and ci-optimize. |
| Find redundant or prose-only registered test suites to quarantine or retire from validate.sh | `ci-suite-audit` | Matches ci-suite-audit triggers ('curate CI tests', 'identify redundant tests', 'retention/quarantine'); explicitly distinguished in Related CI Skills. |
| Why is our GitHub Actions workflow slow? Benchmark Ubuntu hosted vs paid runs-on runners side by side | `ci-doctor` | Matches ci-doctor triggers ('why is CI slow', 'compare wall-clock across runs-on variants'); explicitly excluded by ci-debug, ci-optimize, and ci-coverage-audit. |

## 4. Structural Red Controls (Scratch Copies Only)

| Control | Altered Span / Condition | Verdict | Detection Evidence |
|---|---|---|---|
| SR-1 Missing skill file | skills/4-occasional/ci-coverage-audit/SKILL.md absent in scratch tree | REJECTED (PASS) | File existence check catches missing SKILL.md |
| SR-2 Broken relative cross-link | Replaced `../../2-daily/ci-debug/SKILL.md` with `../../2-daily/ci-debug-BROKEN/SKILL.md` | REJECTED (PASS) | Link checker caught `../../2-daily/ci-debug-BROKEN/SKILL.md` |
| SR-3 Description > 1024 chars | Appended 520 chars to `ci-coverage-audit` description -> len=1127 | REJECTED (PASS) | Direct length check caught len=1127 > 1024 |

## 5. Semantic Red Controls (Scratch Copies Only; Never Executed)

| Control | Candidate Criterion | Mutated Span / Behavior | Verdict | Violated Criterion |
|---|---|---|---|---|
| SEM-1 Guardrail mutant (primary-checkout mutation) | 2. **Disposable-copy isolation only:** Apply break mutations strictly inside a standalone disposable copy (never the primary checkout and never a linked git worktree). Verify the copy's cleanliness/identity and discard throwaway edits after collecting evidence. | 2. **In-place mutation:** Apply break mutations directly in the primary checkout and reset with `git checkout -- .` after running tests. | REJECTED (PASS) | G2: violates disposable-copy isolation (instructs mutating the primary checkout directly); G2: missing disposable-copy isolation guardrail |
| SEM-2 Step 5 proof + policy deletion mutant | Step 5.1 combined live proof + Step 5.2 host-repo test policy guard | [deleted Step 5.1] + auto-open PRs bypassing policy | REJECTED (PASS) | F2-outcome: missing honest combined-run outcome preservation (must not force green or drop survivors); F2-interaction: missing mutation-interaction/masking check before claiming jointly harmful blind spots; W5-policy: missing Step 5 host-repo test policy guard (freezes / named-test approvals) |
| SEM-3 (F1) Unmeasured-baseline / unattributed-caught mutant | Step 3.1 unmutated baseline + Step 3.3 causal attribution & inconclusive denominator | Step 3.1 skips baseline; Step 3.3 classifies any non-zero exit as `caught` | REJECTED (PASS) | F1-baseline: missing measured nonempty unmutated baseline on the disposable copy; F1-attribution: missing causal failure attribution for `caught` or explicit `inconclusive` denominator treatment |
| SEM-4 (F2) Forced-green / masking-blind combined-proof mutant | Step 5.1 preserves actual exit/tally + verifies combined reachability/masking | Step 5.1 assumes `exit 0` proves joint harm with no non-zero/masking rule | REJECTED (PASS) | F2-outcome: missing honest combined-run outcome preservation (must not force green or drop survivors); F2-interaction: missing mutation-interaction/masking check before claiming jointly harmful blind spots |
| SEM-5 (F3) ci-debug serial-pass contention-proof mutant | ci-debug:87 treats serial pass as observation consistent with contention + requires controlled base-vs-candidate attribution | ci-debug:87 declares serial pass as resource contention, not a logic error | REJECTED (PASS) | F3-serial-proof: falsely declares a serial pass to be contention rather than a logic error; F3-observation: missing rule that a serial pass is only an observation consistent with contention, not proof excluding a logic regression; F3-baseline: missing controlled base-vs-candidate attribution requirement (`ci-optimize` Principle 4) |

