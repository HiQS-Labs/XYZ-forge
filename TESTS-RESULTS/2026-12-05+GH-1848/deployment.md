# Local installation

Operator explicitly approved installing the unmerged skill with the Skills Army HQ
allow-drift exception while preserving unrelated drifted payloads.

- Source: 0630ef295953a1672d6ab41dd85e9eae758731de.
- Whole-folder source/deployed equality: PASS (SKILL.md and agents/openai.yaml).
- Manager receipt: clean source, matching digest 5e48db1f26d2c5fd74b2cdbe47b9dbd7235b26e6b2b56fecb4d61a6164e476fa.
- Manager copied and committed the payload; existing Pulse workflow owns remote push.
- Preview and apply added only advance links in six already-enabled app targets:
  Claude, Codex, Codex compatibility, Antigravity, Grok staging and ZCode.
- All six links resolve and read the exact skill bytes. Final reconciliation has
  zero outstanding actions or errors; ten pre-existing drift warnings remain.
- Filesystem readiness verified. App picker refresh and actual invocation behavior
  are not verified. No runtime dependency is required beyond reading instructions.
- No other skill payload was refreshed; no target configuration was changed.
