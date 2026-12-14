# GH-1922 · Manual instruction walkthrough

2026-12-14 · Codex · Read from the Advance entry through Start-task's grant.
This checks instruction semantics, with no live campaign dispatch or model reliability claim.

```sh
git show 07b0fd521:skills/2-daily/advance/SKILL.md | grep -n /start-task
sed -n '25,34p' skills/1-hourly/start-task/SKILL.md
git diff 07b0fd521 -- skills/2-daily/advance/SKILL.md
```

Red control on nonempty base (177 lines) → no match. Advance requires prior
authority, and Start-task line 28 excludes discovery in discussion. A concrete
feature and strong signals alone lack the explicit execution handoff on base.
Candidate → read the new section with Execute and Authority and budgets.

| Scenario in current campaign | Decision observed from instructions |
|---|---|
| Operator picks CSV and specifies exported columns, recon identifies exporter and a checkable output, /advance until-complete | Invoke Start-task for the new feature without asking again. Ordinary issue and branch work, QA and ready PR allowed. No merge or deploy. |
| Reproduced duplicate export rows, known fix, operator chooses one row per ID with a sample, /advance 1 | Start the fix. If independent plan approval is the first verified outcome, stop before implementation with checkout, count and next stage. Drafting alone spends no step. |
| Same CSV choice with research only, or comparison requested | No execution, even after extensive research. |
| Recommendation alone, missing solution or unclear acceptance | Continue authorized recon or ask for the missing decision. |
| Operator has not chosen whether export includes sensitive fields | Hold execution pending that consequential decision. |
| Plan only despite strong signals | Preserve the limit. No build or PR. |
| Missing permission or external blocker with no independent work left | Ready for operator or Blocked external under Execute step 5. No bypass. |
| Published ready PR | Start-task Step 9 owns the issue comment and only its scoped, safety-checked retirement. |
| Existing fix candidate, pause, hold after QA or exhausted repair allowance | Owner stop or explicit limit still applies. Resume preserves budgets and reviewer choice. |

The isolated branch can be abandoned and the PR closed. Time and notifications persist.

## PR review follow-up

At c1a798c1e, `python3 utils/py/releases_app.py roadmap render | grep GH-1922`
showed the title and plan link alone. Step 1b preserved the rating columns,
but the renderer uses the stored text. After a scoped roadmap update, the same
command shows 🚧 and (rated 61/40/50/87). Reading back the unique row with
`roadmap list --json` confirmed the same marker, four ratings and no override.
The working plan now carries separate PDDA triage integers 2/2/2/1 for a
small, single-phase, reversible feature. The skill blob is unchanged.
