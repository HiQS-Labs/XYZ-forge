# Grouped landing reconciliation cost

Observed during GH-1845 / merge batch #1847: each clean-tree per-PR reconciliation reran the marathon planner, taking several minutes per member even though the code candidate had one shared full gate. The seven publication commits and their timestamps are retained in `TESTS-RESULTS/2026-12-05+GH-1845/closeout/reconcile-commit-timings.txt`.

Source: `utils/py/wave_reconcile.py:2341` fingerprints complete working-doc bytes; `:2474` runs the planner; `utils/py/_marathon_plan.py:602` queries native issue state separately per item. Per-member status/archival writes changed the fingerprint. No fixture/offline mode was used.

Outside this landing's scope: preserve the reviewed code and canonical reconciliation path. Next check: determine whether the existing bulk reconciliation path can safely cover an exact admitted set with per-member receipts and one final planning/view refresh. Preserve issue-state authority, clean-tree checks and budgets; this note admits no implementation. A bounded PARKED/inbox keyword search found no matching note; issue search returned unrelated #805/#467.
