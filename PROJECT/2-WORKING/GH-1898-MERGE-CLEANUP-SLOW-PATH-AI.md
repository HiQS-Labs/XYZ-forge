---
gh_issue: 1898
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1898
title: "merge-cleanup: add Slow Path AI recipe mode for governed 4-family review, SHA-bound receipt, and hold clearing"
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
goal: >
  Add an opt-in, caller-owned Slow Path AI recipe mode to `skills/2-daily/merge-cleanup/SKILL.md` so
  operators can trigger the governed 4-family AI Slow Path review, lint-delta check, SHA-bound
  receipt, hold clearing, and SHA-pinned `merge-cleanup` landing handoff without re-explaining the
  recipe every session.
---

# GH-1898 · merge-cleanup: Slow Path AI Recipe Mode

## Status

| What was just completed | What's next |
|---|---|
| Filed `HiQS-Labs/XYZ-forge#1898`, provisioned fresh full clone off `origin/development@76d07bbd1ced`, completed recon + Triangulate, registered PRS rating (`70/45/50/85`), and revised plan after Codex Plan QA Round 1 (`F1`–`F4` + test class name fix). | Codex Plan QA Round 2 (`relay-system/2026-12-09/gh1898-plan.codex.md`), then `--accepted-start`, implement `skills/2-daily/merge-cleanup/SKILL.md`, run disposable full-clone verification (`gh436-merge-cleanup.sh` + `validate.sh`), record `TESTS-RESULTS/2026-12-09+GH-1898/` (`README.md` + `provenance.jsonl`), Codex Final QA, and open ready PR. |

## Problem

When landing Slow Path PRs (`hold: slow-path` / `Critical:` PRs) in repositories adopting a staged multi-model AI Slow Path pilot (e.g., `BinoidCBD/LTVera-Pandas#1522` / PR #1523), `merge_cleanup.py` natively skips `hold: slow-path` PRs (`HOLD_LABEL_TOKENS`), which is the right deterministic safety guard — but the operator currently has to re-explain the entire 4-family review pipeline, family-independence rules, merge-base lint delta, escalation tripwires, SHA-bound receipt schema, and hold-clearing conditions to the agent on every Slow Path run.

## Recon (base `76d07bbd1ced`)

- **Canonical skill file:** `skills/2-daily/merge-cleanup/SKILL.md` (899 lines on `origin/development@76d07bbd1ced`).
  - `## Conversational Triggers` (lines 32–38): defines natural-language trigger phrases for `merge-cleanup`.
  - `### Two modes: the Forge overlay (default) and --standalone` (lines 50–58): documents script-level modes (`default` vs. `--standalone`).
  - `## Drive loop — how an agent runs this skill end to end` (lines 469–600): guarded by `test/gh534_phase_c_tests.py::TestGh623DriveLoopDocContract` (line 893), which extracts `## Drive loop.*?(?=\n## Caller decision ladder)` and asserts exact load-bearing phrases (`--resume --execute`, `do not report Done unless Phase 5 ran`, `--teardown-only`, `--scan-only`, `--prs-only`, `exit 0 or a stop`, `retry the identical command once`, `permission`). Must remain intact.
  - `## Capability table (parity guard)` (lines 718–752): guarded by `test/gh534_phase_c_tests.py::TestParityGuard` (`parity_failures`, lines 575–615), which verifies every required capability row, its `Owner` (`script` or `caller`), its pinned test method (for `script` rows), and every `` `--flag` `` on the line `CLI options this document describes and the guard asserts exist: ... --landing-reason.` (line 752; test control mutates `` `--landing-reason`. `` verbatim). Existing caller-owned capabilities (`code-conflict-recon`, `code-conflict-resolution`, `batch-regression-sweep`, `post-deploy-carryover-dual-sink`) use `caller | —`.
  - `## Provenance` (lines 873–899): per GH-1690, issue tags belong in the `## Provenance` table rather than inline in headings or rule prose.
- **Deterministic script guard & SHA pinning:** `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:70` defines `HOLD_LABEL_TOKENS = ("hold", "do not merge", "do-not-merge", "blocked", "wip")`, enforced by `hold_label()` (`:774–785`) and `_final_eligibility_veto()` (`:2472–2477`). `merge_cleanup.py:789` supports explicit `--prs N@<sha>` pins, and `:656–659` passes the pinned head to `--match-head-commit`, while `:2472–2477` checks draft/hold (not receipt freshness). Therefore the skill recipe itself must pin `--prs N@<receipt-head>` and suspend ordinary auto-repin/B1/caller-repair continuation whenever an AI-receipted PR's head changes.
- **Changelog write mode:** `.pdda-mode` has no `CHANGELOG_WRITES` entry and `ENV CHANGELOG_WRITES` is unset, so effective `CHANGELOG_WRITES=off` (`PROJECT/PDDA.md:1064–1068`, `utils/py/wave_reconcile.py:1986–2020`). Under `off`/`landing`, PR branches do **not** edit `CHANGELOG.md`.
- **Adjacent doc:** `skills/2-daily/merge-cleanup/STANDALONE.md` covers non-overlay standalone mode and prose fallback only; no edits needed.
- **CI routing:** `printf 'skills/2-daily/merge-cleanup/SKILL.md\n' | bash utils/ci-route.sh pull_request` routes to `route=full`, `tier=3` (`kernel/gate surface`), so verification must run in a disposable full clone (`-gate`) per `AGENTS.md` (GH-564) and cover `test/gh436-merge-cleanup.sh` (which runs `TestParityGuard` and `TestGh623DriveLoopDocContract`) plus `validate.sh` and `utils/pdda/pdda.sh`.
- **Prior art:** `python3 utils/py/prior_art_recon.py --query merge-cleanup` confirmed no existing issue or PR adds a Slow Path AI recipe mode to `merge-cleanup`.

## Triangulate Routing

`triangulate → recon-lite + falsify` (Reversible: opt-in caller-owned mode in one skill doc; Crossing: consumed across repos and pinned by `TestParityGuard`, `TestGh623DriveLoopDocContract`, and `ci-route.sh` Tier 3). Falsified need for `merge_cleanup.py` or `STANDALONE.md` changes: `HOLD_LABEL_TOKENS` and `--prs N@<sha>` (`--match-head-commit`) already provide deterministic hold enforcement and exact-SHA merge pinning without new CLI flags or script LLM hooks.

## Preflight Bet Check (Solution-Fit)

- **Outcome sought:** An operator can say `"run merge-cleanup in slow-path AI mode on PR #N"` (or equivalent) and have the agent execute the repo's governed Slow Path AI review recipe, post the SHA-bound receipt, clear `hold: slow-path` only when eligible and complete, and hand off to SHA-pinned `merge-cleanup` landing — without re-explaining the recipe.
- **Smallest viable bet:** Add one self-contained, opt-in, caller-owned **Slow Path AI recipe mode** section + conversational trigger + `caller` capability-table row + provenance entry in `skills/2-daily/merge-cleanup/SKILL.md`. Explicitly **not** building: any Python/CLI changes in `merge_cleanup.py`, any LLM runner scripts, any new test files, or any hardcoded repo-specific policy that overrides a target repo's own `SOP.md`.
- **Alternatives rejected:**
  1. Adding a `--slow-path-ai` CLI flag to `merge_cleanup.py`: rejected because `merge_cleanup.py` is a deterministic Git/GitHub driver that should not orchestrate LLM calls or hardcode consumer-repo governance; adding a CLI flag would add unnecessary coupling and test surface.
  2. Creating a separate standalone skill (e.g., `slow-path-review`): rejected because the user specifically asked to embed this as a mode inside `merge-cleanup` so Slow Path review, hold clearing, and SHA-pinned landing flow seamlessly in one invocation.
- **Rollback / containment:** Pure doc addition in `skills/2-daily/merge-cleanup/SKILL.md` (opt-in trigger only; default `merge-cleanup` runs are untouched). Single-commit revert cleanly removes the mode with zero script or data-model impact.

## PRS Task Rating Rationale (2026-12-09)

- **Rating:** `70/45/50/85` (calc sum `250`, no operator `ovr`).
- **Severity (`45`):** Operational friction and risk of agents missing independence/receipt/floor steps when manually prompted for Slow Path reviews; bounded because `merge_cleanup.py`'s existing `hold: slow-path` veto already prevents accidental unreviewed merges.
- **Priority (`70`):** Explicit operator request immediately following `BinoidCBD/LTVera-Pandas#1522` / PR #1523 to eliminate repeated recipe explanation during the live 1/3 Slow Path AI pilot.
- **Appeal (`50`):** Neutral default (no numeric appeal specified by operator).
- **Effort/cheapness (`85`):** Localized, high-leverage surgical edit to one canonical skill doc with existing parity/contract test coverage and zero script refactors.
- **Recurrence (14-day window, 2026-11-25 to 2026-12-09):** `0` prior Slow Path AI recipe issues in `XYZ-forge` (newly enabled by `BinoidCBD/LTVera-Pandas#1522` on 2026-12-09; `unknown trend`).

## Surgical Implementation Plan

1. **Extend `skills/2-daily/merge-cleanup/SKILL.md`** (canonical skill; zero edits to `scripts/merge_cleanup.py` or `STANDALONE.md`):
   - **Frontmatter `description`:** Keep concise and mention optional Slow Path AI recipe mode for `hold: slow-path` PRs while staying within the `LESSONS-LEARNED.md:307–310` bounds (**≤ 1,024 characters and ≤ 150 words**).
   - **`## Conversational Triggers`:** Add one trigger bullet for Slow Path AI recipe mode (e.g., `"Run merge-cleanup in slow-path AI mode on PR #N"` / `"Run the slow-path AI recipe on PR #N"`), explicitly opt-in (never triggered by ordinary `"Run merge-cleanup"` requests) and deferring to the target repo's own Slow Path policy.
   - **New caller-owned section `### Slow Path AI recipe mode — caller-owned pre-landing review & hold clearing`** (placed right after `### Two modes: the Forge overlay (default) and --standalone`, leaving `## Drive loop` → `## Caller decision ladder` untouched so `TestGh623DriveLoopDocContract` stays intact):
     1. **Opt-in & Repo-Policy-First (fail closed):** Runs **only** when explicitly invoked by the operator. First read the target repo's Slow Path policy (`SOP.md` or equivalent governance doc, plus any referenced model-pin table such as `docs/qa/slow-path-panel-models.md`). If the target repo declares no Slow Path AI Panel policy, stop and report that rather than inventing one. The target repo's policy is the sole authority for eligibility, Human-Mandatory Floor rules, pilot split (e.g., `PR# % 3 == 0`), model pins, required CI jobs, lint delta rules, and receipt fields.
     2. **Route & Eligibility Gate (fail closed):** Inspect live PR state (`gh pr view` for head SHA, base, title, labels, reviews/decision, files, and checks). Independently re-derive eligibility from the actual diff and round **up** to the Human-Mandatory Floor on any ambiguity:
        - **Human-Mandatory Floor** (e.g., high/missing/provisional risk, destructive migrations/Safe Mode/prod mutations, L0/L1 ownership surfaces, governance/CI/audit-gate files, standing human `CHANGES_REQUESTED`, or explicit human hold): AI panel may run as prep **only** if requested; **never** clear `hold: slow-path` and **never** land without required non-author human approval(s).
        - **Human Baseline / Control route** (e.g., `PR# % 3 != 0` under a 1/3 pilot): follow the repo's human-review route; do not clear `hold: slow-path` via AI-only review unless the operator explicitly authorizes an eligible non-author procedural override under the repo's policy (never self-override, never on Human-Mandatory Floor, never over `CHANGES_REQUESTED`, never waiving required CI/Fast Path floor).
        - **Eligible AI Panel route** (e.g., `PR# % 3 == 0` and outside the Human-Mandatory Floor): proceed through the staged 4-family pipeline below.
     3. **Baseline Checks:** Confirm Slow Path title/hold markers (e.g., `Critical:` + `hold: slow-path`), verify required CI / full-isolation checks have `conclusion: success` (not `skipped`) at the exact live head SHA, and execute the repo's formal-review merge-base lint delta check (e.g., Ruff `F`-rule delta against `git merge-base origin/<integration> "$HEAD_REF"`, using `--stdin-filename` and failing closed on tool exit `>= 2` or invalid JSON).
     4. **Staged 4-Family AI Pipeline (fresh clean-room subagents / model delegates, Principle 12 independence):**
        - **Stage 1 — Clean-Room Primary Review:** Different model family from **every** model that authored or fixed the PR (Claude or OpenAI/GPT family per repo pins; if both primary families edited the final change, escalate to human). Clean context (no author conversation history); reviews full diff, full touched files, and lint delta within a **unified max 2 review-fix-verify cycles**. Bare "LGTM" is invalid; approval must record (a) re-verified eligibility, (b) checked invariants + ≥1 executed probe/test per hotspot, and (c) a **Consult Focus List** (1–3 highest-risk files/functions + invariants).
        - **Stage 2 — One-Shot Split 2-Way Consult:** Runs **only after Stage 1 passes**, across two distinct model families where **neither consult seat shares the PR author/fixer's family, the Primary Reviewer's family, or the other consult seat's family** (default Gemini + Kimi per repo pins; if author/fixer is Gemini or Kimi, substitute the unused Stage 1 Primary family into the conflicted seat — only valid when all four seats remain distinct families). Neither consult model sees the other's output; timeout/unavailability makes the panel **incomplete** (stop and escalate to human):
          - **Model A (Focused):** full diff + full touched files/contracts + Primary's Focus List (Primary verdict withheld).
          - **Model B (Blind):** full diff + full touched files/contracts with **no** Focus List and **no** Primary verdict.
          - Evidence standard: every blocking finding cites `file:line`, quoted code, and a failing test, safe probe output, or contract contradiction.
        - **Stage 3 — Remediation & Scoped Delta Verification:** If blocking findings exist within the unified 2-cycle cap, fix, push, re-verify required CI + lint delta at the new head SHA, and run delta verification with a pinned family different from both author and fixer (or full Stage 1+2 re-run if edits go beyond named findings or alter design). Blocking findings close only via verified fix + passing probe or named human acceptance.
     5. **Escalation Tripwires (immediate stop → human):** Stop AI review, keep `hold: slow-path` active, and escalate to a human if: Primary fails to approve within 2 cycles; **even one** consult raises a substantiated High/Critical finding that remains unresolved, disputed, or requires redesign; delta verification fails or exceeds the 2-cycle cap; any panel seat is unavailable/times out; required CI or lint check errors/skips; or any reviewer reclassifies the PR onto the Human-Mandatory Floor.
     6. **SHA-Bound Slow Path Receipt, Hold Clearing & SHA-Pinned Landing Handoff:**
        - Post one standardized **SHA-Bound Slow Path Receipt** PR comment containing verifiable links/artifacts at the exact live head SHA `H` (head SHA, route, required CI run link with `conclusion: success`, lint delta command/version/paths/result, participating families proving independence, and links to Stage 1 / Stage 2 Model A & B / Stage 3 evidence — or human approval / valid non-author override fields per repo policy).
        - **Freshness invariant (caller-observed boundary):** Any new commit pushed after a receipt immediately invalidates it (`H2 != H`). Whenever the caller observes a head change (before hold removal, before landing, or after a deferred/repaired run), the caller MUST refuse landing `H2`, retain or re-apply `hold: slow-path`, and require renewed review/verification and a fresh receipt covering `H2`. (This is enforced at caller inspection/handoff checkpoints; it does not claim continuous background monitoring after the caller exits.)
        - **Pre-hold-removal clean-landing gate & single-PR isolation:** Before removing `hold: slow-path`, run a single-PR dry run pinned to the receipt head (`merge_cleanup.py --primary "$PRIMARY" --prs N@H`, with `--standalone` on standalone repos). Verify live `headRefOid == H` **and** that the dry run reports a clean landing (`[DRY RUN] Would merge PR #N`, zero conflict / zero B1 preview). If the dry run shows any conflict or B1 preview, do **not** remove `hold: slow-path` and do **not** invoke `--execute`; resolve on the PR branch, re-run CI + lint delta + Stage 3 delta verification (or full Stage 1+2 re-review) + fresh SHA-bound receipt at `H2`, and repeat the dry run until `H2` previews clean. Always land an AI-receipted PR alone in its own single-PR `--prs N@H --execute` invocation (never bundled behind earlier PRs whose landings could advance `origin/<integration>` into a conflict mid-run).
        - **Hold clearing & mode-aware receipt-safe landing contract (honest driver boundary):** **Only** when the PR is on an eligible AI-routed path (not Human-Mandatory, no standing human `CHANGES_REQUESTED`, zero active tripwires), the complete receipt matches live head `H`, and the single-PR dry run above previews clean, remove `hold: slow-path` (noting the receipt comment URL) and invoke the single-PR `--prs N@H --execute` landing:
          - *Standalone mode (non-Forge repos without overlay files):* `scripts/merge_cleanup.py` has no automatic B1 repair (`standalone` hands conflicts off without pushing a new head, `:2730–2739`), so `--prs N@H --execute` strictly enforces exact-SHA landing on `H` via `--match-head-commit`.
          - *Forge-overlay mode (repos where `--standalone` is refused):* `scripts/merge_cleanup.py` has no `--no-b1` flag today; if a concurrent push to `origin/<integration>` causes a ledger/changelog conflict during `--execute`, in-process B1 can resolve, push `H2`, re-pin `args._pins[N] = H2`, and merge `H2` without returning to the caller (`:2796–2985`). Caller prose **cannot** intercept that internal B1 success path once `--execute` starts. Therefore, on Forge-overlay repos the recipe narrows its guarantee and fails closed: (a) never clear `hold: slow-path` or call `--execute` when the dry run previews any conflict/B1 repair; (b) fail closed before hold removal (keep `hold: slow-path` and escalate to human landing) if the PR touches B1-repaired Forge ledger/changelog paths while concurrent landings on `origin/<integration>` are active or if the repo policy forbids any residual B1 race; and (c) immediately after `--execute` lands a Forge-overlay PR, verify `gh pr view N --json headRefOid,mergeCommit` and, if `headRefOid != H`, post an immediate **unreviewed B1 repair escalation** on the PR and to the operator for human post-merge audit.
        - **Caller-level suspension on driver return (handoff / deferral / external head move):** Whenever the driver returns without merging (standalone conflict handoff, exit-3 deferral, or any caller-observed head change `H2 != H`), suspend ordinary drive-loop auto-repin and caller-ladder repair continuation; immediately restore `hold: slow-path` and require renewed Stage 3 delta verification (or full Stage 1+2 re-review) + CI + lint delta + new SHA-bound receipt at `H2` before re-entering landing.
        - For `Human-Mandatory` or `Human Baseline` PRs, leave `hold: slow-path` in place and stop/skip that PR while continuing any independent unheld PRs in the queue.
     7. **Continuation contract boundary:** Ordinary `"Run merge-cleanup"` never enters Slow Path AI recipe mode automatically; Slow Path AI recipe mode never widens authority to bypass `hold: slow-path` without a verified SHA-bound receipt, never pierces the Human-Mandatory Floor, and never alters `scripts/merge_cleanup.py`'s deterministic veto.
   - **`## Capability table (parity guard)`:** Add one `caller`-owned row `| slow-path-ai-recipe | 4-5 | caller | — |` without modifying any existing row or the CLI options line (`line 752`).
   - **`## Provenance`:** Add one row mapping `Slow Path AI recipe mode — caller-owned pre-landing review & hold clearing` to `GH-1898` (keeping issue tags out of headings/rule prose per GH-1690).
2. **Honor `CHANGELOG_WRITES` mode (`PROJECT/PDDA.md:1064–1068`):** Because `.pdda-mode` and env leave `CHANGELOG_WRITES` unset (effective `off`), make **no** PR-branch edit to `CHANGELOG.md`. Only if an explicit `CHANGELOG_WRITES=branch` setting were active would a branch entry be added; under `off`/`landing`, post-merge reconciliation owns changelog behavior.
3. **Record durable verification evidence** in `TESTS-RESULTS/2026-12-09+GH-1898/README.md` **and** `TESTS-RESULTS/2026-12-09+GH-1898/provenance.jsonl` (`AGENTS.md:140–141`), tying every cited command, commit SHA, clone-identity check, exit code, and manual decision-control walkthrough (including any failed attempt honestly) to its artifact.

## Bounded Test Scope & Acceptance Checks (GH-831 Compliant)

- **Test non-scope:** No new test files, runners, or `validate.sh` registry entries (`AGENTS.md` *No new tests* / GH-831).
- **Automated existing suites (run in disposable full clone `XYZ-forge-gh1898-merge-cleanup-slow-path-ai-2026-12-09-gate`):**
  - `bash test/gh436-merge-cleanup.sh` — proves `TestParityGuard` (all required capability rows, owners, tests, CLI options line, AST calls) and `TestGh623DriveLoopDocContract` (all load-bearing drive-loop phrases) remain green.
  - `bash validate.sh --parallel 4` — full Tier-3 gate required by `ci-route.sh` for `skills/2-daily/merge-cleanup/SKILL.md`.
  - `bash utils/pdda/pdda.sh frontmatter`, `roadmap-coverage` + `python3 utils/py/releases_app.py check`.
  - Pre/post clone identity check (`HEAD`, `core.bare`, `remote -v`, `user.email`) per `AGENTS.md` (GH-564), logged in `provenance.jsonl`.
- **Decision-gate red / green manual walkthrough controls (recorded with exact inputs & decisions in `TESTS-RESULTS/2026-12-09+GH-1898/README.md` and indexed in `provenance.jsonl`):**
  - **Absence/presence & description-bounds baseline observation:** Pre-edit `grep -i 'slow-path' skills/2-daily/merge-cleanup/SKILL.md` = 0 matches; post-edit confirms new section, trigger, `caller` capability row, `Provenance` row, zero inline `GH-1898` tags in headings/prose (GH-1690), and manual character/word count of frontmatter `description` proving **≤ 1,024 characters and ≤ 150 words** (`LESSONS-LEARNED.md:307–310`).
  - **Negative (red) decision controls — every one must STOP and retain/restore `hold: slow-path`:**
    1. *Stale-head receipt, pre-execute B1 gate & Forge-overlay B1 boundary (`F1`):* (a) Single-PR dry run on `N@H1` previews a B1/ledger conflict (or Forge-overlay PR touches B1-repaired paths under concurrent base churn) → caller refuses to clear `hold: slow-path` and refuses `--execute` (preventing in-process B1 entry); (b) narrow-window Forge-overlay in-process B1 repair lands `H2 != H1` (`:2796–2985`) → post-merge `headRefOid != H1` check flags an immediate unreviewed-B1 human post-merge escalation rather than falsely claiming caller interception; (c) standalone handoff or external push moves head `H1 -> H2` before/during landing → caller suspends ordinary drive-loop re-pin/continuation, restores/retains `hold: slow-path`, and requires renewed verification + fresh receipt at `H2`.
    2. *Colliding model families:* PR authored by Gemini and Stage 2 attempts default Gemini + Kimi without substitution (or both primary families edited the PR) → must reject colliding panel and substitute unused Stage 1 Primary family (or escalate to human if 4 distinct families cannot be formed).
    3. *Incomplete panel:* Stage 2 Model B times out or is unavailable → must classify panel incomplete, keep `hold: slow-path`, and escalate to human.
    4. *Skipped or erroring required check / lint delta:* `pytest db full` returns `conclusion: skipped` (not `success`) or Ruff exits `>= 2` / invalid JSON → must fail closed, keep `hold: slow-path`, and refuse receipt/landing.
    5. *Human-Mandatory Floor & missing repo policy:* PR touches `.github/` or `SOP.md` or carries standing human `CHANGES_REQUESTED` → prep only, `hold: slow-path` stays active; repo with no Slow Path policy → fail-closed stop without inventing rules.
  - **Positive (green) decision controls:**
    6. *Eligible matched-head `PR# % 3 == 0` L2 PR (with Stage 2 substitution tested too):* Complete 4-family independent review + `conclusion: success` CI + clean merge-base lint delta + SHA-bound receipt at `H1` → clears `hold: slow-path` and hands off pinned as `--prs N@H1` to standard `merge-cleanup` landing.

## Dependencies, Risks & Rollback

- **Dependencies:** None (purely additive skill documentation in `XYZ-forge`; consumer repos opt in via their own `SOP.md` and receive the updated skill after merge + explicit `skills-army-hq` sync).
- **Risks:**
  1. Breaking `TestGh623DriveLoopDocContract` or `TestParityGuard` regex/line anchors in `SKILL.md` → mitigated by placing the new section outside `## Drive loop`→`## Caller decision ladder` and keeping the CLI options line verbatim, verified by `test/gh436-merge-cleanup.sh`.
  2. Receipt staleness across `merge-cleanup`'s ordinary repair/re-pin loop and Forge-overlay in-process B1 (`:2796–2985`) → mitigated by pre-hold-removal single-PR clean dry-run gating, single-PR `--prs N@H --execute` isolation, fail-closed refusal on B1 previews or concurrent overlay ledger churn, post-merge `headRefOid == H` verification with escalation, and caller-level suspension of ordinary re-pin/continuation on driver return.
  3. Over-coupling `XYZ-forge`'s cross-repo skill to `LTVera-Pandas` specifics → mitigated by making the target repo's own `SOP.md` + model-pin doc authoritative and keeping `LTVera-Pandas` details strictly as non-binding examples.
- **Rollback:** Revert the single PR commit; `scripts/merge_cleanup.py` and existing modes are unaffected.
