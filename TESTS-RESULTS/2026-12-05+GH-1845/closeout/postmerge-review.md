**GO for pre-deployment QA — no blocker found in the bounded interaction review; live agent behavior, downstream publication and promotion qualification remain unverified.**

**Review Mode:** Post-Merge Regression Review (/recon + /debug-mantra), report-only
**Batch:** #1847; #1844, #1796, #1798, #1800, #1814, #1830, #1839
**Pre-landing:** `81667da66747a830a2cecae231a21dc67c9ca61d`
**Last landed merge:** `4ecfc818f1cac0198287a2aedc1d95e858b0cbe3`
**Tested/probed:** `bd5c9781ecdc709b68f4c577d66d67b162632250` (one evidence-only commit after the last merge).

| Suspect rank | Attribution / source | Result |
|---|---|---|
| 1. Repaired ledger/view paths | All six post-bootstrap repairs; batch conflict_sites | [Pass] Canonical releases check succeeds; independent final review verified preservation of base rows and all seven member receipts. No hand-written DB/SQL union. |
| 1. LESSONS repair | #1798 × #1800, `LESSONS-LEARNED.md`; exact common base `608f3cb86170d4acbf7471e670330f0365ef8486` | [Pass] Exact additive union reproduced from Git blobs; dropping the incoming addition fails the equality control. |
| 2. Shared files | Batch shared_files: LEADERBOARD, LESSONS, releases DB/SQL | [Pass] All seven parent pairs and ancestry rechecked. Regenerated views remain derived from the canonical ledger. |
| 3. Attempt contract | #1830, `utils/py/gate_receipt.py:244`, `utils/py/rtl.py:70` | [Pass] Actual attempt-status lists active and legacy rows, preserves file bytes, retains UNPROVEN wording; invalid task returns 2. Cap refusal remains at `rtl.py:101`. |
| 3. Batch lifecycle | #1796 × #1844, `skills/3-weekly/stale-issues/scripts/stale_issues.py:13` and consumer `:107` | [Pass] Actual imported expression recognizes merge-batch title; old expression is red; unrelated title stays negative. Holds/SWEPT still precede classification. |
| 3. Instruction contracts | #1798 × #1844 × #1830 × #1839 | Source review: compatibility screen does not replace receipt freshness, owner checks, attempt budgets or finish-on-success. No demonstrated contradiction. Behavioral compliance is an Unknown below. |
| 4. Weakened tests | Whole base-to-tested range | [Pass] No change to test/, validate.sh or utils/ci-route.sh. |

**Suite result read, not rerun:** final local macOS full gate passed 408/408 on exact tested SHA, with matching identity brackets and a valid full-scope receipt; installed pre-push reused it. Native Claude Opus 5.5 medium final review PASS is distinct from that deterministic gate. No source changed after that review.

**Recon / downstream boundary:** stale-issues classification feeds its existing UMBRELLA branch; attempt diagnostics read the existing attempt record and local Git refs, without changing reserve/finish/receipt writes. The existing primary-owned attempt and batch records remain canonical across the explicitly selected run-primary clone. No new persisted format or retry owner is introduced.

**Unknowns:** no seven-workflow live-agent behavioral qualification; no new execution of Form 2 probes (their landed artifact is evidence-only); no downstream XYZ-mini publication or production verification; #1799's relay-input freshness limitation remains tracked, not repaired here. The report does not establish main promotion qualification. Later reconciliation commits are outside this frozen product-tree review and receive their applicable metadata gate. Held PRs are outside the range.

**QA targets:** shared ledger/view regeneration after reconciliation; attempt lifecycle finish after the final intended push; owner/wait instruction behavior during subsequent real work.

**Suggested fixes:** none from this review. Existing attributed follow-ups remain unchecked in the batch carry-overs.
