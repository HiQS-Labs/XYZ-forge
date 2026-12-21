### 1. Context & Operator Alignment

**Problem:** Radar's Lens 2 currently detects recurring *code* defects, false closes, and red trunk CI (Signals 1–9), but has a blind spot for **recurring PR-review / policy friction** and **disproportionate governance-doc growth**. When CI stays green and issues do not bounce back, weeks of repeated review friction over an ambiguous or inconsistently applied process rule remain invisible to Radar until they quietly tax velocity or trigger an unscheduled, multi-hour policy rewrite.

**Observed pattern (anonymized from a private product repository):**
- Across four consecutive Radar runs over two months, Radar surfaced zero findings on process-rule review friction because trunk CI stayed green and PR review/comment threads were not inspected.
- Meanwhile, one ambiguous testing/approval policy dominated 40–80% of PR conversation comments across multiple PRs, triggered follow-up rework PRs, stalled merges, and drew conflicting reviewer enforcement (blocking on some PRs, advisory/nit on others).
- Because the friction was never surfaced early for a quick policy clarification, it escalated into an unscheduled multi-hour audit and an ~80% net expansion of the governing instruction document in an open PR.

**Operator alignment (desired outcome):**
1. **Primary (10A) — Catch recurring PR review/policy friction early:** Surface when multiple PRs in the window repeatedly stall or churn on the **same** governance/process rule so the team can resolve ambiguity early instead of paying weeks of review drag.
2. **Lightweight companion (10B) — Governance-doc growth tripwire:** Track sharp net expansion in repository governance/instruction files over the window (plus large unlanded governance PRs in flight), cross-check whether observed friction or related Lens 2 incidents back the expansion, and route disproportionate growth to Radar's existing `Sibling: sanity-check` recommendation.
3. **Explicitly excluded:** Do **not** add break-it / mutation / "compliant-but-untested" test coverage audits to Radar; Radar already detects regressions via Signal 4, Signal 9, and *Regressed After Declared Fixed*.

---

### 2. Recon & Code Seams

Pinned to `HiQS-Labs/XYZ-forge` `origin/development@7c0af98f1` (no open duplicate issue found via `gh issue list`; closed `#1090` is the nearest historical relative).

`radar` is a markdown-only skill (`skills/3-weekly/radar/SKILL.md`, 909 lines; `skills/3-weekly/radar/install.sh` — no runtime scripts). Verified seams at `7c0af98f1`:

- **Recite block (`skills/3-weekly/radar/SKILL.md:36`):** Says `Mine 9 evidence signals to isolate chronic debt and short-cycle regressions...`.
- **Write-nothing / persistence gate (`:62-65`, `:522`, `:624-626`, `:765-766`):** Currently skips the full coaching narrative, Structured Evidence, and Step 5 (Sink A + Sink B) whenever there are zero defect targets **and** zero umbrella observations (Signal 8). **Critical seam:** without updating these four locations, a green-CI Signal 10-only run (the exact motivating scenario) would be downgraded to an all-clear and persisted nowhere.
- **Step 0 window & live-tracker rules (`:86-111`):** Requires explicit `[start, end)` bounds in the repo's operating timezone, UTC observation timestamps for GitHub reads, and disclosing truncated/capped lists as partial coverage rather than exhaustive negatives.
- **Step 1 git wrapper guard (`:136-143`):** Uses `/usr/bin/git` to avoid silent proxy/wrapper truncation.
- **Lens 2 signals (`:182-360`):**
  - Intro (`:184-188`) and Signals 1–9 (`:196-315`). Signal 1 (`:207-210`) separates kinship from background/context citations; Signal 2 (`:211-219`, `:358-359`) defines the recurrence discriminator (`≥2` distinct calendar days AND `≥2` distinct originating PRs/branches/issues) and excludes hub-file coincidence.
  - Three-state yield contract (`:325-329`): `parser failure`, `structurally unavailable`, or `available and genuinely empty`.
  - Target ranking (`:339-349`) and Sink B strike-through rules (`:703-714`) apply to code-defect `RADAR-*` targets.
- **Step 2b open-PR check (`:361-412`):** Already lists open PRs; reusable to spot in-flight policy clarifications or large unlanded governance-doc PRs.
- **Step 2c CI churn check (`:413-476`):** Defines `E1–E8` triggers (`any two triggers`, or `any one for 7 consecutive days`; `E7` alone is Day 0). **Do not touch Step 2c.**
- **Step 4 report & Step 5 sinks (`:516-620`, `:622-805`):**
  - `:526-527` requires every narrative number to come from a lens table; `:536` already permits inferring burden from `"review/merge friction"`.
  - Sink B `## Quick wins — codebase` (`:786`) explicitly excludes workflow/process items; `## Top 3 — highest-impact improvements` (`:792-804`) already allows workflow/process proposals.
- **Degradation table (`:840-856`):** `:844` already requires marking the whole report degraded/partially verified on missing/partial GitHub access; add an explicit note for sampling caps / missing start-snapshot history.
- **Sibling sections (`:858-871`, `:873+`):** `## Sibling: sanity-check for a disputed blocker` defines the non-auto-invoking recommendation boundary (`:867`) and decision vocabulary (`fix now, simplify, defer, or propose retirement`, `:863-864`). Verification-assets sibling (`:873+`) stays scoped to defect/regression targets.
- **Pinned manual test (`test/gh779-radar-ci-health.sh:23`):** Literal pin `pin "recital counts 9 signals" "Mine 9 evidence signals"`. Exempt from CI registry enforcement per `test/gh306-registry-bidirectional.sh:62` (GH-831: skill text, not harness code), but must stay aligned for manual runs.

**Blast radius:** `skills/3-weekly/radar/SKILL.md` (keep additions tight and proportional) and `test/gh779-radar-ci-health.sh:23`. Zero runtime scripts, zero `releases.db` changes, zero Step 2c changes, zero Sink B schema or target carry-forward changes.

---

### 3. Proposed Sketch & Approach

Add **Signal 10** to Lens 2 in `skills/3-weekly/radar/SKILL.md`, keeping Signal 10 findings as a **third persisted observation kind** (alongside defect targets and Signal 8 umbrellas) rather than `RADAR-*` defect targets.

#### Signal 10A — Recurring PR review / policy friction (primary)
1. **Window-scoped discovery (Stage 1 — metadata/counts only):**
   - Discover PRs with activity during `[start, end)` using server-side filtering (`gh pr list --state all --search "updated:>=$START_DATE" --limit 200 --json number,title,state,createdAt,updatedAt,mergedAt,reviewDecision` or an equivalent GraphQL query returning `comments.totalCount`, `reviews.totalCount`, `reviewThreads.totalCount`, and `pageInfo.hasNextPage`), reusing Step 2c's PR read where possible.
   - Record UTC observation time per Step 0 (`:107-111`). If `--limit` is hit or `hasNextPage` is true, mark coverage as partial/capped (never an exhaustive negative).
2. **Bounded inspection across all three GitHub review surfaces (Stage 2):**
   - **Candidate selection (normative default, overridable only by explicit operator instruction):** Select PRs active in the window that have **at least one `CHANGES_REQUESTED` review OR `≥4` total comments/review-comments** (excluding known bot logins), capped at the **top 25** candidates ranked by total comment+review activity. Always disclose the cap and count of uninspected PRs; never call uninspected PRs friction-free.
   - Inspect all three surfaces for selected PRs:
     1. PR conversation comments (`gh api repos/{owner}/{repo}/issues/{N}/comments`)
     2. Submitted review summaries (`gh api repos/{owner}/{repo}/pulls/{N}/reviews`)
     3. Inline review comments (`gh api repos/{owner}/{repo}/pulls/{N}/comments` or GraphQL `reviewThreads`)
   - **Counting & bot hygiene:** Deduplicate by stable GitHub event ID; count a submitted review and its bundled inline comments as one review pass; filter out known bot logins (`[bot]` suffix and known automated review bots such as `coderabbitai`, `copilot-pull-request-reviewer`, etc.) while noting that agent reviews posted under a human login cannot be mechanically separated (mirroring Signal 3, `:227-228`).
3. **Policy-rule clustering & recurrence discriminator:**
   - Filter qualifying review/comment events to timestamps within `[start, end)` in the repo's operating timezone.
   - Apply Signal 1's kinship-vs-context rule (`:207-210`) and Signal 2's hub-file rule (`:358-359`): boilerplate mentions of `AGENTS.md` or ordinary background `#N` links do not cluster. Cluster only on the **same identifiable rule, subsection, obligation, or explicitly policy-defining issue** cited as a review objection, change request, or compliance disagreement.
   - Apply Signal 2's recurrence discriminator to event dates: surface a confirmed **Process / Policy Friction** observation only when that same policy rule recurs across **≥2 distinct PRs** AND **≥2 distinct calendar days** in the window.
   - Only report inconsistent enforcement when conflicting dispositions (e.g., blocker vs nit on the same rule) are directly observed in inspected PRs — never infer "unflagged merges" from uninspected PRs.
   - Cross-check Step 2b open PRs to note whether a policy clarification PR is already in flight.

#### Signal 10B — Governance-doc growth check (lightweight companion)
1. **Verified trunk-snapshot tree comparison (zero extra GitHub API calls):**
   - Resolve `<start-sha>` on trunk at the window start boundary (using Step 0's boundary method; if unavailable, mark 10B `structurally unavailable`).
   - Using `/usr/bin/git` (per `:136-143`), compare verified snapshots directly so merge-resolution edits and renames are captured accurately:
     ```bash
     /usr/bin/git diff --numstat "$start_sha" "$trunk_sha" -- \
       AGENTS.md CLAUDE.md SOP.md CONTRIBUTING.md docs/agents \
       .github/pull_request_template.md .github/PULL_REQUEST_TEMPLATE.md .github/PULL_REQUEST_TEMPLATE
     ```
     and obtain exact endpoint blob sizes with `/usr/bin/git cat-file -s "$sha:$path"` (treating missing baseline paths as new files excluded from the percentage rule).
   - **In-flight visibility:** Using the open-PR list already read in Step 2b, also note any open PR proposing a large governance-doc expansion as **`in-flight / unlanded`** (kept strictly distinct from landed trunk growth).
2. **Advisory tripwire & three-state justification:**
   - Normative default thresholds (overridable only by explicit operator instruction): fire an advisory note when an **existing** governance file grows by **≥ +30% net bytes AND ≥ +2,048 bytes**, OR combined governance paths grow by **≥ +200 net lines** in the window (brand-new files from 0 bytes use only the `+200` net-line floor).
   - Cross-check growth against Signal 10A and related Lens 2 incidents using three explicit states:
     - **Evidence-backed expansion:** Related recurring 10A friction or Lens 2 incidents establish a connection (reported neutrally; alone does **not** force Step 5 persistence).
     - **Candidate for proportionality review:** Adequate 10A + Lens 2 coverage finds no matching recurring friction or incidents → recommend `/sanity-check` via `## Sibling: sanity-check for a disputed blocker` (`:858-871`), naming the doc, net delta, and decision (`fix now, simplify, defer, or propose retirement`).
     - **Justification unknown:** 10A coverage or baseline history is incomplete/unavailable → state `justification unknown`; never infer disproportionate growth from missing evidence.

#### Persistence, reporting & yield contracts
- **Separate yields:** Report **10A yield** (GitHub PR/review reads + inspected/total counts) and **10B yield** (local git tree diff + open-PR check) separately under Radar's three-state yield rule (`:325-329`).
- **Persistence gate (`:62-65`, `:522`, `:624-626`, `:765-766`):** Recognize **actionable Signal 10 observations** (confirmed recurring 10A friction OR a 10B `/sanity-check` proportionality-review recommendation) as a third persisted observation kind alongside defect targets and umbrella observations. Neutral, evidence-backed 10B growth alone does not trigger persistence.
- **No defect-target conflation:** Exclude Signal 10 from the `:339-349` defect score formula, `RADAR-*` target IDs, Sink B target carry-forward, `## Quick wins — codebase` (`:786`), and the defect verification-assets sibling (`:873+`). Surface in Step 4 Paragraph 2, a concise **Process Friction & Governance Growth** highlight in Structured Evidence (`:565-593`) + Sink A, and optionally in Step 4.2 / Sink B `## Top 3` (`:792-804`) when operator action is warranted.

#### Implementation plan (ordered steps)
1. Add concise **Signal 10 (10A + 10B)** definition after Signal 9 (`:315`) in `skills/3-weekly/radar/SKILL.md`, explicitly excluding it from defect scoring (`:337-349`) and noting separate 10A/10B yields.
2. Update the Recite block (`:36`) to `Mine 10 evidence signals` (briefly acknowledging recurring process friction alongside defects/regressions) and Lens 2 intro (`:184-188`).
3. Update the four persistence-gate locations (`:62-65`, `:522`, `:624-626`, `:765-766`) to include actionable Signal 10 observations as a third persisted observation kind.
4. Add the **Process Friction & Governance Growth** highlight bullet to Step 4 Structured Evidence (`:565-593`) + Sink A, and note open-PR governance-doc visibility in Step 2b (`:361-412`).
5. Add a targeted row/clause to the **Degradation table** (`:840-856`) for capped PR-review sampling and missing trunk start-snapshot history (aligning with `:844`'s whole-report degraded rule on partial API access).
6. Add one sentence to `## Sibling: sanity-check for a disputed blocker` (`:858-871`) covering Signal 10B disproportionate governance-doc growth using the section's exact decision terms (`fix now, simplify, defer, or propose retirement`) and non-auto-invoke boundary.
7. Update `test/gh779-radar-ci-health.sh:23` pin label and string (`recital counts 10 signals` / `Mine 10 evidence signals`) and run `bash test/gh779-radar-ci-health.sh` locally.

#### Trade-offs & rollback
- **Why Signal 10 inside Lens 2 (not Lens 4 or `E9`):** Preserves Radar's 3-lens structure, reuses Signal 2's recurrence discriminator and three-state yield contract, and keeps Step 2c's pause-non-CI-work triggers completely untouched.
- **Why keep added prose tight:** `SKILL.md` is already 909 lines; adding bloated instructions to catch instruction bloat would undercut the goal.
- **Rollback:** Pure markdown edit + 1 test pin line; trivially reversible via `git revert`.

---

### 4. Acceptance & Non-Goals

#### Acceptance criteria
- [ ] `skills/3-weekly/radar/SKILL.md` defines **Signal 10** in Lens 2 with **10A** (window-scoped bounded PR discovery + inspection across conversation comments, review summaries, and inline review comments; `≥2` distinct PRs and `≥2` distinct event calendar days on the same identifiable policy rule) and **10B** (verified `<start-sha>`..`<trunk-sha>` `/usr/bin/git diff --numstat` + `cat-file -s` growth check + Step 2b in-flight open-PR check).
- [ ] Signal 10A and 10B report **separate yields** under `:325-329`, record UTC observation times per `:107-111`, exclude known bots, reject hub-file/boilerplate false clusters, and never claim uninspected PRs are friction-free.
- [ ] Signal 10B excludes newly created 0-byte files from the `%` threshold, enforces three explicit justification states (*evidence-backed*, *candidate for proportionality review*, *justification unknown*), and routes disproportionate growth via `Sibling: sanity-check` using its exact vocabulary (`fix now, simplify, defer, or propose retirement`) without auto-invoking it.
- [ ] The four write-nothing / persistence-gate locations (`:62-65`, `:522`, `:624-626`, `:765-766`) recognize actionable Signal 10 observations as a third persisted observation kind (surviving an otherwise clean green-CI run), while neutral evidence-backed 10B growth alone does not force persistence.
- [ ] Signal 10 findings stay outside `RADAR-*` defect scoring (`:339-349`), target carry-forward, `## Quick wins — codebase` (`:786`), verification-assets sibling (`:873+`), and Step 2c (`E1–E8` unchanged).
- [ ] `skills/3-weekly/radar/SKILL.md:36` and `test/gh779-radar-ci-health.sh:23` are updated in lockstep and `bash test/gh779-radar-ci-health.sh` passes locally.

#### Manual verification matrix (no new CI test suite, per GH-831 / `AGENTS.md:181`)
- [ ] Same identifiable policy rule disputed across 2 PRs on 2 review days, green CI, 0 defect targets → confirmed 10A finding surfaces in coaching memo and persists on confirmation.
- [ ] Same rule across 2 PRs on 1 calendar day, OR 2 PRs citing `AGENTS.md` for unrelated rules → no recurring 10A finding.
- [ ] Inline-only review comment policy objection (`pulls/{N}/comments`) → detected; bot-only comments (`coderabbitai`, `[bot]`) → excluded.
- [ ] Older open PR receiving policy-friction comments during `[start, end)` → included; capped/inaccessible review reads → partial/unavailable disclosure, never zero friction.
- [ ] Existing governance doc grows ≥30% and ≥2,048 bytes (including via merge resolution) → 10B fires; new 100-line governance doc → no `%` false spike; large open governance PR → noted as `in-flight / unlanded`.
- [ ] Governance growth with incomplete 10A coverage → `justification unknown` (no `/sanity-check` proportionality claim).
- [ ] One Step 2c CI trigger + Signal 10 finding → Step 2c does not reach `any two triggers`.

#### What it's not (explicit boundaries)
- **Not a break-it / mutation test coverage audit (excluded Option C):** Does not mutate code or test whether passing tests cover edge cases.
- **Not a CI-churn trigger (`E9`) or work-pause mechanism:** Step 2c is unchanged.
- **Not a new Lens 4, `RADAR-*` defect target, or Sink B schema rewrite.**
- **Not a new runtime script, linter, CI gate, or new registered CI test suite.**
- **Not an auto-invoker of `/sanity-check`** (preserves `:867`).
- **Not a penalty on justified governance updates** or a policy-syntax/dense-clause linter.
- **Deferred (not in this issue):** Cross-repo automatic threshold calibration, semantic NLP classification of review comments, or non-GitHub review tools.

---

Recon: `7c0af98f1` · base: `development@7c0af98f1` · review: consult reconciled (Codex 6.3 Astra + Claude Fable 5.2)
