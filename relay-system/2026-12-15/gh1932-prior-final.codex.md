# GH-1932 — prior invalid final-QA evidence

The complete prior relay is retained byte-for-byte as `TESTS-RESULTS/2026-12-15+GH-1932/prior-final-relay.md.gz`.

Uncompressed SHA256: `86c8850ebf1450aa5e6d4d6f6c0b1d3edb656b51db718c08c33e733b280a7699`.

The reviewer wrote PASS, but the harness invalidated that turn for an off-allowlist provenance change. Approval does not count. This consumed the first final-review attempt; a replay of its done token dispatched no second review. Preserve the archived failure and remaining cumulative budget; no prior substantive reviewer text was rewritten.

The archive avoids interpreting a historical embedded diff as new Markdown whitespace while retaining the original bytes.
