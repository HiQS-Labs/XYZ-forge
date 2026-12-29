# GH-2013 build QA via T3, Gemini 4 Neon high

Opus 5.6 high wrote the plan and built the skill. The orchestrator applied the artifact, clarified event identity and PR review scope, and ran the replay before this review.

**STATUS: Approved**

Reviewed committed diff `7bac79a0..e47ec2923` for GH-2013 under Forge GH-831 (Markdown-only skill scope, manual receipts, no new runtime or test suites).

### Fresh-reader walkthrough (`skills/2-daily/end-session-xyz/SKILL.md`)

- **Without flag:** Runs `"only when the invocation contains a literal -ledger or --ledger; otherwise it does no lookup and no write, and is not listed"` (`:217-218`, `:49`, `:84`, `:348`).
- **Preview:** `--preview` / `--hold` `"holds every step of this skill"` (`:62-67`); `"Preview does no writes. Show the same reads, eligible drafts and any proposed creation"` (`:337-338`).
- **Existing ledger:** Dual lookup (`search/issues` + REST `since=<start>`, full `issues?state=all` fallback on saturation); `"lowest number is the ledger; the others are duplicates to report and never close"` (`:248-253`); skips creation (`:298`) and writes/updates up to two marked comments (`:306-335`).
- **Missing ledger:** `"Create the ledger only if all of these hold: step 2 completed and found none; at least one outcome or activity entry can be published"` (coverage alone insufficient), live GraphQL permission/visibility checks, neutral label-free body, and immediate pre/post-create dual lookups (`:298-305`).
- **Held / closed / locked ledger:** `"no hold covers the ledger"` (`:299-300`), `"a held, closed or locked ledger gets drafts only, never a replacement issue"` (`:308-309`), pre-write `state`/`locked`/hold recheck (`:331`), and held targets omitted from both lists (`:292`).
- **Failed read:** `"An incomplete ledger or ledger-comment read forbids every write in this step"` (`:227`), `"A failed or capped read is not absence"` (`:253-254`), `"never show one as zero"` (`:295`), and Step 5L marks `[x]` on any receipt so failures never block closeout or park to `PARKED/` (`:84-86`, `:219-221`).
- **Second session:** Per-session Outcomes marker (`<!-- end-session-ledger: <session-key>:YYYY-MM-DD -->`, `:314`) and per-account Activity marker (`<!-- end-session-activity: <login>:YYYY-MM-DD -->`, `:318`), deduped across `"this account's marked comments on any same-date ledger"`, adding new entries without shrinking prior lists (`:324-330`).
- **Unchanged rerun:** `"With nothing new, write nothing, even if the coverage or 'as of' time changed"` (`:329-330`).
- **Date rollover:** `"Compute this once. If the date in that zone has changed before a write, stop this step"` (`:247`, `:331`).
- **Private-to-public:** `"current repo only"` (`:219`, `:255`), `"leave out ... anything learned from a private repo when this repo is public"` (`:292-294`), and Part 2 disclosure/unknown-visibility holds (`:306-310`).

### Mutation checks

- **Dropping same-date ledger exclusion (`:291-292`):** Activity's `since=<start>` + `issues/N/timeline` scan ingests Run 1's own ledger comment as a new event, breaking rerun idempotence into a self-triggering write loop.
- **Treating failed lookup as absence (`:227,253-254,298`):** A failed or capped Step 2 read satisfies `"found none"`, causing duplicate ledger creation.

### Plan, receipts, and governance assessment

- **Scope, rating, and PR linkage:** Matches `PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md` and `releases.sql` (rating `50/30/50/85`, `In progress`). Frontmatter description is 963 chars / 150 words (within 1,024 / 150). Instruction text only—no new runtime, scripts, timers, IDE/T3 transcript scans, or test suites. Deployed-copy refresh is post-merge via `skills-army-hq`, so `Refs #2013` is appropriate (`PROJECT/2-WORKING/GH-2013-END-SESSION-LEDGER.md:105`).
- **Part 2 permissions:** Explicitly overrides Part 2 rows 1 and 6 (`:308-309`), converts ask-rows into hold/report (`:309-310`), aligns both single-writer statements (`:165`, `:212-213`), and enforces live repository/issue capability and visibility reads (`:300-301`, `:310`, `:331`).
- **Idempotence and claims safety:** Line-1 account-owned markers, lowest-ID update, additive dedup, uncertain-write single read-back with no blind retry (`:324-334`), and strict prohibition against editing ledger title/body/checklist or `daily-planner` claim comments (`:156-158`, `:335`).
- **Attribution:** Enforces `gh api user` `type == User`, login/ID matching (`node_id` for GraphQL `CommitAuthor.id`), write hold on operator mismatch (`:259-261`, `:273-275`), `"by this account, including agents using it"` (`:319`), and explicit fixed blind spots (`:295-297`).
- **Bounded reads and smoke receipts:** Enforces 40 discovery/comment pages, 80 activity requests, 60s elapsed budget, per-request timeouts, and single-page fetches without `--paginate` (`:223-228`). `TESTS-RESULTS/2026-12-28+GH-2013/SUMMARY.md` and `provenance.jsonl` verify a 14.75s read-only live Dec 28 preview with unchanged counts, Dec 22/24 replay matching the event feed, negative controls (`merged-by:`, timeline-only reviews), and honestly note live posting remains untested.

### Findings

None (0 blocking, 0 non-blocking). Ready for full gate and PR (`Refs #2013`).

## Round 2, Greptile P2 follow-up, Gemini 4 Neon high via T3

STATUS: Approved

Focused recheck of `fd549a22..b71800bed` (4 files, Markdown + GH-831 manual receipts only; no new test suites):

- **Untrusted canonical hold & planner identity:** `skills/2-daily/end-session-xyz/SKILL.md` (Step 5L item 2, lines 253–264) keeps lowest-number canonical selection without switching to higher numbers or creating replacements. Before reading comments, it checks live `user.id` against the authenticated operator, else requires an explicitly configured planner bot or live `collaborators/LOGIN/permission` matching the same `user.id` with `write`/`maintain`/`admin`. Missing or untrusted identity fails closed (report + hold), and non-operator comment bodies are discarded before interpretation.
- **Duplicate & race rechecks:** Item 7 (lines 311–315) repeats item 2 before creation (canceling if a match appears) and after creation with author verification. Item 8 (lines 341–343) rechecks exact title, author verification, `state`, `locked`, date, and holds before each write.
- **Default & preview isolation:** Untouched (`-ledger`/`--ledger` gate and read-only preview remain unchanged).
- **Manual red control:** `TESTS-RESULTS/2026-12-28+GH-2013/SUMMARY.md` and `provenance.jsonl` record the `fd549a22` outsider counterexample, revised hold path, and read-only live API field check.

No findings.
