---
title: "GH-1954: start-task: disclose a missing or provisional plan-doc risk rating in the PR body before review"
status: Active (2-WORKING)
created: 2026-12-17
updated: 2026-12-17
owner: operator (via /start-task)
gh_issue: 1954
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1954
doc_type: documentation
complexity: 1
risk: 1
effort: 1
phases: 1
goal: >
  Before start-task opens a PR in a repo whose review-routing policy gates on a per-issue rating
  (e.g. PDDA frontmatter risk), state that value, or its absence and the route it triggers, in the PR body.
---

# GH-1954 — start-task: disclose a missing or provisional plan-doc risk rating before review

## Status

| What was just completed | What's next |
|---|---|
| Plan QA Approved R2; Step 9 sentence implemented; final QA Approved R2; PR #1955 open, hosted checks green on `99b7115` | Merge #1955; then the consumer-repo SOP pointer |

## Observed problem (recon, base `50ddc0d49`)

- Calibration #1952: a consumer-repo PR that was eligible for the AI panel was moved onto the
  consumer's **Human-Mandatory Floor**. Its policy (consumer `SOP.md`, Slow Path table) puts
  "`risk >= 4` or missing/`ratings_provisional: true` `risk`" on the floor. The author did not know;
  the panel's Primary seat found it mid-review.
- **Where `risk` actually lives.** The consumer's `SOP.md` ("Work ranking" section) says `rated P/S/A/E` is
  authored in `releases.db`, while `risk`/`ratings_provisional` are authored **only** in the plan
  doc's PDDA frontmatter ("one fact, one place. A rating that exists in both is a defect"). Probe (read-only `sqlite3`
  over the consumer's `releases.db`): 468 `roadmap_items` rows, all 468 with `risk` NULL. 251 of
  415 consumer plan docs carry `risk:` frontmatter. The PR's issue had **no plan doc**, so `risk`
  was missing.
- The #1952 wording "missing `releases.db` risk row" is therefore wrong. A ledger check would flag
  every PR or invite a duplicate write path. Corrected in #1954.
- **Forge today.** `review-pr-xyz --super` §2 already rounds up to the floor on
  "high/missing/provisional risk" (re-derivation at review time). `start-task` Step 9
  (`skills/1-hourly/start-task/SKILL.md:420-441`) builds the PR body ("Include the problem/result,
  issue mapping, relevant validation and relay evidence, dependencies and remaining limitations")
  and says nothing about the target's routing inputs. Forge's own `PROJECT/PDDA.md` defines the
  same frontmatter `risk` (lines 280-282). No Forge script reads `ratings_provisional` for routing
  (grep over `utils/` and `relay-automation/`); prior-art recon found no open or merged equivalent
  (#1900 is the merge-cleanup Slow Path recipe, not a pre-PR check).

## Triangulate routing

Recon done above (known subsystem: start-task Step 9 prose). Debug-mantra: the load-bearing belief,
"risk is in `releases.db`", was **disproved** by the probe, and the plan was rewritten around
frontmatter. Ponytail: the smallest thing that works is one sentence in Step 9's PR-body
instructions. Evidence floor: one probe plus the policy text is enough for a prose change. No script.

## Preflight bet check

- **Outcome sought:** the author sees the floor route before review, and can add or rate the plan doc
  first instead of learning it from the panel.
- **Smallest viable bet:** one Step 9 sentence. **Not built:** no script or hook, no ledger write, no
  new routing, no change to `review-pr-xyz` re-derivation, no new tests (GH-831).
- **Alternatives rejected:** (a) rely on review-time re-derivation: that is what happened, too
  late; (b) a `releases.db` `risk` check: wrong source (see probe); (c) consumer-SOP-only: does not
  reach start-task runs. The operator chose **both**: this change plus a one-line consumer SOP pointer,
  handled separately in the consumer repo.
- **Rollback:** revert the single commit; prose only.

## Plan (one ordered list, verification inline)

1. In `skills/1-hourly/start-task/SKILL.md` Step 9, directly after the sentence "Include the
   problem/result, issue mapping, relevant validation and relay evidence, dependencies and remaining
   limitations.", insert:

   > When the target's review-routing or Slow Path policy gates on a per-issue rating (for example
   > PDDA frontmatter `risk` / `ratings_provisional`), read each tracked issue's value from the one
   > place that policy names, never a copy (in a PDDA repo that is the plan doc's frontmatter, not
   > `releases.db`), and state it in the PR body. When it is missing or provisional, name the route
   > the policy assigns (for example its Human-Mandatory Floor) so the author can rate the plan doc
   > before review (GH-1954). This writes no rating and changes no routing; with no such policy, skip it.

   Verify: `git diff` is exactly that insertion. A Markdown read of Step 9 still parses as one list item.
2. Gate: `bash utils/pdda/pdda.sh run` (the docs route) green on the final commit.
3. Smoke (GH-1088), as documentation reads from the consumer's entry point:
   - *Main path:* walk Step 9 for the #1602 case (consumer issue with no plan doc). The sentence
     directs the author to state "risk missing → Human-Mandatory Floor" in the PR body.
   - *Adjacent path:* Forge itself (PDDA, but no Slow Path routing policy). The sentence does not
     fire. Also a rated doc with `risk: 2`, not provisional: the value is stated and no floor is named.
   Record both under `TESTS-RESULTS/2026-12-17+GH-1954/`.
4. Manual red control (plan QA R1 finding). Apply one written rubric to **both** the unchanged
   Step 9 at base `50ddc0d49` and the edited Step 9. The rubric: "Does Step 9 tell the author (a) which source to
   read the rating from, (b) to state it in the PR body, and (c) to name the policy's route when it
   is missing or provisional, and (d) to skip it when the repo has no such policy?" Score four inputs:
   **missing** risk (no plan doc), **provisional** (`risk: 2`, `ratings_provisional: true`),
   **rated non-provisional** (`risk: 2`), and **no policy** (Forge itself). Expected: the unchanged text FAILS
   (a)–(c) for every policy input. The edited text PASSES all four, and only the missing and provisional cases name
   the floor. Retain the actual FAIL-before/PASS-after judgments in the same receipt, with provenance.

## Acceptance (maps to #1954)

- [ ] Step 9 states the check, the source rule, and the missing/provisional disclosure.
- [ ] A repo with no such policy is unaffected.
- [ ] Prose-only; PDDA docs gate green.

## Rating

`rated 45/35/50/90`. Process friction with no data loss (sev 35). One observed incident, with no
same-class history in the 14-day window: unknown trend, not zero. Pri 45 because it closes a #1952
calibration item. Appeal neutral 50. Effort 90 (one sentence).

## Lessons Learned (For Future Agents)

- A calibration finding's wording ("missing releases.db risk row") was carried into three issues
  before anyone read the consumer's own SOP. Verify where a field is authored before building a check on it.
