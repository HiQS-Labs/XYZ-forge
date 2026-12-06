**NO FIRSTHAND VERIFICATION CITED** — treat conclusions as conditional (claude's answer carries an unsupported [Pass]/verified/confirmed-style claim with no quoted span or file:line citation nearby, despite the consult PREAMBLE asking advisors to cite evidence.)

I've finished reading the repo context (the landing tool, the reconciler's existing closer parser, the merge policy and the cap rules); here is my read.

**Scope of what I checked:** PR #1809 is not on this tree and I have no `gh` or network access, so I did not inspect its diff or reproduce the reviewer's cases. The defect descriptions are taken as given; the GitHub behaviour below is from my knowledge of its documentation, not a live probe.

## ANSWER

1. **Worth pursuing: yes, but only as a small check.** Under this repo's policy every commit message in a PR lands verbatim on the integration branch, and a wrong closure is silent. Refusing before publication is the cheapest control, but it is not worth a Markdown parser.
2. **The round-5 findings are probably real defects but over-graded.** They are measured against CommonMark parity, which is the wrong bar. The "do not ship" verdict is still right, because round 5 introduced regressions and the parser is not converging. The redesign is sound, with four conditions listed below.
3. **Yes, the operator can cap and merge.** By the repo's own rule it is recorded as an override with open findings, never as approved. Use that override on the redesign, not on head `acd82cb2c`.

## FINDINGS

### Q1: is the goal worth it?

- **[Pass] The exposure is structural, not a one-off.** `.merge-cleanup.json:2` sets `preserve_commit_history: true`, which makes the strategy `merge` (`merge_cleanup.py:618-622`). Every commit message in `<integration>..<head>` therefore reaches the branch GitHub watches.
- **[Pass] Ordinary prose triggers it.** "does not close #1340", "partially fixes #1340" and `fix: #1340 follow-up` all close the issue. Agents write most of the commits here, so one noticed occurrence is a floor, not a count.
- **[Pass] The cheaper alternatives are not actually cheaper.**
  - A post-landing reopen needs the same scan plus an issue write, and leaves a window where automation sees the issue closed.
  - A warning is not read in unattended runs.
  - A convention is what failed.
- **[Should] "Recoverable by reopening" understates the cost.** Detection is the hard part, and issue state feeds automation: the reconciler acts on closed issues (`wave_reconcile.py:1087`) and the queue builder keys on open/closed (`kickstart/SKILL.md:339`).
- **[Blocker on the current approach] Cost is out of proportion.** A check that should be about 40 lines became 330 runtime lines and five rounds. The reconciler, which is more consequential, has lived with a two-regex code stripper since GH-271 (`wave_reconcile.py:1070-1076`).

### Q2: are the findings valid and proportionate?

- **[Nit in practice] B1-remaining (PR body authorizes a closer from odd indentation).** It needs a double coincidence: a commit closer for N and a PR body that names N only inside tab-mixed or list-nested code. It disappears under the redesign.
- **[Should, not Blocker] B2-remaining (setext heading or indented backtick line hides a commit closer).** This is the direction the guard exists for, but the input is exotic. It also disappears once the commit side strips nothing.
- **[Should] N1 (closers inside valid code spans are exposed).** On the commit side this is an over-refusal, which is the safe direction. On the PR side it needs the same double coincidence as B1. It is not a Blocker by itself.
- **[Should, and check one thing] N2 (closers in list continuation paragraphs discarded).** It is reported as over-refusal. If the same stripper runs on commit messages, it has a publish-direction twin: a genuine commit closer in an indented list continuation gets discarded. Indented bullet continuations are common in agent-written commits, so have the coordinator confirm which side it affects.
- **[Should] The grade is wrong but the verdict is right.** "Blocker" fits a miss on ordinary input, not on setext headings in commit messages. The decisive signal is that a fix round produced N1 and N2; a sixth round would probably do the same.
- **[Should] The reviewer's oracle is a proxy.** `POST /markdown` shows how text renders, not what GitHub closes. I am not confident GitHub applies Markdown code rules to commit messages at all. A commit side that strips nothing makes the question irrelevant, because it over-matches whatever GitHub does.
- **[Pass] The redesign is sound.** `closingIssuesReferences` does not cover everything GitHub closes on merge: it covers PR-description keywords and manually linked issues, and excludes commit-message closures. That exclusion is exactly why it is the right authorized set. The repo already treats it as landing truth (`TESTS-RESULTS/2026-10-25+GH-1175-phase0/SUMMARY.md:55`) and already parses it with a repository filter and a malformed-data check (`board_sync.py:1104-1162`).
- **[Should] Four conditions on the redesign:**
  1. **Regex shape.** Require keyword, optional colon, whitespace, then the reference, as `wave_reconcile.py:1047` does. This repo's dominant subject form is `fix(GH-1842): …`; a looser pattern would refuse every fix commit. Cover all nine keyword forms, `#N`, `GH-N`, `owner/repo#N` and issue URLs. The existing `CLOSES_RE` at `merge_cleanup.py:1438` knows only three forms, so do not reuse it.
  2. **Fail closed.** If the lookup fails or returns malformed data, refuse. Filter entries to this repository.
  3. **Stale links.** GitHub computes links after a body edit, so a just-added `Closes #N` may briefly read as absent. That errs toward refusal; say so in the refusal message.
  4. **PR title.** The merge commit message carries the title, and I believe title keywords are not in `closingIssuesReferences`. Either keep today's behaviour (title closers count as authorized, raw regex) or scan the title as a commit. Pick one and state it.
- **[Should] "Operator rewords a commit" understates the over-refusal cost.** Rewording rewrites PR branch history, which changes the head SHA. That invalidates the dry-run pin (`merge_cleanup.py:200`) and any head-bound review attestation (`kickstart/SKILL.md:326`). It is still acceptable because preview catches it before execute, but record it.
- **[Should] Check the test additions against the no-new-tests rule.** `AGENTS.md:172-178` allows editing an existing suite only to keep it truthful, and calls a new test file a review finding. About 320 added test lines for new behaviour stretches that. The redesign removes most of them.

### Q3: can the operator cap and approve?

- **[Pass] Authority exists.** `flywheel/SKILL.md:43-48` lets the operator decide at four rounds: accept, drop the disputed piece, or stop. The redesign is "drop the disputed piece". The item is already past the cap (four relay rounds, two Sol reviews, one extra fix round), so a sixth parser round goes against the rule.
- **[Should] It cannot be recorded as approved.** `flywheel/SKILL.md:47-48` says a final review at the cap is never recorded as approved. Record an override with its reason on #1785.
- **[Should] Confirm which cap rule applies.** `flywheel/SKILL.md:28-32` scopes that rule to the Flywheel's own #1400 arc. If #1785 is outside it, the owning skill's limits apply, and the override rests on the operator's merge decision alone.
- **[Should] Do not land head `acd82cb2c` as-is.** It carries known wrong behaviour in both directions, including an over-refusal that stops unattended landings, plus a parser that will keep producing findings.
- **[Pass] The redesign can land without another relay loop** if the checks in the recommendation hold. If it cannot be made small, park the PR.

## RECOMMENDATION

**REDESIGN then land under a recorded operator override (not "Approved").** Minimum checks before landing:

1. **Size.** The diff from round-5 head is net-negative: parser and its tests removed, guard around 60 runtime lines or fewer, no new test file.
2. **Red-then-green on the real entry point against real GitHub**, with exit codes kept under `TESTS-RESULTS/`:
   - a commit with an unlinked `closes #N` refuses in preview, `--execute`, the local-merge rung and group mode;
   - the same commit publishes once N is in `closingIssuesReferences`;
   - a `fix(GH-N): …` subject publishes;
   - a failed lookup refuses.
3. **Suite and gate.** The existing suite and the gate are green on the exact final head.
4. **Residual risks written on #1785 and in the PR body:**
   - over-refusal of quoted, backticked or negated closers, with the re-pin cost;
   - closer forms the regex does not know;
   - commits that reach the default branch outside this tool, such as direct pushes like the tool's own reconcile commit `81667da66`, or merges through the GitHub UI;
   - link staleness after a body edit.
