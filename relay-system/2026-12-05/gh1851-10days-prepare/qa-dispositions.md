# QA dispositions: GH-1851 prepare-only sweep

Author: the orchestrator session (GLM family). Independent reviewers are named per round. A
reviewer's finding is evidence the author adjudicates; it is not an instruction.

## Round 1: Codex on `39cb64383`

- Reviewer: Codex (OpenAI family), through `relay-automation/consult.sh`, 2026-12-06 02:24:10Z to
  02:27:53Z. Receipt: `gh1851-prepare-review.codex.md` in this folder. `FIRSTHAND_COUNT=4`.
- Verdict: request changes. Eight findings.
- What the reviewer confirmed: base probe readings, the 18 new ledger rows (section, ratings 1 to 100,
  no override, 612 existing SQL rows unchanged), no kernel path in any `agy_safe` list, and the GH-1803
  and GH-1732 specifics asked for.

| # | Severity | Finding | Disposition | Where |
|---|---|---|---|---|
| 1 | blocker | GH-1806 would reject its own fix: two `path_absent` probes stay unfixed once the broken links are removed; the GH-1777 row-ID probe edits a doc the issue keeps to its status table | Accepted. Three probes removed. Eight bug markers and one required receipt remain. | `PROJECT/1-INBOX/GH-1806-WAVE-1-DOCS-SWEEP.md` |
| 2 | should fix | Nine probes detect wording: GH-1623, GH-1631, GH-1686, GH-1732, GH-1754, GH-1776, GH-1834, GH-1846, GH-1803 | Accepted. Every `grep_absent` probe in the twelve regenerated captures is gone. GH-1623, GH-1846 and GH-1834 carry a behavioral command probe; each was seen red on the base and green on a patched throwaway copy. The others require a witness receipt. The audit now refuses such a probe (RC10). | the twelve captures; `red-controls.txt` RC6 to RC10 |
| 3 | blocker | GH-1776 omits `test/gh436-merge-cleanup.py`, which its checklist must update; GH-1623, GH-1686, GH-1806 and GH-1846 require receipts they do not declare | Accepted. The test file is declared with the builder lane as owner. The four declare their receipts as new artifacts with a `path_absent` probe and one owner each. | GH-1776, GH-1623, GH-1686, GH-1806, GH-1846 |
| 4 | should fix | Derived acceptance drops options the issue allows: GH-1754, GH-1776, GH-1806 | Accepted. GH-1754 keeps "or document the vendored form". GH-1776 keeps the batch-targeted option. GH-1806 carries both addenda and resolves the ledger row by issue at use time. | the three captures |
| 5 | blocker | Preflight hands inferred tests and helpers to the builder lane as writable, beyond the declared artifacts | Accepted as a finding; **not fixed here**. It is existing harness behavior (`expand_effective_artifacts`, GH-55 and GH-137), and changing it is outside a prepare-only change. Every capture now lists the added paths under "Effective writable scope". 131 inferred paths across 20 contracts. Needs an operator decision before any lane fires. | all 20 captures; `TESTS-RESULTS/2026-12-05+GH-1851/effective-scope.tsv` |
| 6 | blocker | Five gates pass while the defect remains: GH-1631, GH-1732, GH-1754, GH-1794, GH-1846 | Accepted. Each requires a witness receipt beside its gate and says the gate alone is not proof. GH-1794's gate now applies the file's two checkbox regexes to plus-bullet samples. GH-1846 gained the 15/16 boundary probe. | the five captures |
| 7 | should fix | GH-1771's hosted trial needs explicit authorization | Accepted. The capture grants none. It requires per-run operator authorization naming the disposable remote before any push, PR or merge. Without it the hosted leg is recorded as pending and the item is not reported done. | `PROJECT/1-INBOX/GH-1771-CHANGELOG-UNION-MERGE-TEST.md` |
| 8 | note | Closing-keyword phrases in `step3-verdicts.jsonl` | Accepted in part. The four quoted phrases are paraphrased to `Refs`. Three remain, quoted verbatim in this folder's review receipt, because a reviewer's words are not edited. No tool reads them there: issue state comes from commit messages. | `step3-verdicts.jsonl`; `gh1851-prepare-review.codex.md` |

Finding 5 is the one item a second reviewer should weigh as still open.

## Round 1: Claude, no verdict

Two attempts on `39cb64383`, both without a verdict (`gh1851-prepare-review.claude.md`). The second
reviewer family for the revised commit is therefore Agy.

## Round 2: the revised commit

To be written after the review returns.
