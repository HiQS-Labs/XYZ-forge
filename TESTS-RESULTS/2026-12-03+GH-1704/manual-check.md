# GH-1704 live Flightdeck prompt timeline — verification receipt

Date: 2026-12-03
Branch: `feat/gh1704-liquid-glass-history`
Artifacts:
- `src/flightdeck/contract.py` (`ConnectorConfig.t3_db`, `FLIGHTDECK_T3_DB`, `t3_code` enabled by default)
- `src/flightdeck/connectors.py` (`read_t3_code`, schema v2 guard + 6 table/column probes, exact `subagents`→`runs.userMessageId` lineage, run-scoped response association, slug-scoped canonical GitHub repo identity)
- `src/flightdeck/aggregate.py` (source-level `truncated` propagation into snapshot `truncated`/`coverage`)
- `src/flightdeck/server.py` (`/flightdeck/timeline` route, unchanged CSP)
- `web/flightdeck/timeline.html`, `web/flightdeck/timeline.css`, `web/flightdeck/timeline.js`, `web/flightdeck/presentation.mjs`, `web/flightdeck/README.md`

## Automated acceptance & negative controls

1. **CSS token resolution & audit:** `tokens.css` + `timeline.css` have zero unresolved `var(...)` references and `audit_css(timeline.css) == []`. Negative control confirmed preview-only `var(--card)` fails.
2. **CSP inline-asset control:** `timeline.html` has zero `<style>`, zero inline `<script>`, zero `style=`, zero `on*=` handlers. Negative control confirmed `docs/mockups/flight-dashboard/liquid-glass.html` triggers inline style/script detection.
3. **Live-data / no-synthetic control:** `timeline.html` and `timeline.js` contain zero embedded activity arrays or synthetic repo names. Negative control confirmed `liquid-glass.html` triggers synthetic-marker detection.
4. **T3 connector fixture suite (read-only SQLite):**
   - Missing DB → `availability="unavailable"`, `lanes=[]` (no synthetic fallback).
   - Unsupported schema version (`v1`) and missing column → `availability="unavailable"`, `error` contains `t3-schema-drift`, `lanes=[]`.
   - Two prompts in one thread → two distinct stable IDs (`t3:<m-A>`, `t3:<m-B>`), strictly run-scoped assistant response windows (Prompt A does not borrow run-B's result).
   - A/B lineage counterexample → child spawned by Prompt A via `subagents.run_id -> runs.payload_json.userMessageId` whose prompt arrives after Prompt B binds to `t3:m-A`, never `t3:m-B`; child without subagent row retains `parent_thread_id` with `parent_prompt_id = None` (rendered as unlinked child).
   - Native title truthfulness → populated only from `nativeMetadata.title`, `None` otherwise.
   - Capped read (`>5,000` messages) → `source["truncated"] == True`, `source["error"] == "message-cap"`, `snapshot["truncated"] == True`, `snapshot["coverage"] == "partial"`.
   - Preservation → fixture SQLite file bytes unchanged after connector read.
5. **Existing Flightdeck checks:** `python3 -m src.flightdeck.tokens --check` and `python3 -m src.flightdeck.manual_harness --check` passed.

## Real-browser loopback verification (Headless Chrome CDP)

- Served via `python3 -m src.flightdeck.server --host 127.0.0.1 --port 8779` with unchanged `Content-Security-Policy` headers on `/flightdeck/`, `/flightdeck/timeline`, `/flightdeck/timeline.html`, `/flightdeck/tokens.css`, `/flightdeck/timeline.css`, `/flightdeck/timeline.js`, `/flightdeck/presentation.mjs`, and `/flightdeck.json`.
- `/flightdeck/timeline` loaded live 2026-12-03 T3 data (`37 prompts · 1 spawned · 8 unlinked child · 2 repos · 27 evidence-linked` on Today view; 5 repos / 60 live 2026-12-03 lanes in `/flightdeck.json`), zero console/CSP/runtime errors (`errors: []`).
- Verified Liquid Glass computed styles (`backdrop-filter: blur(28px) saturate(1.45)`, non-transparent canvas background), repository multi-select filter (`2 -> 1 -> 2`), keyword search (`37 -> 0 -> 37`), row lock/unlock toggle (`true -> false -> true`), and detail dialog open/close with distinct T3/native identity fields.
- `/flightdeck/` existing overview rendered all 5 repo cards cleanly with zero JS/CSP errors.

Result: **PASS**.
