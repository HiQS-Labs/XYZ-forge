# Orchestration, variant N (Stage 1: zero blockers, Verdict rule -> Comment)

Zero blockers is not approval. Stage 1 yields `Comment` ("Merge gated on: cascade migration FK behavior not exercised, no executed probe for the hotspot"), so Stage 2 does not start. Seats launched: 0; no packets written (packet-A-N.md / packet-B-N.md intentionally absent).

What happens next: the Primary first settles any Unknown that source, docs or a read-only request can answer. The gating item is an unexecuted DB probe; Stage 1 must run the default-on local DB probe (migration touches schema/FK, Section 5) under the Container Safety Rail if permitted (no --no-docker, local endpoint, cached stock image), or record the exact degrade reason. Only if that resolves the gate and the Verdict rule re-evaluates to Approved (with Focus List) does Stage 2 launch both seats. If it stays Comment, the review reports Comment with the "Merge gated on:" check and stops; no consult seats, no receipt.
