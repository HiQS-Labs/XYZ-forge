# GH-1927 · Manual instruction replay, 2026-12-15

Read from the skill entry point through the report, stop rules and issue decision.
These are synthetic inputs and a manual walkthrough of the required output. No live
incident scan, model reliability measurement or issue filing was performed.

```sh
S=skills/3-weekly/whack-a-mole/SKILL.md
git show bf2551f28:$S | grep -nE 'unclustered|< 5 bug|above \*\*5'
grep -nE 'Serious incidents|unclustered|< 5 bug|above \*\*5' "$S"
git diff -U0 bf2551f28 fac860f6e -- "$S"
```

**Red control.** In the base, give the scanner a single Dec 10 incident A.
The issue reports zero deliveries for four hours despite a green sync indicator.
The same issue has a recovery comment repeating the gap and confirming catch-up.
Base line 365 permits “thin data, widen window” alone. In a busy window, line 162
allows A to disappear into a count. Neither output identifies A, so both fail.
This demonstrates an omission allowed by the instructions, not that every run omits A.

**Candidate walkthrough.** Lines 70–90 precede clustering and the exits at 189 and 385.
Use Dec 1–14 UTC. For each churn cluster below its members share both a module and
a distinct error signature. Counts other than size and repeat fixes are zero.

- Mixed window. Add A to three unrelated groups of four, three and two fix commits.
  Scores are 13, 9 and 5. The report first gives “A, Dec 10 issue and follow-up.
  FACT — source reports four hours without deliveries and subsequent catch-up.
  Affected customer count unknown. HYPOTHESIS — the indicator used another feed.
  Compare indicator source and delivery timestamps for those hours.” One entry despite
  the comment. Same winner (13), same top three. A contributes no member. Pass.
- Thin window. A alone yields the same incident entry before the wider-window offer.
  Add a separate reconciliation in A showing 20 omitted invoices, still unresolved.
  Report that discrepancy separately, check the invoice IDs against the export filter,
  and infer no shared cause. No umbrella. Pass.
- Cutoff. Keep the two-fix group, A and two unrelated minor issues. The score is
  3 + 2 = 5. Report A, then stop without a draft. Pass.
- Negative. Replace A with a severity label and a warning about a possible stall,
  no observed failure and no telemetry. Output “none evidenced in the material reviewed”
  with telemetry unavailable. No all-clear or inferred outage. Pass.

The diff leaves membership, score arithmetic, §5–7 including signature and approval,
and the existing-umbrella rule untouched. The incident notice cannot authorize filing.

## Final review follow-up at 96f7e57fd

Ran the Round 1 R1 Python probe in the final relay on fac860f6e file contents.
It failed at 1,093 characters and 181 words. Reran the same length assertions on the
trimmed line and checked every quoted phrase from the base description against it.
Result 588 characters, 96 words, all seven phrases present. No live loader claim.

Read §1 and the limited-access edge case together. Base missing-gh behavior required both
stopping before clustering and clustering with git. Now a local outage log with no gh
gets the incident report, missing GitHub coverage and access needed, then stops before
clustering. With authenticated read-only access the same report precedes normal scoring
using permitted reads. Mark inaccessible signals unmeasured. Stop at most at a draft.
Neither path can file. With write access the original §7 exact-body approval still applies.
Revisited the mixed and thin paths above. No change to §2 incident criteria or churn decisions.

## PR #1928 review · selected-source retrieval

At 0950f173b the report could still miss an incident mentioned only in a body.
In a disposable full clone, extract the PR fields and first git format from §2
of that revision and the revised skill. Run each pair on the same inputs.

- `gh pr list --state all --limit 5 --search 'updated:>=2026-12-01' --json "$fields"`
  returned #1930, #1928, #1925, #1923 and #1919 in both runs. Nonempty PR bodies
  went from 0/5 to 5/5 after adding `body`.
- `git log -1 e540cb1c7 --format="$fmt" --grep=fix -i --stat` returned the commit both times.
  The body-only phrase “exit-0 empty response” appeared zero times with `%h %cI %s`
  and once with `%h %cI %s%n%b`.
- `gh pr view 1928 --json reviews,comments` lacked “the starter queries do not return it”.
  `gh api --paginate repos/HiQS-Labs/XYZ-forge/pulls/1928/comments` found it in
  comment 4933618484. The review summary alone contained the heading.

These probes establish text availability. They do not classify these examples as incidents.
An inaccessible thread stays a coverage gap. A single documented outage in a retrieved body
now reaches the same §2 screen before the thin-data exit. Membership and scores are unchanged.

## Post-review replay at f0ab60809

The author repeated the manual walkthrough on the disposable clone at
`f0ab60809ff9943d93fe8d36d3550f8090d68810`, skill blob
`04bf9bb9d83eb728f7889c96c4a4f120e4cd599f`. Earlier runs above describe their own revisions.
Read §1, §2, §4 and Edge cases in order for the same Dec 1–14 inputs. Compared the
nonempty working bytes to `git show HEAD:skills/3-weekly/whack-a-mole/SKILL.md`.
Compared §3 through the score table and §5 through §7 to bf2551f28. Both spans match.
The source checks found all ten selected retrieval, reporting, impact, grouping and access
clauses on this revision and none on base. They check instructions, not model compliance.

| Input | Manual result |
|---|---|
| A in a PR body alongside 4, 3 and 2 matching fixes | Report A first with Dec 10 source, four hours lost, recovery and uncertain mechanism. Compare feed timestamps. Recomputed scores with size + 3 × (size − 1) give 13, 9 and 5. No points for A. |
| A only, repeated in a recovery comment | One incident, then thin data and a wider-window offer. No umbrella. |
| A plus the 20 omitted invoices | Separate outage and discrepancy. Reconciliation remains unresolved. Compare missing IDs with export filters. |
| A, the two fixes and two minor issues | Report A before stopping at 5. No draft. |
| Label and warning, missing telemetry | No evidenced incident. Disclose missing coverage without claiming health. |
| Local outage log without gh / authenticated read-only | Report local evidence then stop before clustering / score only with permitted reads and stop at draft. Neither can file. |
| Existing umbrella with write access | Draft additions only. A new umbrella still requires approval of its exact body. |

Description remeasured at 588 characters and 96 words, all seven quoted triggers present.
These access and approval cases were read through without changing credentials or filing.

## Historical qualification at 0950f173b

Recovered the original installed hook output, classifier and matching pre/post identity snapshots
from the isolated push clone. The initial push invoked `git push origin HEAD:refs/heads/<task-branch>`.
The hook selected tier 1 and ran `utils/pdda/pdda.sh run`. It printed
`pre-push: documentation gate GREEN in 99s — pushing.` No bypass. The full runtime gate
was outside the selected route. Optional LLM readiness was skipped. The 126 warnings came
from issue sync, governance and marathon QA. This historical result applies only to that push.
