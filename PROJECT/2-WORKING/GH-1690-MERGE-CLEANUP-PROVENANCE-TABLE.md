---
gh_issue: 1690
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1690
title: "docs(merge-cleanup): move GH-#### provenance tags out of SKILL.md prose into one provenance table"
status: Active
created: 2026-11-28
updated: 2026-11-28
owner: start-task sub-session (parent session does final QA and opens the PR)
doc_type: feedback
branch: docs/XYZ-forge-gh1690-provenance-table-2026-11-28
non_goals:
  - Any script edit (code-comment tags and the `GH-1066 section` message in `merge_cleanup.py` stay)
  - `skills/2-daily/merge-cleanup/STANDALONE.md` (154 lines, 9 refs, out of scope)
  - Rewording any rule beyond removing the tag, plus the two in-file anchors that name a retagged heading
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
| Intake, fresh clone at `012a5e6e3`, hook check, recon of every consumer, tag-by-tag disposition and a scratch dry run of the edit (78 edits, 20-row table, word-level check green) on 2026-11-28. No SKILL.md edit is committed yet. | Codex plan review (relay, cap 3 rounds), then apply the recipe, commit, run the four named suites and the docs gate route, record the manual check, push the task branch. The parent runs final QA and opens the PR. |

## Acceptance

<!-- Copied from the issue. -->

- [ ] Inline issue tags in SKILL.md prose drop from 92 to the few that are operative references; each one that remains is justified.
- [ ] Every removed tag appears in the Provenance table against its section.
- [ ] Any suite that greps SKILL.md text still passes: `test/gh436-merge-cleanup.sh`, `test/path-integrity.sh`, and the published-skill suites `test/gh620*` and `test/gh589*`.
- [ ] A diff review shows no rule text changed except the removed tags.

## Observed problem

`skills/2-daily/merge-cleanup/SKILL.md` is 776 lines. `rg -o "(#|GH-)[0-9]{3,4}"` finds **92** references on 69 lines (base `012a5e6e3`). 88 are provenance tags in headings and rule prose; 4 are `TESTS-RESULTS/<date>+GH-N/` evidence paths in the capability table (rows `standalone-mode`, `landing-forecast`, `batch-sweep-record`). The paths are pointers a reader opens, not provenance, so they stay and are excluded from the tag count. Every agent that runs merge-cleanup reads this file, so the tags cost tokens each run.

## Recon (base `012a5e6e3`, 2026-11-28)

Entry point is the file itself: `/merge-cleanup` loads it, and other skills link to it.

| Consumer | What it reads | Effect of this change |
|---|---|---|
| `test/gh436-merge-cleanup.sh` → `test/gh534_phase_c_tests.py` (`SKILL_MD`, lines 528, 902, 949) | `## Capability table` section (rows by capability, owner, test name), the `## Drive loop` section by regex `## Drive loop[^\n]*\n`, phrases inside it, `**Done rule:**`, `**Permission-classifier blocks:**`, and the `## Caller decision ladder` heading | Headings keep their text minus the tag, so the regexes still match. No assertion mentions a GH tag. |
| `utils/ci-route.sh:336` | the path `skills/*/merge-cleanup/SKILL.md` | Protected Markdown: routes to the classified (not docs) gate. Path unchanged. |
| `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3131` | prints `Guidance: See skills/2-daily/merge-cleanup/SKILL.md (GH-1066 section).` | Script cannot change. The heading `CI-heavy repositories: plan merge groups before qualification (GH-1066)` keeps its tag so the message still names a findable section. |
| `skills/2-daily/merge-cleanup/scripts/batch_record.py:35` | emits `## Strategy and sequence review\n<!-- ... finding dispositions (GH-1066) -->` into every batch issue body | SKILL.md line 612 quotes that template byte for byte. Keep its `(GH-1066)` so the doc matches what the script writes. |
| `skills/4-occasional/vendor-stack/SKILL.md:87`, `skills/3-weekly/merge-cleanup-deep/SKILL.md:84,197` | anchors `#project-merge-policy` and `#committed-documentation-parking--caller-owned-before-executing-phase-0` | Both headings are untagged. Unchanged. |
| In-file anchors (SKILL.md lines 52, 413, 444) | `#landing-without-unrelated-checkout-teardown-gh-1470` (twice) and `#batch-issue-protocol-gh-944-gh-1064--script-owned-record-for-queues-of-two-or-more` | GitHub slugs follow the heading text, so removing the heading tag breaks these links. They must become `#landing-without-unrelated-checkout-teardown` and `#batch-issue-protocol--script-owned-record-for-queues-of-two-or-more`. This is the only added text. |
| `test/gh267-express-skill.sh:444`, `test/ci-route.sh`, `test/gh645*`, `test/gh549*`, `test/gh674*`, `utils/py/releases_app.py` | path mentions or fixtures only (`rg -n "merge-cleanup/SKILL.md" test utils skills`, then read each hit) | No text assertion on this file. |
| `test/gh620*`, `test/gh589*` | the published-skill payload suites. They read `SKILL.md` files of published skills (fixtures and `skills/*/*/SKILL.md` frontmatter); merge-cleanup is not in a published payload | Run as the brief requires; expected unaffected. |
| `test/path-integrity.sh` | path literals in skill docs | Run as required; no new path is introduced. |
| Other docs linking a retagged heading | `rg` over the repo (excluding `relay-system/`, `TESTS-RESULTS/`, `PROJECT/3-COMPLETED/`, `releases.sql`) | None. Historical `TESTS-RESULTS` logs quote the script message, not the heading. |

Untraced: external repos that vendor this skill via the downstream publisher. The change is text-only inside one file, and the publisher copies it as is.

## Smallest viable bet

Outcome sought: the runbook reads cleanly and cheaply, and an auditor can still see which issues shaped each section.

Build: apply 78 exact-substring edits to SKILL.md (each edit names its line, the old text and the new text, and must match once), then append one `## Provenance` table of 20 rows (section → issues). Not built: any rewording, any script change, any `STANDALONE.md` change, any new check in the repo.

Alternative rejected: delete the tags and keep no table. That loses the issue trail the issue says must survive. A separate PROVENANCE.md file was also rejected because the issue asks for the table at the end of SKILL.md.

Rollback: revert one commit. Nothing else depends on the change.

## Tags that stay inline (5 lines, 4 issues) and why

Rule: keep a tag only where removing it needs a rewording, or where an unchanged script or template quotes it.

| Line | Tag | Why it stays |
|---|---|---|
| 52 | `GH-1576 stands: without the flag a landing clone with no installer still refuses` | The tag is the sentence's subject and names a policy defined in start-task's *Target repository qualification*. Dropping it leaves a subjectless clause; the fix would be a rewording. |
| 294 | heading `(GH-1066)` | `merge_cleanup.py:3131` prints `(GH-1066 section)` and scripts are out of scope. |
| 322 | `GH-1470 also names the **conflict hubs**` | Same: the tag is the grammatical subject, and the forecast heading no longer carries it. |
| 612 | `(GH-1066)` in the batch template comment | Byte mirror of the text `batch_record.py:35` emits. |
| 687 | `start-task's GH-970 location` | Points the reader to the clone-location rule, defined in start-task Step 3 under that number. |

One deliberate deletion that is not a tag: line 531, `GH-1064 moved the record from caller prose into the script. ` is a history sentence with the tag as its subject, not a rule. It is kept verbatim in the Provenance row for the *Batch issue protocol* section (`GH-1064 (moved the record from caller prose into the script)`). The next sentence, `The script owns the batch record...`, carries the rule and is untouched.

Other words removed together with a tag, each part of the reference and not rule text: `A.1`/`A.3`/`A.4` (after GH-534), `D5` (after #854), `delivery 1` (after GH-1108), `class` (after #510), `pattern` (after GH-985), and the connector `per` (before GH-1127 on line 587).

## Ordered implementation list

1. Apply the recipe to `SKILL.md` (78 edits; recipe `strip_tags.py` is kept with the evidence). Append a blank line and the generated `## Provenance` section. Verify: the edit tool refuses any edit that does not match exactly once.
2. `wordcheck.py` before/after: word-level diff per changed line after removing tags and the closed list above. Verify: `fail=0`, and the only inserted text is the two anchor fixes.
3. `provcheck.py` before/after: every tag in the original, per original section, is in that section's Provenance row. Verify: `missing=[]`.
4. Count check: tags outside `TESTS-RESULTS/` paths in the body go from 88 to 5 (regex matches 92 → 9 including the 4 evidence paths, which are unchanged).
5. Line 318 (`When presenting the forecast for a batch of three or more PRs, remind the operator once ...`) is byte-identical. Verify: `diff <(git show origin/development:skills/2-daily/merge-cleanup/SKILL.md | sed -n 318p) <(sed -n 318p skills/2-daily/merge-cleanup/SKILL.md)` is empty. The body keeps its line count, so line numbers up to the new section do not move.
6. Anchor check: every `](#...)` link in SKILL.md resolves to a heading slug in the file; the three cross-skill anchors still resolve.
7. Suites: `bash test/gh436-merge-cleanup.sh`, `bash test/path-integrity.sh`, every `test/gh620*.sh` and `test/gh589*.sh`. Run on the approved commit in a disposable full clone if they mutate (GH-177 guard needs unsandboxed runs).
8. Docs gate route: ask the classifier for the changed path; expect the classified (protected Markdown) route, and run what it names.
9. Smoke (GH-1088, doc-only): read the changed SKILL.md from the consumer entry point `/merge-cleanup` (the skill load path, via a flat read of the same file), confirm the script's `(GH-1066 section)` message finds a heading, and run `python3 skills/2-daily/merge-cleanup/scripts/merge_cleanup.py --help` to confirm nothing else moved. Adjacent path: the in-file anchors and the three cross-skill anchors resolve.
10. Record the manual check under `TESTS-RESULTS/2026-11-28+GH-1690/` with the recipe and checkers, command outputs and base SHA. No new test or registry entry.

## Falsifiable checks (what rejects an unfixed or wrongly fixed candidate)

- Unchanged file: count check reads 88, not 5 → fail. A file that dropped tags without the table: `provcheck` reports `missing=[...]` → fail. A file that also reworded a rule: `wordcheck` reports `FAIL L<n>` with both lines → fail. A file that broke the anchors: anchor check lists the dead link → fail.
- Red control: run `wordcheck.py` once with one changed word planted on a copy (for example `never` → `always` on a line) and show it fails; run `provcheck.py` once on a copy with one Provenance row deleted and show it fails. Both are recorded in the manual check.

## Risks

- A reader of an old link to a tagged heading anchor lands at the top of the file. Only in-repo links were found (all fixed); external links are untraced and low value.
- The Provenance table lists some issues the section only touches. Accepted: the table maps each section to every issue tagged in it.

## Preflight Bet Check (Solution-Fit)

Chore, not feature. The need is an operator-relayed external review ("an accreted changelog, which makes it harder to audit"); no recurrence history beyond this report. The bet is small, reversible, and leaves behaviour untouched.

## Rating rationale (2026-11-28)

Rated 40/15/50/85 (pri/sev/appeal/effort). Severity 15: no behaviour or data risk, a readability and token-cost defect. Priority 40: operator asked for it after the #1680 batch sweep, low urgency. Appeal 50: neutral, no operator value given. Effort 85: one file, mechanical, recipe already proven on a scratch copy. Recurrence: unknown trend (single report; no same-class issue found by `prior_art_recon.py`).

## Plan QA

Pending: Codex relay review, cap 3 rounds. Receipt path and verdict are recorded here after the review.
