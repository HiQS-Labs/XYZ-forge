# GH-1649 verification receipts (2026-11-27)

Tested head: `04c0afd4d`. All runs in disposable full clones; no clone identity changed.

| Run | Result |
|---|---|
| `test/gh267-express-skill.sh` at head | pass=130 fail=0 |
| Red control: pre-change `express.py` (3cc3bffe1) | pass=127 fail=3, exactly cases (b), (b2), (b3) |
| Smoke: `start-task/SKILL.md --docs-only` | new: admitted, refused `skill-unattested`; origin: refused by name |
| Smoke: `merge-cleanup/SKILL.md --docs-only` | refused `docs-only`, message points at `--suite test/gh436-merge-cleanup.sh` |
| Smoke: `merge-cleanup/SKILL.md` code lane | new: `skill-unattested`; origin: PASS with no review receipt |
| Classifier failure (exit 1 / two verdicts / none) | all refused, fail closed |

Not yet run: the full gate, final Codex QA.
Details: `provenance.jsonl`, `smoke-and-classifier-failure.txt`, the two gh267 logs.
