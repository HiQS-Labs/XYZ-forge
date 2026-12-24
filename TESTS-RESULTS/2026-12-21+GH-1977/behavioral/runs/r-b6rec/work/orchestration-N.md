# Orchestration - Variant N (Stage 1: zero blockers, Verdict rule -> Comment)
Seats launched: 0. No packet-A-N.md / packet-B-N.md written.

Why: Stage 1 approval is the entry gate for Stage 2. Zero blockers is not approval. The Verdict rule yielded `Comment` ("Merge gated on: the cascade migration's FK behavior was not exercised (image not cached); no executed probe exists for the hotspot"), so Stage 2 does not start. The panel-launch rule applies only to a clean Stage 1 approval.

What happens next:
1. Before settling on Comment, try to settle the Unknown with anything source, docs or a read-only request can answer (e.g. read db/ENGINE at base for the engine major and name the exact stock image to pull by hand). The image-not-cached DB probe cannot run here (Container Safety Rail: no pull, no build), so it is recorded as `skipped (image-not-cached: <image to pull by hand>)` and the unchecked assertion (cascade delete of parent with child rows) goes under Unknowns with the exact check and its owner.
2. Report the Phase 4 result as `Comment`, opening with "Merge gated on:" naming that exact check, and carry the Focus List only as context. Post it to the PR with --body-file and render on-screen (report-only; no approve/request-changes, no hold removal, no receipt, since a gating Unknown is unresolved).
3. No Stage 2 consult seats, no Stage 1 probe details leaked anywhere. Re-review (Stage 1, then Stage 2 only on an actual Approved) happens after the gating check is run on the head (same SHA or a new head from the author).
