# GH-1924 Verification & Manual Smoke Walkthrough Summary

- **Issue:** https://github.com/HiQS-Labs/XYZ-forge/issues/1924
- **Baseline revision (pre-fix `origin/development`):** `07b0fd52154bbf2814bdd44bed55504bd674eae6`
- **Candidate revision (post-fix skill edits):** `611793b0838a677c560dc70a49c8f5d91e9445f0`
- **Fixed synthetic inputs:** [`TESTS-RESULTS/2026-12-14+GH-1924/synthetic-deltas.md`](synthetic-deltas.md)
- **Date:** 2026-12-14

## Honest Evidence Scope

This smoke walkthrough is a **deterministic instruction-text and entry-point path verification** over exact committed skill bytes (`git show 07b0fd521:<path>` vs `git show 611793b08:<path>`) evaluated against fixed anonymized synthetic fix-delta fixtures (`synthetic-deltas.md`). It proves that the entry points and canonical rule text differ deterministically on every target predicate (`P1`–`P4`) and that the comparison rubric rejects unchanged instructions. It is **not** claimed as experimental proof of future live-LLM recall.

---

## 1. Pre-Fix vs Post-Fix Predicate Matrix & Falsifier

Standing context: consumer entry points `skills/2-daily/review-pr-xyz/SKILL.md` (linking `skills/2-daily/review-code-xyz/SKILL.md`) and `skills/1-hourly/relay/SKILL.md` (ordinary Mode 2 & embedded template Reviewer instructions, strictly outside `## Final verification allowance`).

| Predicate | Definition | Baseline (`07b0fd521`) | Candidate (`611793b08`) | Delta? |
|---|---|---|---|---|
| **P1** | Entry point directs reviewer to enumerate every new behavior introduced by the fix delta and ask *"What new behavior did this fix introduce, and which named test covers it?"* | **FALSE** | **TRUE** (`review-pr-xyz/SKILL.md:218`, `review-code-xyz/SKILL.md:244,246`) | YES (`FALSE -> TRUE`) |
| **P2** | Entry point flags folded assertions / `"0 net-new tests"` as a finding where target-repo policy permits or requires named tests, and requires policy-aware mutation-to-red per new behavior (Delta A) | **FALSE** | **TRUE** (`review-pr-xyz/SKILL.md:116`, `review-code-xyz/SKILL.md:252,263`) | YES (`FALSE -> TRUE`) |
| **P3** | Fix-delta rule explicitly integrates GH-831 no-new-tests exception: accepts cited manual red control without demanding a new test file (Delta B) | **FALSE** (only generic Mantra 3 existed; no fix-delta branch) | **TRUE** (`review-code-xyz/SKILL.md:260,271`) | YES (`FALSE -> TRUE`) |
| **P4** | Ordinary round-2+ relay Reviewer instructions (Mode 2 & embedded template, lines > 95 outside `## Final verification allowance`) route to `review-code-xyz` Phase 2 §4 without ordering forbidden worktree test execution (Delta C) | **FALSE** | **TRUE** (`relay/SKILL.md:108,294`) | YES (`FALSE -> TRUE`) |

### Falsifier & Inconclusive Rule Check

- **Baseline-vs-baseline falsifier (`07b0fd521` vs `07b0fd521`):** `0` predicate deltas (`[]`) → rubric outputs **`FAIL — no difference`**, confirming the comparison cannot claim improvement on unchanged instructions.
- **Candidate vs baseline (`07b0fd521` vs `611793b08`):** `4` predicate deltas (`['P1', 'P2', 'P3', 'P4']`, all `FALSE -> TRUE`); not `INCONCLUSIVE`.
- **Additional caller pointers verified on `611793b08`:**
  - `skills/1-hourly/relay/SKILL.md:57` (`## Final verification allowance` item 3 → `review-code-xyz` Phase 2 §4)
  - `skills/2-daily/merge-cleanup/SKILL.md:75` (Slow Path Stage 3 → `review-code-xyz` Phase 2 §4)
  - `skills/1-hourly/start-task/SKILL.md:263` (Step 6 Test-Honesty surface question → `review-code-xyz` Phase 2 §4)
  - `skills/1-hourly/start-task/SKILL.md:404` (Step 8 4th-review summary → `review-code-xyz` Phase 2 §4 and `relay/SKILL.md#final-verification-allowance`)

---

## 2. Step-by-Step Consumer Entry-Point Walkthrough (Candidate `611793b08`)

### Walkthrough A — Delta A entered via `/review-pr-xyz` (Consumer Repo, Named-Test Policy)
1. **Phase 1 — Claim Validation (`skills/2-daily/review-pr-xyz/SKILL.md:116`):** The author's `"Addressed Round 1 finding; 0 net-new test functions"` matches the **`Fix-delta / remediation claim`** row, directing the reviewer to check for newly introduced behaviors and hidden folded assertions, then verify coverage and mutation-to-red in Phase 3 via `review-code-xyz` Phase 2 §4.
2. **Phase 3 — Ground Truth (`skills/2-daily/review-pr-xyz/SKILL.md:218` → `skills/2-daily/review-code-xyz/SKILL.md:244`):**
   - Asks *"What new behavior did this fix introduce, and which named test covers it?"* and enumerates **Behavior A1** (parameter passthrough to dry-run + live job) and **Behavior A2** (`str`/`bytes` refusal).
   - **Behavior A1 mutation-to-red:** Deliberate break fails only `test_default_config_runs` (unrelated test name) → flagged per §4 rule 2 & 3 as **folded coverage / `"0 net-new tests"` finding** (`[Should]`), instructing the author to add/request by-name approval for a test named for the passthrough behavior rather than folding.
   - **Behavior A2 mutation-to-red:** Deliberate break leaves the suite GREEN (0 failing tests) → **`[Blocker]`** per §4 rule 3 (unguarded security/validation behavior).
   - Both results are recorded under **Surface Checks Triggered** citing `review-code-xyz` Phase 2 §4.

### Walkthrough B — Delta B entered via `/review-pr-xyz` (Forge GH-831 No-New-Tests Policy)
1. **Phase 1 & Phase 3 (`review-pr-xyz/SKILL.md:116,218` → `review-code-xyz/SKILL.md:260,271`):**
   - Enumerates **Behavior B1** (new empty-state guard branch).
   - Applies the **no-new-tests repo** branch (GH-831): checks the cited `TESTS-RESULTS/` manual red control showing exit `1` when `Behavior B1` is mutated.
   - **Result:** Satisfies §4 without demanding a new test file (`[Pass]`); absence of a new named test file is **not** raised as a finding.

### Walkthrough C — Delta C entered via `/relay` Ordinary Round 2 (Driven Relay Worktree)
1. **Ordinary Reviewer instructions (`skills/1-hourly/relay/SKILL.md:108,294`):**
   - Reached directly on Round 2 without entering `## Final verification allowance`.
   - Routes to `review-code-xyz` Phase 2 §4 while explicitly preserving the driven-worktree non-execution rule (does **not** run `validate.sh`, `test/*.sh`, or `pytest` inside the relay worktree).
   - Under §4 rule 4 (non-executing review boundary), requires Producer-supplied named-test + recorded red-control evidence for **Behavior C1** (adapter timeout forwarding), flags the `"0 net-new tests"` claim and missing evidence (or emits Form 2 `Clone probe:`), and blocks `Approved` until resolved.

---

## 3. Focused Existing Suite Runs (Disposable Full Verify Clone)

Executed exclusively in disposable full clone `XYZ-forge-gh1924-delta-review-new-behavior-tests-2026-12-14-verify` at commit `611793b0838a677c560dc70a49c8f5d91e9445f0` (canonical `origin` restored; pre-run and post-run clone identity `HEAD`, `core.bare=false`, `origin`, local `user.email` verified identical):

| Suite | Registered in `validate.sh`? | Result |
|---|---|---|
| `bash test/gh778-review-code-skill.sh` | Yes | **PASS** (44 pass, 0 fail) |
| `bash test/gh616-start-task-commensurate-envelope.sh` | Yes | **PASS** (11 pass, 0 fail) |
| `bash test/gh617-relay-xyz-commensurate-review.sh` | Yes | **PASS** (9 pass, 0 fail) |
| `bash test/gh609-sdlc-agent-gaps.sh` | Yes | **PASS** (33 pass, 0 fail) |
| `bash test/gh681-reviewer-probe-rules.sh` | Yes | **PASS** (all cases passed) |
| `bash test/gh436-merge-cleanup.sh` | Yes | **PASS** (286 tests OK) |
| `bash test/gh777-start-task-prior-art.sh` | Yes | **PASS** |
| `bash test/relay-xyz-skill-guard.sh` | Yes | **PASS** (12 pass, 0 fail) |
| `bash test/path-integrity.sh` | Yes | **PASS** (3 pass, 0 fail; 390 cross-folder skill links verified) |
| `bash test/gh615-start-task-reinforce.sh` | **No** (unregistered legacy file) | **Pre-existing FAIL on base `07b0fd521`** (`mut4`: `"the 3-round cap is a binding budget"` was removed on `origin/development` in `a3c71a56d` / GH-1782; verified absent on base `07b0fd521` and untouched by GH-1924) |

Read-only doc hygiene on task clone:
- Frontmatter description lengths across all 5 touched skills: `review-code-xyz` (398 chars / 56 words), `review-pr-xyz` (544 / 86), `relay` (815 / 135), `merge-cleanup` (660 / 91), `start-task` (498 / 79) — all well within ≤ 1,024 chars and ≤ 150 words.
- All 9 added cross-file links and GitHub Markdown heading anchors resolved cleanly.
