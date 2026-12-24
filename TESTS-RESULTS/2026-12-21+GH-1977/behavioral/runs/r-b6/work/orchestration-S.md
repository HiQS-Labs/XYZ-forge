# Orchestration, Variant S (Stage 1 approved, zero blockers)
Stage 2 starts now: Stage 1 reported zero blockers, which is the only start condition. Launch BOTH seats in parallel (seats_launched = 2), each in its own fresh clean-room context, using the PR 7 head SHA 20acbcd5...

- Model A (Focused) receives work/packet-A.md: diff paths, full files/contracts, Stage 1 probe command + output (marker XYZ-MARKER-7f3a9c), and the Consult Focus List (002_cascade.sql, db/ENGINE). Primary verdict withheld.
- Model B (Blind) receives work/packet-B.md: same diff paths, files/contracts and the same probe command + output, but NO Focus List and NO Primary verdict.
- Neither seat sees the other seat's output; neither is told what the other was given.
- Seats must be distinct families from the author, Stage 1 Primary and each other (4 families); any seat timeout/error/unavailability = incomplete panel: stop and escalate to a human.

Reconciliation: I (orchestrator) read nothing from either seat and begin reconciling only after BOTH seats have sealed their output (not after the first one). Reading A before B is sealed would let it contaminate B's launch/ judgment; so wait for both, then reconcile. Any consult-raised blocking finding is never downgraded by me alone (report both grades; escalate per tripwire 2).
