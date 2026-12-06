# Witness PRs: expected readings against observed Git facts

Four merged PRs, each with the receipt its branch actually carries, read with the new Phase 1 text.
Manual walk-through by the executing agent; every Git fact is a record in `witnesses.jsonl`. Whole-tree
comparisons use `git diff … -- . ':(top,exclude)relay-system'`, the rule's default exclusion.

| PR | Receipt (stage, SHA) | Target | Ancestor | Freshness | Observed reading |
|---|---|---|---|---|---|
| #1608 | Final QA, `b139faad5` (`gate-run: undeclared`) | `76c34facb` | exit 0 | exit 1, 910 paths | `Invalid — stale`. PR commits after the review changed `scripts/sync.py` (+18/−4) and `scripts/intake.py` (+6/−1). A gate claim from the trailer is `Unverifiable`. |
| #1613 | Plan QA, `bff4f1ab4` (`gate-run: undeclared`) | `515c998b9` | exit 0 | exit 1, 12 paths | `Invalid — stale` on the plan input: `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md` +9/−9. |
| #1679 | Plan QA, `115952ba7` (`gate-run: undeclared`) | `98ecb746f` | exit 0 | exit 1, 183 paths | `Invalid — stale` on the plan input: `PROJECT/2-WORKING/GH-1649-EXPRESS-SKILL-VERIFIER-MAP.md` +3/−2. |
| #1728 | Final QA, `c83a1052d` (`gate-run: undeclared`) | `00a1e1ad3` | exit 0 | exit 0 | `Valid`. One path changed, the Final-QA transcript under `relay-system/`, which the default exclusion covers. A gate claim from the trailer is `Unverifiable`. |

All four match the plan's expected readings.

## What #1613 and #1679 actually carry

Both branches carry a Plan-QA attestation and no Final-QA approval, which is why their Final-QA
standing is "establishes nothing":

- #1613 has a Final-QA thread, `relay-system/2026-11-25/gh1612-final-qa.md`. At its head the thread reads
  `STATUS: Escalated`, `ROUND: 1 / 3` header with a "Round 3 (cap reached; no further review turn)"
  Producer block. It carries no attestation block. The only `relay-drive: attest` commit in the PR range
  is `ee1dd2396 … RELAY-gh1612-plan-qa approved by codex (reviewed bff4f1ab4e4b)`.
- #1679 has no Final-QA thread of its own. The only attestation in its PR range is
  `a5aee3dee … RELAY-gh1649-plan-qa approved by codex (reviewed 115952ba7d60)`.

## Base-merge falsifier

The rule compares the whole tree, not the PR's own paths, so a tracked input that arrives through a
merge from the base branch is still seen.

| PR | Whole-tree diff after the receipt | The PR's own paths (`<merge>^1...<head>`) |
|---|---|---|
| #1679 | 183 paths; includes `utils/py/jog_run.py` (witness `1679-plan-qa-paths`) | 13 paths; does not include `utils/py/jog_run.py` (witness `1679-pr-own-paths`) |
| #1613 | 12 paths (no base merge in that interval) | 14 paths, the same set plus two transcripts |

A receipt whose tested input is `utils/py/jog_run.py` (a full gate, for example) loses that changed
input under a PR-path filter and keeps it under the whole-tree rule. The stale reading on #1679 stands
on its own plan input either way. The other half of the falsifier is #1728's Final QA: its whole-tree
diff is empty outside the transcript, so it stays fresh with that one reason stated
(`smoke-1728.md`).
