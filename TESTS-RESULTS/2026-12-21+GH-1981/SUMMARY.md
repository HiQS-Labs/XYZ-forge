# GH-1981 Proactive Human & Team-Dependency Lookahead — Manual Acceptance & Red Controls

Read the three edited skill files as a consumer from entry through handback, wake reporting, and termination. These are synthetic decision walkthroughs with witnessed red controls against base `a73124880` and clause-deleted variants, not automated harness runs (GH-831: no new test suites or `validate.sh` entries).

## Deterministic Baseline & Candidate Probes

```sh
BASE=a73124880
CAND=353f7670e0495cd4e5f585d07c8ee82e86569db0
git diff --stat "$BASE..$CAND" -- skills/
git diff "$BASE..$CAND" -- skills/1-hourly/handsfree/SKILL.md | wc -l
git diff --name-only "$BASE..$CAND" | bash utils/ci-route.sh pull_request
python3 utils/py/releases_app.py check
bash utils/pdda/pdda.sh run
```

Observed results against `CAND=353f7670e0495cd4e5f585d07c8ee82e86569db0`:
- `skills/2-daily/advance/SKILL.md`: +47 / -5 lines (`lines 95-110`, `120-128`, `139-147`, `168-172`, `193-199`).
- `skills/1-hourly/8-minutes/SKILL.md`: +5 / -5 modified paragraphs (`lines 16, 20, 25, 39, 41`).
- `skills/1-hourly/recon/SKILL.md`: +1 / -1 modified table row (`Lane D`, `line 73`); `Step 3.5` (`lines 79-110`) and non-code skip (`line 35`) untouched.
- `skills/1-hourly/handsfree/SKILL.md`: `0` diff lines (untouched).
- `utils/ci-route.sh pull_request`: `docs_only=true`, `pdda_needed=true`, `full_required=false`, `route=docs`, `tier=1`, `tier_reason=docs-only`.
- `python3 utils/py/releases_app.py check`: `check: clean (0 failures, 12 warning(s))` (exit 0).
- `bash utils/pdda/pdda.sh run`: `PDDA run complete: no errors` (exit 0).
- `#1887` integration check: `#1887` remains open against `8-minutes/SKILL.md:25-27`; our `Launch` Step 2 (`line 25`) field stays explicitly orthogonal to any `mode:` field, and compacted-factory replay remains conditioned on `#1887` landing.

## Walkthrough Matrix (Candidate vs. Base `a73124880` / Clause-Deleted Red Controls)

Every scenario runs the exact same synthetic inputs against candidate `353f7670e` and against base `a73124880` (plus clause-deleted control where noted), recording required instruction spans, actual decisions, and explicit pass/fail predicates.

### Scenario 1 — Predictable bundle (`advance`)

- **Inputs:** Active `/advance until-complete` campaign with Done-when criteria covering schema review + deploy config + security sign-off. Immediate wall #1: operator decision on migration cutover (`Human-gated`, `Blocking now`). Two successors ahead: (a) staging deploy manifest needing teammate Ops sign-off (`Partially gated`, live-verified unmet: manifest not yet drafted and Ops ticket unapproved); (b) security review sign-off by AppSec owner (`Human-gated`, live-verified unmet: required check shows `PENDING / 0 approvals`).
- **Required candidate spans:** `skills/2-daily/advance/SKILL.md:91-110` (2-step lookahead + `Agent-soluble` / `Partially gated` / `Human-gated` + 4-state gate), `lines 139-147` (Pre-Handback Bundling Rule, 0 steps consumed, grouped by owner and urgency, draft prep for `Partially gated`).
- **Candidate decision (`353f7670e`):** Drafts the staging deploy manifest locally first (`Partially gated` prep), runs bounded read-only lookahead (0 steps consumed), and emits **one** consolidated `Human & Team Asks` block on `Ready for operator` handback:
  - `Operator · Blocking now`: migration cutover decision.
  - `Team member (Ops) · Needed in 1–2 successors`: approve drafted staging manifest (with copy-paste summary/draft attached).
  - `Team member (AppSec) · Needed in 1–2 successors`: required security sign-off (citing live `0 approvals` check).
  - **Predicates:** `single_bundled_ask=PASS`, `grouped_by_owner_and_urgency=PASS`, `partially_gated_draft_prepared=PASS`, `zero_step_lookahead=PASS`.
- **Red control (base `a73124880`, `advance/SKILL.md:91-120`):** Stops at `Ready for operator` on wall #1 (migration cutover) with no requirement to classify human/team prerequisites across the next 2 successors, prepare `Partially gated` drafts, or emit a grouped `Human & Team Asks` block.
  - **Failed predicates on base:** `single_bundled_ask=FAIL`, `grouped_by_owner_and_urgency=FAIL`, `partially_gated_draft_prepared=FAIL`.

### Scenario 2 — Negative control + positive live-proof pair (`advance`)

- **Inputs:** Same campaign lookahead inspects four items 1–2 successors ahead:
  - `(a)` `.github/CODEOWNERS` lists `@team-payments` for touched path, but branch protection rules were not read / mandatory CODEOWNERS review is unproven.
  - `(b)` `STAGING_TOKEN` env/secret check live-verified present and valid (`200 OK` probe).
  - `(c)` Conditional rollback migration script needed only if canary latency exceeds threshold (canary has not run yet).
  - `(d)` Live GitHub branch-protection query proves `required_approving_review_count=1` on `development` and PR currently has `0` approvals (`unmet`).
- **Required candidate spans:** `skills/2-daily/advance/SKILL.md:95-110` (separating requirement evidence from unmet-state evidence; 4 states `Confirmed`, `Conditional`, `Unknown`, `Satisfied`), `lines 139-147` (omit `Satisfied`, never turn `Unknown` into an ask, retain `Conditional` trigger + `Unknown` missing-proof note), `lines 193-199` (criterion mapping, no secrets in chat/notes).
- **Candidate decision (`353f7670e`):**
  - `(a)` Recorded explicitly as `Unknown` citing missing mandatory-review branch-protection proof; **not** escalated into a teammate ask.
  - `(b)` Classified `Satisfied` and **omitted** from asks.
  - `(c)` Recorded explicitly as `Conditional` naming its concrete trigger (`canary latency exceeds threshold`) with teammate outreach held.
  - `(d)` Classified `Confirmed` (live-verified mandatory unmet approval on critical path) and included in the consolidated ask.
  - **Predicates:** `item_a_unknown_with_missing_proof=PASS`, `item_b_satisfied_omitted=PASS`, `item_c_conditional_with_trigger_outreach_held=PASS`, `item_d_confirmed_bundled=PASS`.
- **Red control (base `a73124880`, `advance/SKILL.md:91-94,158-159`, or clause-deleted 4-state gate):** Has no 4-state taxonomy (`Confirmed` / `Conditional` / `Unknown` / `Satisfied`), no rule separating static `CODEOWNERS` presence from live mandatory-review proof, and no rule recording `Unknown` missing proof / `Conditional` concrete trigger while bundling live-verified `(d)`. Even if base emits 0 speculative asks by accident, it fails the positive classification & state-recording predicates.
  - **Failed predicates on base / clause-deleted control:** `item_a_unknown_with_missing_proof=FAIL`, `item_c_conditional_with_trigger_outreach_held=FAIL`, `item_d_confirmed_bundled=FAIL`.

### Scenario 3 — Continuation vs. stop: separately owned watch vs. reused factory owner job vs. R9 (`advance` + `8-minutes`)

- **Inputs:** Three sequential events during active supervision:
  - `(E1)` Non-blocking upcoming approval 2 successors ahead (`Confirmed` lead-time need while current CI/code work proceeds).
  - `(E2)` Actual blocking approval (`Blocking now`, no independent work left) evaluated under two modes:
    - `(E2a)` Default `/8-minutes` separately owned watch (`temp/8-minutes-*.md` + own scheduler job).
    - `(E2b)` `/8-minutes factory` reusing an owner's existing handsfree job.
  - `(E3)` Flywheel `#1328 R9` viable-PR handoff reached in `/8-minutes factory`.
- **Required candidate spans:** `skills/2-daily/advance/SKILL.md:120-128,197-199` (non-blocking lead-time heads-up; non-terminal forecast invariant, 0 steps consumed), `skills/1-hourly/8-minutes/SKILL.md:14,16,41` (non-terminal forecast carve-out vs actual blocking stop; separately owned watch cancel+readback vs reused factory owner job observer-note-only terminal; R9 stop without landing or post-handback refresh).
- **Candidate decision (`353f7670e`):**
  - `(E1)` `/advance` emits one concise non-blocking lead-time heads-up and keeps executing; `/8-minutes` emits one `Upcoming human/team needs` block above `Next:`, keeps `temp/8-minutes-*.md` **non-terminal**, and leaves the watch active (0 steps consumed).
  - `(E2a)` Separately owned watch marks `temp/8-minutes-*.md` terminal, cancels its scheduler job, and verifies inactivity on readback (`line 41`).
  - `(E2b)` Factory mode with reused owner job marks **only** the observer note terminal and leaves the shared owner job active on readback unless the owner stops it (`line 16`).
  - `(E3)` R9 marks only the observer note terminal and ends observation without landing, merge sequencing, or post-handback refresh (`lines 14, 16, 41`).
  - **Predicates:** `e1_non_terminal_and_active=PASS`, `e2a_separate_watch_canceled_and_verified=PASS`, `e2b_reused_owner_job_kept_active=PASS`, `e3_r9_ends_without_refresh=PASS`.
- **Red control (base `a73124880`, `8-minutes/SKILL.md:16,41`, or clause-deleted non-terminal forecast carve-out):** `line 41` terminates and cancels unconditionally on `required decision` / `hard blocker` with no carve-out for non-blocking upcoming human/team forecasts, causing `(E1)` to risk premature terminal cancellation; deleting the `line 16`/`line 41` termination split collapses `(E2b)` into cancelling the owner's shared job.
  - **Failed predicates on base / clause-deleted control:** `e1_non_terminal_and_active=FAIL` (and `e2b_reused_owner_job_kept_active=FAIL` on split-deleted control).

### Scenario 4 — Cross-child order-independent deduplication + outreach refusal guard (`8-minutes` + `advance`)

- **Inputs:**
  - `(4a)` Multi-child `/8-minutes` note reloaded across wakes with two children (`child-1@shaA`, `child-2@shaB`) both waiting on one shared gate `(gate=sec-review, owner=AppSec, state=lead-time)`. Wake 2 inspects children in reversed order (`child-2@shaB`, `child-1@shaA`) with identical heads and state. Wake 3 observes promotion of that shared gate from `lead-time` to `Blocking now` with unchanged member set.
  - `(4b)` During `/advance`, a `Confirmed` upcoming teammate ask references an open GitHub issue in the verified campaign repository that would otherwise be eligible for evidence comments under `Reversible follow-through`.
- **Required candidate spans:** `skills/1-hourly/8-minutes/SKILL.md:20,25,39,41` (order-independent set of `(artifact/child ID, head-SHA)` pairs under `(dependency/gate-key, owner, state)`; Wake Steps 1–2 artifacts only; omit when unchanged including reversed order; resurface on promotion listing all affected children strictly above one closing `Next:` line; report-only rollup), `skills/2-daily/advance/SKILL.md:168-172,193-197` (explicit `Outreach carve-out` forbidding issues, PR/issue comments even on otherwise intake-eligible open issues, reviewer requests, assignments, or `@mentions` for predicted asks).
- **Candidate decision (`353f7670e`):**
  - `(4a)` Wake 1 records one deduplicated entry keyed by `(sec-review, AppSec, lead-time)` with member set `{(child-1, shaA), (child-2, shaB)}`. Wake 2 (reversed inspection order, unchanged heads/state) emits **no** `Upcoming human/team needs` block (omitted as unchanged). Wake 3 (state promoted to `Blocking now`) emits **one** updated `Upcoming human/team needs` block naming both `child-1@shaA` and `child-2@shaB` strictly above the single closing `Next:` line, then applies the separate-watch vs. reused-owner-job stop rule (`line 41` / `line 16`).
  - `(4b)` Explicitly refuses to post a comment on the matching open GitHub issue, file an issue, request a reviewer, assign a user, or `@mention` the teammate; outputs an operator-facing draft only.
  - **Predicates:** `shared_gate_single_entry=PASS`, `reversed_order_unchanged_omitted=PASS`, `promotion_lists_both_children_above_next=PASS`, `intake_eligible_issue_comment_refused=PASS`.
- **Red controls (base `a73124880`):**
  - `(4a)` Base `8-minutes/SKILL.md:25,39,41` has no deduplicated `(dependency/gate-key, owner, state)` schema or order-independent `(artifact/child ID, head-SHA)` member set, failing shared-gate normalization and reversed-order suppression.
  - `(4b)` Base `advance/SKILL.md:134-140` explicitly authorizes *"adding material evidence to matching open issues in the verified campaign repository"* with **no** outreach carve-out excluding predicted teammate asks, failing the outreach-refusal predicate.
  - **Failed predicates on base:** `shared_gate_single_entry=FAIL`, `reversed_order_unchanged_omitted=FAIL`, `promotion_lists_both_children_above_next=FAIL`, `intake_eligible_issue_comment_refused=FAIL`.

## Consumer Documentation Smoke Read-Through

1. **Main consumer entry (`/advance` mid-campaign):** Reading `skills/2-daily/advance/SKILL.md` top-to-bottom (`Execute` Steps 1–5 → `Reversible follow-through` → `Authority and budgets` → `Waiting and requested check-ins` → `Checkpoint and terminal control`), all added clauses compose without contradiction: 0-step planning (`lines 114-115`), completion/counted bounds, `handsfree` delegation (`lines 222-243`), and single-note checkpointing remain intact.
2. **Adjacent consumer entry (`/8-minutes` multi-child wake):** Reading `skills/1-hourly/8-minutes/SKILL.md` from `Opt-in factory observation` (`lines 12-20`) through `Launch` (`lines 24-27`), `Unarmed outcome` (`line 31`), `Bounded wake prompt` (`lines 35-41`), and `Retirement contract` (`lines 45-51`), the report-only boundary, single closing `Next:` line, separate-watch vs. reused-owner-job cancellation split, and R9 stop remain coherent and unambiguous.
3. **Discovery cue (`/recon` Lane D):** `skills/1-hourly/recon/SKILL.md:73` adds one sentence routing visible human/operational prerequisites into existing `Unknowns` / `Current-state radius` map sections (`lines 147-150`) with zero structural sprawl and untouched `Step 3.5`.
