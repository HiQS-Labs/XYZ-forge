# GH-1851 / PR #1866 — round 6 (final official QA) dispositions

- Reviewer: Kimi K3.1 Pro (`kimi-code/k3.1-pro`, effort high, the model's default), Kimi Code CLI 2.6.3,
  non-interactive `-p` mode, run in a disposable clone with no git remote.
- Author and adjudicator: Claude Opus 5.5 (`claude-opus-5-5`).
- Operator instruction (2026-12-08): "Do a review ... with Kimi K3.1 Pro high effort as the final official QA.
  You adjudicate and remediate. Then take PR out of draft. Make sure to add all QA rounds to the PR to
  minimize re-litigation later."

## Round 6 review

- Reviewed head: `c365ddba5` (the operator's 2026-12-08 decision plus four corrected statements).
- Prompt: `r6-kimi.PROMPT.txt`. Answer: `r6-kimi.md`.
- Verdict: Changes requested — 1 Blocker, 3 Should.

| # | Finding | Adjudication | Fix in `88f06beb6` |
|---|---|---|---|
| 1 | [Blocker] The reuse route (Step 4 intro) still sent `remediate` through Steps 5–6, which write a plan and a packet | Accepted. Verified: the sentence was unqualified, `marathon-plan.sh --write` writes the plan, and a ready live preflight writes the packet | Reuse through Steps 5–6 is executing-mode only; `remediate` copies the doc into the scratch draft and runs only the Step 3.5 dry-run |
| 2 | [Should] Two rating rules (Step 3, Step 4 "No doc exists") still required a ledger write or read-back | Accepted. Verified against both passages | Both rules scoped to executing modes; `remediate` keeps the Step 3 provisional assessment with `ratings_provisional: true` |
| 3 | [Should] The second default-tree explanation (before Step 4) omitted `SWARM_PREFLIGHT_ROOT` | Accepted. Verified: `utils/py/swarm_preflight.py:1438-1444`, `utils/swarm-preflight.sh:75` | Order now stated as `--target-root`, then `SWARM_PREFLIGHT_ROOT`, then the tool's own clone |
| 4 | [Should] Step 8 demanded execution facts from every mode | Accepted. Verified against the Step 8 bullets | New `remediate` report bullet; the Execution Ledger is labelled executing modes |

## Restricted verification

- Head `88f06beb6`; scope limited to the four findings and defects the patch itself introduced.
- Prompt: `r6-verify.PROMPT.txt`. Answer: `r6-verify-kimi.md`.
- Result: all four Resolved, no new defects. Verdict: **Approved**.
