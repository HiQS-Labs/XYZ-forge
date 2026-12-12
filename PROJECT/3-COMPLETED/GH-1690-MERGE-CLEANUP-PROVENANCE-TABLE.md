---
gh_issue: 1690
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1690
title: "docs(merge-cleanup): move GH-#### provenance tags out of SKILL.md prose into one provenance table"
status: Complete
created: 2026-11-28
updated: 2026-11-29
owner: start-task sub-session (parent session does final QA and opens the PR)
doc_type: feedback
branch: docs/XYZ-forge-gh1690-provenance-table-2026-11-28
non_goals:
  - Any script edit (code-comment tags and the `GH-1066 section` message in `merge_cleanup.py` stay)
  - `skills/2-daily/merge-cleanup/STANDALONE.md` (154 lines, 9 refs, out of scope)
  - Rewording any rule beyond removing the tag, plus the three in-file anchors that name a retagged heading and one parent-authorized subject fix at line 322 (below)
  - A new test, suite or registry entry (AGENTS.md, GH-831)
goal: >
  `skills/2-daily/merge-cleanup/SKILL.md` carries its issue provenance in one `## Provenance` table at the
  end instead of 92 inline references, with no rule text changed, so the file reads as a runbook and costs
  fewer tokens on every merge-cleanup run.
---

# GH-1690 · merge-cleanup SKILL.md: provenance tags move to one table

## Status

| What was just completed | What's next |
|---|---|
| Intake, clone at `012a5e6e3`, recon, three Codex plan QA rounds (FAIL ×3, cap spent) and the parent's decision on the one open item (line 322, Option A) on 2026-11-28. The 81 edits and the Provenance table are applied; `check.py` and `provcheck.py` pass on the real file. | Run the four named suites and the smoke read, record the manual check, qualify the exact commit and push the task branch. The parent runs final QA and opens the PR. |

## Acceptance

<!-- Copied from the issue. -->

- [ ] Inline issue tags in SKILL.md prose drop from 92 to the few that are operative references; each one that remains is justified.
- [ ] Every removed tag appears in the Provenance table against its section.
- [ ] Any suite that greps SKILL.md text still passes: `test/gh436-merge-cleanup.sh`, `test/path-integrity.sh`, and the published-skill suites `test/gh620*` and `test/gh589*`.
- [ ] A diff review shows no rule text changed except the removed tags.

## Observed problem

`skills/2-daily/merge-cleanup/SKILL.md` is 776 lines. `rg -o "(#|GH-)[0-9]{3,4}"` finds **92** references on 71 lines (base `012a5e6e3`). 88 are provenance tags in headings and rule prose; 4 are `TESTS-RESULTS/<date>+GH-N/` evidence paths in the capability table (rows `standalone-mode`, `landing-forecast`, `batch-sweep-record`). The paths are pointers a reader opens, not provenance, so they stay and are excluded from the tag count. Every agent that runs merge-cleanup reads this file, so the tags cost tokens each run.

## Recon (base `012a5e6e3`, 2026-11-28)

Entry point is the file itself: `/merge-cleanup` loads it, and other skills link to it.

| Consumer | What it reads | Effect of this change |
|---|---|---|
| `test/gh436-merge-cleanup.sh` → `test/gh534_phase_c_tests.py` (`SKILL_MD`, lines 528, 902, 949) | `## Capability table` section (rows by capability, owner, test name), the `## Drive loop` section by regex `## Drive loop[^\n]*\n`, phrases inside it, `**Done rule:**`, `**Permission-classifier blocks:**`, and the `## Caller decision ladder` heading | Headings keep their text minus the tag, so the regexes still match. No assertion mentions a GH tag. The new `## Provenance` section is last, so no extraction boundary moves. |
| `utils/ci-route.sh:336` | the path `skills/*/merge-cleanup/SKILL.md` | Protected Markdown. Probe: `printf '%s\n' skills/2-daily/merge-cleanup/SKILL.md \| bash utils/ci-route.sh pull_request` gives `docs_only=true full_required=true route=full tier=3`. The full gate applies (see Qualification). |
| `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3131` | prints `Guidance: See skills/2-daily/merge-cleanup/SKILL.md (GH-1066 section).` | Script cannot change. The heading `CI-heavy repositories: plan merge groups before qualification (GH-1066)` keeps its tag so the message still names a findable section. |
| `skills/2-daily/merge-cleanup/scripts/batch_record.py:31-32` | names the heading `Project merge policy` (`.merge-cleanup.json` ... `Project merge policy`) | Heading is untagged and unchanged. |
| `skills/2-daily/merge-cleanup/scripts/batch_record.py:35` | emits `## Strategy and sequence review\n<!-- ... finding dispositions (GH-1066) -->` into every batch issue body | SKILL.md lines 611–612 quote that template byte for byte, so line 612 keeps its `(GH-1066)`. The fidelity claim is limited to those two lines: the sweep line at 617 already differs from `batch_record.py:40` today (see Parked). |
| `skills/4-occasional/vendor-stack/SKILL.md:87`, `skills/3-weekly/merge-cleanup-deep/SKILL.md:84,197` | anchors `#project-merge-policy` and `#committed-documentation-parking--caller-owned-before-executing-phase-0` | Both headings are untagged. Unchanged. |
| In-file anchors (SKILL.md lines 52, 413, 444) | `#landing-without-unrelated-checkout-teardown-gh-1470` (twice) and `#batch-issue-protocol-gh-944-gh-1064--script-owned-record-for-queues-of-two-or-more` | GitHub slugs follow the heading text, so removing the heading tag breaks these links. They become `#landing-without-unrelated-checkout-teardown` and `#batch-issue-protocol--script-owned-record-for-queues-of-two-or-more`. A repo-wide search (excluding `releases.sql`, `relay-system/`, `TESTS-RESULTS/`) finds no other link to either old slug (Codex round 1 reproduced this). |
| `test/gh267-express-skill.sh:444`, `utils/py/express.py:109`, `test/ci-route.sh`, `test/gh645*`, `test/gh674*`, `test/gh549*`, `utils/py/releases_app.py:5546` | path mentions, synthetic fixtures or script references only | No text assertion on this file. |
| `test/gh620*`, `test/gh589*`, `test/path-integrity.sh` | published-skill payload and inventory/name checks; path-literal destinations with fragments discarded | Run as the brief requires; expected unaffected. |
| Other docs linking a retagged heading | `rg` over the repo (excluding `relay-system/`, `TESTS-RESULTS/`, `PROJECT/3-COMPLETED/`, `releases.sql`) | None. |

Untraced: external repos that vendor this skill via the downstream publisher. The change is text-only inside one file, and the publisher copies it as is.

## Smallest viable bet

Outcome sought: the runbook reads cleanly and cheaply, and an auditor can still see which issues shaped each section.

Build: apply 81 exact-substring edits to SKILL.md (each names its line, old text and new text, and must match once), then append one `## Provenance` table of 21 rows (section → issues). Not built: any other rewording, any script change, any `STANDALONE.md` change, any new check in the repo.

Alternative rejected: delete the tags and keep no table. That loses the issue trail the issue says must survive. A separate PROVENANCE.md file was also rejected because the issue asks for the table at the end of SKILL.md.

Rollback: revert one commit. Nothing else depends on the change.

### Table grouping convention

Each tag goes to the nearest preceding heading (leaf `##`/`###`/`####` as it reads after the edit). A tag inside a fenced code block goes to the enclosing `##` section: the three CLI examples at lines 741, 744, 747 belong to `CLI Usage`, and lines 687–700 (the retirement text) to `Automatic retirement after ready PR publication`. The preamble states this. Sub-references that were attached to a tag (`A.1`, `A.3`, `A.4`, `D5`, `delivery 1`) are kept in the cell next to its number, and the one deleted history sentence is kept in the `Batch issue protocol` row.

## Tags that stay inline (2 lines, 1 issue) and why

Rule: keep a tag only where an unchanged script or template quotes it, so removing it would make the file disagree with what the script prints or writes. The earlier plan also kept `GH-1576 stands` (52), `GH-1470 also names` (322) and `start-task's GH-970 location` (687); Codex round 1 showed the rules are fully stated locally, so all three go. Lines 52 and 687 are plain deletions; line 322 takes the parent-authorized subject fix.

| Line | Tag | Why it stays |
|---|---|---|
| 294 | heading `(GH-1066)` | `merge_cleanup.py:3131` prints `(GH-1066 section)` and scripts are out of scope. |
| 612 | `(GH-1066)` in the batch template comment | Byte mirror of the text `batch_record.py:35` emits. |

Edits other than pure tag deletions are only the three anchors and the line 322 subject fix below; the rest are named so the diff review can check them:

- Lines 52, 413, 444: three in-file anchor rewrites (slug follows the heading). These, plus the two words at line 322, are the only inserted text.
- Line 322: `GH-1470 also names the **conflict hubs**` → `the forecast also names the **conflict hubs**`. This is the single permitted wording edit, authorized by the parent on 2026-11-28 (see Decision). Two words replace the tag; the rule and the rest of the line are byte-identical, and the checker allowlists exactly this replacement.
- Line 52: `(GH-1576 stands: without the flag ...` → `(without the flag ...`. The removed words are the tag and `stands`; the rule clause is intact.
- Line 531: `GH-1064 moved the record from caller prose into the script. ` is a history sentence, not a rule, and is kept in the `Batch issue protocol` row. The next sentence, `The script owns the batch record...`, carries the rule and is untouched.
- Words removed together with a tag, each part of the reference: `A.1`/`A.3`/`A.4` (after GH-534), `D5` (after #854), `delivery 1` (after GH-1108), `class` (after #510), `pattern` (after GH-985), the connector `per` (before GH-1127, line 587), and the dash before `GH-1064` on line 454.
- Mixed lines keep their non-citation content: the decisions path on line 249, `C` on line 400, and the timing rationale after `#854 D5:` on line 406.

## Ordered implementation list

1. Apply the 81 edits to `SKILL.md` and append a blank line and the generated `## Provenance` section. Verify: each edit must match its line exactly once (the recipe refuses otherwise).
2. `check.py 012a5e6e3cbd4002316b0869ba614c8b3631bd0c <candidate>` (fail-closed, kept with the evidence; the pinned reviewed commit, not a moving branch): (a) extract the base with `git show <that commit>:<path>`; refuse a failed call, empty output, or output that lacks the forecast reminder on line 318; (b) audit every edit: `difflib` must show only deletions of a tag, a tag-attached word or connecting punctuation, except the three anchor rewrites, the line 322 subject fix and the single history sentence at line 531 (named exactly in the checker; the same sentence must appear in the `Batch issue protocol` row); (c) replay the edits on the base and require the candidate body to be byte-identical to the result; (d) line 318 byte-identical; (e) report tag counts. Verify: exit 0.
3. `provcheck.py 012a5e6e3cbd4002316b0869ba614c8b3631bd0c <candidate>` (same pinned commit; an unextractable base exits nonzero before any comparison, as in `check.py`): every tag in the base body (outside `TESTS-RESULTS/` paths, with those paths' issue numbers mapped too), grouped by the convention above, is in its section's Provenance row. Verify: `missing=[]`.
4. Count check, printed by `check.py`: tags outside `TESTS-RESULTS/` paths in the body go from 88 to 2 (regex matches 92 → 6, including the 4 unchanged evidence paths).
5. Anchor check: every `](#...)` link in SKILL.md resolves to a heading slug in the file; the three cross-skill anchors still resolve.
6. Suites: `bash test/gh436-merge-cleanup.sh`, `bash test/path-integrity.sh`, every `test/gh620*.sh` and `test/gh589*.sh`, in a disposable full clone (GH-177 guard needs unsandboxed runs), on the committed candidate.
7. Smoke (GH-1088, doc-only): read the changed SKILL.md from its consumer entry point (the skill load path, a flat read of the same file), find the heading the driver message names (`(GH-1066 section)`), and run `python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --help` as adjacent sanity evidence that no script moved.
8. Record the manual check under `TESTS-RESULTS/2026-11-28+GH-1690/` with `provenance.jsonl` (commands, pinned base and candidate SHAs, results). The recipe and checkers (`strip_tags.py`, `check.py`, `provcheck.py`) live in that folder as manual-check tooling, not under `test/` and with no registry entry; the printed edit list is in `outputs/`, and commit it. No new test or registry entry. These receipts, the focused suite results and the smoke are what final relay QA reads.
9. Qualify and push, as the operator's brief directs (the brief of 2026-11-28 tells this sub-session to push the task branch, not open the PR, and stop, because the parent runs final relay QA and opens the PR). Qualification is route=full, tier 3: in a separate disposable full clone of the exact committed SHA with the same attempt context, run `ci-local.sh --fast`, then push the task branch from that clone so its installed hook runs `./validate.sh` once on that exact commit. Record the SHA and the hook result in the manual-check record. If the parent's final QA changes the revision, the parent re-qualifies the new commit; this plan makes no claim that the pushed SHA is the final approved one.

## Falsifiable checks (what rejects an unchanged or wrongly changed candidate)

- Unchanged file: count check reads 88, and replay differs. File that dropped tags without the table: `provcheck` reports `missing=[...]`. File with any extra mutation, including one that only strips the dashes from `--no-auto-sweep` or changes the line-318 reminder: replay is not byte-identical and `check.py` exits 1. File whose base cannot be extracted: `check.py` exits 1 before comparing.
- Red controls, run once and recorded in the manual check: (1) candidate whose only extra change removes the dashes from `--no-auto-sweep` on line 569 → `FAIL candidate body differs`; (2) candidate with `once` → `twice` on line 318 → fails; (3) `check.py` with a nonexistent base ref → `FAIL cannot extract base`; (4) candidate with one Provenance row deleted → `provcheck` `missing=[...]`. All four were run on scratch copies on 2026-11-28 and failed as expected.
- Human diff review: the 81 reviewed edits (line, old, new) are printed in the manual-check record so a reader can check each old/new pair directly.

## Risks

- A reader of an old link to a tagged heading anchor lands at the top of the file. Only in-repo links were found (all fixed); external links are untraced and low value.
- The Provenance table lists some issues the section only touches. Accepted: the table maps each section to every issue tagged in it.
- Line 322 gains the words `the forecast` (parent-authorized, disclosed above).

## Parked (separate disposition; not part of this issue)

- `SKILL.md:189` says `every mode` while the targeted retirement exception at lines 139–145 and early returns in `merge_cleanup.py:3013-3024` say otherwise (Codex round 1 whole-file sweep).
- `SKILL.md:617` omits `; a clean sweep records what ran` that `batch_record.py:40` emits (template drift).

## Preflight Bet Check (Solution-Fit)

Chore, not feature. The need is an operator-relayed external review ("an accreted changelog, which makes it harder to audit"); no recurrence history beyond this report. The bet is small, reversible, and leaves behaviour untouched.

## Rating rationale (2026-11-28)

Rated 40/15/50/85 (pri/sev/appeal/effort). Severity 15: no behaviour or data risk, a readability and token-cost defect. Priority 40: operator asked for it after the #1680 batch sweep, low urgency. Appeal 50: neutral, no operator value given. Effort 85: one file, mechanical, recipe already proven on a scratch copy. Recurrence: unknown trend (single report; no same-class issue found by `prior_art_recon.py`).

## Plan QA

- Round 1 (Codex, `relay-system/2026-11-28/gh1690-plan-qa.md`): FAIL. Findings: [Blocker] five inline exceptions vs Acceptance; [Blocker] word check not fail-closed; [Should] grouping and quote boundary; [Should] qualification route; [Pass] consumers, anchors, line 531; [Nit] line count. All dispositioned in the relay thread; this revision implements them.
- Round 2 (Codex, same thread): FAIL. Findings: [Blocker] line 322 `It` is a word substitution; [Should] pin the base commit in both checkers; [Should] put qualification and push after smoke and receipts. Passes: recon, anchors, line 531, grouping, check design. Dispositions: 322 is now a pure deletion; both checkers take the pinned commit `012a5e6e3...` and refuse an unextractable base; the ordered list runs suites, smoke and the record before qualification, with the push placed last and tied to the operator's brief.
- Round 3 (Codex, same thread): FAIL, cap spent, escalated; resolved by the parent's Decision below, with no round 4. Findings: [Blocker] line 322 `When conflicts exist, also names ...` has no subject, so it is not a readable standalone sentence under "no wording change beyond the tag"; [Should] the checker contract must name the line 531 history-sentence deletion as a scoped exception. Passes: consumer recon, anchors, line 531 as history, pinned base, grouping, route and ordering (the push before final QA is accepted as a scoped handoff on the operator's brief; the parent reviews the pushed SHA before opening the PR).

## Decision (2026-11-28, the parent)

Line 322 was the only open Codex blocker (round 3). The parent chose **Option A**: `GH-1470 also names` → `the forecast also names`. Reason: the operator wrote the "no rewording" constraint in the brief and authorizes this two-word subject fix, because deleting only the tag leaves a clause with no subject while the rule is unchanged. Option B (keep `GH-1470` inline) was not chosen. The parent directed **no further Codex round** (the cap is spent); the parent's final QA stands in for re-review of this one change. The checker allowlists exactly this replacement and nothing else beyond the three anchors and the line 531 history sentence. Counts are unchanged: tags 88 → 2, 81 edits, 21 rows.

The [Should] from round 3 is built: `check.py` exempts exactly the line 531 sentence (`HISTORY`), and step 2 above names it.

Parked for separate disposition (unchanged, plus one more from round 3): `SKILL.md:756` and `:759` state "every executing run" and "Every PR is gated on the ledger" without the retirement and standalone qualifications stated at lines 139–145 and 50–52.
