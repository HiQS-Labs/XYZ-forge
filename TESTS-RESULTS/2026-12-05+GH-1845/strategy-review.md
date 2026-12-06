# GH-1845 independent grouped strategy review

Author: Codex GPT-6.1-sol. Reviewer: Claude Opus 5.5, model claude-opus-5-5, effort medium, explicitly selected by operator. Review round 1 FAIL; round 2 PASS. Kimi's earlier attempt hit its five-hour quota before any verdict and is not approval. No claim of a relay-drive attestation for the T3-native Claude review.

## Round 1 findings and dispositions

1. Reconciliation refuses dirty trees: implemented one local commit per member, one combined metadata push.
2. Live heads can move after full gate; MERGED confirmation can fail: implemented immediate pre-push all-pin/base/eligibility check, explicit landed-not-MERGED hold/owner recovery and reviewed-revert-only post-publication rollback.
3. Sequential conflicts differ from alone forecasts: implemented expectation of six post-bootstrap ledger repairs, each inside the primary-owned two-repair cap.
4. LESSONS must be staged before resolver: implemented exact-common-base additive proof and direct resolver invocation, not another driver merge.
Optional accepted: final candidate review covers gate_receipt.py and rtl.py from #1830.

## Round 2 reviewer verdict (verbatim)

**VERDICT: PASS.** All four round-1 fixes are in the plan text, and none of them caused a serious new problem. This approves the plan only. The final review of the frozen candidate and the full gate are still to come.

- **R1-1 fixed.** `utils/py/wave_reconcile.py:248` refuses to run on a dirty tree, and the file never pushes on its own. So committing locally after each member, then pushing all the paperwork once, works.
- **R1-2 fixed.** Steps 5–7 now cover the re-check of all seven PR heads after the gate and before the push. They also cover the `landed, not MERGED` hold, and they separate rollback before the push (abandon the candidate) from rollback after it (a reviewed revert).
- **R1-3 fixed, no conflict with the repair cap.** The cap is two repairs per PR, not per batch (`attempt_record.py:31`, `merge-cleanup/SKILL.md:401`). Six ledger repairs at one each stay inside it. If a member's existing record already shows two repairs, it is parked, which is existing behaviour.
- **R1-4 fixed.** Once `LESSONS-LEARNED.md` is staged it is no longer unmerged, so the resolver's "non-ledger conflict" refusal (`ledger_merge.py:578-581`) doesn't fire. Its post-check only rejects untracked files and leftover unmerged entries (`:666-677`), so the staged LESSONS change goes into the merge commit it creates (`:678`).
- **One condition on R1-4 (not a new policy concern).** For #1800, call the resolver directly after staging. Do not re-run the driver: it does its own `git merge` and runs B1 straight away, so it would hand off on the LESSONS conflict and use up one of #1800's two repair slots.
- The optional addition is accepted: `utils/py/gate_receipt.py` and `utils/py/rtl.py` are in step 4's final review.
