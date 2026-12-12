### 1. ANSWER
Only **#2** is pure ceremony (and already bypassed in code). **#8** (clean-room `main` witness) is load-bearing on real targets, **#5**'s repair-disclosure core is load-bearing for evidence truthfulness, and the other seven are **split**—load-bearing on real targets, ceremony on disposable targets or when demanding operator micro-approvals.

### 2. FINDINGS

| # | Verdict | Concrete Failure Prevented | Smallest Safe Replacement | Conf. |
|---|---|---|---|---|
| 1 | **Split** (Real: LB / Disp: Cer) | Merging unreviewed or drifted heads on real repos (`flywheel/SKILL.md:141-151`); none on disposable. | Keep exact SHA pin (`merge_cleanup.py:2681-2690`); delegate disposable landing approval to supervisor. | High |
| 2 | **Ceremony** | None beyond B1 path/check/base guards (`ledger_merge.py:552-605`, `merge_cleanup.py:2724-2755`). | Use existing auto-repin (`merge_cleanup.py:2682-2755`, `merge-cleanup/SKILL.md:291`); drop #1328 fresh-approval overlay [unverified]. | High |
| 3 | **Split** (Counters+2-red: LB / +N ask: Cer) | Retry-until-green gaming, erased history, runaway loops (`gate_receipt.py:190-193`, `AGENTS.md:342-347`). | Keep append-only log + 2-identical-red halt (`anti-stall/SKILL.md:79`); give supervisor bounded cap (4 real / 6 disp) [#1328 W1 unverified]. | High |
| 4 | **Split** (Ceiling: LB / Sub-ext: Cer) | Runaway spend and silent override of operator cutoffs (`anti-stall/SKILL.md:38,77`). | Set one outer time/spend cap up front; supervisor self-extends inside it, stops at ceiling. | High |
| 5 | **Split** (Disclosure: LB / Penalty: Cer) | Falsifying harness reliability as "clean unattended" when patched mid-run (`AGENTS.md:59-62`, `GUIDING-PRINCIPLES.md:35-36`). | Keep disclosure; use 3 tiers: `unattended-clean`, `unattended-supervisor-repaired`, `human-assisted` [#1328 R4 unverified]. | High |
| 6 | **Split** (Real conflicts: LB / Disp or clean: Cer) | Cross-PR semantic conflicts and bad rollback order (`merge-cleanup/SKILL.md:348-360`; `merge_cleanup.py:3259` checks flags only). | Skip on disposable; on real repos trigger only on forecast code conflicts or ≥5 PRs. | High |
| 7 | **Split** (Record: LB / 33-row sign: Cer) | Silent erasure of known milestone caveats [#1400 unverified] (`GUIDING-PRINCIPLES.md:35-37`). | Supervisor drafts table flagging material risk waivers; operator gives one bulk accept/reject. | Med |
| 8 | **Load-Bearing** (Real `main`; Cer on disp) | Shipping `main` on self-reported local receipts from skewed/drifted clones (`AGENTS.md:289-302,324-341`, `gate_receipt.py:217-245`). | Keep local PR merges/suites on `development` (Principle 4); keep hosted witness only at `development→main`. | High |
| 9 | **Split** (Real: LB / Disp fixtures: Cer) | Broken pushes and untracked retries on real branches (`githooks/pre-push:90-99,390-458`, `gate_receipt.py:92-129`). | Omit Forge `pre-push` hook in disposable fixture repos (or exempt fixture repos from `admit`/full gate). | High |

- **[Blocker] Most dangerous to cut — #8 (hosted promotion evidence on real `main`):** Local receipts (`gate_receipt.py:217-245`) are unauthenticated files from a local host prone to env skew and clone drift (`AGENTS.md:289-302`). Because PRs already merge and test locally on `development` (`AGENTS.md:78-81`), cutting hosted verification at `development→main` saves little time while removing the sole clean-room integrity boundary.
- **[Should] Bigger ceremony not on the list:** Requiring an issue + `PROJECT/` pointer doc + ledger row for any fix over 2–3 lines (`GUIDING-PRINCIPLES.md:100`), which drives most ledger conflicts and B1/reconcile churn; restrict pointer-doc/ledger ceremony to Costly or multi-session work (`AGENTS.md:154-162`).
- **[Pass] Verified code fact:** `merge_cleanup.py:2682-2755` already auto-repins in-run B1 repairs without fresh operator approval.

### 3. RECOMMENDATION
Gate controls by blast radius (real vs. disposable) and pre-approved supervisor envelopes, while keeping exact-head pins, truthful attempt/repair accounting, and hosted clean-room verification at `development→main`.
