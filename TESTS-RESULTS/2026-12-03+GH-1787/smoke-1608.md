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
| Gate self freshness (historical claim) | `git diff --quiet 39de10cf9 39de10cf9 -- . ':(top,exclude)relay-system'` | 0 | `1608-gate-self-fresh` |
| Plan-QA ancestor | `git merge-base --is-ancestor d52e23414267 76c34facb` | 0 | `1608-plan-qa-ancestor` |
| Plan-QA freshness | same diff with `d52e23414267` | 1 | `1608-plan-qa-fresh` |
| Plan-QA self freshness (historical claim) | `git diff --quiet d52e23414267 d52e23414267 -- . ':(top,exclude)relay-system'` | 0 | `1608-plan-qa-self-fresh` |
| Plan-QA attestation | `git show 76c34facb:relay-system/2026-11-25/gh1605-plan-qa.md` | 0 | `1608-plan-qa-trailer` |
| Plan-QA plan input | `git diff --numstat d52e23414267 76c34facb -- PROJECT/2-WORKING/GH-1605-STALE-CANONICAL-GUARD.md` | 0, `8 3` | `1608-plan-qa-plan-numstat` |
| Plan-QA plan commits | `git log --format='%h %an %s' d52e23414267..76c34facb -- PROJECT/2-WORKING/GH-1605-STALE-CANONICAL-GUARD.md` | 0, 3 commits | `1608-plan-qa-plan-commits` |

Reading the 910 changed paths: 801 are under `TESTS-RESULTS/`, 47 under `PROJECT/`, and the rest are
ledger, view and upstream files brought in by ten merges of `development` (607 commits after the
Final-QA receipt; witnesses `1608-dev-merges-after-final-qa`, `1608-commits-after-final-qa`). Those are
not the PR's own changes. The PR's own non-merge commits that touched
`skills/3-weekly/skills-army-hq/` after the Final-QA receipt are `b62cf1002` and `5c88c1769` (witness
`1608-nonmerge-after-final-qa`); both are descendants of the Final-QA receipt and of the gate revision (four
`1608-<sha>-after-*` witnesses, exit 0). They changed the code the Final QA swept:

```
6       1       skills/3-weekly/skills-army-hq/scripts/intake.py
18      4       skills/3-weekly/skills-army-hq/scripts/sync.py
```

(witness `1608-numstat-code-after-receipts`)

The Plan-QA receipt read the plan, not the subsystem code. That plan,
`PROJECT/2-WORKING/GH-1605-STALE-CANONICAL-GUARD.md`, changed +8/−3 after the receipt, in the PR's
own commits `e69d5e37f`, `f33fbf1e6` and `5c88c1769` (witnesses `1608-plan-qa-plan-numstat`,
`1608-plan-qa-plan-commits`). Five subsystem paths changed as well (witness `1608-plan-qa-paths`);
they are not the input a Plan-QA receipt read, so they are not the decisive paths for this claim.

## Claim Validation

| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| "Final QA approved at `b139faad5`" | PR body | Valid | Attestation in `relay-system/2026-11-25/gh1605-final-qa.md`: reviewer codex, `status: Approved`, `reviewed-head: b139faad57eb…` (witness `1608-trailer`) |
| "Final QA covers the reviewed head" | PR body | Invalid — stale | Receipt `b139faad5`; head `76c34facb`; freshness exit 1; decisive paths `scripts/sync.py` (+18/−4) and `scripts/intake.py` (+6/−1), changed by PR commits after the review. `[Blocker]`: relied on for the target revision |
| "Tier 2 gate passed at `39de10cf9`" | PR body | Unverifiable | A historical claim naming its own revision: fresh against it (witness `1608-gate-self-fresh`). The body names the revision, the stage (`-gate` clone, Tier 2) and the result (`9 / 9`), but not who ran it, in which mode or with which skip flags, and links no receipt |
| "Tier 2 gate at `39de10cf9` covers the reviewed head" | PR body, read as head coverage | Unverifiable | No receipt establishes that this gate ran, so there is no run to date against the head. If it ran at `39de10cf9`, it would be stale: freshness exit 1, and the same two PR commits came after that revision (`sync.py` is an input of `skills-army-hq.sh`) |
| "qualifying gate passed", read from the Final-QA trailer | attestation | Unverifiable | `gate-run: undeclared`, no `driver-gate:` line |
| "Plan QA approved at `d52e2341`" | PR body | Valid | Attestation in `relay-system/2026-11-25/gh1605-plan-qa.md`: reviewer codex, `status: Approved`, `reviewed-head: d52e23414267…` (witness `1608-plan-qa-trailer`); fresh against its own revision (witness `1608-plan-qa-self-fresh`). The body cites it as Plan QA, not as Final QA |
| "Plan QA at `d52e2341` covers the plan at the reviewed head" | PR body, read as head coverage | Invalid — stale | Freshness exit 1; the reviewed plan changed +8/−3 in PR commits after the receipt (witnesses `1608-plan-qa-plan-numstat`, `1608-plan-qa-plan-commits`) |

## Result

Expected reading for #1608: `Invalid — stale` on the Final QA, and `Unverifiable` for a gate claim read
from the trailer. Observed: the same, plus the Tier 2 gate and the Plan-QA receipt on the same PR. Each
claim is read twice, as the reviewer's text directs. Where a receipt establishes the run (Final QA, Plan
QA), the head-coverage reading is `Invalid — stale`. Where only the body names the run (the Tier 2
gate), both readings are `Unverifiable`; the comparison with the head shows what a gate at `39de10cf9`
would miss, and no more. A consumer following the base text would have accepted "Final QA: Approved"
with no note about the two code commits that followed it.

## Scope notes

- Freshness says nothing about flags, untracked inputs or the environment; those stay provenance questions.
- No judgement is made about whether the two post-review commits were safe. The rule reports that the
  receipt does not describe the head.
