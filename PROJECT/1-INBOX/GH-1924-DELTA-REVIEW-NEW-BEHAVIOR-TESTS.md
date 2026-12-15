---
gh_issue: 1924
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1924
title: "GH-1924: Delta/re-review new-behavior named-test check across review, relay, Slow Path, and start-task skills"
status: Plan drafted — awaiting Codex Plan QA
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
  Require delta reviews, re-reviews, relay final-verification reviews, and Slow Path delta
  verification to ask "What new behavior did this fix introduce, and which named test covers it?",
  mutate each new behavior to red (or verify Producer-supplied red-control evidence in non-executing
  relay worktrees), and flag folded/"0 net-new tests" coverage wherever target-repo test policy
  permits or requires named tests, while respecting repos that forbid new tests (GH-831).
---

# GH-1924 — Delta/Re-Review New-Behavior Named-Test Check

## Status

| What was just completed | What's next |
|---|---|
| Initial recon at `origin/development` (`07b0fd521`), prior-art scan, `triangulate` pass, PRS rating (`75/78/50/88`), and surgical DRY plan drafted in `PROJECT/1-INBOX/` | Run independent Codex Plan QA (`relay-xyz`) on this plan; upon Approval, promote to `PROJECT/2-WORKING/`, admit `--accepted-start`, execute edits, smoke-walkthrough, run Final QA, and qualify/push PR |

## Quad Concepts

- Delta and re-review instructions verify only whether the original finding turned red, missing new behaviors added during remediation → define one canonical `Fix Deltas & Re-Reviews (New-Behavior Coverage)` check in `review-code-xyz` Phase 2 and reference it from `review-pr-xyz`, `relay`, `merge-cleanup`, and `start-task`.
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
| `skills/2-daily/review-code-xyz/SKILL.md:162-238` | Phase 2 defines `§1 Testing Fixes` (4 debug mantras, `A check that cannot fail is not a check`, `Bounded Mutation Scope`, `Test-Honesty Body Audit`), `§2 Testing Features`, and `§3 Asynchronous Callbacks That Mutate State`. Phase 4 (`:330-346`, `:377-416`) defines finding grades and `Surface Checks Triggered`. | **Canonical writer / single source of truth.** Add `### 4. Fix Deltas & Re-Reviews (New-Behavior Coverage)` directly after `### 3`. |
| `skills/2-daily/review-pr-xyz/SKILL.md:107-116, 196-215` | Phase 1 validates PR claims (`Defect`, `Request`, `Novelty`, `Evidence`, `Scope`, `Root-cause`, `Test-invariance`). Phase 3 delegates ground-truth testing to `review-code-xyz` Phase 2 and explicitly links `§3` for callbacks (`:210-213`). | Add one concise Phase 1 claim-table row for **Fix-delta / remediation claims** (e.g. `"Addressed finding X"`, `"0 net-new tests"`) + one concise Phase 3 pointer linking `review-code-xyz` Phase 2 `§4`. |
| `skills/1-hourly/relay/SKILL.md:37-75` | `## Final verification allowance` item 3 (`:55-59`) restricts the 4th Reviewer to checking whether prior findings were addressed and whether fixes caused regressions. | Add one concise clause in item 3 referencing `review-code-xyz` Phase 2 `§4` for new behavior introduced by remediation and its named-test coverage, respecting driven-worktree execution boundaries (`relay-automation/relay-turn-lib.sh:1123`). |
| `skills/1-hourly/relay-xyz/SKILL.md:499-506` | Delegates final-verification eligibility and restricted scope directly to `../relay/SKILL.md#final-verification-allowance`. | **No edit needed** (DRY; avoids duplicating scope rules). |
| `skills/2-daily/merge-cleanup/SKILL.md:75` | Slow Path `Stage 3 — Remediation & Scoped Delta Verification` runs delta verification with an independent pinned family and closes blocking findings via verified fix + passing probe or named human acceptance. | Add one concise sentence inside Stage 3 referencing `review-code-xyz` Phase 2 `§4` for new behaviors introduced by remediation and named-test / anti-folding checks. **Stage count, hold rules, and driver behavior unchanged.** |
| `skills/1-hourly/start-task/SKILL.md:263, 403-405` | Step 6 (`:263`) lists surface-triggered QA questions (`modified or new tests → Test-Honesty body audit ... and historical-invariant test-inversion check`). Step 8 (`:403`) summarizes the 4th-review final-verification allowance (`verifies dispositions and directly fix-induced regressions`). | Extend `:263` with a short fix-delta new-behavior named-test clause referencing `review-code-xyz` Phase 2 `§4`, and align `:403` with `relay/SKILL.md` item 3. |
| `skills/2-daily/review-merged-xyz/SKILL.md:217` | Reuses `review-code-xyz` Phase 2 by link. | **No edit needed** (inherits Phase 2 `§4` automatically). |
| `relay-automation/relay-turn-lib.sh:1123` | Driven relay reviewer prompt explicitly forbids running `validate.sh`, `test/*.sh`, `pytest`, or executable fixtures inside the relay worktree (`[Unverified — needs clone run]` / Form 2 `Clone probe:`). | **Constraint observed (not edited):** canonical `§4` and `relay/SKILL.md` must NOT tell a driven relay reviewer to execute forbidden test suites; instead, in non-executing boundaries the reviewer checks Producer-supplied named-test + mutation-to-red evidence (or flags missing/folded evidence / Form 2). |
| `test/gh778-review-code-skill.sh:38-69` | Pins exact GH-1587 strings in `review-code-xyz` and `"Test-invariance / historical-invariant claim"` in `review-pr-xyz`. | Preserve every pinned string verbatim; run `bash test/gh778-review-code-skill.sh` as focused check. |
| `utils/ci-route.sh:336-338` | Touching `skills/*/merge-cleanup/SKILL.md` sets `full_required=true` (`route=full`, `tier=3`). | Plan accounts for Tier-3 full qualification (`ci-local.sh --fast`, then push from a separate disposable qualification clone running `./validate.sh`). |

### Untraced / Unknowns

- Downstream vendored `.xyz/` copies and host `~/.claude/skills/` links are not updated until after merge (standard Skills Army HQ / `re-vendor-xyz` flow; out of scope here).
- Whether LLM reviewers reliably execute the new instruction on future live PRs is not proven by doc edits alone; Step 7 manual smoke walkthrough tests instruction clarity and path resolution from the consumer entry point (`review-pr-xyz`) against a synthetic fix delta.

## Triangulate Assessment (Step 4)

```text
SUBJECT: Add DRY delta/re-review new-behavior named-test check across review, relay, Slow Path, and start-task skills
CELL:    reversible x crossing -> floor: recon-lite + falsify
GROUND:  5 skill files to edit (review-code-xyz:219-238, review-pr-xyz:107-116 & :210-214, relay:55-64,
         merge-cleanup:75, start-task:263 & :403); 2 confirmed pass-throughs (relay-xyz:501, review-merged-xyz:217);
         containment rule at relay-turn-lib.sh:1123; pin suite test/gh778-review-code-skill.sh; route=full via utils/ci-route.sh:336
FALSIFY: (1) Belief "all delta reviewers can run mutation tests directly" — DISPROVED by relay-turn-lib.sh:1123
         (driven relay worktrees forbid pytest/test suites). Resolved by specifying direct mutation-to-red in
         disposable clones AND evidence/Form-2 check inside non-executing relay boundaries.
         (2) Belief "relay-xyz/SKILL.md must also be edited" — DISPROVED by relay-xyz/SKILL.md:501 delegating to relay/SKILL.md.
         (3) Belief "named-test rule applies uniformly to all repos" — DISPROVED by Forge GH-831 ("No new tests") and
         consumer repos requiring by-name test approval. Resolved with explicit target-repo test policy branching.
SMALLEST: 1 canonical Phase 2 §4 subsection in review-code-xyz/SKILL.md + 4 concise cross-references (review-pr-xyz,
          relay, merge-cleanup, start-task) — skipped: relay-xyz, review-merged-xyz, new-relay.sh, frontmatter edits,
          and any scripts/tests/gates; revisit only if a future audit shows a bypassed caller.
UNKNOWNS: Whether existing full-suite tests pin any exact wording inside merge-cleanup Stage 3 or relay Final
          verification allowance — settled by running focused tests and full ./validate.sh in disposable qualification clone.
```

## Preflight Bet Check (Solution-Fit)

- **Outcome sought:** When any Forge review skill or delta-verification stage checks a remediation diff, it catches newly introduced behaviors that lack dedicated named-test coverage (including assertions silently folded into unrelated tests to report "0 net-new tests") before merge.
- **Smallest viable bet:** Define the canonical delta/re-review new-behavior check once in `skills/2-daily/review-code-xyz/SKILL.md` (Phase 2 `§4`) and add brief, anchored cross-references in `review-pr-xyz`, `relay`, `merge-cleanup` Stage 3, and `start-task` Step 6/8. **Explicitly NOT built:** no new scripts, hooks, CI gates, test suites, registry entries, Slow Path stage-count changes, or authority widening.
- **Alternatives rejected:**
  1. *Adding a static lint/CI script checking "0 net-new tests"*: violates GH-831 (no new tests/gates/machinery in Forge) and cannot semantically tell whether a remediation diff introduced a new behavior versus a one-line bug fix in an already-tested branch.
  2. *Editing only `review-code-xyz/SKILL.md` without updating `review-pr-xyz`, `relay`, `merge-cleanup`, or `start-task`*: leaves the restricted-scope language in `relay/SKILL.md` ("checks only whether those findings were correctly addressed and whether their fixes caused regressions") and `merge-cleanup` Stage 3 silently narrowing reviewers away from asking what new behavior the fix added.
- **Rollback / containment:** Pure Markdown change across 5 skill files; cleanly revertible in a single `git revert` with zero schema, state, or runtime migration cost.

## Task Rating & Rationale (PRS)

- **Rating:** `rated 75/78/50/88` (computed rank `291`, no `ovr`)
- **Severity (`78`):** Missed regression coverage on security-relevant behaviors introduced during PR remediation (5 of 29 deliberate breaks caught by zero tests, 3 more only inside tests named for other behaviors) survived a 5-stage AI review pipeline and merged in a consumer repository. High consequence on security-sensitive code, just below the 80–100 immediate-crash / irreversible-data-corruption band because missing tests are recoverable once noticed.
- **Priority (`75`):** Driven by severity (`78`) and broad cross-repo reach (shared across Forge and vendored consumer review/relay/Slow-Path flows), tempered by single observed incident of this exact folding failure mode.
- **Appeal (`50`):** Neutral (`50`) per operator instruction.
- **Effort / Cheapness (`88`):** Surgical Markdown-only edit across 5 skill docs, zero runtime/code/test changes, verified via existing suites and a manual smoke walkthrough.
- **Recurrence evidence (2026-11-30..2026-12-14 vs 2026-11-16..2026-11-29):**
  - Exact class (delta review missing named-test coverage for newly introduced fix behavior / folded "0 net-new tests"): 1 observed incident (consumer-repo security-hardening PR).
  - Broader review-skill blind-spot family in Forge issues: 2 distinct issues in prior 14 days (`#1587`, `#1686`) vs 6+ distinct issues in recent 14 days (`#1787`, `#1788`, `#1789`, `#1799`, `#1816`, `#1874`, plus `#1924`). Coverage limit: consumer-repo post-merge audits outside Forge are not automatically indexed in Forge issues.

## Surgical Implementation Plan

**Existing subsystem extended:** Review & Relay skill instructions (`skills/2-daily/review-code-xyz/SKILL.md` as canonical writer for Phase 2 ground-truth testing, referenced by `review-pr-xyz`, `relay`, `merge-cleanup`, and `start-task`). No new subsystem or parallel writer.

### Ordered Implementation Steps (with inline verification)

1. **Add canonical section `### 4. Fix Deltas & Re-Reviews (New-Behavior Coverage)` to `skills/2-daily/review-code-xyz/SKILL.md` (Phase 2, after `### 3. Asynchronous Callbacks That Mutate State`, around line 237).**
   - Content requirements (exact contract):
     - Trigger: whenever reviewing a fix delta (a re-review, delta verification, post-remediation check, or restricted final-verification round).
     - Mandatory question: **"What new behavior did this fix introduce, and which named test covers it?"**
     - Enumerate every new behavior introduced by the fix delta (new parameter passthrough, validation/refusal branch, adapter forwarding, guard, or fallback — not only the original finding's symptom).
     - **Named-test & anti-folding rule (respecting target-repo test policy):**
       - Behavior added while remediating must be covered by a test **named for that behavior**, not folded into an existing test named for something else.
       - A **"0 net-new tests"** (or "0 net-new test functions") outcome reached by folding checks for new behavior into unrelated tests is a finding (`[Should]`, or `[Blocker]` when it leaves a security/correctness behavior unguarded or fails mutation-to-red), **never** treated as a virtue — wherever the target repository's test policy permits or requires named tests. Where a consumer repo requires by-name approval for new tests, flag the missing named test so the author requests/lists that approval rather than folding.
       - Where the target repo forbids new tests (XYZ-forge: `AGENTS.md` *No new tests*, GH-831), require coverage by an existing covering suite or a recorded manual red-control check under `TESTS-RESULTS/`, and continue treating an unauthorized new test file as a `[Should]`.
     - **Mutation-to-red per new behavior:** Consistent with *"A check that cannot fail is not a check"* (Phase 2 §1 Mantra 3), break/mutate each new behavior in the disposable clone (bounded to the new behaviors in the delta) and verify the named test for that behavior turns **RED**. No failing test → `[Blocker]`. Failure only inside an unrelated test named for something else → flag as folded coverage per the policy rule above.
     - **Non-executing review boundary (e.g., driven relay worktrees under `relay-automation/relay-turn-lib.sh`):** Where running test suites/mutations is forbidden in the review boundary, do not run forbidden suites; instead require Producer-supplied named-test mapping and recorded mutation-to-red evidence for each new behavior, and flag missing/folded coverage (or emit Form 2 `Clone probe:` when runtime verification is required) rather than approving on unverified claims.
     - **Reporting & authority boundary:** Record triggered checks and per-behavior results under **Surface Checks Triggered** (citing this section) and any unverified behaviors under **Unknowns**. Uses existing isolation, mutation bounds, and repo test policy; adds no new test framework/suite and widens no reviewer write/execution authority.
   - *Inline verification:* `bash test/gh778-review-code-skill.sh` passes (all GH-1587/GH-778 pins intact); anchor `#4-fix-deltas--re-reviews-new-behavior-coverage` matches GitHub Markdown heading slug rules.

2. **Reference the canonical check from `skills/2-daily/review-pr-xyz/SKILL.md`.**
   - In **Phase 1 — Claim Validation** table (after the `Test-invariance / historical-invariant claim` row at `:115`): add one concise row for **`Fix-delta / remediation claim`** (e.g. `"Addressed finding X"`, `"0 net-new tests"`): verify whether the remediation diff introduced new behaviors beyond the original defect and whether a `"0 net-new tests"` claim hides checks folded into unrelated tests; verify named-test and mutation-to-red coverage in Phase 3 via `review-code-xyz` Phase 2 `§4`.
   - In **Phase 3 — Ground Truth** (after the callback lifetime paragraph at `:210-213`): add one concise paragraph mirroring the GH-1874 pattern linking `[new-behavior coverage check](../review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage)`, requiring the reviewer to ask *"What new behavior did this fix introduce, and which named test covers it?"*, mutate each new behavior to red in the disposable clone, flag folded/"0 net-new tests" coverage where target-repo policy permits/requires named tests, and report under **Surface Checks Triggered** and **Unknowns**.
   - *Inline verification:* `bash test/gh778-review-code-skill.sh` passes; link target resolves cleanly.

3. **Reference the canonical check from `skills/1-hourly/relay/SKILL.md` (`## Final verification allowance`, item 3 at `:55-59`).**
   - Extend item 3 concisely: alongside checking whether prior findings were addressed and whether their fixes caused regressions, apply [`review-code-xyz` Phase 2 `§4`](../../2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage) — ask what new behavior the fix introduced and which named test (or target-repo equivalent) covers it, flagging folded/"0 net-new tests" coverage and verifying Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
   - Note: `skills/1-hourly/relay-xyz/SKILL.md:501` already delegates final-verification scope to `../relay/SKILL.md#final-verification-allowance`, so no edit to `relay-xyz/SKILL.md` is needed.
   - *Inline verification:* `bash test/gh681-reviewer-probe-rules.sh` passes; link target resolves cleanly.

4. **Reference the canonical check from `skills/2-daily/merge-cleanup/SKILL.md` (Slow Path `Stage 3 — Remediation & Scoped Delta Verification` at `:75`).**
   - Add one concise sentence inside Stage 3's bullet: delta verification also applies [`review-code-xyz` Phase 2 `§4`](../review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage) — checking what new behavior remediation introduced, verifying mutation-to-red per new behavior under a test named for it (per target-repo test policy), and flagging folded/"0 net-new tests" outcomes rather than treating them as a virtue.
   - **No change** to Slow Path stage count (remains Stages 1–3), family independence rules, hold clearing, or `merge_cleanup.py`.
   - *Inline verification:* `bash test/gh436-merge-cleanup.sh` (or targeted Slow Path checks in disposable clone if mutation-heavy — verify via dry inspection before running) and `utils/pdda/pdda.sh run`.

5. **Reference the canonical check from `skills/1-hourly/start-task/SKILL.md` (Step 6 `:263` and Step 8 `:403`).**
   - Step 6 (`:263`): extend the `modified or new tests →` surface-triggered QA clause to include fix-delta new-behavior named-test coverage (`review-code-xyz` Phase 2 `§4`; flag folded `"0 net-new tests"` where target-repo policy permits/requires named tests).
   - Step 8 (`:403`): align the summary of the fourth-review final verification allowance (`verifies dispositions, directly fix-induced regressions, and named-test coverage for new behavior added by the fix per review-code-xyz Phase 2 §4 and relay/SKILL.md`).
   - *Inline verification:* `bash test/gh615-start-task-reinforce.sh`, `bash test/gh616-start-task-commensurate-envelope.sh`, `bash test/gh609-sdlc-agent-gaps.sh`, and `bash test/path-integrity.sh`.

## Bounded Verification & Smoke Plan (GH-831 Compliant)

- **No new test files, suites, gates, or `validate.sh` registry entries** (strictly honors `AGENTS.md` *No new tests*, GH-831).
- **Focused existing suites during implementation:**
  - `utils/pdda/pdda.sh run` (PDDA hygiene, broken link check, frontmatter & doc checks)
  - `bash test/gh778-review-code-skill.sh` (review-code-xyz + review-pr-xyz pins)
  - `bash test/gh615-start-task-reinforce.sh`, `bash test/gh616-start-task-commensurate-envelope.sh`, `bash test/gh609-sdlc-agent-gaps.sh` (start-task skill pins)
  - `bash test/gh681-reviewer-probe-rules.sh` (relay probe/rule pins)
  - `bash test/path-integrity.sh` (verify all relative markdown links and repo-relative paths resolve)
  - Frontmatter description character/word measurement across all 5 touched skills (must remain ≤ 1,024 chars and ≤ 150 words; unchanged by this diff).
- **Red-control witness (manual, recorded under `TESTS-RESULTS/2026-12-14+GH-1924/`):**
  - Pre-fix baseline vs post-fix comparison: walk the consumer entry point (`skills/2-daily/review-pr-xyz/SKILL.md` → linked `skills/2-daily/review-code-xyz/SKILL.md`) on a synthetic remediation delta containing (a) a newly introduced parameter-refusal behavior whose assertion was folded into an unrelated existing test with a `"0 net-new tests"` comment (consumer-repo policy requiring named tests) and (b) an adjacent Forge-policy delta (`AGENTS.md` *No new tests*, GH-831, verifying the instruction asks for an existing suite or recorded manual red-control rather than demanding a new test file).
  - Record pre-fix outcome (existing instructions do not flag the folded `"0 net-new tests"` behavior or ask what new behavior the fix added) vs post-fix outcome (flags the folded check, requires named-test + mutation-to-red per new behavior in the consumer case, and respects GH-831 in the Forge adjacent case) under `TESTS-RESULTS/2026-12-14+GH-1924/SUMMARY.md` with exact commands/citations and provenance.
- **Final qualification (Step 7/9):**
  - Classify changed paths with `utils/ci-route.sh` (expected: `route=full`, `tier=3` because `skills/2-daily/merge-cleanup/SKILL.md` is a protected Markdown input).
  - After Final QA Approval, run `ci-local.sh --fast` (or full `./validate.sh` in a separate disposable full qualification clone), then push from the disposable qualification clone with `bash githooks/install.sh --check` verified immediately before push so the `pre-push` hook executes and attests `./validate.sh`.

## Acceptance Criteria

1. `skills/2-daily/review-code-xyz/SKILL.md` Phase 2 `§4` defines the canonical delta/re-review check ONCE, including the exact question *"What new behavior did this fix introduce, and which named test covers it?"*, mutation-to-red per new behavior, anti-folding / `"0 net-new tests"` flagging, target-repo test policy branching (named tests vs by-name approval vs GH-831 no-new-tests repos), and non-executing relay boundary handling.
2. `review-pr-xyz`, `relay` (`## Final verification allowance`), `merge-cleanup` (Slow Path Stage 3), and `start-task` (Step 6 & Step 8) each reference `review-code-xyz` Phase 2 `§4` concisely without copying its procedure or changing stage counts / authority boundaries.
3. No new scripts, hooks, gates, CI steps, tests, or `validate.sh` entries; all existing focused suites + `utils/pdda/pdda.sh run` + full qualification gate pass on the final approved commit.
4. Manual smoke walkthrough (main path: consumer-repo folded `"0 net-new tests"` synthetic delta via `review-pr-xyz` entry point; adjacent path: Forge GH-831 no-new-tests synthetic delta) is recorded with pre-fix/post-fix contrast under `TESTS-RESULTS/2026-12-14+GH-1924/`.
5. Independent Codex Plan QA and Final QA both approve via `relay-xyz`.
6. No private consumer repository names, paths, PR/issue numbers, or code identifiers appear anywhere in the diff, commit history, plan, or receipts.

## Operational Envelope & Plan QA Questions

- **Operational envelope:** Grade against the stated requirements in `#1924`, commensurate complexity (`/ponytail`), Forge's public-repo privacy rule (no private consumer identifiers), GH-831 (*No new tests*), and no widening of execution authority.
- **Surface-triggered QA questions:**
  - *Instruction / protocol seam (`review-code-xyz` ↔ `review-pr-xyz`, `relay`, `merge-cleanup`, `start-task`):* Are all cross-file anchors valid? Does any edit duplicate prose instead of referencing `§4`? Does `relay/SKILL.md`'s reference conflict with `relay-automation/relay-turn-lib.sh:1123`?
  - *Protected Markdown (`merge-cleanup/SKILL.md`):* Does the Stage 3 addition preserve stage count, family-independence rules, hold-clearing invariants, and driver parity?
  - *Rating & scope:* Is `rated 75/78/50/88` grounded in the observed incident and recurrence evidence, with neutral appeal `50` and zero new machinery?

## Checkout Manifest Reference

Live absolute checkout paths are tracked in private handoff state outside the checkouts under task ID `GH-1924`.

## Lessons Learned (For Future Agents)

*(To be updated before Step 9 handoff — either one structured `LESSONS-LEARNED.md` entry passing admission rules or explicit `NO_ENTRY`.)*
