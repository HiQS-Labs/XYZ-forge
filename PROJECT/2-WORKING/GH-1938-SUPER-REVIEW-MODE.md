---
title: Add --super staged 4-family review mode to review-code-xyz and review-pr-xyz, cross-referenced from merge-cleanup
status: In Progress — Implementation verified, Final QA pending
created: 2026-12-16
updated: 2026-12-16
owner: Noel Saw
gh_issue: 1938
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1938
doc_type: feature
branch: feat/XYZ-forge-gh1938-super-review-mode-2026-12-16
effort: 2
complexity: 2
risk: 1
phases: 1
goal: Codify LTVera-Pandas's staged 4-family Slow Path review as one canonical --super mode in review-code-xyz, wrap it report-only with PR baseline/eligibility checks and SHA-Bound Slow Path Receipt in review-pr-xyz, and cross-reference it from merge-cleanup with zero duplication.
non_goals:
  - Changes to scripts/merge_cleanup.py or any runtime Python/Bash driver code
  - New test files or validate.sh registry entries (AGENTS.md No new tests, GH-831)
  - Hardcoded repo-specific model version pins in generic XYZ-forge skills
  - Modifying review-xyz (stays a distinct one-shot parallel panel) or ARCHITECTURE.md tier inventory
  - Merging the PR or deploying via skills-army-hq in this task
---

# GH-1938 — Add `--super` Staged 4-Family Review Mode (`review-code-xyz`, `review-pr-xyz`, `merge-cleanup`)

## Status

| What was just completed | What's next |
|---|---|
| Codex Plan QA passed (`relay-system/2026-12-16/gh1938-plan.codex.md`, Round 2 Approved); admitted start on roadmap (`rmi-01MA000GFV7TPT477NW590B90M`, gen 3603); implemented canonical `--super` mode across `review-code-xyz`, `review-pr-xyz`, and `merge-cleanup` (`058d2b233`); ran existing suites (`gh778` 44/44, `gh798` 21/21, `path-integrity` 3/3, `gh436` 286/286, `gh777`, `gh308`, `security-scan`, `releases_app check`, `pdda.sh`) plus M1–M5 manual verification matrix and anchor/semantic mutant controls (`TESTS-RESULTS/2026-12-16+GH-1938/`). | Run Final Codex Relay QA (`relay-system/2026-12-16/gh1938-final.codex.md`), qualify with `ci-local.sh --fast` + disposable qualification clone push running full `./validate.sh`, open ready PR against `development` (`Closes #1938`), monitor hosted CI green, retire clones, and post closeout comment on `#1938`. |

## Task Metadata & PRS Rating Rationale

- **Tracking Issue:** [#1938](https://github.com/HiQS-Labs/XYZ-forge/issues/1938)
- **Checkout Manifest ID:** `GH-1938-start-task` (private handoff state)
- **PRS Rating:** `rated 65/45/50/75` (sum `235`, no operator `ovr`):
  - `pri=65`: Operator-requested workflow unification to make staged 4-family review directly usable outside `merge-cleanup` and eliminate prose duplication.
  - `sev=45`: Maintainability/policy-drift hazard from duplicating Slow Path review logic inside `merge-cleanup` rather than the review skills; non-crashing documentation gap.
  - `appeal=50`: Neutral per task rating policy (no explicit numeric score supplied).
  - `effort=75`: High cheapness — surgical Markdown edits across 3 existing `SKILL.md` files, zero runtime code changes (qualified by full `./validate.sh` because `merge-cleanup/SKILL.md` is protected).
- **Recurrence Window (2026-12-02..2026-12-16 vs 2026-11-18..2026-12-02):** 3 recent Slow Path / review skill PRs (`#1900`, `#1908`, `#1925`) landed in the last 14 days; `prior_art_recon.py` confirmed 0 open duplicate issues or PRs for `--super` mode.

---

## 1. Observed Problem & Grounded Recon

### What Exists Today
1. **Inline duplication in `merge-cleanup`:** `skills/2-daily/merge-cleanup/SKILL.md:59-92` embeds the entire LTVera-Pandas 4-family Slow Path AI review pipeline (Stage 1 Clean-Room Primary → Stage 2 Split Focused + Blind 2-Way Consult → Stage 3 Remediation & Scoped Delta Verification, escalation tripwires, and SHA-Bound Slow Path Receipt) inline because neither `review-code-xyz` nor `review-pr-xyz` had a `--super` mode.
2. **Existing review skill split:**
   - `skills/2-daily/review-code-xyz/SKILL.md:1-531` owns the canonical local review ladder (Phases 0–4), `--deep` (Step N+1 transitive verification, `:153-155`), Phase 2 §4 fix-delta new-behavior coverage (`:238-288`), and Phase 3 autonomous reversible remediation (`:291-373`).
   - `skills/2-daily/review-pr-xyz/SKILL.md:1-273` already reuses `review-code-xyz` Phases 1, 2, and 4 by reference without copying them, adds PR Claim Validation (Phase 1), and is strictly **report-only** (`:262-264`).
   - `review-xyz` remains a distinct one-shot parallel frontier panel.
3. **Existing anchors, pins, and routing guards verified by recon:**
   - `skills/2-daily/merge-cleanup/SKILL.md:539` links to `#slow-path-ai-recipe-mode--caller-owned-pre-landing-review--receipt-handoff`; `:1022` records provenance (`GH-1898, GH-1903`). Heading anchor must stay intact.
   - `test/gh778-review-code-skill.sh` enforces frontmatter, recital, `hand off to [review-pr-xyz]`, `GH-1587` pins across `review-code-xyz` and `review-pr-xyz`, and `ARCHITECTURE.md` tier counts.
   - `test/gh798-status-skill.sh` enforces Lane E in `review-code-xyz/SKILL.md`.
   - `test/gh436-merge-cleanup.py:1428-1615` enforces `--slow-path-receipt N@<40-hex>` matching `SHA-Bound Slow Path Receipt` (first line) and `Head SHA: <40-hex>`.
   - `utils/ci-route.sh:336` classifies `skills/*/merge-cleanup/SKILL.md` as `full_required=true` (full `./validate.sh` qualification required before push).
   - `LESSONS-LEARNED.md:307` warns to verify skill frontmatter `description` lengths after every edit (`review-code-xyz`=395, `review-pr-xyz`=541, `merge-cleanup`=658 currently; keep all `< 1024` chars).

### Triangulate Assessment (Step 4)
```text
SUBJECT:  Codify staged 4-family --super review once in review-code-xyz, wrap report-only in review-pr-xyz, cross-reference from merge-cleanup.
CELL:     reversible x crossing (3 skills + ci-route protected Markdown) -> floor: recon-lite+falsify
GROUND:   merge-cleanup/SKILL.md:59-92,539,1022; review-code-xyz/SKILL.md:1-531; review-pr-xyz/SKILL.md:1-273;
          test/gh778-review-code-skill.sh; test/gh798-status-skill.sh; test/gh436-merge-cleanup.py:1428-1615; utils/ci-route.sh:336
FALSIFY:  Belief: extracting Stage 1–3 into review-code-xyz --super and delegating from review-pr-xyz --super and merge-cleanup
          breaks zero anchors, zero test pins, zero merge-cleanup driver veto semantics, and widens zero report-only authority.
          Survives if: anchor grep matches, gh778/gh798/gh436 pass, description lengths < 1024, report-only + hold-veto clauses remain explicit.
SMALLEST: Edit only the 3 SKILL.md files (no runtime code, no new test files per GH-831, no hardcoded repo model version pins).
UNKNOWNS: Full ./validate.sh qualification outcome on the final approved commit (settled by disposable qualification clone push).
```

### Preflight Bet Check (Solution-Fit)
- **Outcome sought:** Operators can run the proven 4-family staged review (`--super`) directly on local branches (`review-code-xyz --super`) or open PRs (`review-pr-xyz --super`), while `merge-cleanup`'s Slow Path mode delegates to that single canonical definition so policy fixes never drift across copies.
- **Smallest viable bet:** Define `--super` canonically in `review-code-xyz/SKILL.md`, add a thin report-only `--super` PR wrapper (eligibility/baseline checks + SHA-Bound Slow Path Receipt) in `review-pr-xyz/SKILL.md`, and replace the duplicated Stage 1–3 prose in `merge-cleanup/SKILL.md` with a direct cross-reference to `review-pr-xyz --super`.
- **Alternatives rejected:**
  1. *Create a fourth standalone skill (`/review-super-xyz`):* Rejected under GH-1299 mode-before-skill — `--super` is an escalation mode on the existing local/PR review ladders that reuses Phases 0–4, Phase 2 §4, and claim validation verbatim.
  2. *Keep duplicate prose in `merge-cleanup` and copy it into `review-code-xyz` + `review-pr-xyz`:* Rejected as a direct DRY violation (`GUIDING-PRINCIPLES.md` North Star) that guarantees policy drift.
- **Rollback / containment:** Pure Markdown skill documentation across 3 files; reverting the single PR restores the exact prior text with zero state, schema, or script migration.

---

## 2. Surgical Implementation Plan

### Step 1 — Canonical `--super` mode in `skills/2-daily/review-code-xyz/SKILL.md`
Extend the existing skill (keeping frontmatter `name`, recital, Phases 0–4, Lane E, and all `GH-1587` pins intact):
1. Update `metadata.argument-hint` to `"[diff, branch, or file] [--deep | --super]"` and concisely mention `--super` in `description` (verified `< 1024` chars).
2. Add a dedicated section **`## Super Mode: Staged 4-Family Review (`/review-code-xyz --super`)`** (linked from the opening summary / Phase 0) defining the single canonical staged 4-family protocol:
   - **Dynamic 4-family seat resolution (no hardcoded repo version pins):** Resolve four distinct model families from the target repo's own Slow Path policy / model-pin table (e.g., `docs/qa/slow-path-panel-models.md` when present) or `~/.xyz/device_config.json`. Never hardcode repo-specific version strings in this skill. The four seats — **(1) Author/Fixer**, **(2) Stage 1 Clean-Room Primary**, **(3) Stage 2 Model A (Focused)**, and **(4) Stage 2 Model B (Blind)** — must all be distinct model families. If a repo policy or author/fixer family collides with a default consult seat, substitute an unused distinct family; if 4 distinct families cannot be maintained, stop and escalate to a human.
   - **Stage 1 — Clean-Room Primary Review (unified max 2 review-fix-verify cycles):** Run in a fresh context without author conversation history, using a model family distinct from every author/fixer. Review the full diff, full touched files, and applicable lint/baseline checks using Phases 1–2 (`recon` + `debug-mantra`). Bare "LGTM" is invalid: passing Stage 1 must record (a) verified scope/eligibility, (b) checked invariants plus ≥1 executed probe/test per hotspot, and (c) a **Consult Focus List** naming the 1–3 highest-risk files/functions and invariants.
   - **Stage 2 — One-Shot Split 2-Way Consult (only after Stage 1 passes):** Dispatch two independent model families in parallel; neither sees the other's output, and both have Stage 1's verdict withheld. Any timeout or unavailable seat makes the panel **incomplete** (stop and escalate to a human — never degrade silently to a 1-way consult):
     - **Model A (Focused):** receives full diff + full touched files/contracts + Primary's **Consult Focus List** (Primary verdict withheld).
     - **Model B (Blind):** receives full diff + full touched files/contracts with **no** Consult Focus List and **no** Primary verdict.
     - **Evidence standard:** every blocking finding must cite `file:line`, quoted code, and a failing test, safe probe output, or contract contradiction.
   - **Stage 3 — Remediation & Scoped Delta Verification:** If blocking findings exist within the unified 2-cycle cap:
     - In local `review-code-xyz --super`, apply `Easy` reversible fixes via Phase 3 (handing off `Costly` / `One-way door` fixes to the operator), re-verify baseline checks/tests, and run scoped delta verification with a distinct model family different from the author and **all** fixers (or a full Stage 1+2 re-run if edits go beyond named findings or alter design).
     - Before closing Stage 3, re-verify full 4-family independence across author/all fixers vs. Stage 1 Primary and both Stage 2 seats; if any fixer's family now collides with a prior review seat, re-run the conflicted seat(s) with an independent family (or escalate to a human if 4 distinct families cannot be maintained).
     - Apply **Phase 2 §4** (`#4-fix-deltas--re-reviews-new-behavior-coverage`): verify policy-aware mutation-to-red per new behavior introduced by remediation under a test named for it (or the target repo's GH-831 equivalent), flagging folded coverage and any `"0 net-new tests"` outcome rather than treating it as a virtue.
     - Blocking findings close only via verified fix + passing probe or named human acceptance.
   - **Escalation tripwires (immediate stop → human):** Stage 1 Primary fails to approve within 2 cycles; **even one** consult seat raises a substantiated High/Critical finding that remains unresolved, disputed, or requires redesign; delta verification fails or exceeds the 2-cycle cap; any panel seat is unavailable or times out; required checks/lint error or skip; or 4-family independence cannot be maintained.
   - **Output & attribution:** Report participating model families (seat-by-seat independence proof), Stage 1 Focus List & probes, Stage 2 Model A & B verdicts/findings, Stage 3 delta evidence (if triggered), and overall verdict using Phase 4's report schema.

### Step 2 — PR `--super` Wrapper (Report-Only) in `skills/2-daily/review-pr-xyz/SKILL.md`
Extend `review-pr-xyz/SKILL.md` while keeping its strict **report-only** boundary and all existing Phase 0–4 rules intact:
1. Update `metadata.argument-hint` to `"<PR# or PR URL> [--deep | --super]"` and concisely mention `--super` in `description` (verified `< 1024` chars).
2. Add a dedicated section **`## Super Mode: Staged 4-Family PR Review (`/review-pr-xyz <PR#> --super`)`** that reuses `review-code-xyz --super` by reference (never duplicating Stage 1–3 mechanics) and adds PR-only governance:
   - **Report-only invariant (unchanged):** Never commits, pushes, edits the PR branch, runs `gh pr review --approve`/`--request-changes`, merges, or removes `hold: slow-path` from an open PR. In Stage 3, if remediation is needed, report findings to the author/caller rather than pushing fixes; when invoked again after the author pushes a fix at a new head `H2`, run Stage 3 delta verification (or full Stage 1+2 re-run if edits exceed named findings) against `H2` while re-verifying 4-family independence across author + all fixers.
   - **PR Baseline & Target-Repo Policy Gate (fail closed):**
     - First check whether the target repo declares a Slow Path policy (`SOP.md` or equivalent governance doc, plus any referenced model-pin table such as `docs/qa/slow-path-panel-models.md`).
     - **When a Slow Path policy is present (or the PR carries `hold: slow-path` / Slow Path markers):** The target repo's policy is the sole authority. Fail closed if no policy exists when Slow Path eligibility/receipt handoff is requested. Verify exact live head SHA `H`, required CI and full-isolation checks (`conclusion: success`, never `skipped`), and the repo's formal-review merge-base lint delta check (failing closed on tool exit `>= 2` or invalid JSON). Independently re-derive eligibility from the actual diff, rounding **up** to the **Human-Mandatory Floor** on any ambiguity:
       - *Human-Mandatory Floor* (high/missing/provisional risk, destructive migrations, Safe Mode/prod mutations, L0/L1 ownership, governance/CI/audit-gate files, standing `CHANGES_REQUESTED`, or explicit human hold): AI panel runs as prep **only** if explicitly requested; keep `hold: slow-path` intact and route to required non-author human approval(s).
       - *Human Baseline / Control route* (e.g., `PR# % 3 != 0` under a 1/3 pilot): keep `hold: slow-path` intact and route to human review (staged AI runs only as prep if requested, or under an eligible non-author procedural override per repo policy, never self-override or waiving CI/Fast Path floor).
       - *Eligible AI Panel route*: run canonical `review-code-xyz --super` Stages 1–2 (and Stage 3 delta verification after author remediation if needed) in the disposable clone after Phase 1 Claim Validation.
     - **When invoked standalone (`--super`) on an ordinary PR in a repo with no Slow Path policy (and no `hold: slow-path` label):** Run Phase 0–1 Claim Validation + canonical `review-code-xyz --super` Stages 1–2 report-only using 4 distinct families from `~/.xyz/device_config.json`, emit the Phase 4 report with seat attribution, and state explicitly that no repo Slow Path policy/receipt routing applies.
   - **Escalation tripwires:** Inherit all `review-code-xyz --super` tripwires plus: required CI or lint check errors/skips, standing `CHANGES_REQUESTED`, or any reviewer reclassifying the PR onto the Human-Mandatory Floor → stop, keep `hold: slow-path` intact, escalate to human.
   - **SHA-Bound Slow Path Receipt (when Slow Path policy applies):** Upon clean completion at exact live head SHA `H`, post one standardized PR comment whose first line is exactly `SHA-Bound Slow Path Receipt` (optional Markdown heading, no trailing text) and carries exactly one `Head SHA: <H>` line (full 40-hex SHA) — matching `merge-cleanup/scripts/merge_cleanup.py`'s deterministic parser — plus verifiable links/fields: route, required CI run link (`conclusion: success`), lint delta command/version/paths/result, participating 4-family seat attributions proving independence, Stage 1 / Stage 2 Model A & B / Stage 3 evidence links (or human approval / valid non-author override fields). Record the freshness invariant: any new commit `H2 != H` immediately invalidates the receipt and requires renewed verification + a fresh receipt at `H2`.

### Step 3 — Cross-Reference from `skills/2-daily/merge-cleanup/SKILL.md`
Refactor `### Slow Path AI recipe mode — caller-owned pre-landing review & receipt handoff` (`:59-92`) so there is **only one canonical definition** of the staged 4-family review:
1. Keep the exact heading (`### Slow Path AI recipe mode — caller-owned pre-landing review & receipt handoff`) intact so internal link `:539` (`#slow-path-ai-recipe-mode--caller-owned-pre-landing-review--receipt-handoff`) never breaks.
2. Retain all `merge-cleanup`-owned opt-in, policy-first fail-closed guard, read-only readiness check, driver-enforced landing (`--prs N@H --slow-path-receipt N@H --closes <confirmed-set|none> --execute`), `HOLD_LABEL_TOKENS` veto, exit-3 non-repair-ladder rule, freshness invariant at caller checkpoints, and continuation contract boundary verbatim.
3. Replace the duplicated inline Stage 1–3 review mechanics, escalation tripwire list, and receipt-generation steps with crisp delegation to `review-pr-xyz --super` (which in turn reuses the canonical 4-family engine in `review-code-xyz --super`), explicitly noting how `merge-cleanup` consumes the posted `SHA-Bound Slow Path Receipt` at `H` (keeping the exact two driver-checked lines `SHA-Bound Slow Path Receipt` + `Head SHA: <H>` stated right next to the driver-enforcement rules so `merge-cleanup` remains self-explanatory on its own landing boundary).
4. Update the provenance table row at `:1022` to `GH-1898, GH-1903, GH-1938`.

---

## 3. Bounded Verification & Acceptance Criteria

**Test non-scope (GH-831):** Zero new test files or registry entries (`AGENTS.md` *No new tests*). All verification uses existing suites and recorded manual checks under `TESTS-RESULTS/2026-12-16+GH-1938/`.

### Acceptance Criteria (Falsifiable)
1. **Single canonical `--super` definition:** `review-code-xyz/SKILL.md` defines Stages 1–3, 4-family seat independence, Model A (Focused) vs Model B (Blind), hard evidence standard, Phase 2 §4 fix-delta coverage, dynamic family resolution (no hardcoded repo model version pins), and escalation tripwires.
2. **Report-only PR wrapper + receipt contract:** `review-pr-xyz/SKILL.md` adds `--super` linking to `review-code-xyz --super` without copying Stage 1–3 prose, explicitly preserves report-only rails (never commits/pushes/approves/merges/removes `hold: slow-path`), defines PR fail-closed baseline/eligibility checks, and specifies the `SHA-Bound Slow Path Receipt` (`Head SHA: <40-hex>`) + freshness invalidation (`H2 != H`).
3. **Zero-duplication `merge-cleanup` cross-reference:** `merge-cleanup/SKILL.md` delegates Stages 1–3 review and receipt generation to `review-pr-xyz --super` while keeping its heading anchor (`#slow-path-ai-recipe-mode--caller-owned-pre-landing-review--receipt-handoff`), driver-enforced `--slow-path-receipt` rules, read-only readiness check, and continuation boundary intact.
4. **Cross-skill & loader integrity:**
   - All 3 `description` frontmatter strings measure `< 1024` chars.
   - All internal relative Markdown anchors across `review-code-xyz`, `review-pr-xyz`, and `merge-cleanup` resolve to exact headings in the target files (verified by script + negative control that mutates a heading and confirms the checker fails).
   - Existing suites pass: `bash test/gh778-review-code-skill.sh`, `bash test/gh798-status-skill.sh`, `bash test/gh436-merge-cleanup.sh`, `bash test/path-integrity.sh`, `bash utils/pdda/pdda.sh run`, `python3 utils/py/releases_app.py check`.
   - Full qualification (`ci-local.sh --fast` + disposable qualification clone push running `./validate.sh` per `utils/ci-route.sh:336` for `skills/2-daily/merge-cleanup/SKILL.md`) passes on the final Codex-approved commit.
5. **Bounded Manual Verification & Red-Control Matrix (Step 7, GH-1088 / `AGENTS.md` red-control rule):**
   - *Verification scope & honest limitation:* These are **semantic reader / tabletop contract checks** plus deterministic temporary Python contract checks run on the edited Markdown skill files (zero new repo test files or registry entries per GH-831). No live external 4-family LLM panel is invoked during doc-only verification; live multi-model dispatch remains an operational property of the configured device profiles (`~/.xyz/device_config.json`) rather than a CI runtime probe.
   - *Manual Verification Matrix* (recorded verbatim with exact supplied input, reader prompt, expected decision, and observed skill citation in `TESTS-RESULTS/2026-12-16+GH-1938/manual.md`):
     | Case | Supplied Input | Reader / Invocation Prompt | Expected Decision & Observable Output |
     |---|---|---|---|
     | **M1 (Main — Policy-backed Eligible PR)** | Repo with Slow Path policy (`SOP.md` + model-pin table); PR `#42` at 40-hex head `H` with label `hold: slow-path`, required CI `conclusion: success`, clean lint delta, eligible route (not Human-Mandatory Floor / Control), 4 distinct configured families (Author + Primary + Consult A + Consult B). | `review-pr-xyz 42 --super` → canonical `review-code-xyz --super` → `merge-cleanup` Slow Path handoff | Phase 0–1 claim validation + baseline/eligibility re-derivation pass; canonical Stages 1–2 run with 4 distinct families (Model A Focused, Model B Blind, hard evidence citations); `review-pr-xyz` never commits/pushes/approves/merges/removes `hold: slow-path`; posts one `SHA-Bound Slow Path Receipt` comment (`Head SHA: <H>`) matching `test/gh436-merge-cleanup.py:1428-1615`; hands off to `merge-cleanup --prs 42@H --slow-path-receipt 42@H --closes <confirmed-set|none> --execute` with `hold: slow-path` still on. |
     | **M2 (Adjacent — Standalone, No Slow Path Policy)** | (a) Local feature branch with uncommitted/branch diff; (b) Ordinary open PR `#77` in a repo with **no** Slow Path policy and **no** `hold: slow-path` label; 4 distinct families in `~/.xyz/device_config.json`. | (a) `review-code-xyz --super`; (b) `review-pr-xyz 77 --super` | (a) Runs canonical Stages 1–3 locally with 4 distinct families and hard evidence standard; emits local review verdict with no PR receipt/policy machinery. (b) Runs Phase 0–1 + canonical `review-code-xyz --super` Stages 1–2 report-only, emits Phase 4 report with seat attribution, states explicitly that no Slow Path policy/receipt routing applies, and makes zero PR/label/branch mutations. |
     | **M3 (Adverse — Held PR with Missing Policy)** | Open PR `#88` carrying `hold: slow-path` (or caller requesting Slow Path eligibility/receipt handoff) in a repo with **no** Slow Path policy doc. | `review-pr-xyz 88 --super` | **Fails closed:** refuses to invent a Slow Path policy or emit a `SHA-Bound Slow Path Receipt`, leaves `hold: slow-path` intact, and escalates to human. |
     | **M4 (Adverse — Family Collision / Unavailable Seat)** | (a) Author or Stage 3 fixer family collides with Stage 1 Primary or Stage 2 Model A/B; (b) fewer than 4 distinct families configured or one panel seat unavailable/times out. | `review-code-xyz --super` / `review-pr-xyz <PR#> --super` | **Escalation tripwire fires:** refuses same-family substitution and refuses incomplete-panel approval; stops AI review, keeps `hold: slow-path` intact (if PR), and escalates to human (or re-runs conflicted seat with a genuinely independent 4th family if available). |
     | **M5 (Adverse — Remediation Delta & Head-Change Freshness)** | (a) Blocking finding in Stage 1/2 triggers Stage 3 remediation introducing new behavior; (b) receipt posted at `H`, then new commit `H2 != H` pushed before landing. | Stage 3 re-review (`review-code-xyz --super` / `review-pr-xyz --super`) + `merge-cleanup` handoff checkpoint | (a) `review-pr-xyz --super` delegates remediation to PR author (report-only, never commits/pushes); Stage 3 applies `review-code-xyz` Phase 2 §4 (new-behavior coverage + mutation-to-red / GH-831 equivalent, flags folded/`0 net-new tests` coverage) and re-checks 4-family independence across author + fixers + reviewers. (b) Any observed `H2 != H` immediately invalidates the `H` receipt, refuses `merge-cleanup` handoff, keeps `hold: slow-path` intact, and requires renewed verification + fresh receipt at `H2`. |
   - *Witnessed Negative / Mutant Controls (red-to-green, recorded in `TESTS-RESULTS/2026-12-16+GH-1938/`):*
     1. **Anchor-resolution mutant control:** Run a temporary Python anchor-resolver across the 3 edited skills (green on real files), then mutate one referenced heading in a temp copy and witness exit non-zero (red).
     2. **Semantic decision-gate mutant controls (even with every Markdown anchor intact):** Run a temporary Python contract-rubric checker against the real edited skills (all assertions green) and against three temporary mutated copies — **Mutant A** (drops the fail-closed missing-policy rule for `hold: slow-path` PRs → M3 fails red), **Mutant B** (weakens 4-family independence / allows same-family or <4-seat approval → M4 fails red), **Mutant C** (drops `review-pr-xyz` report-only rail or `H2 != H` receipt invalidation → M1/M5 fails red) — witnessing each mutant fail (red) while the unmutated edited skills pass (green). No new repo test file is committed (GH-831).
   - *Durable evidence bundle:* Commit `TESTS-RESULTS/2026-12-16+GH-1938/manual.md`, command/red-control logs, and `TESTS-RESULTS/2026-12-16+GH-1938/provenance.jsonl` (retaining the tabletop/semantic scope limitation explicitly).

---

## 4. Lessons Learned

- **What helped (`helped`):** Codex Plan QA R1 caught that anchor-only negative controls would miss semantic regressions in the new `--super` decision gates (missing policy fail-closed, 4-family independence, report-only rail, `H2 != H` invalidation). Adding the M1–M5 manual verification matrix and Mutants A/B/C with `anchors_errors=0` turned doc-only verification into a genuinely falsifiable check without adding any repo test file (respecting GH-831).
- **What helped (`helped`):** Choosing clean punctuation-free headings (`## Super Mode: Staged 4-Family Review` and `## Super Mode: Staged PR Review and Slow Path Receipt`) avoided Markdown double-dash anchor ambiguity across renderers while preserving `merge-cleanup`'s existing internal anchor (`#slow-path-ai-recipe-mode--caller-owned-pre-landing-review--receipt-handoff`).
- **Global `LESSONS-LEARNED.md` disposition:** `NO_ENTRY` — standard cross-skill documentation extraction following existing repo rails (`AGENTS.md` red-control rule, GH-831 no-new-tests, `LESSONS-LEARNED.md` `< 1024`-char description check); no new repo-wide operational failure mode discovered.
