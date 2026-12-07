# Independent review — Codex via the relay-xyz harness (different model family from the producer, Claude)

Thread: `relay-system/2026-12-04/gh1825-rebase-squash-review.md` (task `RELAY-gh1825-rebase-squash-review`,
driven with `relay-automation/relay-drive.sh --review-once` and `codex-turn.sh`, `ALLOW_PATHS=""`, un-sandboxed).
Question: does the new wording close #1825's falsifier, avoid a false unknown on a genuine one-commit squash
and a genuine merge commit, and avoid widening execution authority?

| Round | Reviewed head | Verdict | Findings |
|---|---|---|---|
| 1 | bfac0ec1a (wording 90c689819) | FAIL (exit 5) | Blocker: the classified start was not carried through selection, attribution, pre-landing SHA, baseline. Should: ordered rebase check before a squash heuristic, and patch-id is whitespace-blind. Should: GO rows must carry the coverage gap. |
| 2 | 358660f88 (wording 0276ae23a) | FAIL (exit 5) | Blocker: the squash fallback dropped mode lines (`old mode`/`new mode`). Should: an ordered patch match proves patches, not the boundary. Should: say what to print when the start is UNKNOWN. |

Round 1 passes recorded by Codex: genuine squash and merge controls, no widened authority. Round 2 passes:
original falsifier and range propagation, whitespace and verdict findings closed, positive controls, authority
("The new wording grants no authority to merge, delete or bypass a gate").

## Dispositions after round 2 (the final head)

- Blocker (mode lines): implemented. The squash comparison is now the whole `git diff -U0` text with only `@@`
  and `index` lines dropped. Fixture added (`falsifier-old-vs-new.py`, "mode-only first patch"): old SQUASH, new UNKNOWN.
- Should (boundary): implemented as an Unknowns line unless a receipt or the batch record pins the pre-landing OID.
- Should (UNKNOWN start reporting): implemented; pre-landing is reported UNKNOWN and base comparisons are skipped.

## Status of the final head

**The final head was NOT re-reviewed.** The brief allowed one bounded review round and one re-review; both
returned FAIL, and the third change set above is unreviewed. Zero blockers is required to land, so the wording
needs one more Codex round before anyone lands it. Nothing here claims an Approved attestation
(`.git/relay-attest/` was not written).
