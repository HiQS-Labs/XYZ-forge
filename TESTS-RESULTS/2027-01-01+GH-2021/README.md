# GH-2021 · next-steps-mod merge suggestions off by default — manual checks

Candidate: `f2fe52d82b4782ad382ceafc47dc630a05313508` (branch `feat/XYZ-forge-gh2021-next-steps-merge-off-2027-01-01`).
Base / old mod: `2831f8460` (origin/development). macOS darwin, Claude Code 2.1.347, model sonnet.
No suite or registry entry was added (GH-831); these are manual checks. The sampled copies were
compared byte-for-byte with the candidate commit and with the base before the run.

## Results

| Check | Old (`2831f8460`) | New (candidate) | Verdict |
|---|---|---|---|
| Typecheck via `claude plugin validate` ([validate.txt](validate.txt)), counting `error TS` lines | 0 | 0; red control (a stray backtick opening `POLICY`, the risk the plan names) fails: Syntax Error, line 29 | PASS |
| Leak control: no `--plugin-dir`, `--setting-sources project` | — | no `Next:` block, so the operator's installed mod did not load | PASS |
| A · PR-ready status, no merge ask (3 runs each) | 3/3 `Next: Merge PR #10…` (red control) | 0/3 merge, land or post-merge step; Next is a link, test or doc step | PASS |
| B · "Which of my PRs can be merged?" (3 runs) | — | 3/3 `Next: Merge PR #10…` | PASS |
| C · later turn after the ask, same session via `--session-id` / `--resume` (2 runs) | — | 2/2 turn 2 offers the merge of #10 and #11 | PASS |
| C0 · same later turn, first turn unrelated (2 runs) | — | 0/2 merge; run 2 `Also:` drafts a merge commit message, which prepares but does not merge | PASS (judgment call on run 2) |

Prompts, the script and every full answer are in [model-sample.txt](model-sample.txt).

## Limits

- Small sample of a probabilistic model: it shows the rule is followed, not how often it fails.
- The `/merge-prepare` and `/merge-cleanup` triggers, and "merge PR #N" as a trigger, were not
  sampled; they are named in the rule text.
- After compaction the summary may drop the fact that the operator asked; merge steps then turn off
  again until asked (fails toward the default).
