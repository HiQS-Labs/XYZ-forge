# GH-1851: prepare-only `/10days` sweep, 2026-12-05

Run record for issue #1851. A `/10days` sweep of this repository in `remediate` mode: Step 4
preparation, then stop before execution. The run's own log is the comment thread on #1851.

## Result

| | |
|---|---|
| Base | `development` at `85b517e965002bab422dd7e95579fedb06564024` |
| Window | 84 open issues updated in the last 10 days |
| Verdicts | `INCLUDE` 32, `EXCLUDE` 36, `HELD` 9, `HAS-PR` 7. One per issue, each with evidence. |
| Selected | 23, after the parent adjudicated the evaluator verdicts |
| Prepared and passing a preflight dry-run | 20: 18 new captures in `PROJECT/1-INBOX`, one contract refreshed in the existing GH-1803 doc, one existing capture (GH-1665) rechecked and reused |
| Held for an operator decision | 3: #1697, #1687, #1760 |
| Ledger | 18 new rows in `Queue / parked intake`, every one `ratings_provisional: true`. Rows 612 to 630. No existing rating changed. |
| Independent review | Round 1 on the first commit (Codex, a different model family from the author): request changes, 8 findings. All eight are addressed in this change. Dispositions: `relay-system/2026-12-05/gh1851-10days-prepare/qa-dispositions.md`. |
| Builder lanes run | 0. No marathon fired. No issue closed. Nothing pushed to `development`. |

No capture was written to `2-WORKING`. PDDA reserves that folder for work that has started, and this
run starts nothing. `/10days` Step 4 says `2-WORKING`; the run followed PDDA and recorded the conflict.

## The 20 prepared items

| Issue | Ledger selection | Rated (pri/sev/appeal/effort) | Acceptance | Fix probes read on the base | Paths preflight adds to the builder lane | Preflight |
|---|---|---|---|---|---|---|
| #1623 | `rmi-01M94HG51PFJA15GMGJ8J3JAP1` | 50/55/50/85 | derived (5) | 1 behavioral probe, 1 required receipt | 2 | exit 0 |
| #1630 | `rmi-01M94J4KZTV0AR05DKD2QXBSJE` | 45/35/50/80 | derived (3) | 2 behavioral probes, 1 wording, 2 required receipts | 2 | exit 0 |
| #1631 | `rmi-01M94HTTEAGT95DB7HSX117GRA` | 45/50/50/75 | derived (4) | 2 required receipts | 54 | exit 0 |
| #1665 | existing row | 68/62/50/94 | copied (3) | 1 behavioral probe | 12 | reused; one section added |
| #1686 | `rmi-01M94J7TF6REP1H8N86J6TVYT8` | 40/45/50/70 | copied (3) | 2 required receipts | 2 | exit 0 |
| #1723 | `rmi-01M94J38QN1JKPB7TGMQ8RNYVP` | 55/60/50/65 | derived (4) | 1 bug marker, 1 wording | 18 | exit 0 |
| #1732 | `rmi-01M94J4DQEJFMBHVQ29EK62BA4` | 30/30/50/60 | derived (5) | 3 required receipts | 1 | exit 0 |
| #1754 | `rmi-01M94HQHQA1N3ZNDWQCYGADA83` | 50/45/50/90 | derived (5) | 1 bug marker, 2 required receipts | 2 | exit 0 |
| #1763 | `rmi-01M94HZDKQ1WQ82TGWND749SPT` | 50/40/50/90 | derived (5) | 2 wording | 0 | exit 0 |
| #1771 | `rmi-01M94J6S70NX24K1X7J5JWA5NT` | 40/40/50/70 | copied (1 carried, 1 declared dropped) | 3 required receipts | 0 | exit 0 |
| #1776 | `rmi-01M94H0KNN2775N7DNRCY1RNR3` | 65/60/50/80 | derived (4) | 2 bug markers, 2 required receipts | 2 | exit 0 |
| #1789 | `rmi-01M94HTFGS3EG0QHZ827A520VV` | 45/40/50/75 | derived (6) | 2 wording | 12 | exit 0 |
| #1794 | `rmi-01M94HZJR43K4NPA83GE1A8JPM` | 30/30/50/95 | derived (5) | 2 bug markers, 2 required receipts | 0 | exit 0 |
| #1799 | `rmi-01M94H3QEQ9E48BEWT4HQ3FB7V` | 50/55/50/90 | derived (4) | 1 wording | 2 | exit 0 |
| #1803 | existing row | 60/40/50/85 | no section in the issue | 2 required receipts | 2 | contract refreshed in the existing doc |
| #1806 | `rmi-01M94HZR5R9FCH5V0H9X1Y4360` | 45/40/50/85 | derived (8) | 8 bug markers, 1 required receipt | 0 | exit 0 |
| #1818 | `rmi-01M94GVWSK45YNM8H7TSW3EP66` | 45/45/50/95 | derived (3) | 2 bug markers, 1 wording | 0 | exit 0 |
| #1820 | `rmi-01M94HB0VW3MSCX6K3SP9F51EQ` | 50/60/50/90 | derived (4) | 1 bug marker, 1 wording | 0 | exit 0 |
| #1834 | `rmi-01M94HTNB6M3Y809XWG9FT1SGC` | 55/35/50/85 | copied (5) | 1 behavioral probe, 2 bug markers | 20 | exit 0 |
| #1846 | `rmi-01M94J3HS7F5N6D1WW53FYZ3Q9` | 40/15/50/95 | derived (3) | 1 behavioral probe, 2 bug markers, 1 required receipt | 0 | exit 0 |

How to read two of the columns:

- **Fix probes** are what preflight reads on the base commit; every one reads "bug present" there. A
  **bug marker** is the defective text. It reads fixed when that text is gone, however the fix is
  written. A **behavioral probe** runs the behavior and passes only when the behavior is right. A
  **required receipt** is a file the lane must produce; preflight cannot read the item as landed
  without it. **Wording** means the probe reads fixed only when chosen words appear, so it can reject
  a correct fix that uses other words. Seven contracts still carry one or two; see "What this
  evidence does not show".
- **Paths preflight adds** are test and helper files preflight infers and hands to the builder lane
  on top of the declared artifacts. They are not approved. Each capture lists its own set under
  "Effective writable scope", and `effective-scope.tsv` has all 20.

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

## Independent review, round 1

The reviewer read every probe in the 19 changed contracts and the live text of eight issues. Its
verdict was request changes. What each finding changed:

| Finding | Severity | What changed |
|---|---|---|
| GH-1806 would reject its own fix: two probes stay "unfixed" after the links are fixed, and one edits a doc the issue keeps out of scope | blocker | The three probes are gone. Both addenda are carried. The dead ledger row is resolved by issue number at use time, not replaced with another literal. |
| Nine probes detect the fix's wording, not the defect | should fix | Removed. Three contracts gained a behavioral probe (GH-1623, GH-1834, GH-1846). The rest require a witness receipt. |
| GH-1776 omitted a test file its checklist must update; four contracts required receipts they did not declare | blocker | `test/gh436-merge-cleanup.py` is declared with the builder lane as owner. GH-1623, GH-1686, GH-1806 and GH-1846 declare their receipts, each with one owner. |
| Derived acceptance dropped options the issue allows | should fix | GH-1754 keeps the issue's "or document" option. GH-1776 keeps the batch-targeted option. GH-1806 carries both addenda. |
| Preflight widens the builder's writable scope beyond the declared artifacts | blocker | Recorded, not fixed. Every capture now lists the added paths. This needs a decision; see below. |
| Five gates pass while the defect remains (GH-1631, GH-1732, GH-1754, GH-1794, GH-1846) | blocker | Each now requires a witness receipt beside the gate. GH-1794's gate tests the checkbox regexes on plus-bullet samples instead of counting characters. GH-1846 gained the boundary probe. |
| GH-1771's hosted trial needed authorization | should fix | The capture grants none. It requires the operator's explicit, per-run authorization naming the disposable remote before any push, PR or merge. Without it the hosted leg is recorded as pending and the item is not reported done. |
| Closing-keyword phrases in the evidence | note | The four quoted in the verdict file are paraphrased. Three remain, quoted verbatim inside the committed review receipt that reports them. |

The Claude reviewer gave no verdict on the same commit, twice. The first attempt was killed at the
consult's idle threshold. The second, with that limit off, stopped at `error_max_budget_usd`: 0.61 USD
against the 0.50 cap the consult passes from `CLAUDE_MAX_BUDGET` (`utils/py/consult.py`). The cap is
a spend setting on the operator's account and was not raised.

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

These must not run in the same wave. The list is computed from the declared artifacts
(`overlaps.json`).

- #1686 and #1732 share `test/marathon-closeout.sh`.
- #1754 and #1763 share `skills/1-hourly/kickstart/SKILL.md`.
- #1776 and #1803 share the merge-cleanup `SKILL.md` and `merge_cleanup.py`.
- #1776 and #1818 share `batch_record.py` and `test/gh436-merge-cleanup.py`.
- #1776 and #1820 share `test/gh436-merge-cleanup.py`.
- #1818 and #1820 share `test/gh436-merge-cleanup.py`.

Open PR #1824 also edits the merge-cleanup `SKILL.md`, which #1776 and #1803 touch.

## Checks

- Preflight dry-run: 20 of 20 exit 0, taken again after the review revision. Every probe reads "bug
  present" on the base. Outputs in `preflight/`.
- Ledger: `releases_app.py check` is clean. The 11 warnings were all present at baseline.
- Document checks: `frontmatter`, `status-table`, `hardcoded-paths` and `roadmap-coverage` each report `errors=0`.
- Clone identity: the same before and after (`identity-before.txt`, `identity-after.txt`).
- Red controls: ten, in `red-controls.txt`. RC6 to RC10 cover the revision. The three behavioral
  probes and the new gate each fail on the base and pass on a patched throwaway copy of the file. The
  link probe passes in a fixture where every named link resolves. The audit refuses the three
  wording-pinned probes it accepted the first time.
- Scans: no home path or account identifier in the files this change adds. The ledger SQL carries six
  old strings that predate the run. No closing-keyword phrase originates in this change: the four
  quoted in the verdict file were paraphrased, and the three in the review receipt are the reviewer's
  own quotation of them.

## What this evidence does not show

- It does not show that any of these items is buildable as contracted. No builder lane ran. The
  contracts are auto-drafted and each one says its artifacts and lanes are not yet operator-verified.
- It does not show the 15 derived acceptance lists are what the operator wants. They are proposals.
- **Preflight widens the builder's writable scope.** Across the 20 contracts preflight adds 131
  inferred test and helper paths to the builder lane, on top of 71 declared artifact paths. The most
  are on GH-1631 (54), GH-1834 (20), GH-1723 (18), GH-1665 (12) and GH-1789 (12). This is existing
  harness behavior (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`, GH-55 and GH-137).
  This change records it and does not restrict it. Before any lane fires from these contracts, one
  decision is needed: trim each lane to its reviewed list, or accept the inference.
- A required receipt shows that a file exists, not that the witness passed. Closeout has to read it.
  Each capture says the receipt ends with `RESULT: PASS`, or the item is not done.
- Seven contracts keep a wording probe: #1630, #1723, #1763, #1789, #1799, #1818 and #1820. In each
  the wording is the deliverable or a name the issue itself uses, and the review did not flag them.
  They can still reject a correct fix that uses different words.
- The behavioral probes were seen to fail on the base and pass on a patched throwaway copy. They
  have not been seen against a real lane's fix.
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
- `preflight/GH-*.dry.json`: 20 preflight dry-run outputs, taken after the revision.
- `effective-scope.tsv`: per capture, the declared writable paths and the ones preflight adds.
- `overlaps.json`: pairs of captures that share a declared artifact.
- `prepare/GH-*.pickup.txt`: the ledger pickup outputs.
- `red-controls.txt`: the ten controls.
- `relay-system/2026-12-05/gh1851-10days-prepare/`: the independent reviews and their dispositions.
