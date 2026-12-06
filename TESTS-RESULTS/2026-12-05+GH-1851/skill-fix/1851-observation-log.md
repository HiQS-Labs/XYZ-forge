# The #1851 observation log as it stood when the skill fix was written

Three comments on HiQS-Labs/XYZ-forge#1851, copied verbatim on 2026-12-06 (UTC). Comment 7452131906 is the Step 8 report; comment 7453270322, the correction that added observations 9 to 13, followed and is summarized in the commit message. This is the log the eight edits in skills/3-weekly/10days/SKILL.md answer.

=== comment 7449366499 at 2026-12-06T01:40:52Z (1718 chars)
**Steps 0 to 2 done (2026-12-05, 17:33 PST). Mode: `remediate`, prepare-only.** Posted by the orchestrator session. Refs #1851.

| Step | Result |
|---|---|
| 0 | Two full clones at `development` `85b517e965`: a harness clone and a disposable sweep clone. Push hooks are installed in the sweep clone. |
| 1 | 84 open issues updated in the last 10 days. |
| 2 | 69 have no capture doc. 14 have a ledger row, all rated, none with an operator override. |

## What the front of the chain looks like so far

1. **The skill names a command that no longer exists.** Step 2 says `releases roadmap show <N>`. The CLI has no `show` subcommand. It exited 2 on all 84 issues. I took the same facts from `roadmap list --json`.
2. **Filing an issue does not put it in the ledger.** 70 of these 84 recent issues have no ledger row. Someone or some LLM carries that step by hand.
3. **Most issues carry nothing a builder can be checked against.** 70 of 84 have no acceptance section that preflight's checker can read.
4. **Two skills disagree on where a prepared capture lives.** `/10days` Step 4 writes to `2-WORKING`. PDDA reserves `2-WORKING` for work that has started and keeps a prepared capture in `1-INBOX`. This run prepares and starts nothing, so it writes to `1-INBOX`.
5. **The harness locator resolves to the operator's primary checkout** when it is run from the default directory. This run sets `XYZ_HARNESS` to its own clone for every harness command.

## Step 3, running

Six read-only evaluators, 14 issues each, one verdict per issue: `INCLUDE`, `HAS-PR`, `HELD` or `EXCLUDE`, each with evidence. Nothing is closed. Duplicates and already-delivered issues will be listed with their evidence when the verdicts are in.


=== comment 7449478576 at 2026-12-06T01:49:56Z (3437 chars)
**Step 3 done and the selection is made (2026-12-05, 17:55 PST).** Posted by the orchestrator session. Refs #1851.

## 84 issues, one verdict each

| Decision by the evaluators | Count |
|---|---|
| `INCLUDE` | 32 |
| `EXCLUDE` | 36 |
| `HELD` | 9 |
| `HAS-PR` | 7 |

An evaluator's `INCLUDE` is provisional eligibility. I then adjudicated as the parent. **23 items are selected for preparation.** Ten evaluator verdicts changed, each with its reason in the selection note. The one that matters most: #1823 was marked "delivered" and I moved it to held, because its Part 2 is still owed.

## Selected set, by effective PRS score

#1665, #1776, #1820, #1799, #1623, #1754, #1818, #1803, #1723, #1763, #1760, #1834, #1631, #1806, #1630, #1687, #1789, #1794, #1686, #1697, #1846, #1771, #1732.

#1665 already has a prepared capture. Its preflight dry-run passed: exit 0, three of three acceptance criteria copied verbatim. It needs no new preparation.

## Delivered but still open: yours to close. Nothing was closed.

The evaluators reported a merged PR that addresses each current ask. The list is evidence for you, not a result I have verified merge by merge.

| Issue | Merged PR |
|---|---|
| #977 | #1636 |
| #1657 | four reviewed PRs, named in the run record |
| #1661 | #1674 and #1667 |
| #1664 | #1669 |
| #1700 | #1703 |
| #1751 | #1801 |
| #1777 | #1779 |
| #1812 | #1814 |
| #1821 | #1830 |
| #1838 | #1839 |
| #1843 | #1844 |

Batch and run records whose work has landed: #1103, #1610, #1611, #1640, #1645, #1655, #1658, #1659, #1695, #1711, #1717, #1740, #1749, #1774, #1804, #1807, #1819, #1845, #1847.

## Duplicates

- **In the window:** one was flagged, #1340 against #1344. I disagree with the label. #1340 is the tracker for two child issues, and it was reopened on 2026-12-03 after an accidental closure (#1785). It should stay open.
- **Outside the window:** #1810 and #1811 have the same merge-plan title an hour apart. Both are closed already. The double-fire itself is noted for #1766.

## `HAS-PR` ledger

| Issue | Open PR | State now | Handoff |
|---|---|---|---|
| #1704 | #1802 | Conflicting | `pr-minder` |
| #1769 | #1783 | Conflicting | `pr-minder` |
| #1785 | #1809 | Conflicting | `pr-minder` |
| #1815 | #1802 | Conflicting | `pr-minder` |
| #1822 | #1824 | Conflicting | `pr-minder` |
| #1828 | #1829 | Mergeable | `merge-cleanup`, with your approval at an exact head |
| #1848 | #1850 | Conflicting | `pr-minder` |

## Held

- **Waiting on an operator decision (9):** #1691, #1698, #1752, #1764, #1813, #1816, #1833, #1840, #1841.
- **Held by my adjudication (7):** #1823, #1476, #1157, #1701, #1766, #1770, #1842.
- **Not selected, boards and umbrellas (3):** #293, #1252, #1400.

## Observations added in Step 3

6. **Delivered issues stay open, and the ledger does not notice.** #1664, #1812 and #1821 each have a merged PR, and their ledger rows still read "In progress". Nothing reconciles that without a person.
7. **A separate harness clone misresolves the capture path.** A relative `--project-doc` resolves against the tool's own clone, not the swept repository. Both are at the same commit today, so nothing went wrong. This run now uses the swept clone's own copy of the tool.
8. **Five of the seven open PRs conflict with `development`** after the 2026-12-05 grouped landing.

Step 4 is running: research in waves of six, then capture, ledger pickup and a preflight dry-run for each item.


=== comment 7452131906 at 2026-12-06T05:15:04Z (4576 chars)
## Step 8 report: prepare-only run, 2026-12-05

**State: preparation done, nothing executed.** One preparation PR is open against `development` for approval at an exact head: #1860, head `2d76f517926c723aa6e006c3d90bdbd89aa69d4b`. No builder lane ran, no marathon fired, no issue is closed, and nothing was pushed to `development`.

### Result

| | |
|---|---|
| Window | 84 open issues updated in the last 10 days |
| Verdicts | `INCLUDE` 32, `EXCLUDE` 36, `HELD` 9, `HAS-PR` 7 |
| Selected | 23 |
| Prepared, preflight dry-run exit 0 | 20: 18 new captures in `PROJECT/1-INBOX`, a contract refreshed in the existing GH-1803 doc, GH-1665 reused |
| Held for a decision | 3: #1697, #1687, #1760 |
| Ledger | 18 new rows in `Queue / parked intake`, all provisional. No existing rating changed. |

### Independent review (GH-784)

- Three rounds, each request changes. Codex (OpenAI family) in all three, Agy (Google family) in rounds 2 and 3. The author session runs GLM.
- Round 3 confirmed every round-2 blocker resolved. Its further findings are applied in the fourth commit, **which was not re-reviewed**: three rounds is the cap. The merge of `development` and the two evidence commits after it have no independent review either.
- The Claude reviewer gave no verdict in round 1, twice: idle threshold, then `error_max_budget_usd` at 0.61 USD against the 0.50 consult cap. The cap was not raised.
- Receipts and per-finding dispositions: `relay-system/2026-12-05/gh1851-10days-prepare/`.

### Checks on the head

- Preflight dry-run at `development`'s tip `819e32481`: 20 of 20 exit 0, every probe reads "bug present" (RC16).
- Document gate, ledger check and four document checks: no errors. Local push gate: the documentation gate ran green on both pushes, on booked attempts, with no bypass flag.
- Hosted CI on `2d76f5179`: [run 47612016336](https://github.com/HiQS-Labs/XYZ-forge/actions/runs/47612016336), `success`. One job ran and passed: the vendored smoke gate, 10 steps, none skipped. The workflow did not run the macOS boundary or the Ubuntu canary on this event. That is the full extent of hosted checking on this PR; the full registry qualifies a promotion, not a PR.
- Evidence: `TESTS-RESULTS/2026-12-05+GH-1851/` (`SUMMARY.md`, `provenance.jsonl`, `red-controls.txt` with RC1 to RC16).

### What was learned about the chain

The first thirteen are in the earlier comments on this issue. These came out of the review and the publication.

14. **A probe type pins the repair's wording by construction.** Preflight's `grep_absent` probe reads fixed only when chosen words appear. Twelve first-draft contracts used it. They now carry bug markers, behavioral probes and required witness receipts. One contract keeps two, and its issue defines those words.
15. **Regenerating a capture drops whatever was added by hand.** A deviation section vanished on regeneration. Preflight caught it. It now lives in the spec.
16. **The Claude consult lane stops at a dollar cap on a review of this size.** 0.61 USD at 18 turns against a 0.50 default.
17. **Preflight widens the builder's writable scope.** It hands 131 inferred test and helper paths to the builder lane across these 20 contracts, on top of 81 declared. 53 pairs of captures collide only through those paths.
18. **Preflight reads a contract's probes at the local `target.ref`, not in the checkout.** With a stale local branch a dry-run describes an older tree, and says so only in `freshness.evaluated_ref_commit`. Caught at publication: the dry-runs for the first three revisions described the base. All 20 were run again at the tip before the PR was opened.

### Waiting on the operator

1. **PR #1860**: approve or reject at head `2d76f517926c723aa6e006c3d90bdbd89aa69d4b`.
2. **Before any lane fires from these contracts:** trim each builder lane to its reviewed artifact list, or accept preflight's inference (observation 17).
3. **Confirm or correct** the 15 derived acceptance lists and the 18 provisional ratings.
4. **GH-1665 and GH-1803** are not marked provisional and are not shielded from automatic pickup.
5. **GH-1771's hosted leg:** authorize it per run (naming a disposable remote), or accept the local legs as the result.
6. **Three held items:** #1697, #1687, #1760.
7. **Eleven delivered issues still open** (listed in the Step 3 comment). Closing them is the operator's act.
8. **The consult's Claude cap** (`CLAUDE_MAX_BUDGET`, default 0.50): leave it, or raise it for large reviews.

Nine incidental findings are parked in `PARKED/2026-12-05-gh1851-prepare-sweep.md` in the same PR.

