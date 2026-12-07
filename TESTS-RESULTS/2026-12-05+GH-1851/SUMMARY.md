# GH-1851: prepare-only `/10days` sweep, 2026-12-05

Run record for issue #1851. A `/10days` sweep of this repository in `remediate` mode: Step 4
preparation, then stop before execution. The run's own log is the comment thread on #1851.

## Result

| | |
|---|---|
| Base | `development` at `85b517e965002bab422dd7e95579fedb06564024`, where the preparation was made |
| Refreshed against | `development` at `819e32481ff8d42cb1a16955daafdb1fe8409bb2`, 28 commits later, merged into the preparation branch before publication. The two ledger files conflicted and were resolved with `utils/releases-merge-resolve.sh`. |
| Window | 84 open issues updated in the last 10 days |
| Verdicts | `INCLUDE` 32, `EXCLUDE` 36, `HELD` 9, `HAS-PR` 7. One per issue, each with evidence. |
| Selected | 23, after the parent adjudicated the evaluator verdicts |
| Prepared and passing a preflight dry-run | 20: 18 new captures in `PROJECT/1-INBOX`, one contract refreshed in the existing GH-1803 doc, one existing capture (GH-1665) rechecked and reused |
| Held for an operator decision | 3: #1697, #1687, #1760 |
| Ledger | 18 new rows in `Queue / parked intake`, every one `ratings_provisional: true`. No existing rating changed. Each capture names its row by id; the row numbers moved when `development` was merged in. |
| Independent review | Three rounds, each request changes. Round 1: Codex. Rounds 2 and 3: Codex and Agy, both a different model family from the author. Round 3 confirmed every round-2 blocker resolved. Its further findings are applied in the fourth commit, **which was not re-reviewed**: three rounds is the cap. The merge of `development` and the evidence commit after it have no independent review either. Per-finding dispositions: `relay-system/2026-12-05/gh1851-10days-prepare/qa-dispositions.md`. |
| Builder lanes run | 0. No marathon fired. No issue closed. Nothing pushed to `development`. |

No capture was written to `2-WORKING`. PDDA reserves that folder for work that has started, and this
run starts nothing. `/10days` Step 4 says `2-WORKING`; the run followed PDDA and recorded the conflict.

## The 20 prepared items

| Issue | Ledger selection | Rated (pri/sev/appeal/effort) | Acceptance | Fix probes, each read "bug present" at the base and at the tip | Paths preflight adds to the builder lane | Preflight |
|---|---|---|---|---|---|---|
| #1623 | `rmi-01M94HG51PFJA15GMGJ8J3JAP1` | 50/55/50/85 | derived (5) | 1 required receipt | 2 | exit 0 |
| #1630 | `rmi-01M94J4KZTV0AR05DKD2QXBSJE` | 45/35/50/80 | derived (3) | 1 behavioral probe, 3 required receipts | 2 | exit 0 |
| #1631 | `rmi-01M94HTTEAGT95DB7HSX117GRA` | 45/50/50/75 | derived (4) | 2 required receipts | 54 | exit 0 |
| #1665 | existing row | 68/62/50/94 | copied (3) | 1 behavioral probe | 12 | reused; one section added |
| #1686 | `rmi-01M94J7TF6REP1H8N86J6TVYT8` | 40/45/50/70 | copied (3) | 2 required receipts | 2 | exit 0 |
| #1723 | `rmi-01M94J38QN1JKPB7TGMQ8RNYVP` | 55/60/50/65 | derived (4) | 1 bug marker, 1 required receipt | 18 | exit 0 |
| #1732 | `rmi-01M94J4DQEJFMBHVQ29EK62BA4` | 30/30/50/60 | derived (5) | 3 required receipts | 1 | exit 0 |
| #1754 | `rmi-01M94HQHQA1N3ZNDWQCYGADA83` | 50/45/50/90 | derived (5) | 1 bug marker, 2 required receipts | 2 | exit 0 |
| #1763 | `rmi-01M94HZDKQ1WQ82TGWND749SPT` | 50/40/50/90 | derived (5) | 2 required receipts | 0 | exit 0 |
| #1771 | `rmi-01M94J6S70NX24K1X7J5JWA5NT` | 40/40/50/70 | copied (1 carried, 1 added, 1 declared dropped) | 3 required receipts | 0 | exit 0 |
| #1776 | `rmi-01M94H0KNN2775N7DNRCY1RNR3` | 65/60/50/80 | derived (4) | 1 bug marker, 3 required receipts | 2 | exit 0 |
| #1789 | `rmi-01M94HTFGS3EG0QHZ827A520VV` | 45/40/50/75 | derived (6) | 2 wordings, 2 required receipts | 12 | exit 0 |
| #1794 | `rmi-01M94HZJR43K4NPA83GE1A8JPM` | 30/30/50/95 | derived (5) | 2 bug markers, 2 required receipts | 0 | exit 0 |
| #1799 | `rmi-01M94H3QEQ9E48BEWT4HQ3FB7V` | 50/55/50/90 | derived (4) | 2 required receipts | 2 | exit 0 |
| #1803 | existing row | 60/40/50/85 | no section in the issue | 2 required receipts | 2 | contract refreshed in the existing doc |
| #1806 | `rmi-01M94HZR5R9FCH5V0H9X1Y4360` | 45/40/50/85 | derived (8) | 1 behavioral probe, 6 bug markers, 1 required receipt | 0 | exit 0 |
| #1818 | `rmi-01M94GVWSK45YNM8H7TSW3EP66` | 45/45/50/95 | derived (3) | 2 bug markers, 1 required receipt | 0 | exit 0 |
| #1820 | `rmi-01M94HB0VW3MSCX6K3SP9F51EQ` | 50/60/50/90 | derived (4) | 1 bug marker, 1 required receipt | 0 | exit 0 |
| #1834 | `rmi-01M94HTNB6M3Y809XWG9FT1SGC` | 55/35/50/85 | copied (5) | 1 behavioral probe, 2 bug markers | 20 | exit 0 |
| #1846 | `rmi-01M94J3HS7F5N6D1WW53FYZ3Q9` | 40/15/50/95 | derived (3) | 1 behavioral probe, 2 bug markers, 1 required receipt | 0 | exit 0 |

How to read two of the columns:

- **Fix probes** are what preflight reads at the contract's `target.ref`, in a temporary worktree at
  that commit and never in the checkout. Every one reads "bug present" at the base and at
  `development`'s tip, `819e32481`. A
  **bug marker** is the defective text. It reads fixed when that text is gone, however the fix is
  written. A **behavioral probe** runs the behavior and passes only when the behavior is right. A
  **required receipt** is a file the lane must produce; preflight cannot read the item as landed
  without it. **Wording** means the probe reads fixed only when chosen words appear, so it can reject
  a correct fix that uses other words. One contract still carries two, #1789; its issue defines that
  label and token.
- **Paths preflight adds** are test and helper files preflight infers and hands to the builder lane
  on top of the declared artifacts. They are not approved. Each capture lists its own set under
  "Effective writable scope", and `effective-scope.tsv` has all 20. Scheduling must use these effective
  paths, not the declared ones alone.

"Copied" means the acceptance block was taken from the issue by preflight's own extractor and read
back equal. "Derived" means the issue has no acceptance section preflight can read, so the criteria
were derived from its ask and are marked in the capture as needing confirmation before execution.
That is 15 of the 18 new captures. All ratings are proposals under the rating policy (appeal 50 unless
the operator stated a preference) and stay provisional until the operator confirms them.

## Held: 3 items need an operator decision before any capture

| Issue | The decision |
|---|---|
| #1697 | Which rewrite-evidence mechanism covers the direct fast-forward push path. `begin()` must stay local-only under GH-1453. |
| #1687 | Document the per-lane capture mode, or support it. And whether the readiness label is required or waived. |
| #1760 | Item 2 is an either/or: preserve ledger order in `build_queue.py`, or document the rule. Item 3 already looks satisfied and is verify-and-report only. |

## Independent review, rounds 1 and 2

Both rounds asked for changes. Each reviewer read every probe in the changed contracts and the
live text of the issues. What each round found, and what changed. Round 3 has its own table below:

**Round 1 (Codex), 8 findings.**

| Finding | Severity | What changed |
|---|---|---|
| GH-1806 would reject its own fix: probes that stay "unfixed" after the links are repaired, and one edit the issue keeps out of scope | blocker | Those probes are gone. Both addenda are carried. The dead ledger row is resolved by issue number at use time. |
| Nine probes detect the fix's wording, not the defect | should fix | Removed. GH-1623, GH-1834 and GH-1846 test behavior instead. The rest require a witness receipt. |
| GH-1776 omitted a test file its checklist must update; four contracts required receipts they did not declare | blocker | Declared, each with one owner. |
| Derived acceptance dropped options the issue allows (GH-1754, GH-1776, GH-1806) | should fix | Each contract now carries one route and says so. The other route needs a refreshed contract. |
| Preflight widens the builder's writable scope beyond the declared artifacts | blocker | Recorded in every capture, not fixed. Open for a decision; see below. |
| Five gates pass while the defect remains | blocker | Each requires a witness receipt. GH-1794's gate tries the checkbox regexes on real samples. GH-1846 tests the 15/16 boundary. |
| GH-1771's hosted trial needed authorization | should fix | See round 2. |
| Closing-keyword phrases in the evidence | note | The four quoted in the verdict file are paraphrased. Three remain, quoted in the round-1 review receipt. |

**Round 2 (Codex and Agy), on the second commit.**

| Finding | Severity | What changed |
|---|---|---|
| GH-1771's hold on the hosted leg sat in the Phase 1 plan, which the builder never sees. Preflight inlines only the acceptance block | blocker, both | The hold is an added acceptance criterion with a declared reason. Preflight reconciles it and inlines two criteria. `goal`, the status row and the contract criteria say the same. Done requires a witnessed hosted result or the operator's recorded acceptance of the local-only result. |
| GH-1794's new gate read one assignment line in one quote style, so a correct fix written another way failed it. Phase 1 had not been updated | blocker, both | The gate finds the checkbox regexes through the Python AST, in either quote style and across lines, and tries them on plus, dash, star and a non-task sample. The replay, which runs the real classifier, is the required witness. Phase 1 says the gate alone is not proof. |
| GH-1631's witness could end in FAIL and still count as done | blocker | The log must end in PASS. A FAIL or a missing log means not done. |
| GH-1754 and GH-1776 carried the issue's alternative in one sentence while every other line required the other route | blocker | Each carries one route, in the acceptance list, the contract criteria and the plan. |
| Three captures asked for a plain-text `RESULT: PASS` line inside `provenance.jsonl`, which is JSON Lines | should fix | Those receipts take a JSON record with a `result` field. |
| Four captures required receipts they did not declare (#1723, #1763, #1789, #1799) | should fix | Declared, with one owner each. |
| GH-1754's lane was widened to a governed `SKILL.md` | should fix | Removed. The edit must be line-count-neutral, or the lane stops for a refresh. |
| Six of the seven retained wording probes could reject a correct fix | should fix | Removed from #1630, #1723, #1763, #1799, #1818 and #1820. Each gained a required witness receipt. #1789 keeps its two: its issue defines that label and token. |
| The new probes had weaknesses: GH-1623 failed a fix that found another interpreter, GH-1834 accepted a broken `../` link, GH-1846 swallowed unrelated errors, GH-1806's link probes matched labels | should fix | Each rewritten. GH-1806 and GH-1630 resolve links and a status table instead of matching text. |
| GH-1665 and GH-1803 are not marked `ratings_provisional` | note | Flagged below. Not changed. |

**Round 3 (Codex and Agy), on the third commit.** Both confirmed that every round-2 blocker is
resolved, that all 34 declared receipts have one owner, and that no capture puts a plain-text line
inside a JSONL file. Both still asked for changes:

| Finding | Severity | What changed in the fourth commit |
|---|---|---|
| GH-1630: a deadline marker I added matches a loop-top check that any correct fix keeps, so it could never read as done | blocker, both | Removed. The defect is an omission; the red-then-green control in the receipts is its proof. |
| GH-1630: the status-table probe read any failure as fixed | should fix | It reads fixed only after verifying a two-row table with equal cell counts. A missing file, a moved heading or prose all read as not fixed. |
| GH-1771: the status row and two plan lines still said "in the same PR" and let authorization alone count as done | blocker | Rewritten. The lane commits the receipts on its own branch and stops. The plan repeats the completion rule: a witnessed hosted result or your recorded acceptance of the local-only result. |
| GH-1794: the gate could pass on an unused literal and reject a fix written `[Xx]` | blocker | It now reads only the regexes the code hands to `re.findall`, selects them by behaviour, and tries four samples plus a negative. |
| GH-1623: the probe inferred a pytest run from loose output text | should fix | Removed. The receipt and the gate carry the proof. |
| GH-1806, GH-1834: the link probes could answer wrongly | should fix | GH-1806 follows the two links the issue names. GH-1834 counts only links used in the Flywheel section and resolves reference definitions document-wide. |
| GH-1846: an unrelated refusal could read as the limit | should fix | One sixteen-target snapshot, and the same snapshot without its sixteenth target. |
| GH-1754: the acceptance promised the literal documented command | should fix | The invocation is stated consistently: run from where the harness is installed, with `--repo-root .` the behavior under test. |
| GH-1776: a marker on the timeout constant would reject a fix that takes the timeout from policy | note | Removed. The witness covers it. |
| Stale plan lines in GH-1763 and GH-1820; a research pointer still wrong in GH-1732 | should fix | Corrected. No capture cites a receipt under the wrong folder now. |

The Claude reviewer gave no verdict in round 1, twice. The first attempt was killed at the consult's
idle threshold. The second, with that limit off, stopped at `error_max_budget_usd`: 0.61 USD against
the 0.50 cap the consult passes from `CLAUDE_MAX_BUDGET` (`utils/py/consult.py`). The cap is a spend
setting on the operator's account and was not raised.

## Where the parent changed a researcher's first draft

An evaluator's verdict and a researcher's proposal are evidence. The parent owns each capture. The
audit refused seven first drafts and preflight refused two more; ten of the 22 proposals needed an edit.

| Issue | What changed, and why |
|---|---|
| #1754 | The gate began with the word "manual". Preflight refused it with exit 5. The gate is now the registered suite that stages this file. The vendored-target run is a required witness receipt. |
| #1820 | The gate held a `<clone>` placeholder. It is now a command that runs under a temp path containing a space. |
| #1631 | `validate.sh` is the gate itself, so it moved to the orchestrator-only lane. |
| #1803 | New receipts were not declared as new. The contract was appended to the existing doc for the remaining scope only. The doc's status row still said a PR was pending; it now says PR #1805 merged. |
| #1763 | A lane entry that is not an artifact was removed. |
| #1794 | The gate was prose with placeholders. After the review it reads the two checkbox regexes from the file and applies them to plus-bullet samples. The replay is the required witness. |
| #1771 | The proposal had no artifact list and its gate called a shell script through python. Both fixed. The issue's second criterion is declared as dropped with its reason. |
| #1732 | The artifact list held only the receipts and not the six test files. The gate began with a shell assignment, which preflight cannot read. The gate is now `bash validate.sh`. One checklist line was added: a leaker outside the list stops the lane for a contract refresh. |
| #1630 | Two new receipts were not declared as new. |
| #1686 | Two lane entries that are not artifacts were removed. |

## Pairs that share a file

These must not run in the same wave. `overlaps.json` has both lists.

Declared artifacts, 5 pairs:

- #1686 and #1732 share `test/marathon-closeout.sh`.
- #1776 and #1803 share the merge-cleanup `SKILL.md` and `merge_cleanup.py`.
- #1776 and #1818 share `batch_record.py` and `test/gh436-merge-cleanup.py`.
- #1776 and #1820 share `test/gh436-merge-cleanup.py`.
- #1818 and #1820 share `test/gh436-merge-cleanup.py`.

A further 53 pairs collide only through paths preflight infers. Almost all of them share
`test/_setup.sh`. Two examples of a different kind: GH-1834 and GH-1732 would both be able to write
`test/relay-turn-timeout.sh`, and GH-1631 and GH-1686 `test/gh544-pre-push-gate.sh`.

Open PR #1824 also edits the merge-cleanup `SKILL.md`, which #1776 and #1803 touch.

## Checks

- Preflight dry-run: 20 of 20 exit 0, taken again after each revision, and once more after the merge,
  at `development`'s tip `819e32481`: every probe reads "bug present" there. Each dry-run records the
  commit it evaluated (`freshness.evaluated_ref_commit`). GH-1771's acceptance reads `match` with two
  deviations declared. Outputs in `preflight/`.
- Ledger: `releases_app.py check` is clean. The 11 warnings were all present at baseline.
- Document checks: `frontmatter`, `status-table`, `hardcoded-paths` and `roadmap-coverage` each report
  `errors=0`. The full document gate, `pdda.sh run`, reports no errors.
- Clone identity: the same before and after (`identity-before.txt`, `identity-after.txt`), and re-read at the
  final head with the same recipe (`identity-at-head.txt`): the same setting as in the operator's
  checkout, and one author and committer identity on all six commits.
- Red controls: sixteen, in `red-controls.txt`. RC6 to RC10 cover the first revision, RC11 to RC13 the
  second, RC14 and RC15 the third. RC14 runs twenty-seven probe and gate cases: each fails on the
  base and passes on a patched throwaway copy, and the counterexamples the reviewers described are each
  answered. RC15 shows the audit refusing a wording probe. RC16 runs all 20 dry-runs at `development`'s
  tip and finds the 75 artifact and probe-target paths the contracts name identical on this branch and
  at that tip.
- Scans: no home path or account identifier in the files this change adds. The ledger SQL carries six
  old strings that predate the run. No closing-keyword phrase originates in this change: the four
  quoted in the verdict file were paraphrased, and the three in the round-1 review receipt are the
  reviewer's own quotation of them.

## What this evidence does not show

- It does not show that any of these items is buildable as contracted. No builder lane ran. The
  contracts are auto-drafted and each one says its artifacts and lanes are not yet operator-verified.
- It does not show the 15 derived acceptance lists are what the operator wants. They are proposals.
- **Preflight widens the builder's writable scope.** Across the 20 contracts preflight adds 131
  inferred test and helper paths to the builder lane, on top of 81 declared artifact paths. The most
  are on GH-1631 (54), GH-1834 (20), GH-1723 (18), GH-1665 (12) and GH-1789 (12). This is existing
  harness behavior (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`, GH-55 and GH-137).
  This change records it and does not restrict it. Before any lane fires from these contracts, one
  decision is needed: trim each lane to its reviewed list, or accept the inference. Until then,
  scheduling has to use the effective paths, because 53 pairs of captures collide only through them.
- **GH-1665 and GH-1803 are not shielded from automatic pickup.** The 18 new captures carry
  `ratings_provisional: true`. Those two existing docs do not. They need the same decision before any
  lane fires, and they were not changed here.
- A required receipt shows that a file exists, not that the witness passed. Closeout has to read it.
  Each capture says what a passing receipt looks like.
- **The fourth commit was not re-reviewed.** Round 3's findings are applied and verified by preflight
  and by RC14, but no independent reviewer has read that commit. Three review rounds is the cap. The
  merge of `development` and the evidence commit that follows it are not reviewed either.
- **Where a probe is read matters.** The dry-runs cited for the first three revisions were taken while
  this clone's local `development` was still the base, 28 commits behind the remote, so they describe
  the base only. Preflight evaluates at the local `target.ref` and reports the commit in
  `freshness.evaluated_ref_commit`. The final dry-runs were taken with that branch at the tip.
- Each capture's PRS section cites its ledger row by id (`rmi-...`). If the ledger is replayed when
  these land, that id may be re-minted. Find the row by its issue number before relying on the id.
- Most contracts have no probe that runs the behavior. Five carry one (GH-1630, GH-1665, GH-1806,
  GH-1834, GH-1846) and GH-1794 has a gate that tries the regexes. For the other fourteen the proof is
  the gate plus the required receipt.
- One contract keeps a wording probe: #1789. Its issue defines that label and token. The probe shows
  presence only, not placement.
- The behavioral probes and the GH-1794 gate were seen to fail on the base and pass on patched
  throwaway copies. They have not been seen against a real lane's fix. The GH-1794 gate does not run the
  classifier; the replay does, and it is that item's required witness.
- GH-1771's hosted leg is pending the operator's authorization and is not part of what a lane may do.
- #1803's remaining scope is an audit for a backlog that had 41 entries on 2026-12-03 and none on
  2026-12-05. Whether it is still wanted is an operator decision, recorded in that doc's status row.

## Incidental finding, not from this run

`releases.db` and `releases.sql` on `development` already carry eight home-directory paths, in old
queue failure reasons from 2026-11-04. They were there before this run and are unchanged by it.

## Files

- `provenance.jsonl`: one record per check, with the command and its result.
- `step1-window.jsonl`: the 84 issues in the window.
- `step3-verdicts.jsonl`: the 84 evaluator verdicts with evidence, before the parent's adjudication.
- `selection-note.md`: the selected set and every adjudication, with its reason.
- `research/GH-*.md`: 22 research receipts.
- `preflight/GH-*.dry.json`: 20 preflight dry-run outputs, taken at `development`'s tip `819e32481`
  after the merge.
- `effective-scope.tsv`: per capture, the declared writable paths and the ones preflight adds.
- `overlaps.json`: pairs that share a declared artifact, and pairs that collide only through inferred paths.
- `prepare/GH-*.pickup.txt`: the ledger pickup outputs.
- `red-controls.txt`: the sixteen controls.
- `relay-system/2026-12-05/gh1851-10days-prepare/`: the three review rounds and their dispositions.
- `PARKED/2026-12-05-gh1851-prepare-sweep.md`: findings outside this run, parked for triage.
