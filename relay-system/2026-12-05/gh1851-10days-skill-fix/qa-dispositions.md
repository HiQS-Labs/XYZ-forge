# Dispositions: five QA rounds on the 10days skill fix

**State: operator approval by manual override, 2026-12-06. Not merged.** Five QA rounds ran on this PR: three review rounds and two one-shot consults. After the fifth, the operator ended the QA rounds and approved the PR by manual override of the independent QA process. That approval is the acceptance mechanism for this PR.

**How to read the commit names.** The branch was rebased onto `development` before publication, so the commit names inside the three receipts and below are from before the rebase. They map one to one, in order, and the content of each is unchanged:

| Before the rebase | On the published branch |
|---|---|
| `5a4062b6b` | `ac77ec142` |
| `c652353a3` | `5522e9030` |
| `bd6670e4e` | `0fb8259e5` |
| `7fe35573b` | `1e0acd6d1` |
| `d2eae37bb` | `0d471b6b9` |
| `fc38be6d9` | `5970509df` |

The names `e67f76778`, `c5bc79cd0`, `d6d24f68b`, `996a176e5` and `64b432a89` were on a local branch that no longer exists.

Two commits came after the rebase and have no earlier name: `df2aad498`, the evidence retaken on the rebased branch, and `24bee6610`, the one-shot consult applied. The evidence taken after it is in `bc900996e` and names `24bee6610`. Two more followed the second consult: `d21308bf9` corrects two sentences, and `674eb3b2c` retakes the evidence there.

Issue #1851. One file changed, `skills/3-weekly/10days/SKILL.md`. The author session runs GLM; both reviewers were Codex on `gpt-6.2-astra`, a different model family. The branch was rebuilt on `development` after round 2, so the commit names in the two receipts are local and are not in this history. The text they reviewed is the starting point of the diff in `5a4062b6b`.

## Round 1, low effort: request changes

| Finding | Severity | Disposition |
|---|---|---|
| Ledger rows were matched by issue number alone. The listing spans every repository the ledger tracks. | should fix | Addressed. A row is matched by its full `issue_url`, or by `repo_slug` with `gh_number`. |
| The fast-forward command is refused on a checked-out branch, which is this skill's own flow. The dry-run was not asked for JSON, which is what exposes the field. | should fix | Addressed. Both forms are given, the dry-run is run as JSON, and the evaluated commit is required to equal the remote one. |
| The deviations section is not inlined into the builder packet, and an added constraint could be declared without being in the checklist. | should fix | Addressed. The text says only the checklist is inlined and that an added criterion goes in the block and is declared. |
| The locator's order was overstated, and `XYZ_HARNESS` was described as the swept clone. | should fix | Addressed. The order is as `find-harness.sh` documents it, and `XYZ_HARNESS` names a harness. |
| Step 4 still reused only from `2-WORKING`, and Step 2 inferred who had prepared a capture. | should fix | Addressed. |
| The `bash -c` statement was too broad. `bash -c ./validate.sh` passes. | note | Addressed. The note is narrowed, and a control shows that case passing. |
| The evidence cited the parent of the edit. | note | Addressed. Every record now names the commit it ran on. |

## Round 2, medium effort: request changes

Round 1's findings 1, 3, 4, 5, 6 and 7 were confirmed resolved.

| Finding | Severity | Disposition |
|---|---|---|
| The text never required the evaluated commit to equal the fetched one, and it assumed the contract's branch is `$BASE_BRANCH`. | should fix | Addressed. It evaluates the branch the contract's `target.ref` names, and stops when the two commits differ. |
| An absolute capture path still let a separate harness clone check its own tree, and Step 6's `--gh-issue` could select a same-numbered capture there. | should fix | Addressed. Every preflight call names both the capture and the tree. Step 6 selects the capture by path. `--gh-issue` looks only in the tool's own `2-WORKING` and does not see `1-INBOX`, which is where a prepared capture now lives. |
| Two sentences claimed more than they should: that the issue text and any constraint outside Acceptance never reach the builder. | note | Addressed. Both are narrowed to acceptance criteria. |
| A reviewer transcript in a local commit held a per-user temporary path and a session ID. | note | Addressed by rebuilding the branch. No transcript is in this history. The receipts hold each reviewer's final message only. |

Round 2 ran at medium effort, not the light effort the operator asked for. The author dropped the explicit effort flag after round 1. Round 3 states it.

## Round 3, low effort: request changes

Findings 1 to 7 of the earlier rounds were confirmed resolved.

| Finding | Severity | Disposition |
|---|---|---|
| Step 6 now names the capture and the tree, but Step 5's planner still plans the clone it lives in. With a separate harness clone it would rank that clone's ledger and write the plan there before Step 6 runs. | should fix | Addressed. Step 5 passes `QUEUE_PLAN_ROOT="$MARATHON_CLONE"`, which the planner honours. The planner's own dry-run cannot be bound that way; the skill says to run the swept clone's own copy of the planner, and the harness limitation is parked. |
| The old sentence still said the issue text reaches no downstream reader and nobody can compare it. | note | Addressed. The builder and the reviewer take the block from the doc; preflight alone compares it with the issue. |
| A commit mismatch was called "an older tree", which is wrong when the local branch is ahead. | note | Addressed. It now says the dry-run did not read the remote's tree. |
| The locator's order omitted `XYZ_REPO_ROOT`. | note | Addressed. |

## One-shot consult, 2026-12-06: split

The operator asked for one consult on the changes only, with Codex on `gpt-6.2-sol` and Claude on `claude-sonnet-5-5`, both at low effort. It reviewed `df2aad498`. Codex asked for changes. Claude approved and states that it checked three places. Each of Codex's five findings was read in the source, and each reproduces. The synthesis, the blind verdict and both answers are in `relay-system/2026-12-06/gh1851-10days-skill-fix/`.

| Finding | Reviewer | Severity | Disposition |
|---|---|---|---|
| Step 5's planner can rank the swept clone's ledger while its dry-run reads the harness clone. | Codex | should fix | Addressed in `24bee6610`, in part. The clause that said a foreign planner would rank its own ledger was wrong under the override, and is removed. The text now says to drop `--deep` when the swept clone has no planner of its own. Binding the delegated call itself is a harness change. It stays parked. |
| Step 5 treats its dry-run as final, yet the runner cannot check which commit it read. A local branch ahead of the remote is not covered. | Codex | should fix | Addressed. A held item is rechecked with the explicit dry-run before it is dropped. A branch whose commit still differs after levelling is left alone, and the item is held. |
| Prepare-only mode still directs `roadmap pickup` and the rating write. The inbox capture has no named status. | Codex | should fix | Status named, from `PROJECT/PDDA.md`. The pickup policy is not changed: the skill's `remediate` mode lists a parent-owned pickup, and the #1851 run wrote 18 ledger rows. Deferring it is the operator's choice, and the question is put to them. |
| With `env` first, preflight checks only `env`, not the script behind it. | Codex, and Claude as a note | should fix | Addressed. One sentence says so and tells the runner to confirm the script exists in the swept tree. Both advisors found this on their own. |
| `grep_present` on a missing file reads blocked. `grep_absent` matches a regular expression. Without an `## Acceptance` section, every checkbox in the doc is inlined. | Codex | note | Addressed. |
| `roadmap list` may belong to another subparser. | Claude | note | Not taken. Claude states it did not confirm this. The command runs and returns its rows. |
| Edit 5 is long. | Claude | note | Not taken. |

The author's own read found two imprecisions before the answers arrived: the Step 5 clause, which Codex also raised, and the dry-run paragraph's "this clone", which names no tree and which Codex did not raise. Following the code found a third: the live run of Step 6 reads the same local branch as a dry-run, and the paragraph spoke only of dry-runs. All three are corrected in the same commit.

## Second one-shot consult, 2026-12-06: split

The operator asked for one more consult on the six passages the author had just edited, and on nothing else. Codex on `gpt-6.2-sol` and Claude on `claude-sonnet-5-5`, both at low effort, reviewed `3c1bc2e58`. Every remark from both was about a changed line, so none was set aside. The receipts are in `relay-system/2026-12-06/gh1851-10days-skill-fix/`.

| Finding | Reviewer | Grade | Disposition |
|---|---|---|---|
| A lasting mismatch between the evaluated commit and the remote does not prove local-only commits. Preflight fetches before it reads the branch. | Codex | critical | Addressed in `d21308bf9`. A scripted check on the unchanged text showed the mismatch with no local-only commit, before and after a redo. The sentence now gives the action only. |
| "Every checkbox" overstates. Preflight keeps the first 25, and only `-` and `*` bullets. | Codex | critical | Addressed in `d21308bf9`. A scripted check on the unchanged text showed 25 of 33 kept. |
| Only a ready live run writes `freshness.json`. | Codex | should | Not changed. It reproduces in the source. The operator scoped the repair to the two critical findings, then ended the QA rounds. |
| The recheck sentence in Step 5 gives no command. | Codex | should | Not changed, for the same reason. |
| `SWARM_PREFLIGHT_ROOT` can set the root when no `--target-root` is passed. | Codex, not graded | | Not changed, for the same reason. |
| The `[added]` check runs only when the issue's criteria could be fetched. | Codex, not graded | | Not changed, for the same reason. |

Claude approved and found nothing. It states that it did not open the code that builds the temporary worktree.

The two scripted checks are throwaway. Their scripts were never in the repository, and nothing was added to the test suite. Their results are two records in `TESTS-RESULTS/2026-12-05+GH-1851/skill-fix/provenance.jsonl`.

## Rounds on this PR

| Round | When | Reviewer | Scope | Verdict | What followed |
|---|---|---|---|---|---|
| 1 | 2026-12-05 | Codex, `gpt-6.2-astra`, low | the eight edits | request changes | Applied |
| 2 | 2026-12-05 | Codex, `gpt-6.2-astra`, medium where low was asked | the eight edits | request changes | Applied. The branch was rebuilt |
| 3 | 2026-12-05 | Codex, `gpt-6.2-astra`, low | the eight edits | request changes | Applied. Not reviewed again: three rounds was the cap |
| 4 | 2026-12-06 | Codex, `gpt-6.2-sol`, low. Claude, `claude-sonnet-5-5`, low | the eight edits at `df2aad498` | split: request changes, and approve after partial checking | Six passages repaired in `24bee6610`. One policy question left to the operator |
| 5 | 2026-12-06 | Codex, `gpt-6.2-sol`, low. Claude, `claude-sonnet-5-5`, low | only the six passages from round 4 | split: request changes with two critical and two should, and approve with no findings | Two critical sentences corrected in `d21308bf9`. The rest is recorded above and not changed |

Five rounds. No reviewer approved the text as it stands: every approval in the record covers an earlier text, and every later edit was checked by the author alone.

**The operator's decision, 2026-12-06.** After round 5 the operator ended the QA rounds and approved the PR by manual override, and asked for it to be marked so. The operator's words, in the session: "stop with all other QA rounds, document how many rounds of PRs and then mark this PR as manually overriden operator approval."

**A third push attempt.** A task label allows two push attempts, and this one had used both before the round-5 corrections were pushed. The operator granted one more in the session on 2026-12-06: "one more push attempt". It was booked with the attempt cap raised to three for that one booking, and with no bypass.

**Left for the operator, from round 4.** Should a prepare-only run write ledger rows? The skill does, and the #1851 run wrote 18. That is a policy choice, and it is not changed.

## What the reviews did not change

Auto-fire, gates, approvals, landing authority, and what a lane may write are as they were. The two reviewers of the rounds checked, and so did Codex in both one-shot consults.
