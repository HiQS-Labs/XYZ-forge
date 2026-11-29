### 1. ANSWER

**Yes — revision 2 resolves every round-1 finding and introduces no blocking defects.** All seven Flywheel-arc record titles (and the two other record titles) match cleanly while all six work titles stay parked, and writing the capture once at the end of a live run is the right control-flow point to capture all supplemental `--daily-goals` rows (with one minor implementation reminder on `build_queue.py:480-481`). The plan is **READY** to build.

---

### 2. ANSWERS TO CONSULT QUESTIONS

1. **Per-finding resolution of round 1:**
   - **[Blocker] A1 stale baseline (`queue-replay-1.md`) → Resolved.** A1 now diffs the pinned base router (`b82a45bd5`, verified identical to `HEAD` on `skills/1-hourly/kickstart/scripts/build_queue.py`) against the candidate on the committed 2026-11-19 inputs (`cmp` exit 0), treating `queue-replay-1.md` as historical evidence only.
   - **[Blocker] `--save-inputs` incomplete for `--daily-goals` → Resolved.** Capture is written once at the end of a live run after all fetches, merging all resolved supplemental rows (daily-goals selection and closing-target safety, OPEN and CLOSED, deduplicated by number, failed lookups omitted) into `issues.json`, plus `daily_goals.json` and `replay.json` with resolved `owner`, resolved `repo_slug`, `as_of`, `since_days`, both override lists, and `daily_goals`.
   - **[Should] Title shapes too broad → Resolved.** All three patterns are anchored and narrowed to the observed record syntax, and all six work titles are added as A4 red controls.
   - **[Should] Read-only claim, receipt write boundary, and clone placement → Resolved.** Docstring discloses `--save-inputs` alongside `--out`, documents capture contents and replay args (including `--repo-slug` and daily-goals inputs), refuses offline replay / non-empty folder / existing file / `--out` aliasing before any write, places captures under `temp/` or outside the checkout, and notes captures hold PR/issue content not to be committed unreviewed.
   - **[Should] Tighten A2, A3, A4, and A6 → Resolved.** A2 covers both unscoped (4 files) and `--daily-goals` (5 files) byte-identical round trips plus zero-repo-mutation checks; A3 compares base vs candidate on a frozen bundle and enumerates every moved ID and title; A4 adds refusal, completeness, 6 work-title, synthetic hold-precedence, and mutation controls; A6 asserts observable outcomes and `run_record.py validate` while leaving resume lines unchanged.
   - **[Nit] Reused folder / stale `daily_goals.json` / existing file → Resolved.** Refuses any non-empty folder or existing file before writing.
   - **[Pass] Closed-list order, `gh280` imports, small scope → Preserved.**

2. **Is anything in revision 2 new and wrong?**
   - **Nothing blocking is wrong.** Every behavioral requirement in revision 2 is consistent with `build_queue.py` and `skills/1-hourly/kickstart/SKILL.md`. Four minor `[Nit]` precision points are listed under Findings below (`SKILL.md:573,583`, `build_queue.py:480-481`, upfront refusal check ordering, and A3/A4 witness edge cases).

3. **First title shape vs. the 7 Flywheel-arc records and 6 work titles:**
   - **Verified directly through `classify_issues()` (`build_queue.py:298-337`) with `re.I` (`build_queue.py:92`):**
     - **Matches all 7/7 Flywheel-arc record titles** (`#1609`, `#1610`, `#1611`, `#1657`, `#1658`, `#1659`, `#1695` → `Not queued`), and shapes 2–3 match `#1634` and `#1616` (9/9 total).
     - **Matches 0/6 work titles** — all six stay in `Needs the operator` as `unclassified; operator picks scope` (none are hijacked by earlier rules either).
     - **Matches 0/53 issues** in `TESTS-RESULTS/2026-11-19+GH-1527/inputs/issues.json`.

4. **Is the capture written at the right point to hold every supplemental `--daily-goals` row?**
   - **Yes.** Every subprocess/network fetch in `build_queue.py` finishes by line 512 (`gh api user` at `422`, `pr_minder.py` at `425`, `gh pr list` at `426-427`, `gh issue list` at `428-430`, `origin_slug` at `432`, `_gh_view_issue` for `dg_obj` at `455`, daily-goals selection at `477`, and closing-target safety at `507`), and every fail-closed `sys.exit` runs before line 541. Writing once at the end of a live run guarantees all fetches have completed and a failed run writes no partial capture.
   - **Implementation caveat:** At `build_queue.py:480-481`, a resolved `CLOSED` referenced issue hits `continue` *before* being added to `issues_by_num` or `safety_issues` (`484-485`). The writer must therefore record `fetched` into a dedicated capture collector *before* line 480 (as well as at `508-510`), rather than serializing `safety_issues` alone.

---

### 3. GRADED FINDINGS

- **[Pass] All three narrowed `OUT_OF_SCOPE` shapes and hold precedence verified (`skills/1-hourly/kickstart/scripts/build_queue.py:92,298-337`).**
  In-memory `classify_issues()` probe confirms 9/9 observed record titles move from `Needs the operator` to `Not queued`, 6/6 work titles stay `unclassified; operator picks scope`, 0/53 committed 2026-11-19 issues change, and a synthetic held ledger (`after #1580` + `"Flywheel arc daily ledger — ..."`) stays parked with `held (after #1580)`.

- **[Pass] Build base `b82a45bd5` and `gh280` compatibility confirmed (`test/gh280-jog-marathon-adapter.sh:170-171`).**
  `git diff b82a45bd5 -- skills/1-hourly/kickstart/` is empty, and `gh280` copies `build_queue.py` solely for `jog_run.hold_refusal`'s imports (`AFTER`, `_sanitize_body`, `issue_hold_reason`), none of which are altered.

- **[Pass] Live-to-replay parity for `--daily-goals` supplemental rows holds (`skills/1-hourly/kickstart/scripts/build_queue.py:438-525`).**
  Keeping `dg_obj` in `daily_goals.json` (not injected into `issues.json` unless already fetched or resolved as a closing target) and merging only selection (`477`) and closing-target (`507`) supplemental rows (OPEN and CLOSED, deduplicated by number, failed lookups omitted) preserves identical `open_refs` (`518-522`), `parked` (`523-524`), `sel_issues` (`471-486`), and fail-closed `uninspectable_targets` (`504-505,512`) between live and offline replay.

- **[Nit] `SKILL.md:583` mirrors `OUT_OF_SCOPE`, and `SKILL.md:573` has two `BQ:` citation spans (`skills/1-hourly/kickstart/SKILL.md:36,573,578,579,583-586`; `build_queue.py:11`).**
  Change 3 updates the router's docstring rules list and recomputes the six citation lines, but `SKILL.md:583` still enumerates only `` `Arc/Plan/Research/Spike/Umbrella/Radar/Daily goals` `` — update it alongside the docstring so the mirror does not drift, and note `SKILL.md:573` carries two separate spans (`BQ:386-399` and `BQ:340-345, 541-544`).

- **[Nit] Collect `CLOSED` supplemental rows before `continue`, and cover both A4 completeness paths (`skills/1-hourly/kickstart/scripts/build_queue.py:474-486,504-512`).**
  Record `fetched` for `issues.json` *before* line 480's `continue` so `CLOSED` referenced items are not dropped if `safety_issues` is used. In A4 *Capture completeness*, note that removing a referenced supplemental row causes a non-zero exit (`474-475`) while removing a safety-only closing target changes the rendered queue (`504-505,524,242-243`); if the live `--daily-goals` issue picked for A2 lacks a supplemental row (or a `CLOSED` reference), verify both branches with a controlled stubbed capture+replay or `--since-days 0`.

- **[Nit] Validate all `--save-inputs` refusals up front before fetches or `--out` (`skills/1-hourly/kickstart/scripts/build_queue.py:404-420,542-543`).**
  Run the offline-replay, existing-file, non-empty-folder, and `--out`-aliasing checks (against `<folder>` itself and all five capture filenames, including `daily_goals.json`) right after arg parsing so no live API calls run and neither `--out` nor `<folder>` is touched on refusal.

- **[Nit] A3 live-vs-fallback completeness.**
  If only a subset of the nine record issues are still open (or any carries a preempting hold/label) on live GitHub during A3, run the 9-row synthetic bundle in addition to the live capture so all nine titles are witnessed moving.

---

### 4. RECOMMENDATION

Proceed directly to implementation on `b82a45bd5` with the four minor `[Nit]` guardrails (capture before `build_queue.py:480`'s `continue`, upfront `--save-inputs` refusal validation, updating `SKILL.md:583` + both spans on `573`, and exercising both supplemental-row removal modes in A4).

READY
CONFIDENCE: High (all referenced files, `b82a45bd5` base parity, `gh280` fixture, `SKILL.md` citation sites, and an in-memory `classify_issues()` check of all 9 record titles, 6 work titles, 53 historical issues, and the hold-precedence case were verified directly in this worktree).
