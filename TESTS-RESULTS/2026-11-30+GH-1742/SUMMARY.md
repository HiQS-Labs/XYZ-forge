# GH-1742: `/anti-stall` router skill, manual verification

Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1742 · base `4065b33e9` (development) · candidate: the skill text whose
SHA-256 is `candidate_skill_sha256` in `provenance.jsonl` (suites last run at the clone HEAD printed in `manual-checks.log`)

No new test, suite or registry entry (AGENTS.md "No new tests", GH-831). Everything here is an existing check run by
hand, or a manual check, recorded with `provenance.jsonl`. The suites ran unsandboxed in a disposable full clone of the
committed branch (the `-verify` clone); its identity (HEAD, `core.bare`, origin, local identity, clean tree) was the same
before and after the run (`manual-checks.log`, first and last blocks).

| Acceptance item (issue section 4) | Check | Result | Red control | Evidence |
|---|---|---|---|---|
| `SKILL.md` exists, frontmatter name equals folder, description carries the triggers | viewer lists `anti-stall` by name; `name: anti-stall` | PASS | the same grep on the base tree's viewer output finds no row (rc 1) | `manual-checks.log` checks 2 and 6, `smoke-run.log` |
| Existing viewer suite | `bash test/gh589-skill-viewer.sh` | PASS, 8 passed, 0 failed (86 skills = 86 folders) | the suite's own controls (missing frontmatter, empty inventory) | `manual-checks.log` check 3 |
| Existing path suite, including skill links | `bash test/path-integrity.sh` (Check C: 325 cross-folder links) | PASS, 3 pass, 0 fail | one dead `../` link planted in the real `SKILL.md`: Check C fails and names it (rc 1); edit discarded, tree clean | `manual-checks.log` check 4 |
| `ARCHITECTURE.md` Skills Index row, parity with the folder | 1-hourly index links equal the folder set (20 = 20) | PASS | base index against candidate folders reports `anti-stall` missing | `manual-checks.log` check 5 |
| Five stall classes, precedence, one route each, `/triangulate` once with its Step 0 exit | manual replay, 8 cases (12 rows); expected values follow the approved plan's route map and were written by the skill's author (see `replay.md` for what the commit order does and does not show) | PASS, 12 of 12 (cases 4b-4e are the final QA round 1-3 inputs: known cause with a third attempt approved, the same with the retry about to start as a session child, an undiagnosed red with its retry about to start, and that red after diagnosis with nothing changed) | case 6 with the precedence passages removed: rows a and d both fit and nothing chooses | `replay.md`, `replay-quote-check.log`, `replay-red-control.log` |
| Every in-repo link resolves | Check C above; per-file extraction in the smoke (16 in-repo links, 0 broken) | PASS | the planted link above | `smoke-run.log` |
| Retry-budget wording and bans | read against the text: row d, "Row d, where a retry budget is applied", and "Limits" | PASS (review item for final QA; not mechanically checked) | none | `skills/1-hourly/anti-stall/SKILL.md` |
| Under 150 lines, no scripts | `wc -l` = 141; folder holds `SKILL.md` only | PASS | n/a | `manual-checks.log` check 1 |
| No new suite, registry entry, script or publish-manifest change | full changed-path list against the base; classifier output `route=docs`, `tier=1` | PASS | n/a | `changed-paths.txt` |

Smoke (documentation-only change): the skill was read from its two consumer entry points, the skill viewer (main path)
and the Skills Index row (adjacent path); both lead to the file and the description carries all four triggers
(`smoke-run.log`). The smoke proves discovery only; behaviour is covered by the replay.

Honest limits: the replay is a reading of instruction text, not an agent run, and its expected values were written by
the skill's author (the route map they follow predates the skill; see `replay.md`). Final QA round 1 found that case 4b
had passed on wording while the classifier excluded it; row c was widened. Round 2 found that a retry about to start
could take row b's background launch instead of row c's stop; the skill now states one exception to the order. Round 3
(the relay's cap, verdict FAIL, status Escalated) found that diagnosing a first red could reclassify it out of row c and
let row b launch the unchanged retry; step 2 now keeps it in row c. That last fix was made after the cap and has **not**
been independently re-reviewed. Every check here was rerun on the final text. The quote check's first run caught one
inexact quote in `replay.md` (a span crossing a line break); it was corrected and the check rerun (noted in the log).
Neither suite runs in the Tier-1 `small` route, which is why both were run by hand.

**Post-escalation fix (2026-12-01, operator decision).** Final QA stayed Escalated at its 3-round cap. The operator then had an
independent re-review run on the skill text (Codex only; Agy returned a 404, so this was a single-model, unreconciled
pass). It confirmed that every in-repo reference resolves and that the skill neither duplicates `/unstuck` nor invents a
mechanism, and it found one gap: a single red whose cause is already known, with a retry queued and attempts remaining,
was not held until something changed (row c excluded it and row b could launch it). The operator chose the one-sentence fix
(row c now adds: "Its queued retry is, while attempts remain and nothing has changed since that red."), applied without a
further independent review. The two existing suites were rerun on the new text (`gh589-skill-viewer.sh` 8 passed, 0 failed;
`path-integrity.sh` 3 pass, 0 fail); the replay's quoted row-c sentence is unchanged, and replay case 1 (cap reached, so
row d) is unaffected because the new sentence applies only while attempts remain. Candidate skill SHA-256 after the fix:
`480248672e59013edddde8a084065e05d5973a2071c903cc0e9e1574d76bdc40`.
