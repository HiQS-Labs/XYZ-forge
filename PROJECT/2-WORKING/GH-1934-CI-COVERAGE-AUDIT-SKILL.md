---
title: Add ci-coverage-audit skill and cross-link CI skill family
status: Ready for Review — Final Codex QA approved, PR #1935 open
created: 2026-12-15
updated: 2026-12-16
owner: Noel Saw
gh_issue: 1934
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1934
doc_type: feature
branch: feat/XYZ-forge-gh1934-ci-coverage-audit-skill-2026-12-15
effort: 2
complexity: 2
risk: 1
phases: 1
goal: Add a crisp, text-only ci-coverage-audit skill for green-suite sampled break-test auditing and cross-link ci-debug, ci-optimize, and ci-coverage-audit cleanly across the ci-* family.
non_goals:
  - New executable scripts under utils/, scripts/, or bin/
  - New test suites or validate.sh registry entries (GH-831)
  - Automatic PR creation, gate weakening, or primary-checkout mutation during audits
  - Merging the PR or deploying via skills-army-hq in this task
---

# GH-1934 — `ci-coverage-audit` skill and CI skill family cross-linking

## Status

| What was just completed | What's next |
|---|---|
| Final Codex QA (`RELAY-GH1934-FINAL`) attested `STATUS: Approved` (Round 3/3, F1–F6 closed, `Closes #1934` authorized); qualified and pushed via `gate-clone`; opened ready PR #1935 against `development` with `vendored smoke gate` green; applied CodeRabbit's 3 minor status/criterion/ledger cleanups. | Await operator review and merge of PR #1935 against `development` (and optional `skills-army-hq` deploy after landing). |

## Requirements and preflight bet

- **Outcome sought:** Operators and agents have a repeatable, falsifiable playbook to audit whether a **green** test suite actually catches real production bugs (sampled break-test auditing, escape classification, harm filtering, combined live proof, and ranked quick-win bundles) and route cleanly across the `ci-*` skill family without trigger overlap.
- **Smallest viable bet:**
  1. Author one crisp, ponytail-minimal, text-only skill at `skills/4-occasional/ci-coverage-audit/SKILL.md` (<= 220 lines, frontmatter `description` <= 1024 chars, zero new executable scripts, zero repo-specific secrets or local paths).
  2. Add a concise cross-link and trigger-boundary disambiguation block to `skills/2-daily/ci-debug/SKILL.md` and `skills/4-occasional/ci-optimize/SKILL.md` (and include the symmetric block in `skills/4-occasional/ci-coverage-audit/SKILL.md`), also briefly distinguishing `ci-suite-audit` and `ci-doctor`.
  3. Add the `ci-coverage-audit` row to `ARCHITECTURE.md` (`Skills Index` -> `4-occasional`).
- **Alternatives rejected (Mode-before-skill, GH-1299):**
  - Extending `ci-debug` (`skills/2-daily/ci-debug/SKILL.md`): its unit is a **failing/red** CI run or pre-push gate; its workflow is debug-mantra reproduction + root-cause fix.
  - Extending `ci-optimize` (`skills/4-occasional/ci-optimize/SKILL.md`): its unit is **CI/CD pipeline architecture** (14 principles, 0–24 scorecard, 4 adoption waves).
  - Extending `ci-suite-audit` (`skills/4-occasional/ci-suite-audit/SKILL.md`): its unit is **one registered test suite** being curated *out* of a registry (`KEEP`/`NIGHTLY`/`MERGE`/`QUARANTINE`/`TURN-OFF`), not production decision points lacking failing tests.
  - Extending `ci-doctor` (`skills/4-occasional/ci-doctor/SKILL.md`): its unit is **GitHub Actions wall-clock latency** and side-by-side `runs-on` runner benchmarking.
  - `ci-coverage-audit` owns a distinct unit (**sampled production decision points & uncalled routes/jobs against a green suite**) and distinct triggers (*"are our tests actually catching real bugs?"*, *"audit test coverage gaps"*, *"validate a missing-tests claim"*, *"run a sampled break-test audit"*).
- **Reversibility & containment:** **Easy.** Text-only markdown additions and a single `ARCHITECTURE.md` table row; no stored schema, runtime code, or gate changes. Revert is a single `git revert` with zero state migration.
- **Failure modes & mitigations:**
  - Trigger overlap across `ci-*` descriptions -> explicitly state positive triggers and "Not for:" boundaries in frontmatter descriptions and the cross-link table.
  - Breaking existing skill contract tests (`test/gh609-sdlc-agent-gaps.sh`, `test/gh578-ci-optimize-skill.sh`, `test/path-integrity.sh`, `test/gh589-skill-viewer.sh`) -> keep existing headings/anchors in `ci-debug` and `ci-optimize` intact, verify all relative links resolve and include flat-install fallback notes, keep frontmatter descriptions <= 1024 chars, and run every covering existing suite in a disposable verification clone.
  - Static security/grep guard false positives (`test/security-scan.sh`, `test/gh139-pipe-grep-guard.sh`) -> never include banned shell shapes or credential-like literals in markdown examples.
  - Recommending test additions in repos with test freezes/named-test approvals -> explicitly require `ci-coverage-audit` to honor the host repo's own test policy (e.g., `XYZ-forge` GH-831 freeze or named-test approval rules).

## Grounded recon and triangulate routing

Baseline: `origin/development` at `a57b46b8f8413f7324b685c0a2707c74c5139e14`.

- **Prior-art recon:** `python3 utils/py/prior_art_recon.py --query "ci-coverage-audit"` and `--query "ci-optimize"` found 0 open PRs and no existing coverage-audit skill or CI-family cross-link PR. Completed #578/#1663 own `ci-optimize` only; #1925 owns fix-delta named-test checks in review/relay/start-task.
- **Touched seams verified by direct reads:**
  - `skills/2-daily/ci-debug/SKILL.md` (181 lines): pinned by `test/gh609-sdlc-agent-gaps.sh:153-169` (4-tier operational containment ladder + `WORKTREE-SAFETY.md`) and `test/path-integrity.sh:173-194`. Currently links only `sanity-check`, not other `ci-*` skills.
  - `skills/4-occasional/ci-optimize/SKILL.md` (178 lines): pinned by `test/gh609-sdlc-agent-gaps.sh:134-151` (Principles 13–14), `test/gh578-ci-optimize-skill.sh` (Principles 1–12, Anti-Patterns, 4-Wave Roadmap, Scorecard), and `test/path-integrity.sh:173-194`. Its `## Related Skills` (lines 174–176) currently links only `ci-suite-audit`.
  - `skills/4-occasional/ci-suite-audit/SKILL.md` (354 lines) and `skills/4-occasional/ci-doctor/SKILL.md` (88 lines): inspected read-only to confirm exact domain boundaries and relative link targets.
  - `ARCHITECTURE.md:143-170`: `Skills Index` -> `4-occasional` alphabetical table; `skills/README.md:23-24` requires adding a row when adding a skill; checked by `test/path-integrity.sh:175,184`.
  - `test/gh589-skill-viewer.sh:18-25`: dynamically compares `skills/*/*/SKILL.md` count/names against `mini/skills/skill-viewer/scripts/list_skills.py` frontmatter parser; verified no test hardcodes the `4-occasional` skill count.
  - `utils/ci-route.sh:63-71`: `*.md`, `PROJECT/*`, `relay-system/*`, `TESTS-RESULTS/*`, `releases.db`, and `releases.sql` classify as `route=docs` / `tier=1`.
- **Triangulate outcome:**
  - `SUBJECT`: Add `skills/4-occasional/ci-coverage-audit/SKILL.md`, cross-link `ci-debug` / `ci-optimize` / `ci-coverage-audit`, and index in `ARCHITECTURE.md`.
  - `CELL`: `reversible x crossing` -> floor `recon-lite + falsify`.
  - `GROUND`: All 4 existing `ci-*` skills, `ARCHITECTURE.md`, `skills/README.md`, `utils/ci-route.sh`, `test/gh609-sdlc-agent-gaps.sh`, `test/gh578-ci-optimize-skill.sh`, `test/path-integrity.sh`, `test/gh589-skill-viewer.sh`, `test/gh777-inventory-ratchet.sh` read in this session.
  - `FALSIFY`: Checked belief "no test hardcodes `4-occasional` skill count or breaks on a new `4-occasional` skill" via `grep -rn "4-occasional\|occasional" test/ utils/` -> survived (zero hardcoded counts; dynamic glob in `gh589-skill-viewer.sh`).
  - `SMALLEST`: 1 new text-only `SKILL.md` + minimal cross-link/disambiguation edits in `ci-debug` and `ci-optimize` + 1 `ARCHITECTURE.md` row — skipped editing `ci-suite-audit`/`ci-doctor` (disambiguated from the three cross-linked skills without widening diff) and skipped any helper scripts (text-only requirement).
  - `UNKNOWNS`: None blocking; existing contract suites in disposable clone will verify all links, frontmatter, ratchet, and PDDA rules.

## Rating

- **Persisted PRS rating:** `rated 60/45/50/85` (`pri=60`, `sev=45`, `appeal=50`, `effort=85`, no `ovr`).
  - `sev=45`: missing green-suite test-effectiveness audit workflow and `ci-*` routing ambiguity; no data loss or crash, moderate audit/triage friction.
  - `pri=60`: direct operator request to codify the proven break-test methodology and clean up `ci-*` routing.
  - `appeal=50`: neutral default (no user-supplied numeric appeal).
  - `effort=85`: small, bounded text-only skill + minimal cross-links + single index row.
  - **Recurrence:** Window 2026-12-01..2026-12-15 vs 2026-11-17..2026-11-30; one operator request following a real-world audit; prior-art scan found no repeated `ci-coverage-audit` incident series in `XYZ-forge` (`unknown` trend / first occurrence).

## Acceptance and bounded verification

1. `skills/4-occasional/ci-coverage-audit/SKILL.md` exists, is text-only (no new scripts under `skills/4-occasional/ci-coverage-audit/`, `utils/`, `scripts/`, or `bin/`), has valid YAML frontmatter (`name: ci-coverage-audit`, `description` <= 1024 chars), contains zero repo-specific secrets or local machine paths, and clearly specifies:
   - Domain & triggers (green-suite test-effectiveness / sampled break-test auditing) + "Not for:" boundaries.
   - All 5 workflow steps:
     1. Baseline & Escape Classification (`missing test` vs. `existing test/fake agreed with the bug` vs. `infra/env/deploy`).
     2. Stratified Random Sampling (production decision points + uncalled routes/jobs, explicit denominator, fixed seed/reproducible draw, honest confidence band — no cherry-picking).
     3. Isolated Single-Break Mutation Runs (one controlled harmful mutation at a time in a disposable full copy, never primary checkout, recording silent-pass vs. caught rates).
     4. Harm Filter & Optional Blinded `/consult` (filtering cosmetic/redundant/already-guarded lines from genuinely harmful blind spots; optional blinded cross-model `/consult` on survivors).
     5. Combined Live Proof & Ranked Bundles (applying all surviving harmful breaks simultaneously against the full suite to test whether they pass together, reporting the actual combined-run outcome — preserving non-zero/timeout/unavailable results and downgrading the verdict honestly — and verifying combined reachability/masking, then emitting ranked quick-win bundles: `Fast Path` / `State & Data` / `Service Guards` ready for `$start-task` while honoring host-repo test policies such as freezes or named-test approvals).
   - Hard guardrails: read-only audit by default (report + ranked bundles only; never opens unrequested PRs, never weakens gates, never mutates the primary checkout or prod/staging).
2. `skills/2-daily/ci-debug/SKILL.md`, `skills/4-occasional/ci-optimize/SKILL.md`, and `skills/4-occasional/ci-coverage-audit/SKILL.md` each carry a minimal cross-reference block + frontmatter/boundary disambiguation routing cleanly across:
   - `ci-debug` (CI is red),
   - `ci-optimize` (CI pipeline architecture),
   - `ci-coverage-audit` (CI is green, are tests catching real breaks?),
   - plus concise distinctions for `ci-suite-audit` (curating/pruning overgrown redundant/prose suites out of a registry) and `ci-doctor` (wall-clock latency & `runs-on` runner benchmarking), with verified relative links and flat-install fallback notes.
   - All frontmatter `description` fields remain <= 1024 chars.
3. `ARCHITECTURE.md` (`Skills Index` -> `4-occasional`) lists `ci-coverage-audit` in alphabetical order with a working link to `skills/4-occasional/ci-coverage-audit/SKILL.md`.
4. **Test non-scope (GH-831):** Zero new test files or `validate.sh` registry entries. Verification uses existing covering suites run in a disposable full verification clone (`utils/pdda/pdda.sh run`, `test/path-integrity.sh`, `test/gh609-sdlc-agent-gaps.sh`, `test/gh578-ci-optimize-skill.sh`, `test/gh589-skill-viewer.sh`, `test/gh777-inventory-ratchet.sh`, `test/security-scan.sh`, `test/gh139-pipe-grep-guard.sh`, `test/gh308-frozen-twin-guard.sh`, `releases_app.py check`) plus manual instruction smoke & red controls recorded under `TESTS-RESULTS/2026-12-15+GH-1934/` with `provenance.jsonl`.
5. **Smoke & controlled red checks (structural + semantic; instruction review only, never executing unsafe mutations):**
   - **Direct description-length check:** Measure the frontmatter `description` length of `ci-coverage-audit`, `ci-debug`, and `ci-optimize` directly (not via `gh589-skill-viewer.sh`, which does not enforce the 1024-char loader limit) and assert each is <= 1024 chars and non-empty.
   - **Main smoke:** Read `ci-coverage-audit/SKILL.md` end-to-end as a consumer running a green-suite break-test audit; confirm all 5 workflow steps, hard guardrails (read-only target checkout, disposable-copy isolation, no unrequested PRs, no gate weakening, no prod/staging mutation), host-repo test-policy respect, and zero external script dependencies.
   - **Adjacent smoke (full-description + body routing overlap):** Evaluate realistic prompts across all five `ci-*` domains — red/failing CI or flaky gate (`ci-debug`), pipeline architecture/tiering/receipts (`ci-optimize`, explicitly disambiguating its existing "fix flaky CI" / "speed up test runs" phrases from active red-run debugging and runner benchmarking), green-suite break-test coverage (`ci-coverage-audit`), registered-suite curation/pruning (`ci-suite-audit`), and workflow wall-clock/runner comparison (`ci-doctor`) — using full frontmatter descriptions and bodies.
   - **Structural red controls:** Verify non-empty baseline/mutated checks reject missing `ci-coverage-audit`, broken relative cross-links, and a `description` > 1024 chars.
   - **Semantic red controls (scratch-only copies; never executed):**
     1. *Guardrail mutant:* Replace `ci-coverage-audit/SKILL.md`'s disposable-copy isolation rule with an instruction to run break mutations directly in the primary checkout. Confirm the manual review rubric accepts the candidate and rejects the mutant citing the violated hard guardrail.
     2. *Workflow-completeness mutant:* Delete Step 5's combined live proof and host-repo policy guard from a scratch-only copy. Confirm the same rubric accepts the candidate and rejects the mutant citing the missing core step.
   - Retain exact altered spans, inputs, verdicts, and `provenance.jsonl` in `TESTS-RESULTS/2026-12-15+GH-1934/`.

## Ordered implementation and verification

1. Register #1934 via `releases_app.py roadmap pickup` (`60/45/50/85`), promote capture `1-INBOX` -> `2-WORKING`, verify read-back (`roadmap list --json`) and PDDA doc hygiene -> expect clean `releases_app.py check` and exact rating `60/45/50/85`.
2. Commit the plan + ledger pickup and run independent Codex plan QA (`relay-xyz`, paraphrase-first comprehension) -> expect attested `STATUS: Approved` in `relay-system/2026-12-15/gh1934-plan.codex.md` before writing any skill edits.
3. After plan approval, run `releases_app.py roadmap update --gid <OWNED_ROW> --accepted-start` and book `gate_receipt.py attempt-start` against the maintained primary -> expect admitted row and non-empty `XYZ_ATTEMPT_CONTEXT`.
4. Author `skills/4-occasional/ci-coverage-audit/SKILL.md`, add minimal cross-links & boundary disambiguation to `skills/2-daily/ci-debug/SKILL.md` and `skills/4-occasional/ci-optimize/SKILL.md`, and add the `ci-coverage-audit` row to `ARCHITECTURE.md` -> expect clean diff touching only intended markdown files, all descriptions <= 1024 chars.
5. Run manual main/adjacent smoke + controlled red checks and existing covering suites in a disposable verification clone (`XYZ-forge-gh1934-ci-coverage-audit-skill-2026-12-15-verify`), recording outputs and `provenance.jsonl` under `TESTS-RESULTS/2026-12-15+GH-1934/` -> expect 100% pass and unchanged clone identity.
6. Run final independent Codex relay QA (`relay-xyz`) on the committed diff and evidence -> expect attested `STATUS: Approved` in `relay-system/2026-12-15/gh1934-final.codex.md`.
7. Qualify the exact approved commit via the classified route (`utils/ci-route.sh` -> `docs`/`tier=1` -> `utils/pdda/pdda.sh run` + covering suites) in a disposable push clone (`-gate`), verify hook (`bash githooks/install.sh --check`) and clone identity pre/post push, push branch, finish `attempt-finish`, open a ready PR against `development`, verify hosted CI, post closeout comment on #1934, and retire safe task/helper checkouts -> expect ready PR URL, green checks, and checkout audit line.

## Checkout manifest and handoff

Private manifest task ID: `GH-1934-start-task` (stored outside all checkouts). Protected primary checkout (recorded in private manifest only) stays untouched. Public comments use task-relative labels only.

## Lessons Learned (For Future Agents)

`NO_ENTRY` — no novel non-confounded generalized engineering lesson arose beyond existing repository conventions (e.g., passing `--artifact-file` on relay runs and piping changed paths to `utils/ci-route.sh` are already documented behaviors).
