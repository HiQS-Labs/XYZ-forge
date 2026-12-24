# GH-1995 manual smoke (2026-12-22)

No code changed and no test added (GH-831). A person-style walk of the new step 3a against live data.

## Method
- Fresh clone of `development` @ c8531ce5c; `merge_cleanup.py --plan` (read-only) → `smoke-live-facts.md`.
- Live tip: `git ls-remote origin refs/heads/development` → c8531ce5c4cabf6f65265323cffa4b56658186f4.
- Candidates: issue #1975 (closed 2026-12-22) as last published, and #1991 as first hand-written
  (its "Previous plan body" comment). Read with `gh issue view`.
- Exit 6 itself was not re-triggered: that needs a second live plan issue. No code on that path changed.

## Main path: compare #1975 with #1991
| Check | #1975 (script-maintained) | #1991 (hand-written) |
|---|---|---|
| Open PRs covered | #1983, #1987; misses #1989, #1993 | #1983, #1987, #1989; #1993 opened after it (17:20Z vs 16:12Z) |
| #1983 head | 21dde16e, stale (live 6f9485a2); ruling READY is void | 6f9485a2, current |
| #1987 head | 4aed686b, current | 4aed686b, current |
| Integration SHA | c8531ce5c, current | c8531ce5c, current |
| Latest judgment | 2026-12-21 | 2026-12-22 |
| Only here | #1979 open mutation-check note, #1383 note, landed-batch history | ASK for #1989 and #1983, release-target note, unknowns 1-5 |

Recommendation: keep #1991, close #1975 (it rules READY on a head that has moved and misses two open
PRs). Live facts settle it, so no `/consult`. Carry over: #1975's #1979 open note.

Found by this smoke: the carry-over sentence named holds, rulings and ASKs only, which would have
dropped that #1979 note. Fixed to include conditions and open unknowns.

## Takeover
The current #1991 body has `## Rulings` below the markers and its hand-written text in a comment, so
step 10's restore instruction has a real source to read.

## Adjacent paths (walked on the text, not executed)
- Unattended: comparison and recommendation go in the run report; no GitHub write; stop.
- Third plan appears while the operator decides: "After the pick, look again" forces a new comparison.
- SHA-only edit while waiting (#1975's #1983 checklist head 21dde16e → 6f9485a2, no ruling changed):
  the body differs from the saved copy, so the old pick is void before any carry comment or re-run.
- Identical, complete re-read: proceeds to carry-over.

## Red control
`development`'s step 3 says "suggest the clearest title": it compares no head, review or SHA and would
close #1975 or #1991 with nothing carried. Verdict: PASS.

## Follow-up: Greptile P2 on PR #1996 (shell text from a plan body)
- The command now takes `$INTEGRATION` from the run and quotes it; no plan or comment text reaches the shell.
- `INTEGRATION=development; git ls-remote origin "refs/heads/$INTEGRATION"` → `c8531ce5c4cabf6f65265323cffa4b56658186f4 refs/heads/development`.
- Red control: the previous `<integration>` placeholder named no source, so a plan's own branch name could be pasted in unquoted.

## Follow-up: CodeRabbit on PR #1996 (walked on the text against `publish_plan`, not executed)
- Third plan appears after the re-read: only the compared loser is closed by hand; the re-run without
  `--plan-issue` sees two candidates, exits 6 and writes nothing. Before this fix it was closed unread.
- Run stops after closing, before step 10: the next run reads the "Carried over" comment in step 10.
