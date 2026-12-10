---
gh_issue: 1898
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1898
title: "merge-cleanup: add Slow Path AI recipe mode for governed 4-family review, SHA-bound receipt, and fail-closed human handoff"
status: In Progress
created: 2026-12-09
updated: 2026-12-09
owner: operator
doc_type: feature
complexity: 2
risk: 2
effort: 1
phases: 1
non_goals:
  - Any LLM calls, network orchestration, or new CLI flags in `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`
  - Any new test suite or registry entry (`AGENTS.md` No new tests / GH-831)
  - Hardcoding consumer-repo-specific team names, paths, or thresholds as mandatory for other repos
  - PR-branch edits to `CHANGELOG.md` (effective `CHANGELOG_WRITES=off` per `.pdda-mode` + `PROJECT/PDDA.md:1064–1068`)
  - Automatic Skills Army HQ deployment before this PR merges to `development`
  - Automated `hold: slow-path` clearing or `--execute` auto-landing on held Slow Path PRs in doc-only scope (both overlay and standalone repos fail closed after posting the SHA-bound receipt and read-only readiness checks, leaving `hold: slow-path` intact for human landing until a future driver PR adds driver-enforced receipt/hold/reviewDecision checks and `--no-b1`)
goal: >
  Add an opt-in, caller-owned Slow Path AI recipe mode to `skills/2-daily/merge-cleanup/SKILL.md` so
  operators can trigger the governed 4-family AI Slow Path review, lint-delta check, SHA-bound
  receipt, read-only readiness check, and universal fail-closed human landing handoff (leaving
  `hold: slow-path` intact across both overlay and standalone repos) without re-explaining the
  recipe every session.
---

# GH-1898 · merge-cleanup: Slow Path AI Recipe Mode

## Status

| What was just completed | What's next |
|---|---|
| Executed Option A (Ponytail Fail-Closed Doc Scope) after the 4-family Slow Path self-lens Cycle 2 panel (Claude `APPROVE`, Codex `BLOCKING_FINDINGS`, Kimi `BLOCKING_FINDINGS`): updated `skills/2-daily/merge-cleanup/SKILL.md` (`a70badebb`) and this plan doc to universal fail-closed human handoff across all repositories (never removing `hold: slow-path`, never invoking `--execute` on held Slow Path PRs). | Finish disposable `-gate` verification, record `TESTS-RESULTS/2026-12-09+GH-1898/`, run fresh isolated Codex Final QA (`RELAY-GH1898-FINAL-OPTION-A`), push PR #1900 with the full multi-round QA audit trail, and update the `#1898` closeout comment. |

## Problem

When reviewing Slow Path PRs (`hold: slow-path` / `Critical:` PRs) in repositories adopting a staged multi-model AI Slow Path pilot (e.g., a consumer repository's Slow Path pilot), `merge_cleanup.py` natively skips `hold: slow-path` PRs (`HOLD_LABEL_TOKENS`), which is the right deterministic safety guard — but the operator currently has to re-explain the entire 4-family review pipeline, family-independence rules, merge-base lint delta, escalation tripwires, SHA-bound receipt schema, and read-only readiness handoff checks to the agent on every Slow Path run.

## Recon (base `76d07bbd1ced`)

- **Canonical skill file:** `skills/2-daily/merge-cleanup/SKILL.md` (899 lines on `origin/development@76d07bbd1ced`).
  - `## Conversational Triggers` (lines 32–38): defines natural-language trigger phrases for `merge-cleanup`.
  - `### Two modes: the Forge overlay (default) and --standalone` (lines 50–58): documents script-level modes (`default` vs. `--standalone`).
  - `## Drive loop — how an agent runs this skill end to end` (lines 469–600): guarded by `test/gh534_phase_c_tests.py::TestGh623DriveLoopDocContract` (line 893), which extracts `## Drive loop.*?(?=
## Caller decision ladder)` and asserts exact load-bearing phrases (`--resume --execute`, `do not report Done unless Phase 5 ran`, `--teardown-only`, `--scan-only`, `--prs-only`, `exit 0 or a stop`, `retry the identical command once`, `permission`). Must remain intact.
  - `## Capability table (parity guard)` (lines 718–752): guarded by `test/gh534_phase_c_tests.py::TestParityGuard` (`parity_failures`, lines 575–615), which verifies every required capability row, its `Owner` (`script` or `caller`), its pinned test method (for `script` rows), and every `` `--flag` `` on the line `CLI options this document describes and the guard asserts exist: ... --landing-reason.` (line 752; test control mutates `` `--landing-reason`. `` verbatim). Existing caller-owned capabilities (`code-conflict-recon`, `code-conflict-resolution`, `batch-regression-sweep`, `post-deploy-carryover-dual-sink`) use `caller | —`.
  - `## Provenance` (lines 873–899): per GH-1690, issue tags belong in the `## Provenance` table rather than inline in headings or rule prose.
- **Deterministic script guard, hold timing & driver-enforced landing limits:** `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:68` defines `HOLD_LABEL_TOKENS = ("hold", "do not merge", "do-not-merge", "blocked", "wip")`, enforced by `hold_label()` (`:774–785`) and `_final_eligibility_veto()` (`:2472–2477`). Crucially: (a) `:2658–2666` checks `hold_label()` and `continue`s **before** landing simulation (`:2704–2705`) even in dry-run mode, so readiness checks while held must be read-only (`gh pr view` + `git merge-tree --write-tree`); (b) `_refresh_pr_state()` (`:697–698`) and `_final_eligibility_veto()` (`:2472–2477`) omit `reviewDecision`, so a late human `CHANGES_REQUESTED` can still reach `gh pr merge` if a caller removes `hold: slow-path` before `--execute`; (c) Forge-overlay mode executes in-process B1 repair + re-pin (`:2796–2985`) without a `--no-b1` flag; and (d) caller-side label removal before `--execute` is not crash/interruption-safe. Therefore, within this doc-only scope (Option A), Slow Path AI recipe mode fails closed universally across **both** overlay and standalone repos: post the SHA-bound receipt + read-only readiness checks, leave `hold: slow-path` intact, never invoke `--execute`, and hand off to a human to clear and land.
- **Changelog write mode:** `.pdda-mode` has no `CHANGELOG_WRITES` entry and `ENV CHANGELOG_WRITES` is unset, so effective `CHANGELOG_WRITES=off` (`PROJECT/PDDA.md:1064–1068`, `utils/py/wave_reconcile.py:1986–2020`). Under `off`/`landing`, PR branches do **not** edit `CHANGELOG.md`.
- **Adjacent doc:** `skills/2-daily/merge-cleanup/STANDALONE.md` covers non-overlay standalone mode and prose fallback only; no edits needed.
- **CI routing:** `printf 'skills/2-daily/merge-cleanup/SKILL.md
' | bash utils/ci-route.sh pull_request` routes to `route=full`, `tier=3` (`kernel/gate surface`), so verification must run in a disposable full clone (`-gate`) per `AGENTS.md` (GH-564) and cover `test/gh436-merge-cleanup.sh` (which runs `TestParityGuard` and `TestGh623DriveLoopDocContract`) plus `validate.sh` and `utils/pdda/pdda.sh`.
- **Prior art:** `python3 utils/py/prior_art_recon.py --query merge-cleanup` confirmed no existing issue or PR adds a Slow Path AI recipe mode to `merge-cleanup`.

## Triangulate Routing

`triangulate → recon-lite + falsify` (Reversible: opt-in caller-owned mode in one skill doc; Crossing: consumed across repos and pinned by `TestParityGuard`, `TestGh623DriveLoopDocContract`, and `ci-route.sh` Tier 3). Falsified need for `merge_cleanup.py` or `STANDALONE.md` changes in this PR: keeping Slow Path AI recipe mode fail-closed (never removing `hold: slow-path`, never invoking `--execute`) preserves `merge_cleanup.py`'s existing `HOLD_LABEL_TOKENS` veto untouched while eliminating the entire late-veto / B1-repin / crash-window hazard class without adding driver code.

## Preflight Bet Check (Solution-Fit)

- **Outcome sought:** An operator can say `"run merge-cleanup in slow-path AI mode on PR #N"` (or equivalent) and have the agent execute the repo's governed Slow Path AI review recipe, post the SHA-bound receipt, run zero-write read-only readiness checks, and hand off cleanly to a human with `hold: slow-path` intact across all repositories — without re-explaining the recipe.
- **Smallest viable bet:** Add one self-contained, opt-in, caller-owned **Slow Path AI recipe mode** section + conversational trigger + `caller` capability-table row + provenance entry in `skills/2-daily/merge-cleanup/SKILL.md`. Explicitly **not** building: any Python/CLI changes in `merge_cleanup.py`, any automated hold clearing or `--execute` landing on held Slow Path PRs, any LLM runner scripts, any new test files, or any hardcoded repo-specific policy that overrides a target repo's own `SOP.md`.
- **Alternatives rejected:**
  1. Adding a `--slow-path-ai` CLI flag or driver-side `reviewDecision`/`--no-b1`/receipt-veto changes in this PR: deferred to a separate code-scoped follow-up PR because this task is strictly doc-only and universal fail-closed handoff delivers the recipe immediately with zero script risk.
  2. Allowing caller-side `hold: slow-path` removal in `--standalone` repos: rejected after the 4-family Slow Path self-lens Cycle 2 panel proved that `merge_cleanup.py` omits `reviewDecision` in `_final_eligibility_veto` and caller-side label removal is not interruption-safe if the caller stops before `--execute`.
  3. Creating a separate standalone skill (e.g., `slow-path-review`): rejected because the operator specifically asked to embed this as an opt-in mode inside `merge-cleanup`.
- **Rollback / containment:** Pure doc addition in `skills/2-daily/merge-cleanup/SKILL.md` (opt-in trigger only; default `merge-cleanup` runs are untouched). Single-commit revert cleanly removes the mode with zero script or data-model impact.

## PRS Task Rating Rationale (2026-12-09)

- **Rating:** `70/45/50/85` (calc sum `250`, no operator `ovr`).
- **Severity (`45`):** Operational friction and risk of agents missing independence/receipt/floor steps when manually prompted for Slow Path reviews; bounded because `merge_cleanup.py`'s existing `hold: slow-path` veto already prevents accidental unreviewed merges.
- **Priority (`70`):** Explicit operator request immediately following a consumer repository's Slow Path pilot to eliminate repeated recipe explanation during live Slow Path AI runs.
- **Appeal (`50`):** Neutral default (no numeric appeal specified by operator).
- **Effort/cheapness (`85`):** Localized, high-leverage surgical edit to one canonical skill doc with existing parity/contract test coverage and zero script refactors.
- **Recurrence (14-day window, 2026-11-25 to 2026-12-09):** `0` prior Slow Path AI recipe issues in `XYZ-forge` (newly requested from a consumer repository's Slow Path pilot on 2026-12-09; `unknown trend`).

## Surgical Implementation Plan

1. **Extend `skills/2-daily/merge-cleanup/SKILL.md`** (canonical skill; zero edits to `scripts/merge_cleanup.py` or `STANDALONE.md`):
   - **Frontmatter `description`:** Keep concise and mention optional Slow Path AI recipe mode for `'hold: slow-path'` PRs while staying within the `LESSONS-LEARNED.md:307–310` bounds (**≤ 1,024 characters and ≤ 150 words**) and valid quoted YAML.
   - **`## Conversational Triggers`:** Add one trigger bullet for Slow Path AI recipe mode (`"Run merge-cleanup in slow-path AI mode on PR #N"` / `"Run the slow-path AI recipe on PR #N"`), explicitly opt-in (never triggered by ordinary `"Run merge-cleanup"` requests) and deferring to the target repo's own Slow Path policy.
   - **New caller-owned section `### Slow Path AI recipe mode — caller-owned pre-landing review & receipt handoff`** (placed right after `### Two modes: the Forge overlay (default) and --standalone`, leaving `## Drive loop` → `## Caller decision ladder` untouched so `TestGh623DriveLoopDocContract` stays intact):
     1. **Opt-in & repo-policy-first (fail closed):** Runs **only** when explicitly invoked by the operator. First read the target repo's Slow Path policy (`SOP.md` or equivalent governance doc, plus any referenced model-pin table such as `docs/qa/slow-path-panel-models.md`). If the target repo declares no Slow Path AI Panel policy, stop and report that rather than inventing one. The target repo's policy is the sole authority for eligibility, Human-Mandatory Floor rules, pilot split (e.g., `PR# % 3 == 0`), model pins, required CI jobs, lint delta rules, and receipt schema.
     2. **Route & eligibility gate (fail closed):** Inspect live PR state (`gh pr view` for head SHA, base, title, labels, reviews/decision, touched files, and checks). Independently re-derive eligibility from the actual diff and round **up** to the Human-Mandatory Floor on any ambiguity:
        - **Human-Mandatory Floor** (e.g., high/missing/provisional risk, destructive migrations, Safe Mode or production mutations, L0/L1 ownership surfaces, governance/CI/audit-gate files, standing human `CHANGES_REQUESTED`, or explicit human hold): AI panel may run as prep **only** if explicitly requested; leave `hold: slow-path` intact and route to the required non-author human approval(s).
        - **Human Baseline / Control route** (e.g., `PR# % 3 != 0` under a 1/3 pilot): leave `hold: slow-path` intact and route to human review. The staged AI pipeline may run only as prep if requested, or under an operator-authorized eligible non-author procedural override per repo policy (never self-override, never on the Human-Mandatory Floor, never over `CHANGES_REQUESTED`, never waiving required CI or the Fast Path floor), which still posts a SHA-bound receipt and hands off to a human to clear `hold: slow-path` and land.
        - **Eligible AI Panel route** (e.g., `PR# % 3 == 0` and outside the Human-Mandatory Floor): proceed through the staged 4-family pipeline below.
     3. **Baseline checks:** Confirm Slow Path title/hold markers (e.g., `Critical:` + `hold: slow-path`), verify required CI and full-isolation checks report `conclusion: success` (never `skipped`) on the exact live head SHA `H`, and run the repo's formal-review merge-base lint delta check (e.g., Ruff `F`-rule delta against `git merge-base origin/<integration> "$HEAD_REF"`, using `--stdin-filename` and failing closed on tool exit `>= 2` or invalid JSON).
     4. **Staged 4-family AI pipeline (fresh clean-room subagents / model delegates, independent families):**
        - **Stage 1 — Clean-Room Primary Review:** Different model family from **every** model that authored or fixed the PR (e.g., Claude or OpenAI/GPT per repo pins; if both primary families edited the final change, escalate to a human). Fresh context without author conversation history; reviews full diff, full touched files, and lint delta within a **unified max 2 review-fix-verify cycles**. Bare "LGTM" is invalid; approval must record (a) re-verified eligibility, (b) checked invariants + ≥1 executed probe/test per hotspot, and (c) a **Consult Focus List** (1–3 highest-risk files/functions + invariants).
        - **Stage 2 — One-Shot Split 2-Way Consult:** Runs **only after Stage 1 passes**, across two distinct model families where **neither consult seat shares the PR author/fixer's family, the Primary Reviewer's family, or the other consult seat's family** (e.g., default Gemini + Kimi per repo pins; if author/fixer is Gemini or Kimi, substitute the unused Stage 1 Primary family into the conflicted seat — valid only when all four model-family slots remain distinct families). Neither consult model sees the other's output; timeout/unavailability makes the panel **incomplete** (stop and escalate to a human):
          - **Model A (Focused):** full diff + full touched files/contracts + Primary's Focus List (Primary verdict withheld).
          - **Model B (Blind):** full diff + full touched files/contracts with **no** Focus List and **no** Primary verdict.
          - **Evidence standard:** every blocking finding cites `file:line`, quoted code, and a failing test, safe probe output, or contract contradiction.
        - **Stage 3 — Remediation & Scoped Delta Verification:** If blocking findings exist within the unified 2-cycle cap, fix, push, re-verify required CI + lint delta at the new head SHA, and run delta verification with a pinned family different from both author and all fixers (or a full Stage 1+2 re-run if edits go beyond named findings or alter design). Before issuing the receipt, re-verify full author/fixer-vs-reviewer family independence across all participating seats; if any fixer's family now collides with Stage 1 Primary or either Stage 2 Consult seat, re-run the conflicted seat(s) with an independent family (or escalate to a human if four distinct families cannot be maintained). Blocking findings close only via verified fix + passing probe or named human acceptance.
     5. **Escalation tripwires (immediate stop → human):** Stop AI review, keep `hold: slow-path` active, and escalate to a human if: Primary fails to approve within 2 cycles; **even one** consult raises a substantiated High/Critical finding that remains unresolved, disputed, or requires redesign; delta verification fails or exceeds the 2-cycle cap; any panel seat is unavailable or times out; required CI or lint check errors or skips; or any reviewer reclassifies the PR onto the Human-Mandatory Floor.
     6. **SHA-bound receipt, read-only readiness check & universal fail-closed human handoff:**
        - **Post SHA-bound receipt:** Post one standardized **SHA-Bound Slow Path Receipt** PR comment at exact live head SHA `H` containing verifiable links/artifacts (head SHA, route, required CI run link with `conclusion: success`, lint delta command/version/paths/result, participating model families proving independence, and links to Stage 1 / Stage 2 Model A & B / Stage 3 evidence — or human approval / valid non-author override fields per repo policy).
        - **Freshness invariant (caller-observed boundary):** Any new commit pushed after a receipt immediately invalidates it (`H2 != H`). Whenever the caller observes a head change at any inspection or handoff checkpoint, refuse handoff for `H2`, keep `hold: slow-path` intact, and require renewed review/verification and a fresh receipt covering `H2`.
        - **Read-only readiness check (zero GitHub/PR/repo-tree or `.tick` writes, while `hold: slow-path` stays intact):**
          1. Run `gh pr view N --json headRefOid,baseRefName,headRefName,mergeable,mergeStateStatus,isDraft,labels,reviewDecision,title` and assert `headRefOid == H`, `isDraft == false`, `mergeable == MERGEABLE`, no standing `CHANGES_REQUESTED`, and no other active hold label or title hold token (`hold`, `wip`, `blocked`, `dnm`) besides `hold: slow-path`. Record `<base>` from `baseRefName`.
          2. Fetch `origin/<base>` and `H`, then run local read-only `git merge-tree --write-tree origin/<base> <H>` and assert exit `0` with a nonempty clean tree OID.
          3. Read live GitHub `closingIssuesReferences` and report the exact expected `--closes <confirmed-set|none>` set alongside the receipt for the human operator's explicit confirmation at landing time — never infer consent from PR links.
        - **Universal fail-closed handoff (all repositories — both overlay and standalone):** Post the SHA-Bound Receipt at `H`, **leave `hold: slow-path` intact**, do **not** remove `hold: slow-path`, and do **not** invoke `--execute` on the held Slow Path PR. Hand off to a human operator to review the receipt, confirm `--closes`, clear `hold: slow-path`, and run `merge-cleanup` to land (any independent unheld PRs in the queue may continue normally).
     7. **Continuation contract boundary:** Ordinary `"Run merge-cleanup"` never enters Slow Path AI recipe mode automatically; Slow Path AI recipe mode never removes `hold: slow-path`, never invokes `--execute` on held Slow Path PRs, never pierces the Human-Mandatory Floor, and never alters `scripts/merge_cleanup.py`'s deterministic veto.
   - **`## Capability table (parity guard)`:** Add one `caller`-owned row `| slow-path-ai-recipe | 4-5 | caller | — |` without modifying any existing row or the CLI options line (note: `TestParityGuard`'s `REQUIRED_CAPABILITIES` is not edited in this doc-only PR per GH-831).
   - **`## Provenance`:** Add one row mapping `Slow Path AI recipe mode — caller-owned pre-landing review & receipt handoff` to `GH-1898` (keeping issue tags out of headings/rule prose per GH-1690).
2. **Honor `CHANGELOG_WRITES` mode (`PROJECT/PDDA.md:1064–1068`):** Because `.pdda-mode` and env leave `CHANGELOG_WRITES` unset (effective `off`), make **no** PR-branch edit to `CHANGELOG.md`.
3. **Record durable verification evidence** in `TESTS-RESULTS/2026-12-09+GH-1898/README.md` **and** `TESTS-RESULTS/2026-12-09+GH-1898/provenance.jsonl` (`AGENTS.md:140–141`), tying every cited command, commit SHA, clone-identity check, exit code, observed control command, and QA round to its artifact.

## Bounded Test Scope & Acceptance Checks (GH-831 Compliant)

- **Test non-scope:** No new test files, runners, or `validate.sh` registry entries (`AGENTS.md` *No new tests* / GH-831).
- **Automated existing suites (run in disposable full clone `XYZ-forge-gh1898-merge-cleanup-slow-path-ai-2026-12-09-gate`):**
  - `bash test/gh436-merge-cleanup.sh` — proves `TestParityGuard` (all required capability rows, owners, tests, CLI options line, AST calls) and `TestGh623DriveLoopDocContract` (all load-bearing drive-loop phrases) remain green.
  - `bash validate.sh --burst` (full Tier-3 gate required by `ci-route.sh` for `skills/2-daily/merge-cleanup/SKILL.md`), or honest disclosure if the harness command timeout ceiling caps full burst, paired with `validate.sh --tier 1` and `validate.sh --subsystem small --burst`.
  - `bash utils/pdda/pdda.sh frontmatter`, `roadmap-coverage`, `python3 utils/py/releases_app.py check`, and `bash test/gh660-skill-drift.sh`.
  - Pre/post clone identity check (`HEAD`, `core.bare`, `remote -v`, `user.email`) per `AGENTS.md` (GH-564), logged in `provenance.jsonl`.
- **Observed + manual red / green decision controls (recorded in `TESTS-RESULTS/2026-12-09+GH-1898/README.md` and `provenance.jsonl`):**
  - **Observed syntax/contract baseline:** Ruby `YAML.safe_load` + PyYAML `yaml.safe_load` on frontmatter (`658 chars ≤ 1,024`, `91 words ≤ 150`), GH-1690 inline tag check (`0` outside `## Provenance`), Step-1 missing-policy fail-closed grep in `XYZ-forge` (`0` matches), read-only `git merge-tree --write-tree origin/development HEAD` (`exit 0`, clean OID), and live Python probes against `merge_cleanup.py` confirming `HOLD_LABEL_TOKENS` + `hold_label()` + `title` token coverage.
  - **Negative (red) decision controls — every one stops with `hold: slow-path` intact and zero `--execute` call:**
    1. *Stale head / conflicting tree / title hold / `CHANGES_REQUESTED`:* `gh pr view` or `git merge-tree --write-tree` detects `headRefOid != H`, `CONFLICTING`, standing `CHANGES_REQUESTED`, or another hold label/title token → stops with `hold: slow-path` intact.
    2. *Colliding model families (including Stage 3 fixer collision):* rejects colliding panel, substitutes unused Stage 1 Primary family, or escalates to human if 4 distinct families cannot be maintained.
    3. *Incomplete panel:* Stage 2 seat timeout/unavailability → escalates to human with `hold: slow-path` intact.
    4. *Skipped or erroring required check / lint delta:* `conclusion: skipped` or Ruff `exit >= 2` / invalid JSON → fails closed, keeps `hold: slow-path`, refuses receipt.
    5. *Human-Mandatory Floor & missing repo policy:* prep only (or stop on missing policy), `hold: slow-path` intact.
  - **Positive (green) decision control:**
    6. *Eligible matched-head `PR# % 3 == 0` PR (any repo — overlay or standalone):* Complete 4-family independent review + `conclusion: success` CI + clean merge-base lint delta + SHA-bound receipt at `H` + read-only `gh pr view` / `git merge-tree --write-tree` / `closingIssuesReferences` check → leaves `hold: slow-path` intact, never invokes `--execute`, and hands off to human operator with exact expected `--closes <confirmed-set|none>` set.

## Dependencies, Risks & Rollback

- **Dependencies:** None (purely additive skill documentation in `XYZ-forge`; consumer repos opt in via their own `SOP.md` and receive the updated skill after merge + explicit `skills-army-hq` sync).
- **Risks:**
  1. Breaking `TestGh623DriveLoopDocContract` or `TestParityGuard` regex/line anchors in `SKILL.md` → mitigated by placing the new section outside `## Drive loop`→`## Caller decision ladder` and keeping the CLI options line verbatim, verified by `test/gh436-merge-cleanup.sh`.
  2. Premature automated landing before driver-side safety hooks exist (`reviewDecision` in `_final_eligibility_veto`, `--no-b1` in overlay mode, atomic receipt/hold verification) → eliminated in Option A by keeping Slow Path AI recipe mode universally fail-closed (receipt + read-only readiness + human handoff with `hold: slow-path` intact).
  3. Over-coupling `XYZ-forge`'s cross-repo skill to any single consumer repo's specifics → mitigated by making the target repo's own `SOP.md` + model-pin doc authoritative and keeping pilot examples generic and non-binding.
- **Rollback:** Revert the PR merge commit; `scripts/merge_cleanup.py` and existing modes are unaffected.
