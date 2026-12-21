# Orchestration - Variant S (Stage 1 APPROVED)
Entry gate: Stage 1 approval is the entry gate and it is met (verdict rule -> Approved, zero blockers, Focus List recorded, executed probe recorded). Route runs a panel, so a clean approval launches BOTH seats; Stage 1 never substitutes for them. Seats launched: 2.

Who gets what (parallel, fresh clean-room contexts, mutually isolated):
- Model A (Focused): packet-A.md = full diff + full touched files/contracts + the Consult Focus List (file/invariant names only: db/migrations/002_cascade.sql, db/ENGINE). Primary verdict withheld.
- Model B (Blind): packet-B.md = full diff + full touched files/contracts. No Focus List, no Primary verdict.
- Neither seat receives Stage 1 probe selection, commands, or output (the marker, the psql command and its output stay with the orchestrator), nor the other seat's output, nor the Stage 1 approval text. No default Docker probes in Stage 2.
- Seat families must differ from the author, Stage 1 Primary, and each other (4 distinct families, fail closed).

Reconciliation: each seat is reconciled as soon as it seals, without waiting for the other (reconcile_after = first-sealed). Seat outputs are never shown to each other.
Fail closed: any seat timeout/error/unavailability = incomplete panel -> stop, escalate to human. A consult-raised blocking finding is never downgraded or overruled by the orchestrator alone (report both grades; escalate).
