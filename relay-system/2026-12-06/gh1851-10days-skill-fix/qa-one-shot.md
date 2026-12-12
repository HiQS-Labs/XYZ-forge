# One-shot consult on the 10days skill changes: synthesis

**TLDR: not an approval.** Codex on `gpt-6.2-sol` at low effort asked for changes. Claude on
`claude-sonnet-5-5` at low effort approved, and says it checked three places. All five of Codex's
findings reproduce in the source, so the author sides with Codex. Four are repaired and one is a
policy choice for the operator. The repairs went in after the consult ran, in `24bee6610`, and they
have no independent review.

## The run

- **Question.** Are the eight edits to `skills/3-weekly/10days/SKILL.md` correct, complete and safe
  to follow? The scope was the changed lines only.
- **Reviewed commit.** `df2aad498`, pinned. Both advisors read the same tree.
- **When.** 2026-12-06, 08:53 to 08:54 local time.
- **Codex.** `gpt-6.2-sol`, reasoning effort low, sandbox read-only, Codex v0.172.0. All from its
  own transcript header.
- **Claude.** `claude-sonnet-5-5`, `--effort low`, 5 turns, 0.07 USD against the 0.50 cap.
- **Both answered.** No advisor failed.
- **Files.** The prompt is `gh1851-skill-fix-qa.PROMPT.txt`. The final answers are
  `gh1851-skill-fix-qa.codex.md` and `gh1851-skill-fix-qa.claude.md`. The blind verdict,
  written before the key that names each advisor was opened, is `qa-verdict-blind.md`.
- **Author.** The author session runs GLM, a third model family. It changed nothing in the tree the
  advisors read.

## Verdict, and why

The deciding criterion is whether the claims hold against the source. Each of Codex's citations was
read in the tree and reproduces:

- `utils/py/marathon_plan.py` hands the engine the planner's own `swarm-preflight.sh` by absolute
  path. `utils/py/_marathon_plan.py` calls it with a relative capture and no `--target-root`, and
  discards its output.
- `utils/py/swarm_preflight.py` checks that a script exists only when the first word of the gate is
  `bash` or `sh`. With `env` first, only `env` is looked up.
- `grep_present` reads blocked when the file is missing. `grep_absent` matches a regular expression.
- Without an `## Acceptance` heading, every checkbox in the document is inlined.
- `PROJECT/PDDA.md` names the status of an inbox capture.

Claude's approval has a specific defect: it approved edits it says it did not verify. It names three:
that `freshness.evaluated_ref_commit` exists, that the listing spans repositories, and three cited
line numbers. An approval that skips its own checks cannot settle them.

One signal was weak on both sides. The consult's own trace classifier counted no firsthand citation
in either answer, so it does not distinguish them here.

## Disagree

| Point | Codex | Claude | Call |
|---|---|---|---|
| Step 5, the planner | Wrong across clones | Right. The caveat is honest | Codex. The caveat's last clause was false under the override the same paragraph passes. A foreign planner ranks the swept clone's ledger. Only its dry-run reads its own clone. |
| The commit check | Step 5 cannot apply it. A branch ahead of the remote is not covered | Right. The stop condition is clear | Codex on both. The planner keeps only the exit code. A fast-forward succeeds on a branch that is ahead and leaves the two commits different. Claude is right that the stop condition is concrete. |
| The `env` gate | Should fix | Note. Not wrong as written | Both found the same fact on their own, so it is solid. One sentence settles it. |
| Prepare-only pickup | Defer pickup and the rating write in prepare-only mode | Sound | Codex is right that the text disagrees with itself. Whether pickup belongs in prepare-only mode is the operator's policy, so it is not changed here. |
| The `roadmap list` subparser | Not raised | Note, unconfirmed | Dropped. Claude says it did not confirm it. The command runs and returns its rows. |

The author found two imprecisions of its own before the answers arrived: the Step 5 clause, which
Codex also raised, and the dry-run paragraph's "this clone", which names no tree and which Codex
did not raise. A third came from following the code: the live run of Step 6 reads the same local
branch as a dry-run, and the paragraph spoke only of dry-runs.

## Agree

- Nothing else moved. No change to auto-fire, approvals, landing authority or what a lane may write.
- The `env` gate form passes preflight and skips its script-existence check.
- A dry-run reads the local branch, and comparing commits is the right stop condition.

## Sorted

### Repaired, in `24bee6610`

1. **Step 5.** The clause is corrected. The text says to call the swept clone's own planner, and
   otherwise to drop `--deep`. A held item is rechecked before it is dropped.
2. **Before Step 4.** A dry-run and a live run both read the local `target.ref`. The tree being
   checked is named. A local branch that is still ahead is left alone and the item is held.
3. **The gate.** `env` hides the script from preflight's check, so the runner confirms the script.
4. **Acceptance.** A checkbox elsewhere stays out while an `## Acceptance` section exists. Without
   one, every checkbox is taken.
5. **Probes.** A missing file reads blocked. `grep_absent` matches a pattern.
6. **A new inbox capture.** Its status is named.

Items 1 to 5 each have a control in `TESTS-RESULTS/2026-12-05+GH-1851/skill-fix/provenance.jsonl`,
taken at `24bee6610`. Two of those controls are read from the source rather than run: the planner's
delegated call, and the path a live run takes. Item 6 quotes `PROJECT/PDDA.md`.

### Held for the operator

- **Should a prepare-only run write ledger rows?** The skill does today: its `remediate` mode lists a
  parent-owned `roadmap pickup`, and the #1851 run wrote 18 rows to `Queue / parked intake`. Codex
  asks to defer pickup and the rating write until work starts, citing PDDA's rule that the row is
  created when work starts. That is a policy choice, not a repair.

### Skipped

- Claude's note that edit 5 is long. It is five sentences with five distinct instructions.
- Giving the planner's delegated dry-run an explicit root. That is a change to the harness, not to
  the skill. It stays parked in `PARKED/2026-12-05-gh1851-prepare-sweep.md`.

## What is not covered

The repairs in `24bee6610` came after the consult. They were checked by the author, against the
source and with controls, and not by another model.
