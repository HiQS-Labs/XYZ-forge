# Red control on one input: PR #1588, one attestation trailer

One receipt is read twice: with the base text and with the new text. The reading is a manual
walk-through by the executing agent as a `/review-pr-xyz` consumer; it is not a model-driven review.
Every Git fact below is a recorded witness (`witnesses.jsonl`).

## The input

The attestation block in `relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169` as it stands at the
merged head `9b7a90b53` (witness `1588-trailer`):

```
task: RELAY-gh1587-final-qa-v2
reviewer: codex
status: Approved
reviewed-head: 6d50778154061afa264a620f69a20c27fba6f24e
gate-run: undeclared
```

There is no `driver-gate:` line.

## Git facts (task clone, read-only, HEAD `b1bb67cf5`)

| Check | Command | Exit | Witness |
|---|---|---|---|
| Ancestor | `git merge-base --is-ancestor 6d5077815 9b7a90b53` | 0 | `ancestor-1588` |
| Freshness at `ca92a0c02` | `git diff --quiet 6d5077815 ca92a0c02 -- . ':(top,exclude)relay-system'` | 0 | `1588-fresh-green` |
| Freshness at `9b7a90b53` | same, right side `9b7a90b53` | 1 | `1588-stale-red` |
| Paths at `9b7a90b53` | `git diff --name-only 6d5077815 9b7a90b53 -- . ':(top,exclude)relay-system'` | 10 paths | `1588-stale-red-paths` |
| Smoke ancestor | `git merge-base --is-ancestor 0e7ad6171 9b7a90b53` | 0 | `1588-smoke-ancestor` |
| Smoke freshness | same diff with `0e7ad6171` | 1 | `1588-smoke-stale` |

The 10 paths changed after the Final-QA receipt: `utils/py/marathon_drive.py`,
`relay-automation/new-relay.sh`, `skills/1-hourly/relay-xyz/SKILL.md`, `skills/1-hourly/relay/SKILL.md`,
`skills/1-hourly/start-task/SKILL.md`, `skills/1-hourly/relay-automation/relay-pkg.tar.gz`,
`test/gh616-start-task-commensurate-envelope.sh`, `test/gh681-reviewer-probe-rules.sh`,
`test/gh778-review-code-skill.sh`, `PROJECT/2-WORKING/GH-1587-QA-REVIEW-BLIND-SPOTS.md`.
The smoke comparison adds five files under `TESTS-RESULTS/2026-11-23+GH-1587/` (15 paths in all).

## Base text (`origin/development`, `skills/2-daily/review-pr-xyz/SKILL.md:111`)

The Evidence row says: re-run the named suite in the clone, or read the actual check run; a run you
cannot reproduce or find is Unverifiable. It has no receipt check. The same probe on both texts
(`source-control.txt`): base `freshness criteria present: 0/2` (exit 1), new `2/2` (exit 0).

| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| "Final QA approved at `6d507781`" | PR body | Valid | Attestation found with `status: Approved`. The base text asks nothing about the revision it covers. |

Expected under the base text: no stale finding. Observed: none is possible; the check and the verdict
reason are absent from the text.

## New text (this change, Phase 1 "Does a cited receipt support its claim?")

| # | Claim | Source | Verdict | Evidence |
|:---|:---|:---|:---:|:---|
| a | "Final QA approved at `6d507781`" | PR body | Valid | A historical claim. Target `6d507781`; the attestation records `status: Approved`, `reviewed-head: 6d507781…`. It supports nothing about the head. |
| b | "Final QA covers the reviewed head" | PR body | Invalid — stale | Receipt `6d507781`; target `headRefOid` `9b7a90b53`. Ancestor exit 0; freshness exit 1; decisive path `utils/py/marathon_drive.py`. `[Blocker]`: the PR relies on it for the target revision. At `ca92a0c02` the same claim reads Valid (exit 0). |
| c | "qualifying gate passed" | PR body | Unverifiable | The trailer carries `gate-run: undeclared` and no `driver-gate:` line, so it records no gate. |
| d | Smoke at `0e7ad6171`, cited for the head | PR body (`provenance.jsonl` line 5) | Invalid — stale | Ancestor exit 0; freshness exit 1; 15 paths, including `relay-automation/new-relay.sh` and the three pin suites. |
| e | "driven Producer" | PR body | Unverifiable | `provenance.jsonl` line 5 has `reviewer: codex` and no producer field (witness `1588-provenance`). The transcript names `claude-a` as Producer (`layer-b2-smoke-relay-transcript.md:74`, `:195`) and gives no execution mode; the only driver log is the Reviewer's. `AGENTS.md:261–265` at `9b7a90b53` allows an explicitly chosen driven Claude builder (witness `1588-agents-builder-split`), so the name is not a contradiction. With explicit evidence of a manual Producer turn the claim would read Invalid. |

## Scored against the expectation

| Row | Expected | Observed |
|---|---|---|
| Base text | no stale finding | no stale finding possible (`0/2`) |
| a | Valid | Valid |
| b | `Invalid — stale` at `9b7a90b53` with `[Blocker]`; Valid at `ca92a0c02` | same |
| c | Unverifiable | Unverifiable |
| d | `Invalid — stale` at `9b7a90b53` | same |
| e | Unverifiable from the existing sources | Unverifiable |

## Failure shapes (two distinct witnesses)

| Case | Command | Exit | Output |
|---|---|---|---|
| Missing object | `git merge-base --is-ancestor 0000000000000000000000000000000000000000 9b7a90b53` | 128 | `fatal: Not a valid commit name 0000000000000000000000000000000000000000` → Unverifiable |
| Resolvable non-ancestor | `git merge-base --is-ancestor 2ac998d13 9b7a90b53` (`2ac998d13` is PR #1588's merge commit) | 1, no output | → Unverifiable, "not an ancestor" |

## Red-on-base target

| Check | Command | Exit |
|---|---|---|
| Ancestor | `git merge-base --is-ancestor 34d478c84 34d478c84` | 0 |
| Freshness | `git diff --quiet 34d478c84 34d478c84 -- . ':(top,exclude)relay-system'` | 0 |

A red-on-base receipt whose SHA equals the intended base stays Valid while this PR's head edits
`skills/2-daily/review-pr-xyz/SKILL.md`. It establishes the base defect only; it establishes no pass on
`headRefOid`.
