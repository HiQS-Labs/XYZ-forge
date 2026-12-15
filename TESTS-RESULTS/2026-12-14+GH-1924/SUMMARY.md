# GH-1924 Verification Summary & Falsifiable Smoke Walkthrough

- **Issue:** https://github.com/HiQS-Labs/XYZ-forge/issues/1924
- **Baseline revision (pre-fix `origin/development`):** `07b0fd52154bbf2814bdd44bed55504bd674eae6`
- **Candidate revision (post-fix skill + generator edits):** `c36e924b2c90473f541edfc4c32ed8ff324d3017`
- **Fixed synthetic inputs:** [`synthetic-deltas.md`](synthetic-deltas.md)
- **Retained command/output receipts & provenance:** [`provenance.jsonl`](provenance.jsonl), [`smoke-predicate-check.log`](smoke-predicate-check.log), [`focused-suites.log`](focused-suites.log)
- **Date:** 2026-12-14

## Honest Evidence Scope

This smoke walkthrough is a **deterministic instruction-text, generator-output, and manual red-control verification** over exact committed bytes (`git show 07b0fd521:<path>` vs `git show c36e924b2:<path>` plus live `relay-automation/new-relay.sh --print` output) evaluated against fixed anonymized synthetic fix-delta fixtures (`synthetic-deltas.md`). It proves that the entry points, generated driven-relay threads, and canonical rule text differ deterministically on every target predicate (`P1`–`P4`), that the comparison rubric rejects unchanged instructions, that both skill-source and generated-thread repo-root references resolve cleanly, and that deliberate breaks (`M1`–`M4`) turn RED. It is **not** claimed as experimental proof of future live-LLM recall, and Delta A mutation outcomes in `synthetic-deltas.md` are explicitly simulated.

---

## 1. Pre-Fix vs Post-Fix Predicate Matrix, Falsifier & Manual Red Controls

Standing context: consumer entry points `skills/2-daily/review-pr-xyz/SKILL.md` (linking `skills/2-daily/review-code-xyz/SKILL.md`), `skills/1-hourly/relay/SKILL.md` (ordinary Mode 2 & embedded Appendix template), and live `relay-automation/new-relay.sh --print` driven-thread scaffolding. Retained command/output log: [`smoke-predicate-check.log`](smoke-predicate-check.log) (indexed in [`provenance.jsonl`](provenance.jsonl)).

| Predicate | Definition | Baseline (`07b0fd521`) | Candidate (`c36e924b2`) | Delta? |
|---|---|---|---|---|
| **P1** | Canonical §4 directs reviewer to ask *"What new behavior did this fix introduce, and which named test covers it?"*, requires named tests + mutation-to-red (with batching in groups of 3–5 for larger deltas), and flags folded `"0 net-new tests"` | **FALSE** | **TRUE** (`review-code-xyz/SKILL.md:244-272`) | YES (`FALSE -> TRUE`) |
| **P2** | `review-pr-xyz` validates fix-delta/remediation claims in Phase 1 and flags folded coverage / `"0 net-new tests"` when no test named for the behavior turns red under mutation in Phase 3 | **FALSE** | **TRUE** (`review-pr-xyz/SKILL.md:116,216-223`) | YES (`FALSE -> TRUE`) |
| **P3** | Canonical §4 integrates GH-831 no-new-tests exception: accepts existing covering suite or cited `TESTS-RESULTS/` manual red control without demanding a new test file | **FALSE** | **TRUE** (`review-code-xyz/SKILL.md:258-262,270-272`) | YES (`FALSE -> TRUE`) |
| **P4** | Ordinary round-2+ relay Reviewer instructions (Mode 2, Appendix template, AND live `relay-automation/new-relay.sh --print`), Slow Path Stage 3 (`merge-cleanup`), and `start-task` Step 6/8 route to `review-code-xyz` Phase 2 §4 without ordering forbidden worktree test execution, resolving from `relay-system/2026-12-14/example.md` | **FALSE** | **TRUE** (`relay/SKILL.md:57,108,294`; `relay-automation/new-relay.sh`; `merge-cleanup/SKILL.md:75`; `start-task/SKILL.md:263,404`; appendix + generator resolution `exists=True, anchor_ok=True`) | YES (`FALSE -> TRUE`) |

### Falsifier & Manual Red Controls (`smoke-predicate-check.log`)

- **Baseline-vs-baseline falsifier (`eval_rev(07b0fd521)` vs independent `eval_rev(07b0fd521)`):** `0` predicate deltas (`[]`), and baseline fails the candidate gate (`all(base_b.values()) == False`).
- **Candidate vs baseline (`07b0fd521` vs `c36e924b2`):** `4` predicate deltas (`['P1', 'P2', 'P3', 'P4']`, all `FALSE -> TRUE`).
- **Manual Red Controls (deliberate breaks verified to fail):**
  - `M1` (remove canonical question from `review-code-xyz/SKILL.md`): `P1` turns **`False` (RED)**.
  - `M2` (break emitted repo-root file path in `relay/SKILL.md:294`): resolution from `relay-system/2026-12-14/example.md` returns **`exists=False, anchor_ok=False` (RED)**.
  - `M3` (break emitted heading anchor slug in `relay/SKILL.md:294`): resolution returns **`exists=True, anchor_ok=False` (RED)**.
  - `M4` (remove §4 repo-root reference from `relay-automation/new-relay.sh --print` output): generator resolution returns **`exists=False`** and `P4` turns **`False` (RED)**.

---

## 2. Step-by-Step Consumer Entry-Point Walkthrough (Candidate `c36e924b2`)

### Walkthrough A — Delta A entered via `/review-pr-xyz` (Consumer Repo, Named-Test Policy)
1. **Phase 1 — Claim Validation (`skills/2-daily/review-pr-xyz/SKILL.md:116`):** The author's `"Addressed Round 1 finding; 0 net-new test functions"` matches the **`Fix-delta / remediation claim`** row, routing to Phase 3 via `review-code-xyz` Phase 2 §4.
2. **Phase 3 — Ground Truth (`skills/2-daily/review-pr-xyz/SKILL.md:216-223` → `skills/2-daily/review-code-xyz/SKILL.md:244-272`):**
   - Enumerates **Behavior A1** (parameter passthrough to dry-run + live job) and **Behavior A2** (`str`/`bytes` refusal).
   - **Behavior A1 simulated mutation-to-red:** Deliberate break fails only `test_default_config_runs` (unrelated test name) → flagged per §4 rules 2–3 as folded coverage (`[Should]`).
   - **Behavior A2 simulated mutation-to-red:** Deliberate break leaves the suite GREEN (0 failing tests) → **`[Blocker]`**.

### Walkthrough B — Delta B entered via `/review-pr-xyz` (Forge GH-831 No-New-Tests Policy)
1. **Phase 1 & Phase 3 (`review-pr-xyz/SKILL.md:116,216-223` → `review-code-xyz/SKILL.md:258-272`):**
   - Applies the **no-new-tests repo** branch (GH-831): checks the cited `TESTS-RESULTS/` manual red control showing exit `1` when `Behavior B1` is mutated; absence of a new named test file alone is **not** a finding.

### Walkthrough C — Delta C entered via `/relay` Ordinary Round 2 & Driven Generator (`new-relay.sh`)
1. **Ordinary Reviewer instructions (`skills/1-hourly/relay/SKILL.md:108,294` + `relay-automation/new-relay.sh`):**
   - Reached directly on Round 2 without entering `## Final verification allowance`.
   - From a generated thread at `relay-system/2026-12-14/example.md`, both the Appendix template and live `relay-automation/new-relay.sh --print` emit `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`, resolving cleanly (`exists=True`, `anchor_ok=True`).
   - Preserves the driven-worktree non-execution rule and requires Producer-supplied red-control evidence for **Behavior C1** (or Form 2 `Clone probe:`).

---

## 3. Focused Existing Suite Runs (Disposable Full Clone)

Executed in disposable full clone `XYZ-forge-gh1924-delta-review-new-behavior-tests-2026-12-14-gate` at commit `c36e924b2c90473f541edfc4c32ed8ff324d3017` (canonical `origin` intact; exact commands, exit codes, decisive outputs, and pre/post identity brackets retained in [`focused-suites.log`](focused-suites.log) and indexed in [`provenance.jsonl`](provenance.jsonl)):

| Suite | Registered in `validate.sh`? | Result |
|---|---|---|
| `bash test/new-relay.sh` | Yes | **PASS** |
| `bash test/gh609-sdlc-agent-gaps.sh` | Yes | **PASS** |
| `bash test/gh681-reviewer-probe-rules.sh` | Yes | **PASS** |
| `bash test/gh436-merge-cleanup.sh` | Yes | **PASS** |
| `bash test/gh777-start-task-prior-art.sh` | Yes | **PASS** |
| `bash test/relay-xyz-skill-guard.sh` | Yes | **PASS** |
| `bash test/path-integrity.sh` | Yes | **PASS** |
| `bash test/gh778-review-code-skill.sh` | **No** (GH-831 exempt, `test/gh306-registry-bidirectional.sh:60`) | **PASS** |
| `bash test/gh616-start-task-commensurate-envelope.sh` | **No** (GH-831 exempt, `test/gh306-registry-bidirectional.sh:65`) | **PASS** |
| `bash test/gh617-relay-xyz-commensurate-review.sh` | **No** (GH-831 exempt, `test/gh306-registry-bidirectional.sh:66`) | **PASS** |
| `bash test/gh615-start-task-reinforce.sh` | **No** (GH-831 exempt, `test/gh306-registry-bidirectional.sh:64`) | **Excluded — pre-existing FAIL on base `07b0fd521`** (`mut4` removed on `origin/development` in `a3c71a56d` / GH-1782; untouched by GH-1924) |
