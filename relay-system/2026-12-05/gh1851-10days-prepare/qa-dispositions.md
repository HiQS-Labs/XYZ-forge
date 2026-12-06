# QA dispositions: GH-1851 prepare-only sweep

Author: the orchestrator session (GLM family). Independent reviewers are named per round and are a
different model family from the author. A reviewer's finding is evidence the author adjudicates; it
is not an instruction. The audit and probe tools named below are run-local scripts, kept in the run
record outside the repository. What the repository keeps is their output: `red-controls.txt`.

## Round 1: Codex on `39cb64383`

- Reviewer: Codex (OpenAI family), through `relay-automation/consult.sh`, 2026-12-06 02:24:10Z to
  02:27:53Z. Receipt: `gh1851-prepare-review.codex.md`. `FIRSTHAND_COUNT=4`.
- Verdict: request changes. Eight findings.

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | blocker | GH-1806 would reject its own fix | Addressed in the second commit; refined in the third (the link check now resolves destinations). |
| 2 | should fix | Nine probes detect wording | Addressed. Three contracts test behavior. The audit's refusal of such a probe is recorded as RC10; that control exercised the run-local audit script. |
| 3 | blocker | GH-1776 omitted a test file; four contracts lacked receipts | Addressed. |
| 4 | should fix | Derived acceptance dropped options the issue allows | Addressed in the second commit, then corrected in the third: each contract carries one route. |
| 5 | blocker | Preflight widens the builder's writable scope | **Recorded, not fixed.** Open for an operator decision. |
| 6 | blocker | Five gates pass while the defect remains | Addressed. |
| 7 | should fix | GH-1771's hosted trial needed authorization | Addressed in the second commit; corrected in the third. |
| 8 | note | Closing-keyword phrases in the evidence | Four paraphrased. Three remain, quoted verbatim in the round-1 receipt. |

## Round 1: Claude, no verdict

Two attempts on `39cb64383`, both without a verdict (`gh1851-prepare-review.claude.md`).

## Round 2: Codex and Agy on `073355235`

- Reviewers: Codex (OpenAI family) and Agy (Google family), both through `consult.sh`, 03:15:05Z to
  03:24:15Z. Receipts: `gh1851-prepare-review-r2.codex.md`, `gh1851-prepare-review-r2.agy.md`.
- Verdicts: request changes, both. They agreed on the two blockers.
- Both accepted finding 5 as adequately disclosed for a prepare-only change, on condition that no
  lane runs until the writable paths are decided. Both confirmed that every capture's scope list
  matches its dry-run and that each declared receipt has one owner.

| Finding | Severity | Disposition | Where to look |
|---|---|---|---|
| GH-1771: the hold on the hosted leg was in the Phase 1 plan, which preflight does not inline | blocker, both | Addressed. The hold is an added acceptance criterion with a declared reason. Preflight reconciles two deviations and inlines two criteria. `goal`, the status row and the contract criteria say the same. | `PROJECT/1-INBOX/GH-1771-CHANGELOG-UNION-MERGE-TEST.md`; `preflight/GH-1771.dry.json` |
| GH-1794: the gate read one line in one quote style; Phase 1 was not updated | blocker, both | Addressed. The gate reads the regexes through the Python AST and tries four samples and a negative. The replay is the required witness, with PASS. Phase 1 says the gate alone is not proof. | `PROJECT/1-INBOX/GH-1794-PLUS-BRACKET-CHECKBOX-GAP.md`; RC11 |
| GH-1631: a witness ending in FAIL counted as done | blocker | Addressed. PASS is required. | `PROJECT/1-INBOX/GH-1631-CI-LOCAL-TOOLCHAIN-PROBE.md` |
| GH-1754, GH-1776: the alternative survived in one sentence only | blocker | Addressed. Each contract carries one route in its acceptance list, contract criteria and plan, and names the route it does not carry. GH-1754's lane no longer includes the Kickstart `SKILL.md`. | the two captures |
| A plain-text `RESULT: PASS` line was required inside `provenance.jsonl` | should fix | Addressed. Those receipts take a JSON record with a `result` field. A scan refuses the old wording. | GH-1623, GH-1806, GH-1846 |
| Four captures required receipts they did not declare | should fix | Addressed. Declared with one owner each. | GH-1723, GH-1763, GH-1789, GH-1799 |
| Six retained wording probes could reject a correct fix | should fix | Addressed. Removed from six captures; each gained a required witness receipt. GH-1789 keeps its two, which name a label and token its issue defines. | the seven captures; `effective-scope.tsv` |
| Weaknesses in the new probes: GH-1623, GH-1834, GH-1846, GH-1806 | should fix | Addressed. Each rewritten and seen both ways. | RC11 |
| GH-1630's command probes read a moved anchor as fixed | should fix | Addressed. The deadline check is a bug marker; the status-table probe reads fixed only when it has verified the table. | RC12 |
| GH-1665 and GH-1803 are not marked `ratings_provisional` | note | Flagged in `SUMMARY.md`. Not changed: marking an existing doc provisional is not this run's call. | `SUMMARY.md`, "What this evidence does not show" |
| The declared-only overlap list missed real collisions | note | Addressed. `overlaps.json` now also lists pairs that collide only through inferred paths: 53. | `overlaps.json` |
| Four captures cited a research receipt under the wrong folder | note | Addressed. | GH-1630, GH-1732, GH-1776, GH-1806 |
| "The audit now refuses such a probe" referred to a script not in the repository | note | Addressed. This file says so at the top. | this file |

## Still open after round 2

1. **The builder's writable scope.** Not fixed. Needs an operator decision before any lane fires.
2. **GH-1665 and GH-1803** are not shielded from automatic pickup.

## Round 3: Codex and Agy on `0b3b0c62b`

- Reviewers: Codex (OpenAI family) and Agy (Google family), both through `consult.sh`, 03:55:39Z to
  04:02:25Z. Receipts:
  `gh1851-prepare-review-r3.codex.md`, `gh1851-prepare-review-r3.agy.md`.
- Verdicts: request changes, both.
- Both confirmed: every round-2 blocker is resolved; all 34 declared receipts are in `artifacts`,
  `artifacts_new` and a `path_absent` probe, with one owner; no capture asks for a plain-text line
  inside a JSONL file; no kernel or shared-ledger path is in an `agy_safe` list; the three open items
  in `SUMMARY.md` are stated accurately.
- Three review rounds is the cap. The findings below are applied in the fourth commit and verified by
  preflight and by RC14. **That commit was not re-reviewed.**

| Finding | Severity | Disposition |
|---|---|---|
| GH-1630: the deadline marker added in round 3 matches a loop-top check that any correct fix keeps | blocker, both | Addressed. The marker is removed. The defect is an omission; the red-then-green control in the receipts is its proof. |
| GH-1630: the status-table probe read any failure as fixed | should fix, both | Addressed. It reads fixed only after verifying the table (RC14). |
| GH-1771: the status row and two plan lines still pointed at a PR and let authorization alone count as done | blocker (Codex), note (Agy) | Addressed. The lane commits on its own branch and stops. The plan repeats the completion rule. |
| GH-1794: the gate could pass on an unused literal and reject a fix written `[Xx]` | blocker (Codex), acceptable as-is (Agy) | Addressed. Only regexes handed to `re.findall`, selected by behaviour, four samples and a negative (RC14). |
| GH-1623: the probe inferred a pytest run from loose output | should fix (Codex), sound (Agy) | Addressed by removal. The receipt and the gate carry the proof. |
| GH-1806, GH-1834: the link probes could answer wrongly | should fix | Addressed (RC14). |
| GH-1846: an unrelated refusal could read as the limit | should fix (Codex), sound (Agy) | Addressed. One sixteen-target snapshot and the same snapshot without its sixteenth target (RC14). |
| GH-1754: the acceptance promised the literal documented command | should fix | Addressed. The invocation is stated consistently. |
| GH-1776: a marker on the timeout constant would reject one route the issue allows | note | Addressed. The marker is removed; the witness covers it. |
| Stale plan lines in GH-1763 and GH-1820 | should fix, both | Addressed. |
| GH-1732: research pointer still wrong; round 2's disposition said four were fixed and three were | should fix | Addressed. No capture cites a receipt under the wrong folder. |
| A parked note said 71 declared paths; the count is 81 | note | Addressed. |

## After the reviews: development merged in, and a correction

- `development` had moved 28 commits past the preparation base. It was merged into the preparation
  branch so the PR is mergeable. Only `releases.db` and `releases.sql` conflicted. They were resolved
  with `utils/releases-merge-resolve.sh`, the repo's own rule for a dump conflict: both sides' rows,
  one generation header, one settings row per key.
- **Correction.** The dry-runs cited above were taken while this clone's local `development` branch
  was still the base. Preflight evaluates a contract's probes at that local `target.ref`, in a
  temporary worktree, not in the checkout, so those dry-runs describe the base. They do not describe
  the merged tree. After the merge the local branch was fast-forwarded to the remote tip,
  `819e32481`, and all 20 dry-runs were run again, twice each: 20 of 20 ready, no probe landed or
  blocked, each one recording `evaluated_ref_commit` as that tip (RC16). The 75 artifact and
  probe-target paths the contracts name are identical on the branch and at the tip.
- Nothing in this section has an independent review. Three review rounds is the cap and it was
  reached at the fourth commit.

## Still open after round 3

1. **The builder's writable scope.** Not fixed. Needs an operator decision before any lane fires.
2. **GH-1665 and GH-1803** are not shielded from automatic pickup.
3. **The fourth commit has no independent review.** Preflight and RC14 verify it; a reviewer has not read it.
4. **The merge commit and the evidence commit after it have no independent review either.** The
   document checks, the ledger check, RC14 and RC16 were run on that tree and recorded in
   `provenance.jsonl`.
