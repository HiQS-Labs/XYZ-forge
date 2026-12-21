---
gh_issue: 1981
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1981
title: "Proactive human & team-dependency lookahead in /advance, /8-minutes, and /recon"
status: Active
created: 2026-12-21
updated: 2026-12-21
owner: operator
doc_type: feature
effort: 1
complexity: 2
risk: 2
phases: 1
ratings_provisional: false
goal: Surface and bundle foreseeable operator and team-member prerequisites 1-2 successors ahead in /advance, /8-minutes, and /recon without drip-feeding asks or widening authority.
non_goals: [new-skill, new-tests, handsfree-edits, auto-outreach, authority-expansion, runtime-scripts]
related: [skills/2-daily/advance/SKILL.md, skills/1-hourly/8-minutes/SKILL.md, skills/1-hourly/recon/SKILL.md, skills/4-occasional/front-door/SKILL.md, skills/1-hourly/handsfree/SKILL.md]
---

# Proactive human & team-dependency lookahead

## Status

| What was just completed | What's next |
|---|---|
| Provisioned fresh task clone off `origin/development@a73124880`, completed recon, consult reconciliation, and PRS pickup (`70/52/50/85`). | Run independent Codex Plan QA via `relay-xyz`, then admit start and execute Steps 1–4. |

## Why & Grounded Recon (`development@a73124880`)

During multi-step campaigns toward a predefined goal, agents currently work until they hit a human-gated wall (permission, credential, approval, design choice, or teammate action), pause for that one item, resume briefly, and return ~10 minutes later with "one more thing" that was already foreseeable 2–3 steps ahead.

Recon of existing seams at `a73124880`:

- `skills/2-daily/advance/SKILL.md`: `Execute` Step 2 (`lines 91–94`) already looks across a 3-action horizon ("the next action and its two likely successors, checking dependencies, authority and evidence"), Step 4 (`lines 102–107`) continues independent work, and Step 5 (`lines 108–120`) owns `Ready for operator` / `Blocked external` handback. Missing: human/team prerequisite classification, non-blocking lead-time heads-up, and pre-handback ask bundling. Safety seams: `Reversible follow-through` (`lines 134–140`) authorizes narrow GitHub issue/comment intake (while forbidding `@mentions` at `line 138` and `message` authority at `line 162`); `#1852` (merged via PR `#1854`, `7edcbd65b`) owns 0-step planning (`lines 98–99`), material-only wake reporting (`line 211`), and single-note checkpointing (`lines 225–229`).
- `skills/1-hourly/8-minutes/SKILL.md`: Default mode permits smallest authorized remediation on non-live-child artifacts (`line 39`); factory mode (`line 14`) and live children's PRs (`lines 14, 39`) are observe-and-route-only; stays `UNARMED` (with one bounded pass, `line 31`) without a native same-conversation scheduler. Critical termination seam: `line 41` (and `skills/1-hourly/handsfree/SKILL.md:115,142`) marks the note terminal and cancels the timer on `required decision` / `hard blocker`. Overlap note: `lines 25–27` also intersect open issue `#1887` (factory-mode compaction); note fields added here must stay orthogonal to `#1887` and preserve factory mode / R9 boundaries.
- `skills/1-hourly/recon/SKILL.md`: `Lane D` (`line 73`) and `Current-state radius` (`lines 149–150`, which already names affected people) provide a 1-sentence seam for discoverable operational/human prerequisites without touching `Step 3.5` (`lines 79–110`) or the non-code skip (`line 35`).
- Precedent & untouched siblings: `AGENTS.md:65` (*"bundle foreseeable missing grants/decisions into one live-checked launch ask"*); `#1763` (`PROJECT/1-INBOX/GH-1763-ONE-PRE-LAUNCH-ASK.md`, still open for Kickstart §6 Step 2 live-check/reconcile wording); `skills/4-occasional/front-door/SKILL.md:61-64` (`Agent-soluble`, `Human-gated`, `Partially gated` taxonomy); `skills/1-hourly/handsfree/SKILL.md` (untouched — inherits `/advance` rules via caller wake-prompt overrides).

### Triangulate & Preflight Bet Check

- **Triangulate routing:** Reversible (pure `SKILL.md` wording, 1-commit revert) × Crossing (3 workflow skills + active supervision termination contract) → `recon-lite + falsify`. Step 0b confirmed necessary via direct source reads: neither `advance/SKILL.md:91-120` nor `8-minutes/SKILL.md:37-41` currently bundles foreseeable human/team asks or distinguishes non-blocking forecasts from terminal decisions.
- **Outcome sought:** Collapse sequential 10-minute "one more thing" interruptions for operators and team members into one evidence-backed consolidated ask (or early non-blocking lead-time heads-up) without speculative noise or broken watch lifecycles.
- **Smallest viable bet:** Extend `/advance` (primary), add a Wake-Step-1–2-only deduplicated rollup in `/8-minutes` (secondary), and add 1 sentence in `/recon` Lane D. **Non-goals:** No new standalone skill, queue, scheduler, Python code, new test suite (GH-831), `/handsfree` edit, or automatic external/GitHub outreach.
- **Alternatives rejected:** (1) `/8-minutes`-only (misses non-timer `/advance` runs and unarmed hosts); (2) new standalone `/lookahead` skill (violates `GUIDING-PRINCIPLES.md:15-22`, adds invocation friction outside the handback boundary).
- **Rollback / containment:** Easy (Reversibility: Easy). Pure Markdown edits in three `SKILL.md` files; revert in one commit with zero schema or runtime migration.

### PRS Rating & Rationale

- **2026-12-21 PRS read-back:** `rated 70/52/50/85` (calc `257`, no operator `ovr`).
- **Consequence / severity (`52`):** Repeated avoidable context-switching for operators and teammates across multi-step campaigns; non-crashing, zero data-loss risk, fully reversible instruction layer.
- **Priority (`70`):** Elevated above severity by explicit operator request to execute, QA, merge, and redeploy now, plus reuse across three core daily/hourly skills.
- **Appeal (`50`):** Neutral per task rating policy (no user desirability score given).
- **Effort / cheapness (`85`):** Quick win — focused Markdown edits across three `SKILL.md` files with manual walkthrough verification and zero runtime code.
- **Recurrence window (Dec 7–21 vs Nov 23–Dec 6, 2026):** 1 new issue in current window (`#1981` on Dec 21) vs 2 related same-class issues in prior window (`#1763` on Dec 2 for Kickstart consolidated pre-launch ask; `#1833` on Dec 5 documenting 85 operator-as-glue + 88 approval rows in 7-day prompt telemetry). Distinct surfaces rather than a single rising defect class; trend stable/recurring across workflows.
- **Checkout manifest:** Maintained privately as `GH-1981` outside checkouts.

## Ordered Implementation & Verification Plan

Test non-scope (GH-831): No new `test/` suite, `validate.sh` TESTS entry, or runner machinery. Verify via `releases_app.py check`, `utils/pdda/pdda.sh run`, `utils/ci-route.sh` classification, and four documented manual walkthrough scenarios + red controls under `TESTS-RESULTS/2026-12-21+GH-1981/` with `provenance.jsonl`.

1. **Extend `skills/2-daily/advance/SKILL.md` (Primary owner):**
   - In `Execute` Step 2 (`lines 91–94`), keep the existing `next + 2 successors` horizon and add prerequisite classification (`Agent-soluble`, `Partially gated`, `Human-gated`, reusing `front-door`'s taxonomy) plus the 4-state grounding gate separating evidence of a *requirement* from evidence of an *unmet* requirement:
     - `Confirmed` (critical path + live-verified unmet + human action required → bundle residual ask; prep draft/config for `Partially gated`).
     - `Conditional` (concrete upcoming branch/trigger → resolve if agent-soluble now, else name trigger and hold teammate outreach).
     - `Unknown` (cannot verify requirement, owner, or current satisfaction → bounded read or record Unknown; never speculate).
     - `Satisfied` (live-verified met → omit).
   - In `Execute` Step 4 (`lines 102–107`), add the **Non-blocking lead-time heads-up** rule: surface confirmed upcoming human/team needs (1–2 successors ahead, grouped by owner with evidence and optional copy-paste draft) while continuing eligible work; omit when empty.
   - In `Execute` Step 5 (`lines 108–120`), add the **Pre-Handback Bundling Rule**: before handing back on `Ready for operator` or `Blocked external` (without delaying a mandatory safety/data-loss stop), run a bounded read-only lookahead (0 meaningful steps consumed) and emit one consolidated **Human & Team Asks** block grouped by owner (`Operator` vs `Team member`) and urgency (`Blocking now` vs `Needed in 1–2 successors`).
   - Add two explicit hard invariants in `Reversible follow-through` (`lines 134–140`) and `Authority and budgets` (`lines 156–164`):
     1. **Non-terminal forecast invariant:** Informational upcoming forecasts never mark a campaign terminal, cancel a timer, or consume a meaningful step (actual blocking conditions keep their existing stop contract).
     2. **No remote outreach for predicted asks:** Predicted human/team asks are operator-facing drafts only — never create GitHub issues, post PR comments, request reviewers, assign users, or `@mention` teammates under `Reversible follow-through`; never request secret values in chat or store credentials in resume notes; every ask must map to an operator-authorized Done-when criterion (`AGENTS.md:54-56`).
   - -> expect: all new rules sit inline in `advance/SKILL.md`, preserve 0-step planning (`lines 98–99`), completion/counted-mode caps, and `handsfree` delegation (`lines 193–205`).

2. **Extend `skills/1-hourly/8-minutes/SKILL.md` (Secondary reporter):**
   - In `Launch` Step 2 (`line 25`), add a compact note field for deduplicated upcoming human/team dependency keys (`(dependency/gate-key, affected artifacts/children, owner, head-SHA/state)`), keeping note schema compatible with `#1887` and factory mode.
   - In `Opt-in factory observation` (`line 20`) and `Bounded wake prompt` Steps 3 & 5 (`lines 39, 41`), add an optional, strictly **report-only** `Upcoming human/team needs` block restricted to artifacts already inspected in Wake Steps 1–2 (`lines 37–38`, zero extra deep repo scanning per wake). Consolidate shared prerequisites across children; omit when empty or unchanged; resurface only on new items, owner/head/state change, or promotion to blocking; place strictly **above** the single closing `Next:` line.
   - In `Bounded wake prompt` Step 5 (`line 41`), add the explicit **non-terminal carve-out**: non-blocking upcoming human/team forecasts do **not** satisfy `required decision` / `hard blocker` termination and must never mark `temp/8-minutes-*.md` terminal or cancel the scheduled watch.
   - -> expect: default vs factory mode authority boundaries (`lines 14, 39`), R9 stop (`line 14`), single closing `Next:` line (`line 41`), and 20-wake/168m cap remain intact.

3. **Add lightweight discovery cue to `skills/1-hourly/recon/SKILL.md`:**
   - Add one concise sentence in `Lane D` (`line 73`) noting discoverable human/operational prerequisites (e.g., required approvals, missing secrets/access, external team-owner gates visible in inspected files/manifests) for inclusion in the existing `Unknowns` / `Current-state radius` map sections (`lines 147–150`). Leave `Step 3.5` (`lines 79–110`) and the non-code skip (`line 35`) untouched.
   - Verify `git diff -- skills/1-hourly/handsfree/SKILL.md` is empty.
   - -> expect: zero structural sprawl in `recon/SKILL.md` and zero diff in `handsfree/SKILL.md`.

4. **Deterministic hygiene & manual walkthrough verification + red controls:**
   - Run `python3 utils/py/releases_app.py check`, `utils/pdda/pdda.sh run`, and `utils/ci-route.sh` diff classification. -> expect: exit 0 on check/PDDA and classified docs route (`tier 1`).
   - Execute and document four manual walkthrough scenarios + pre-edit base (`a73124880`) red controls in `TESTS-RESULTS/2026-12-21+GH-1981/SUMMARY.md` with `provenance.jsonl`:
     1. **Predictable bundle** (1 immediate operator decision + 2 verified upcoming team prerequisites → 1 consolidated ask with `Partially gated` draft prep; red control on base stops at wall #1 alone).
     2. **Negative control** (`CODEOWNERS` without proven mandatory review, live-verified `Satisfied` credential, unresolved `Conditional` branch → 0 premature asks).
     3. **Continuation vs. stop** (non-blocking future approval emits 1 lead-time heads-up while `/advance` work and `/8-minutes` watch stay active; actual blocking approval triggers existing stop/cancel contract; red control on base `8-minutes/SKILL.md:41` shows ambiguity with `required decision`).
     4. **Cross-child deduplication & outreach guard** (two watched children sharing 1 prerequisite → 1 rolled-up item above a single `Next:` line; unchanged wake stays quiet; promotion to blocking resurfaces once; `/advance` refuses to convert teammate ask into GitHub issue/comment/`@mention`).
   - Also run the Step 7 documentation smoke read-through from consumer entry points (main path: `/advance` mid-campaign hit; adjacent path: `/8-minutes` multi-child wake).

## QA Gate & Rollback

- **Plan QA:** Independent Codex relay review (`relay-system/2026-12-21/gh1981-plan-qa.md`) with GH-1414 paraphrase-first check before implementation (`--accepted-start` only after `STATUS: Approved`).
- **Final QA:** Independent Codex relay review (`relay-system/2026-12-21/gh1981-final-qa.codex.md`) on the exact committed diff and `TESTS-RESULTS/2026-12-21+GH-1981/` evidence.
- **Push & Merge:** Push exact approved commit from a separate disposable push clone with installed/verified pre-push hook; verify hosted CI on exact PR head SHA; run operator-requested post-PR QA round before merge, post-merge local `wave_reconcile.py`, checkout retirement, and `skills-army-hq` redeployment of `advance`, `8-minutes`, and `recon` from verified merged `development`.
- **Rollback:** Revert the single commit (pure Markdown wording changes); re-sync previous revision via `skills-army-hq` if already deployed.
