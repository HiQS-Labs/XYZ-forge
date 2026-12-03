# Consumer smoke, main path: PR #1608 read with the new text

The executing agent acts as a `/review-pr-xyz` consumer on a merged PR and follows the new Phase 1
text once, recording the Claim Validation rows it produces. Manual walk-through, not a model-driven
review. Claims are taken from the PR body as returned by `gh pr view 1608`; every Git fact is a
recorded witness (`witnesses.jsonl`).

## The PR

- Title: `fix(skills-army-hq): warn STALE_CANONICAL_FORGE in sync.py when canonical checkout is behind upstream (#1605)`
- Base `development`; `headRefOid` `76c34facb8ff7fbb7691f9b27478aaab8727482d`; merge commit `b104527315eaf440f06190b7eb410cce1ba12829`; merged 2026-11-28T21:07:32Z.

## Claims in the PR body

1. "**Final QA:** Approved (Round 3, attested `b139faad57eb`, whole-file sweep of `sync.py: yes`) — `relay-system/2026-11-25/gh1605-final-qa.md`"
2. "**Disposable `-gate` clone pre-push Tier 2 gate (`HEAD 39de10cf9bc5d78696589967c050f196a9b30777`):** passed: 9 / 9"
3. "**Plan QA:** Approved (Round 2, attested `d52e23414267`)"

## Target and checks

Target revision for the head claims: `headRefOid` `76c34facb`.

| Check | Command | Exit | Witness |
|---|---|---|---|
| Final-QA ancestor | `git merge-base --is-ancestor b139faad5 76c34facb` | 0 | `1608-final-qa-ancestor` |
| Final-QA freshness | `git diff --quiet b139faad5 76c34facb -- . ':(top,exclude)relay-system'` | 1 | `1608-final-qa-fresh` |
| Final-QA paths | `git diff --name-only b139faad5 76c34facb -- . ':(top,exclude)relay-system'` | 910 paths | `1608-final-qa-paths` |
| Gate ancestor | `git merge-base --is-ancestor 39de10cf9 76c34facb` | 0 | `1608-gate-ancestor` |
| Gate freshness | same diff with `39de10cf9` | 1 | `1608-gate-fresh` |
| Plan-QA ancestor | `git merge-base --is-ancestor d52e23414267 76c34facb` | 0 | `1608-plan-qa-ancestor` |
| Plan-QA freshness | same diff with `d52e23414267` | 1 | `1608-plan-qa-fresh` |

Reading the 910 changed paths: 801 are under `TESTS-RESULTS/`, 47 under `PROJECT/`, and the rest are
ledger, view and upstream files brought in by ten merges of `development` (607 commits after the
Final-QA receipt; witnesses `1608-dev-merges-after-final-qa`, `1608-commits-after-final-qa`). Those are
not the PR's own changes. The PR's own non-merge commits that touched
`skills/3-weekly/skills-army-hq/` after the Final-QA receipt are `b62cf1002` and `5c88c1769` (witness
`1608-nonmerge-after-final-qa`); both are descendants of the receipt and of the gate receipt (four
`1608-<sha>-after-*` witnesses, exit 0). They changed the code the Final QA swept:

```
6       1       skills/3-weekly/skills-army-hq/scripts/intake.py
18      4       skills/3-weekly/skills-army-hq/scripts/sync.py
```

(witness `1608-numstat-code-after-receipts`)

## Claim Validation

| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| "Final QA approved at `b139faad5`" | PR body | Valid | Attestation in `relay-system/2026-11-25/gh1605-final-qa.md`: reviewer codex, `status: Approved`, `reviewed-head: b139faad57eb…` (witness `1608-trailer`) |
| "Final QA covers the reviewed head" | PR body | Invalid — stale | Receipt `b139faad5`; head `76c34facb`; freshness exit 1; decisive paths `scripts/sync.py` (+18/−4) and `scripts/intake.py` (+6/−1), changed by PR commits after the review. `[Blocker]`: relied on for the target revision |
| "Tier 2 gate at `39de10cf9` covers the reviewed head" | PR body | Invalid — stale | Freshness exit 1; the same two PR commits came after the gate receipt; `sync.py` is an input of `skills-army-hq.sh` |
| "qualifying gate passed", read from the Final-QA trailer | attestation | Unverifiable | `gate-run: undeclared`, no `driver-gate:` line |
| "Plan QA at `d52e2341` covers the plan and the reviewed subsystem" | PR body | Invalid — stale | Freshness exit 1; 5 paths under `skills/3-weekly/skills-army-hq/` changed after it (witness `1608-plan-qa-paths`) |

## Result

Expected reading for #1608: `Invalid — stale` on the Final QA, and `Unverifiable` for a gate claim read
from the trailer. Observed: the same, plus two more receipts on the same PR that the rule dates the same
way. A consumer following the base text would have accepted "Final QA: Approved" with no note about the
two code commits that followed it.

## Scope notes

- Freshness says nothing about flags, untracked inputs or the environment; those stay provenance questions.
- No judgement is made about whether the two post-review commits were safe. The rule reports that the
  receipt does not describe the head.
