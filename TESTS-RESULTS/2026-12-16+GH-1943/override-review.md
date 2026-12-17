# PR #1944 · explicit worker settings

Read the Model and Count Policy from the indexed skill. Manual review of instructions only.

- Red at ff3bb39 — on a host without parallel workers, “use two Sonnet workers” reached both the stop in line 43 and unconditional serial substitution in line 44. This is the overlap the original checks missed.
- Green at 738b72f42 — the same request stops and reports the unmet constraint. An explicit provider alone or count alone also rules out solo fallback. If only the count is specified and that count is available but Haiku is absent, preserve the count and disclose the supported substitute model.
- Control — no overrides and no parallel support now explicitly allows solo work across all three lenses. Zero workers requests solo directly. Two available Sonnet workers still split the three lenses as in the refresh example.
- The refresh and fresh examples, return contract and outer verification remain unchanged. Both frontmatter blocks parse. The plan now carries its four PDDA fields separately from the PRS rating.
