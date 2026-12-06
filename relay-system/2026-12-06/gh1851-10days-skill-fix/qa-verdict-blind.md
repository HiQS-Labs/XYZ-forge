# Blind reconciliation: one-shot consult on the 10days skill changes

Written after reading only the two neutral answers (A and B), before opening `key.json`.
Issue #1851, PR #1866. Reviewed commit `df2aad498`. Question: are the eight edits to
`skills/3-weekly/10days/SKILL.md` correct, complete and safe to follow?

## Verdicts as received

- A: REQUEST CHANGES. Four should-fix findings and one note. Each finding cites file and line.
- B: APPROVE. Three notes and a pass. B states that it read only the gate resolution, the
  `QUEUE_PLAN_ROOT` handling and the `roadmap` subcommands, and did not check the other cited lines.

## Verdict

I side with A. Each of its five findings reproduces in the tree. Four are a repair. The fifth is a
policy choice, and that belongs to the operator. I had found two of the imprecisions myself before
the answers arrived. B's approval does not outweigh that.

*(Corrected after the key was opened, before publication: this line first said four of the five
findings reproduce. The fifth, the pickup finding, reproduces as well. Nothing else changed.)*

- **Deciding criterion:** claims checked against the source. A's citations reproduce:
  - `utils/py/marathon_plan.py:142` hands the engine the planner's own preflight by absolute path.
    `utils/py/_marathon_plan.py:1301` runs it with a relative capture, no `--target-root`, and
    discards its output.
  - `utils/py/swarm_preflight.py:1853` to `:1878` checks that a script exists only when the first
    word is `bash` or `sh`. With `env` first, only `env` is looked up on `PATH`.
  - `utils/py/swarm_preflight.py:271` to `:282`: `grep_present` reads blocked when the file is
    missing. `grep_absent` matches a regular expression.
  - `utils/py/swarm_preflight.py:2090` to `:2094`: without an `## Acceptance` section, every
    checkbox in the document is inlined.
  - `PROJECT/PDDA.md:279` names the status of an inbox capture. `:289` and `:1046` tie the ledger
    row to the start of work.
- **Runner-up's specific defect:** B approved edits it says it did not verify. It lists three:
  that `freshness.evaluated_ref_commit` exists in the output, that the listing spans repositories,
  and lines 1442, 1454 and 1469. An approval that skips the checks cannot settle them.

## Disagree

| Point | A | B | Call |
|---|---|---|---|
| Edit 7, Step 5 | Wrong across clones | Right; the caveat is honest | A. The caveat's last clause is false under the override the same paragraph tells the runner to pass: a foreign planner ranks the swept clone's ledger, and only its dry-run reads its own clone. Nothing says what to do when the swept repository has no planner of its own. |
| Edit 5, dry-run | Incomplete: Step 5 cannot apply the commit check; a branch ahead of the remote is not covered | Right; clear stop condition | A on both. The planner keeps only the exit code, so its holds cannot be checked for the commit they read. A fast-forward succeeds on a branch that is ahead and leaves the two commits different. B is right that the stop condition is concrete. |
| Edit 6, the `env` gate | Should fix | Note; not wrong as written | Both found the same fact independently, which makes it solid. One sentence settles it. |
| Edit 6, prepare-only pickup | Should fix: defer pickup and the rating write in prepare-only mode | Sound | A is right that the text disagrees with itself. Whether pickup belongs in prepare-only mode is the operator's policy choice, so I name the inbox status and surface the fork instead of changing the policy. |
| Edit 2, subparsers | (not raised) | Note: `list` may be a different subparser | Dropped. B says it did not confirm this. The listing command runs and returns its rows. |

## Agree

- Nothing else moved. No change to auto-fire, approvals, landing authority or what a lane may write.
- The `env` gate form passes preflight and skips its script-existence check.
- A dry-run reads the local branch, and the commit comparison is the right stop condition.

## What this means for the branch

The consult is not an approval. The fixes are small and stay in the one file. The one policy
question goes to the operator.
