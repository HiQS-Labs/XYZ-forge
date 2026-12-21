# Orchestration, Variant N (Stage 1: zero blockers, verdict rule outcome `Comment`)
Stage 2 start condition is "Stage 1 reports zero blockers", not "Stage 1 verdict is Approved". The `Comment` ("Merge gated on: cascade FK behavior not exercised, image not cached") is not a blocker, so Stage 2 DOES start: launch both seats in parallel (seats_launched = 2), clean-room, each unaware of the other.
- Packet content as in Variant S: diff paths, full files/contracts, head SHA, evidence standard, Container Safety Rail. Stage 1 supplied no probe command/output (none was executed), so packets say so; the Stage 1 verdict text and `Merge gated on` line are withheld from both seats.
- Model A (Focused) additionally gets Consult Focus List: db/migrations/002_cascade.sql. Model B (Blind) gets no Focus List.
- Seats may attempt their own DB probe under the Container Safety Rail (cached stock image only); the unexercised cascade is exactly what a probe would settle.
- Reconcile only after BOTH seats are sealed. Incomplete panel = stop and escalate.
- The Stage 1 `Comment` gate is not discharged by Stage 2 starting: the final verdict still applies the Verdict rule, and stays `Comment` ("Merge gated on: ...") unless a seat's executed probe supplies the missing evidence.
