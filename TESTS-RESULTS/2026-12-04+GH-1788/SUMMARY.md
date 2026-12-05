# GH-1788: Surface Checks Triggered slot in review reports

Change: `skills/2-daily/review-code-xyz/SKILL.md` report schema gains a **Surface Checks Triggered**
section under the Recon Map (one row per triggered check; `Surface checks triggered: none` when nothing
triggers; an early-exit sentence for `review-pr-xyz`). `skills/2-daily/review-pr-xyz/SKILL.md` Phase 3
replaces "concurrency where relevant" with a pointer to the checks that section records.

No new tests, pins or gates (GH-831). Verification is three rendered reports plus a read-only anchor check:

| File | What it shows |
|:---|:---|
| `report-a-pr1588-tests-modified.md` | PR #1588 (merge `2ac998d13`): three rows including "tests modified", each with evidence read from git |
| `report-b-pr1805-no-trigger.md` | PR #1805 (merge `1df1e7405`, prose and evidence only): the single `none` line |
| `report-c-early-exit.md` | Early-exit review: the early-exit sentence. Synthetic fixture, not a real PR |
| `anchor-and-evidence-checks.txt` | Cited `file:line` anchors exist and are nonempty; the base-side facts behind report A and B; schema and Phase 3 greps |

Limits: the renderings are excerpts that apply the new schema; they are not new full reviews of those PRs.
No suite was run (suites run only in a disposable full clone). Report C is synthetic because no real
early-exit PR was needed to show the sentence.
