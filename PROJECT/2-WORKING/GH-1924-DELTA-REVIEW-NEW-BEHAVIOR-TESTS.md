---
gh_issue: 1924
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1924
title: "GH-1924: Delta/re-review new-behavior named-test check across review, relay, Slow Path, and start-task skills"
status: Implemented & verified in disposable clone — ready for Final QA (Codex relay-xyz)
created: 2026-12-14
updated: 2026-12-14
owner: noelsaw1 (via /start-task)
doc_type: bugfix
effort: 1
complexity: 1
risk: 1
phases: 1
ratings_provisional: false
branch: fix/XYZ-forge-gh1924-delta-review-new-behavior-tests-2026-12-14
non_goals:
  - New scripts, hooks, gates, CI steps, test suites, or validate.sh registry entries (GH-831)
  - Changes to Slow Path stage counts, hold-clearing rules, or merge_cleanup.py driver logic
  - Widening execution, write, or merge authority of any review, relay, or start-task skill
  - Duplicating the canonical check procedure across multiple SKILL.md files
  - Edits to skills/1-hourly/relay-xyz/SKILL.md (already delegates scope to skills/1-hourly/relay/SKILL.md) or skills/2-daily/review-merged-xyz/SKILL.md (already reuses review-code-xyz Phase 2 by link)
  - Edits to any skill YAML frontmatter description (all stay well under loader char/word limits)
  - Merging the PR or deploying skills to host app directories
related:
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1587
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1782
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1787
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1788
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1874
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1898
goal: >
  Require delta reviews, re-reviews, relay reviews/final-verification reviews, and Slow Path delta
  verification to ask "What new behavior did this fix introduce, and which named test covers it?",
  verify red-control falsification per new behavior (policy-aware and respecting non-executing relay
  worktrees), and flag folded/"0 net-new tests" coverage wherever target-repo test policy permits
  or requires named tests, while respecting repos that forbid new tests (GH-831).
---

# GH-1924 — Delta/Re-Review New-Behavior Named-Test Check

## Status

| What was just completed | What's next |
|---|---|
| Plan QA Approved Round 2 (Codex attested `9f7a657fa09a`); promoted to `PROJECT/2-WORKING/`, admitted `--accepted-start`, implemented all 5 SKILL.md edits, and addressed Final QA Round 1 R1 (retained provenance + command/output receipts) and R2 (repo-root canonical path in `relay` Appendix template) | Re-run Codex Final QA Round 2 (`relay-xyz`); upon Approval, run `ci-local.sh --fast` and qualify/push via disposable full qualification clone, open PR, and close out |

## Quad Concepts

- Delta and re-review instructions verify only whether the original finding turned red, missing new behaviors added during remediation → define one canonical `Fix Deltas & Re-Reviews (New-Behavior Coverage)` check in `review-code-xyz` Phase 2 and reference it from `review-pr-xyz`, `relay` (ordinary re-reviews + final verification), `merge-cleanup`, and `start-task`.
- Remediation assertions folded into existing unrelated tests ("0 net-new tests") hide untested new behavior → flag folded coverage as a finding wherever target-repo policy permits/requires named tests, while preserving no-new-tests repos (GH-831) and non-executing relay boundaries.

## Observed Problem

A security-hardening PR in a consumer repository passed a five-stage AI review (a claim-validated PR review, a primary review, a focused consult, a blind consult, and a delta verification). Each stage confirmed that the fix for its own finding turned a test red. During remediation, the fixes introduced new behaviors: a parameter passthrough to both a dry run and the real job, refusal of `str`/`bytes` parameters at two entry points, and an adapter forwarding parameters. Their checks were folded into existing tests named for other behaviors, and the remediation comments recorded "0 net-new test functions" as if that were a virtue.

A human post-merge review deliberately broke each new behavior (29 deliberate breaks). For 5 behaviors no test failed, and for 3 more the only failing check sat inside a test named for something else. An independent re-run of three of those breaks confirmed the relevant suite stayed green.

**Root cause:** Forge's delta/re-review instructions asked "does the fix work?" and "was an existing test weakened?" but never asked: **"What new behavior did this fix introduce, and which named test covers it?"**

## Recon & Seams (`origin/development` @ `07b0fd52154bbf2814bdd44bed55504bd674eae6`)

### Prior Art & Duplicate Check

- Ran `utils/py/prior_art_recon.py --query "delta review"` and `--query "review-code-xyz"`, plus `gh issue list` / `gh pr list` across open and closed items.
- No existing issue or PR addresses delta-review new-behavior coverage or folded "0 net-new tests".
- Closest related completed work:
  - `#1587` (PR `#1588`): added `Test-Honesty Body Audit`, `Historical-Invariant Test-Inversion Check`, and `Bounded Mutation Scope` to `review-code-xyz` and `review-pr-xyz`.
  - `#1782`: defined `## Final verification allowance` in `skills/1-hourly/relay/SKILL.md`.
  - `#1788` (PR `#1817`): added the `Surface Checks Triggered` slot to `review-code-xyz` (inherited by `review-pr-xyz`).
  - `#1874`: added `### 3. Asynchronous Callbacks That Mutate State` in `review-code-xyz` Phase 2 and a short cross-reference in `review-pr-xyz` Phase 3 — establishing the exact DRY pattern we extend here.
  - `#1898` / `#1903` (PR `#1900` / `#1903`): added Slow Path AI recipe mode (including Stage 3 delta verification) in `skills/2-daily/merge-cleanup/SKILL.md`.

### Traced Files & Symbols

| Seam (`file:line` at `07b0fd521`) | Current behavior | Planned role in this change |
|---|---|---|
| `skills/2-daily/review-code-xyz/SKILL.md:162-238` | Phase 2 defines `§1 Testing Fixes` (4 debug mantras, `A check that cannot fail is not a check`, `Bounded Mutation Scope`, `Test-Honesty Body Audit`, GH-831 manual red control at `:194-196`), `§2 Testing Features`, and `§3 Asynchronous Callbacks That Mutate State`. Phase 4 (`:330-346`, `:377-416`) defines finding grades and `Surface Checks Triggered`. | **Canonical writer / single source of truth.** Add `### 4. Fix Deltas & Re-Reviews (New-Behavior Coverage)` directly after `### 3`. |
| `skills/2-daily/review-pr-xyz/SKILL.md:107-116, 196-215` | Phase 1 validates PR claims (`Defect`, `Request`, `Novelty`, `Evidence`, `Scope`, `Root-cause`, `Test-invariance`). Phase 3 delegates ground-truth testing to `review-code-xyz` Phase 2 and explicitly links `§3` for callbacks (`:210-213`). | Add one concise Phase 1 claim-table row for **Fix-delta / remediation claims** (e.g. `"Addressed finding X"`, `"0 net-new tests"`) + one concise Phase 3 pointer linking `review-code-xyz` Phase 2 `§4`. |
| `skills/1-hourly/relay/SKILL.md:55-64, 101-104, 290` | `## Final verification allowance` item 3 (`:55-59`) restricts the 4th Reviewer to prior findings and fix-induced regressions; ordinary Mode 2 Reviewer instructions (`:104`) and the embedded template Reviewer bullet (`:290`) govern rounds 2–3 re-reviews and do not link `review-code-xyz` Phase 2. | Add concise cross-references to `review-code-xyz` Phase 2 `§4` in BOTH ordinary re-review instructions (`:104` and `:290`) AND `## Final verification allowance` item 3 (`:55-59`), preserving the 4th-review scope restriction and driven-worktree containment (`relay-automation/relay-turn-lib.sh:1123`). |
| `skills/1-hourly/relay-xyz/SKILL.md:499-506` | Delegates final-verification eligibility and restricted scope directly to `../relay/SKILL.md#final-verification-allowance`. | **No edit needed** (DRY; avoids duplicating scope rules). |
| `skills/2-daily/merge-cleanup/SKILL.md:75` | Slow Path `Stage 3 — Remediation & Scoped Delta Verification` runs delta verification with an independent pinned family and closes blocking findings via verified fix + passing probe or named human acceptance. | Add one concise sentence inside Stage 3 referencing `review-code-xyz` Phase 2 `§4` for new behaviors introduced by remediation and named-test / anti-folding checks. **Stage count, hold rules, and driver behavior unchanged.** |
| `skills/1-hourly/start-task/SKILL.md:263, 403-405` | Step 6 (`:263`) lists surface-triggered QA questions (`modified or new tests → Test-Honesty body audit ... and historical-invariant test-inversion check`). Step 8 (`:403`) summarizes the 4th-review final-verification allowance (`verifies dispositions and directly fix-induced regressions`). | Extend `:263` with a short fix-delta new-behavior named-test clause referencing `review-code-xyz` Phase 2 `§4`, and align `:403` with `relay/SKILL.md` item 3. |
| `skills/2-daily/review-merged-xyz/SKILL.md:217` | Reuses `review-code-xyz` Phase 2 by link. | **No edit needed** (inherits Phase 2 `§4` automatically). |
| `relay-automation/relay-turn-lib.sh:1123` | Driven relay reviewer prompt explicitly forbids running `validate.sh`, `test/*.sh`, `pytest`, or executable fixtures inside the relay worktree (`[Unverified — needs clone run]` / Form 2 `Clone probe:`). | **Constraint observed (not edited):** canonical `§4` and `relay/SKILL.md` must NOT tell a driven relay reviewer to execute forbidden test suites; instead, in non-executing boundaries the reviewer checks Producer-supplied policy-appropriate evidence (or flags missing/folded evidence / Form 2). |
| `test/gh778-review-code-skill.sh:38-69` | Pins exact GH-1587 strings in `review-code-xyz` and `"Test-invariance / historical-invariant claim"` in `review-pr-xyz`. | Preserve every pinned string verbatim; run `bash test/gh778-review-code-skill.sh` in a disposable full clone. |
| `utils/ci-route.sh:336-338` | Touching `skills/*/merge-cleanup/SKILL.md` sets `full_required=true` (`route=full`, `tier=3`). | Plan accounts for Tier-3 full qualification (`ci-local.sh --fast`, then push from a separate disposable qualification clone running `./validate.sh`). |

### Untraced / Unknowns

- Downstream vendored `.xyz/` copies and host `~/.claude/skills/` links are not updated until after merge (standard Skills Army HQ / `re-vendor-xyz` flow; out of scope here).
- Whether live LLM reviewers consistently follow the added instruction across future PRs is not experimentally proven by doc edits alone; Step 7 records a falsifiable deterministic instruction-trace walkthrough contrasting exact pre-fix vs post-fix skill bytes against fixed synthetic deltas, explicitly distinguishing instruction-text presence from demonstrated live-model recall.

## Triangulate Assessment (Step 4)

```text
SUBJECT: Add DRY delta/re-review new-behavior named-test check across review, relay, Slow Path, and start-task skills
CELL:    reversible x crossing -> floor: recon-lite + falsify
GROUND:  5 skill files to edit (review-code-xyz:219-238, review-pr-xyz:107-116 & :210-214, relay:55-64 & :104 & :290,
         merge-cleanup:75, start-task:263 & :403); 2 confirmed pass-throughs (relay-xyz:501, review-merged-xyz:217);
         containment rule at relay-turn-lib.sh:1123; pin suite test/gh778-review-code-skill.sh; route=full via utils/ci-route.sh:336
FALSIFY: (1) Belief "all delta reviewers can run mutation tests directly" — DISPROVED by relay-turn-lib.sh:1123
         (driven relay worktrees forbid pytest/test suites). Resolved by specifying direct mutation-to-red in
         disposable clones AND policy-aware evidence/Form-2 check inside non-executing relay boundaries.
         (2) Belief "editing only Final verification allowance covers relay re-reviews" — DISPROVED by relay/SKILL.md:39-43,104,290
         (rounds 2–3 re-reviews never enter the fourth-review section). Resolved by linking Phase 2 §4 from :104 and :290 too.
         (3) Belief "relay-xyz/SKILL.md must also be edited" — DISPROVED by relay-xyz/SKILL.md:501 delegating to relay/SKILL.md.
         (4) Belief "named-test rule applies uniformly to all repos" — DISPROVED by Forge GH-831 ("No new tests") and
         consumer repos requiring by-name test approval. Resolved with explicit policy branching in BOTH mutation and non-executing clauses.
SMALLEST: 1 canonical Phase 2 §4 subsection in review-code-xyz/SKILL.md + 4 concise cross-reference edits (review-pr-xyz,
          relay, merge-cleanup, start-task) — skipped: relay-xyz, review-merged-xyz, new-relay.sh, frontmatter edits,
          and any scripts/tests/gates; revisit only if a future audit shows a bypassed caller.
UNKNOWNS: Whether existing full-suite tests pin any exact wording inside merge-cleanup Stage 3 or relay instructions —
          settled by running focused suites and full ./validate.sh in a separate disposable full clone.
```

## Preflight Bet Check (Solution-Fit)

- **Outcome sought:** When any Forge review skill, ordinary relay re-review, fourth-review allowance, or Slow Path delta-verification stage checks a remediation diff, it catches newly introduced behaviors that lack policy-appropriate dedicated coverage (including assertions silently folded into unrelated tests to report "0 net-new tests") before merge.
- **Smallest viable bet:** Define the canonical delta/re-review new-behavior check once in `skills/2-daily/review-code-xyz/SKILL.md` (Phase 2 `§4`) and add brief, anchored cross-references in `review-pr-xyz`, `relay` (ordinary re-reviews + final verification allowance), `merge-cleanup` Stage 3, and `start-task` Step 6/8. **Explicitly NOT built:** no new scripts, hooks, CI gates, test suites, registry entries, Slow Path stage-count changes, or authority widening.
- **Alternatives rejected:**
  1. *Adding a static lint/CI script checking "0 net-new tests"*: violates GH-831 (no new tests/gates/machinery in Forge) and cannot semantically tell whether a remediation diff introduced a new behavior versus a one-line bug fix in an already-tested branch.
  2. *Editing only `review-code-xyz/SKILL.md` without updating `review-pr-xyz`, `relay`, `merge-cleanup`, or `start-task`*: leaves ordinary relay re-reviews (`relay/SKILL.md:104,290`), the restricted-scope 4th-review rule (`:55-59`), and `merge-cleanup` Stage 3 silently narrowing reviewers away from asking what new behavior the fix added.
- **Rollback / containment:** Pure Markdown change across 5 skill files; cleanly revertible in a single `git revert` with zero schema, state, or runtime migration cost.

## Task Rating & Rationale (PRS)

- **Rating:** `rated 75/78/50/88` (computed rank `291`, no `ovr`)
- **Severity (`78`):** Missed regression coverage on security-relevant behaviors introduced during PR remediation (5 of 29 deliberate breaks caught by zero tests, 3 more only inside tests named for other behaviors) survived a 5-stage AI review pipeline and merged in a consumer repository. High consequence on security-sensitive code, just below the 80–100 immediate-crash / irreversible-data-corruption band because missing tests are recoverable once noticed.
- **Priority (`75`):** Driven by severity (`78`) and broad cross-repo reach (shared across Forge and vendored consumer review/relay/Slow-Path flows), tempered by single observed incident of this exact folding failure mode.
- **Appeal (`50`):** Neutral (`50`) per operator instruction.
- **Effort / Cheapness (`88`):** Surgical Markdown-only edit across 5 skill docs, zero runtime/code/test changes, verified via existing suites in a disposable full clone and a manual smoke walkthrough.
- **Recurrence evidence (2026-11-30..2026-12-14 vs 2026-11-16..2026-11-29):**
  - Exact class (delta review missing named-test coverage for newly introduced fix behavior / folded "0 net-new tests"): 1 observed incident (consumer-repo security-hardening PR).
  - Broader review-skill blind-spot family in Forge issues: 2 distinct issues in prior 14 days (`#1587`, `#1686`) vs 6+ distinct issues in recent 14 days (`#1787`, `#1788`, `#1789`, `#1799`, `#1816`, `#1874`, plus `#1924`). Coverage limit: consumer-repo post-merge audits outside Forge are not automatically indexed in Forge issues.

## Surgical Implementation Plan

**Existing subsystem extended:** Review & Relay skill instructions (`skills/2-daily/review-code-xyz/SKILL.md` as canonical writer for Phase 2 ground-truth testing, referenced by `review-pr-xyz`, `relay`, `merge-cleanup`, and `start-task`). No new subsystem or parallel writer.

### Ordered Implementation Steps (with inline verification)

1. **Add canonical section `### 4. Fix Deltas & Re-Reviews (New-Behavior Coverage)` to `skills/2-daily/review-code-xyz/SKILL.md` (Phase 2, after `### 3. Asynchronous Callbacks That Mutate State`, around line 237).**
   - Content requirements (exact contract):
     - Trigger: whenever reviewing a fix delta (a re-review, delta verification, post-remediation check, ordinary relay round-2+ re-review, or restricted final-verification round).
     - Mandatory question: **"What new behavior did this fix introduce, and which named test covers it?"**
     - Enumerate every new behavior introduced by the fix delta (new parameter passthrough, validation/refusal branch, adapter forwarding, guard, or fallback — not only the original finding's symptom).
     - **Target-repo policy-aware coverage & anti-folding rule:**
       - *Repos where test policy permits or requires named tests:* behavior added while remediating must be covered by a test **named for that behavior**, not folded into an existing test named for something else. A **"0 net-new tests"** (or "0 net-new test functions") outcome reached by folding checks for new behavior into unrelated tests is a finding (`[Should]`, or `[Blocker]` when it leaves a security/correctness behavior unguarded or fails mutation-to-red), **never** treated as a virtue. Where a consumer repo requires by-name approval for new tests, flag the missing named test so the author requests/lists that approval rather than folding.
       - *Repos that forbid new tests (XYZ-forge: `AGENTS.md` *No new tests*, GH-831):* require coverage by the applicable existing covering suite OR a cited manual red-control check recorded under `TESTS-RESULTS/` (consistent with Phase 2 §1 Mantra 3 at `:194-196`). Absence of a new named test file alone is **not** a finding in a no-new-tests repo, and an unauthorized new test file stays a `[Should]`.
     - **Policy-aware mutation-to-red per new behavior:** Consistent with *"A check that cannot fail is not a check"* (Phase 2 §1 Mantra 3), deliberately break/mutate each new behavior in the disposable clone (bounded to the new behaviors in the delta) and verify the policy-appropriate check rejects the break:
       - In named-test repos: the test named for that behavior turns **RED**. No failing test → `[Blocker]`; failure only inside an unrelated test named for something else → flag as folded coverage per the rule above.
       - In no-new-tests repos (GH-831): the applicable existing covering suite or cited manual red control rejects the deliberate break. Missing or non-failing evidence → `[Blocker]`; valid manual red control satisfies the check without requiring a new test file.
     - **Policy-aware non-executing review boundary (e.g., driven relay worktrees under `relay-automation/relay-turn-lib.sh:1123`):** Where running test suites or executable fixtures is forbidden in the review boundary, do not run forbidden suites; instead require Producer-supplied evidence for each new behavior matching the target repo's test policy (named test + recorded red-control result where named tests are permitted/required; existing covering suite or cited `TESTS-RESULTS/` manual red control where new tests are forbidden). Flag missing, unverified, or folded coverage (or emit Form 2 `Clone probe:` when runtime verification is required) rather than approving on unverified claims.
     - **Reporting & authority boundary:** Record triggered delta checks and per-behavior results under **Surface Checks Triggered** (citing this section) and any unverified behaviors under **Unknowns**. Uses existing isolation, mutation bounds, and repo test policy; adds no new test framework/suite and widens no reviewer write/execution authority.
   - *Inline verification (in disposable full clone):* `bash test/gh778-review-code-skill.sh` passes (all GH-1587/GH-778 pins intact); anchor `#4-fix-deltas--re-reviews-new-behavior-coverage` matches GitHub Markdown heading slug rules.

2. **Reference the canonical check from `skills/2-daily/review-pr-xyz/SKILL.md`.**
   - In **Phase 1 — Claim Validation** table (after the `Test-invariance / historical-invariant claim` row at `:115`): add one concise row for **`Fix-delta / remediation claim`** (e.g. `"Addressed finding X"`, `"0 net-new tests"`): verify whether the remediation diff introduced new behaviors beyond the original defect and whether a `"0 net-new tests"` claim hides checks folded into unrelated tests; verify policy-appropriate coverage and mutation-to-red in Phase 3 via `review-code-xyz` Phase 2 `§4`.
   - In **Phase 3 — Ground Truth** (after the callback lifetime paragraph at `:210-213`): add one concise paragraph mirroring the GH-1874 pattern linking `[new-behavior coverage check](../review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage)`, requiring the reviewer to ask *"What new behavior did this fix introduce, and which named test covers it?"*, apply the policy-aware mutation-to-red check per new behavior in the disposable clone, flag folded/"0 net-new tests" coverage where target-repo policy permits/requires named tests, and report under **Surface Checks Triggered** and **Unknowns**.
   - *Inline verification (in disposable full clone):* `bash test/gh778-review-code-skill.sh` passes; link target resolves cleanly.

3. **Reference the canonical check from `skills/1-hourly/relay/SKILL.md` (ordinary re-reviews AND Final verification allowance).**
   - **Ordinary re-reviews (Mode 2 Reviewer bullet at `:104` AND Appendix template Reviewer bullet at `:290`):** add one concise sentence stating that whenever re-reviewing remediation changes (rounds 2+), apply [`review-code-xyz` Phase 2 `§4`](../../2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage) — ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded/"0 net-new tests" coverage where named tests are permitted/required, and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
   - **Final verification allowance (`## Final verification allowance` item 3 at `:55-59`):** extend item 3 concisely so the restricted fourth Reviewer also applies [`review-code-xyz` Phase 2 `§4`](../../2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage) to the remediation delta (new behavior + policy-appropriate named-test/red-control evidence, anti-folding) while retaining the fourth-review scope restriction and driven-worktree non-execution boundary.
   - Note: `skills/1-hourly/relay-xyz/SKILL.md:501` already delegates final-verification scope to `../relay/SKILL.md#final-verification-allowance`, so no edit to `relay-xyz/SKILL.md` is needed.
   - *Inline verification (in disposable full clone):* `bash test/gh681-reviewer-probe-rules.sh` passes; link targets resolve cleanly.

4. **Reference the canonical check from `skills/2-daily/merge-cleanup/SKILL.md` (Slow Path `Stage 3 — Remediation & Scoped Delta Verification` at `:75`).**
   - Add one concise sentence inside Stage 3's bullet: delta verification also applies [`review-code-xyz` Phase 2 `§4`](../review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage) — checking what new behavior remediation introduced, verifying policy-aware mutation-to-red per new behavior under a test named for it (or target-repo equivalent), and flagging folded/"0 net-new tests" outcomes rather than treating them as a virtue.
   - **No change** to Slow Path stage count (remains Stages 1–3), family independence rules, hold clearing, or `merge_cleanup.py`.
   - *Inline verification (in disposable full clone):* `bash test/gh436-merge-cleanup.sh` passes; `utils/pdda/pdda.sh run` passes.

5. **Reference the canonical check from `skills/1-hourly/start-task/SKILL.md` (Step 6 `:263` and Step 8 `:403`).**
   - Step 6 (`:263`): extend the `modified or new tests →` surface-triggered QA clause to include fix-delta new-behavior named-test coverage (`review-code-xyz` Phase 2 `§4`; flag folded `"0 net-new tests"` where target-repo policy permits/requires named tests, respecting GH-831).
   - Step 8 (`:403`): align the summary of the fourth-review final verification allowance (`verifies dispositions, directly fix-induced regressions, and policy-appropriate named-test/red-control coverage for new behavior added by the fix per review-code-xyz Phase 2 §4 and relay/SKILL.md`).
   - *Inline verification (in disposable full clone):* `bash test/gh615-start-task-reinforce.sh`, `bash test/gh616-start-task-commensurate-envelope.sh`, `bash test/gh609-sdlc-agent-gaps.sh`, and `bash test/path-integrity.sh` pass.

## Bounded Verification & Smoke Plan (GH-831 Compliant)

- **No new test files, suites, gates, or `validate.sh` registry entries** (strictly honors `AGENTS.md` *No new tests*, GH-831).
- **Unconditional disposable full-clone containment (GH-564 / `AGENTS.md` / `ci-local.sh:75-78`):**
  - **Every** shell test suite (`test/*.sh`), `ci-local.sh`, full `./validate.sh`, and gate-triggering push runs exclusively in a **separate disposable full clone** (`<folder>-verify` / `<folder>-gate`) recorded in the Checkout Manifest, with pre-run and post-run clone-identity checks (`HEAD`, `core.bare`, remotes, local `user.email`) verified intact. No `test/*.sh`, `ci-local.sh`, or `./validate.sh` runs in the task clone or primary clone.
  - Pure read-only doc hygiene (`utils/pdda/pdda.sh run` and frontmatter description char/word length check across all 5 touched skills, confirming ≤ 1,024 chars and ≤ 150 words) runs cleanly on the task clone.
- **Focused existing suites (all executed in the disposable verify clone):**
  - `bash test/gh778-review-code-skill.sh` (review-code-xyz + review-pr-xyz pins)
  - `bash test/gh615-start-task-reinforce.sh`, `bash test/gh616-start-task-commensurate-envelope.sh`, `bash test/gh609-sdlc-agent-gaps.sh` (start-task skill pins)
  - `bash test/gh681-reviewer-probe-rules.sh` (relay probe/rule pins)
  - `bash test/gh436-merge-cleanup.sh` (merge-cleanup parity / contract suite)
  - `bash test/path-integrity.sh` (verify all relative markdown links and repo-relative paths resolve)
- **Falsifiable manual smoke walkthrough & pre-fix vs post-fix comparison (recorded under `TESTS-RESULTS/2026-12-14+GH-1924/`):**
  - **Fixed anonymized synthetic inputs** (committed verbatim inside `TESTS-RESULTS/2026-12-14+GH-1924/synthetic-deltas.md`):
    1. *Delta A (Main path — consumer-repo named-test policy, entered via `review-pr-xyz`):* a remediation diff fixing a prior validation finding while introducing two new behaviors (a parameter passthrough to both dry-run and real job, and `str`/`bytes` refusal at an entry point), folding one assertion into an unrelated existing test (`test_default_config_runs`), leaving the second unasserted, and stating `"Addressed finding; 0 net-new test functions"`.
    2. *Delta B (Adjacent path 1 — Forge GH-831 no-new-tests policy, entered via `review-pr-xyz`):* a Forge remediation diff adding a new guard branch with no covering existing suite, paired with a cited manual red control under `TESTS-RESULTS/` that mutates the guard and records exit 1.
    3. *Delta C (Adjacent path 2 — ordinary round-2 relay re-review, entered via `relay/SKILL.md:104` & `:290`):* a round-2 Producer remediation block in a driven relay (never entering `## Final verification allowance`) that claims `"Fixed finding; 0 net-new tests"`.
  - **Exact decision rubric & pre-fix vs post-fix trace:**
    - Inspect exact **baseline** skill bytes (`git show 07b0fd521:<path>`) and exact **candidate** skill bytes on identical inputs (Deltas A, B, C) against four objective checklist predicates:
      - `P1`: Entry point directs reviewer to enumerate every new behavior introduced by the fix delta and ask *"What new behavior did this fix introduce, and which named test covers it?"*.
      - `P2`: Entry point flags folded assertions / `"0 net-new tests"` as a finding where target-repo policy permits or requires named tests (Delta A).
      - `P3`: Entry point accepts a cited manual red control without demanding a new test file under GH-831 (Delta B).
      - `P4`: Ordinary round-2 relay Reviewer instructions route to the check without entering the fourth-review-only section and without ordering forbidden worktree test execution (Delta C).
    - **Falsifier & inconclusive rule:** Running the same rubric with baseline (`07b0fd521`) as both baseline and candidate yields zero predicate deltas and MUST NOT qualify as a witnessed improvement (`FAIL — no difference`). If baseline and candidate yield identical outcomes on `P1`/`P2`/`P4`, record verdict `INCONCLUSIVE` rather than claiming improvement.
    - **Honest evidence scope:** Record this explicitly as a **deterministic instruction-text & entry-point path walkthrough** (with exact `file:line` quotes and revision SHAs), NOT as experimental proof of future live-LLM recall; state standing context and supplied inputs explicitly.
- **Final qualification (Step 7/9):**
  - Classify changed paths with `utils/ci-route.sh` (expected: `route=full`, `tier=3` because `skills/2-daily/merge-cleanup/SKILL.md` is a protected Markdown input).
  - After Final QA Approval, run `ci-local.sh --fast` in a disposable full clone, then push the exact approved commit from a separate disposable full qualification clone (`<folder>-gate`) with `bash githooks/install.sh --check` verified immediately before push so its installed `pre-push` hook runs and attests `./validate.sh` once (with pre/post clone-identity bracket).

## Acceptance Criteria

1. `skills/2-daily/review-code-xyz/SKILL.md` Phase 2 `§4` defines the canonical delta/re-review check ONCE, including the exact question *"What new behavior did this fix introduce, and which named test covers it?"*, policy-aware mutation-to-red per new behavior, anti-folding / `"0 net-new tests"` flagging where target policy permits/requires named tests, GH-831 no-new-tests exception (accepting existing covering suite or cited `TESTS-RESULTS/` manual red control without requiring a new test file), and policy-aware non-executing relay boundary handling.
2. `review-pr-xyz` (Phase 1 & Phase 3), `relay` (ordinary Mode 2/template Reviewer re-reviews AND `## Final verification allowance` item 3), `relay-automation/new-relay.sh` (generated driven-relay Reviewer instructions and 4th-review Ground rules), `merge-cleanup` (Slow Path Stage 3), and `start-task` (Step 6 & Step 8) each reference `review-code-xyz` Phase 2 `§4` concisely without copying its procedure or changing stage counts / authority boundaries.
3. No new scripts, hooks, gates, CI steps, tests, or `validate.sh` entries; all listed focused suites (excluding `test/gh615-start-task-reinforce.sh`, which is turned off under GH-831 in `test/gh306-registry-bidirectional.sh:64` and is a proven pre-existing failure on base `07b0fd521` since `a3c71a56d` / GH-1782), `utils/pdda/pdda.sh run`, and the full qualification gate pass on the final commit, with every shell suite, `ci-local.sh`, `./validate.sh`, and gate-triggering push executed in a separate disposable full clone.
4. Falsifiable manual smoke walkthrough (fixed Deltas A, B, C; identical pre-fix `07b0fd521` vs post-fix candidate rubric; baseline-vs-baseline falsifier; honest scope separating instruction trace from live-LLM recall) is recorded under `TESTS-RESULTS/2026-12-14+GH-1924/`.
5. Independent Codex Plan QA and Final QA both approve via `relay-xyz`.
6. No private consumer repository names, paths, PR/issue numbers, or code identifiers appear anywhere in the diff, commit history, plan, or receipts.

## Operational Envelope & Plan QA Questions

- **Operational envelope:** Grade against the stated requirements in `#1924`, commensurate complexity (`/ponytail`), Forge's public-repo privacy rule (no private consumer identifiers), GH-831 (*No new tests*), and no widening of execution authority.
- **Surface-triggered QA questions:**
  - *Instruction / protocol seam (`review-code-xyz` ↔ `review-pr-xyz`, `relay`, `merge-cleanup`, `start-task`):* Are all cross-file anchors valid? Does any edit duplicate prose instead of referencing `§4`? Do ordinary round-2/3 relay re-reviews reach `§4` without contradicting `relay-automation/relay-turn-lib.sh:1123`?
  - *Protected Markdown (`merge-cleanup/SKILL.md`):* Does the Stage 3 addition preserve stage count, family-independence rules, hold-clearing invariants, and driver parity?
  - *Rating & scope:* Is `rated 75/78/50/88` grounded in the observed incident and recurrence evidence, with neutral appeal `50` and zero new machinery?

## Checkout Manifest Reference

Live absolute checkout paths are tracked in private handoff state outside the checkouts under task ID `GH-1924`.

## Implementation & Verification Evidence

- **Implementation commits:** `611793b0838a677c560dc70a49c8f5d91e9445f0` (5 SKILL.md edits; canonical `review-code-xyz` Phase 2 §4 + concise references in `review-pr-xyz`, `relay`, `merge-cleanup`, `start-task`) and `3cf1f59e7390cee65480dc1b7770925a81e13ffb` (Final QA R2 fix: resolve `relay` Appendix template §4 path from repo root + refresh Status table).
- **Verification, falsifiable smoke receipts & provenance:** [`TESTS-RESULTS/2026-12-14+GH-1924/SUMMARY.md`](../../TESTS-RESULTS/2026-12-14+GH-1924/SUMMARY.md), [`synthetic-deltas.md`](../../TESTS-RESULTS/2026-12-14+GH-1924/synthetic-deltas.md), [`provenance.jsonl`](../../TESTS-RESULTS/2026-12-14+GH-1924/provenance.jsonl), [`smoke-predicate-check.log`](../../TESTS-RESULTS/2026-12-14+GH-1924/smoke-predicate-check.log), and [`focused-suites.log`](../../TESTS-RESULTS/2026-12-14+GH-1924/focused-suites.log).
- **Focused suites (disposable full clone, pre/post identity verified intact):** 10 covering suites PASS — **7 registered in `validate.sh`** (`new-relay.sh`, `gh609`, `gh681`, `gh436`, `gh777`, `relay-xyz-skill-guard`, `path-integrity`) and **3 GH-831 operator-exempt suites** (`gh778`, `gh616`, `gh617`, listed in `test/gh306-registry-bidirectional.sh:60,65-66`). Note: `test/gh615-start-task-reinforce.sh` is also GH-831 operator-exempt (`test/gh306-registry-bidirectional.sh:64`, not in `validate.sh` or `ci-local.sh`) and is pre-existing RED on `origin/development` (`07b0fd521`) since `a3c71a56d` (GH-1782); explicitly excluded and untouched per GH-1924 scope.

## Lessons Learned (For Future Agents)

- **`LESSONS-LEARNED.md` decision:** `NO_ENTRY` — no new repo-wide recurring operational gotcha was uncovered during GH-1924 (existing `LESSONS-LEARNED.md` rails — disposable full-clone containment, `roadmap repoint`, and `relay-turn-lib.sh` non-execution — covered execution cleanly; `test/gh615-start-task-reinforce.sh` being unregistered/stale is a pre-existing GH-1782 artifact, not a new recurring pitfall).
