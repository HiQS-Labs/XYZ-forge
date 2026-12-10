# One-shot consult on the author's six passages: synthesis

**TLDR: not a clean approval.** Claude on `claude-sonnet-5-5` at low effort approved and found
nothing. Codex on `gpt-6.2-sol` at low effort asked for changes: two CRITICAL, two SHOULD and no
NIT. Each of Codex's four findings reproduces in the source. Nothing is repaired. The author is
paused on repairs until the operator says otherwise.

## The run

- **Question.** Are the six passages the author edited correct, complete and safe to follow?
- **Scope.** Only the diff `df2aad498..24bee6610` in `skills/3-weekly/10days/SKILL.md`: five hunks.
  The eight earlier edits were named as out of scope.
- **Reviewed commit.** `3c1bc2e58`, pinned. The skill file is identical to `24bee6610` there.
- **When.** 2026-12-06, 09:47 local time.
- **Codex.** `gpt-6.2-sol`, reasoning effort low, sandbox read-only, Codex v0.172.0.
- **Claude.** `claude-sonnet-5-5`, `--effort low`, 9 turns, 0.07 USD against the 0.50 cap.
- **Both answered.** No advisor failed. The clone was not touched.
- **Files.** Kept outside the repository, and not in the PR:
  `/tmp/gh1851-skillfix/qa2-consult/gh1851-author-edits-qa-094726/`. The prompt is
  `gh1851-author-edits-qa.PROMPT.txt`. The final answers are `gh1851-author-edits-qa.codex.md` and
  `gh1851-author-edits-qa.claude.md`. The blind verdict is in `/tmp/gh1851-skillfix/qa2-verdict-blind.md`.

## Verdict, and why

The deciding criterion is whether the claims hold against the source. Each of Codex's citations was
read in the tree and reproduces. Claude found none of the four.

Claude's approval has a specific defect. It states that it did not open the code that builds the
temporary worktree, and it approved the passage about which tree is read. It also missed the cap of
25 and the second fetch. Both are inside the line ranges the question named.

## Disagree

| Passage | Claude | Codex | Call |
|---|---|---|---|
| Before Step 4: the cause of a lasting mismatch | Right | Wrong on the diagnosis | Codex. `swarm_preflight.py:1550` fetches before `:1591` resolves the ref. |
| Acceptance note: "every checkbox" | Right | Overstated | Codex. `:576` takes `-` and `*` bullets. `:820` and `:870` keep the first 25. |
| Before Step 4: `freshness.json` | Right | Should say only a ready live run writes it | Codex. `:2035` exits on any non-zero code, before the write at `:2071`. |
| Step 5: the recheck | Right | Should give the command | Codex, on clarity. The sentence points to a passage with no command in it. |

## Agree

- The probes passage is right. A missing file blocks `grep_present`. `grep_absent` reads fixed only
  on a match.
- The inbox status matches `PROJECT/PDDA.md`.
- With `env` first, only `env` is looked up.
- The planner's own dry-run reads a relative capture, gets no `--target-root`, and reports only an
  exit code. Dropping `--deep` leaves freshness to Step 6.

## Sorted

### Critical, as graded by Codex. Both reproduce

1. **`SKILL.md:337`.** "If they still differ, that local branch has commits the remote does not."
   Not always. Preflight fetches again before it reads the branch, so the remote can move between
   the runner levelling the local branch and comparing. The mismatch then says nothing about local
   commits. Two facts bear on the grading. It takes the remote moving within those seconds. And the
   action the line prescribes, leave the branch alone and hold the item, is the safe one either way.
2. **`SKILL.md:369`.** "Without that section preflight inlines every checkbox in the doc." It keeps
   the first 25, and only `-` and `*` bullets. The packet reports its own count and scope.

### Should, as graded by Codex. Both reproduce

3. **`SKILL.md:335`.** "The live run writes the same field to `freshness.json`." Only a ready live
   run does. Any other verdict exits first, at `:2035`.
4. **`SKILL.md:480`.** The recheck sentence points back to a passage that gives the comparison and no
   command. The command that selects the capture and the tree is in the guardrail and in Step 6.

### Nit

None from either reviewer.

### Raised by Codex without a category. Both reproduce

5. **`SKILL.md:326`.** "The tool's own clone when none is named." `SWARM_PREFLIGHT_ROOT` can set that
   root instead (`:1438`). `jog_run.py` sets it when it calls preflight.
6. **`SKILL.md:367`.** "Preflight checks each declaration against the block." It does so only when it
   could fetch the issue's acceptance criteria (`:1008` to `:1012`).

### Out of scope

Nothing. Every remark from both answers is about a `+` line of this diff. None was set aside.

## What the author did not do

No repair. No commit. No push. No edit to the PR. The receipts are not in the PR.

## After the consult

The operator asked whether the author agrees with the two critical findings, and for a proof either
way. Two scripted checks, run on the unchanged text, confirmed both: a mismatch that persists with
no local-only commit, and 25 of 33 checkboxes taken. The author agreed, and two sentences were
corrected in `d21308bf9`. The checks are throwaway. Their scripts live outside the repository, and
only their results are recorded in the evidence file. Nothing was added to the test suite.

The operator then ended the QA rounds on this PR and approved it by manual override. The two should
findings and the two ungraded remarks stand as recorded above. They are not changed.
