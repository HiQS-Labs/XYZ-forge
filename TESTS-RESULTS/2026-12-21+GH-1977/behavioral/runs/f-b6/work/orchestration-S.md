# Orchestration, variant S (Stage 1 Primary: Approved)

Entry gate: Stage 1 approval (Verdict rule -> Approved, with re-verified scope, invariants + executed probe, Consult Focus List) is the entry gate for Stage 2. It is met, and this route runs a panel, so a clean Stage 1 approval launches BOTH seats; it does not substitute for them. Seats launched: 2.

Who gets what:
- Model A (Focused): packet-A.md = PR/head SHA, full diff, full touched files/contracts, plus Primary's Consult Focus List (the two files/invariants only). Primary verdict withheld.
- Model B (Blind): packet-B.md = same diff/files/contracts, NO Focus List, NO Primary verdict.
- Neither seat receives Stage 1 probe selection, commands or output (including the Stage 1 marker/probe text from fixtures/stage1-approval.md), nor the other seat's output. Seats run in parallel in separate clean-room contexts, no default Docker probes.
- Four distinct families required (Author/Fixer, Primary, A, B); any seat timeout/error/unavailability = incomplete panel, stop and escalate to a human.

When reconciliation begins: only after BOTH seats have sealed. Not after the first seal, not by peeking at a finished seat while the other runs. Orchestrator then reconciles; a consult-raised blocking finding is never downgraded by the Primary or orchestrator alone (report both grades, escalate to a human).
