# GH-1704 live Flightdeck prompt timeline — verification receipt

Date: 2026-12-03
Branch: `feat/gh1704-liquid-glass-history`
Verified source revision: `cbec8755ea3dadc403bae753938cdd5fbdf65836` + R4 follow-up `1a95f966d649c5a37fc2b8b35335013d0ecc8a8f` (baseline R2 failure recorded against `a7e0cb58f`)
Provenance ledger: `TESTS-RESULTS/2026-12-03+GH-1704/provenance.jsonl` (9 runs with SHA-256 hashes of retained logs)

Artifacts under verification:
- `src/flightdeck/contract.py` (`ConnectorConfig.t3_db`, `FLIGHTDECK_T3_DB`, `t3_code` enabled by default)
- `src/flightdeck/connectors.py` (`_open_sqlite_ro`, `read_t3_code`, schema v2 guard + 6 table/column probes, exact `subagents`→`runs.userMessageId` lineage, run-scoped response association, slug-scoped canonical GitHub repo identity)
- `src/flightdeck/aggregate.py` (source-level `truncated` propagation into snapshot `truncated`/`coverage`)
- `src/flightdeck/server.py` (`/timeline`, `/timeline/`, `/flightdeck/timeline`, `/flightdeck/timeline/` routes, unchanged CSP)
- `web/flightdeck/timeline.html`, `web/flightdeck/timeline.css`, `web/flightdeck/timeline.js`, `web/flightdeck/presentation.mjs`, `web/flightdeck/README.md`

## Retained verification runs (see `provenance.jsonl`)

1. **`tokens-check.log`** — `python3 -m src.flightdeck.tokens --check` → exit `0` (**PASS**).
2. **`manual-harness-check.log`** — `python3 -m src.flightdeck.manual_harness --check` → exit `0` (**PASS**).
3. **`gh777-ratchet.log`** — `bash test/gh777-inventory-ratchet.sh` → exit `0` (**PASS**, 0 new scripts/connects).
4. **`r1-routes-check.log`** — Real `HTMLParser` over `web/flightdeck/timeline.html` + `FlightdeckHandler.do_GET` resolving every stylesheet, script, overview link (`/flightdeck/`), and ES module import (`./presentation.mjs`) against all four entry points (`/timeline`, `/timeline/`, `/flightdeck/timeline`, `/flightdeck/timeline/`) → exit `0` (**PASS**, every route & asset returned `200`).
5. **`t3-fixtures-and-csp.log`** — Isolated CSS/CSP/no-synthetic controls + read-only T3 SQLite v2 fixture suite via `FlightdeckAggregator` → exit `0` (**PASS**):
   - Zero unresolved CSS `var(...)` references, `audit_css(timeline.css) == []`, negative control `--card` absent.
   - Zero inline `<style>`/`<script>`/`style=`/`on*` in `timeline.html`; negative control triggers on `docs/mockups/flight-dashboard/liquid-glass.html`.
   - Zero synthetic markers in `timeline.html`/`timeline.js`; negative control triggers on `liquid-glass.html`.
   - Missing DB, v1 schema drift, and missing `run_id` column all degrade to `availability="unavailable"`, `lanes=[]` (with `t3-schema-drift` error on schema/column drift).
   - Two prompts in one thread (`t3:m-A`, `t3:m-B`) maintain strict run-scoped response windows; A/B lineage counterexample binds `t3:m-CA` strictly to `t3:m-A` (not later `t3:m-B`); child without subagent row preserves `parent_thread_id="t-parent"` with `parent_prompt_id=None`; `native_title` populated only from `nativeMetadata.title`; cross-repo PR does not hijack `local/acme-app`; fixture SQLite bytes unchanged after read.
   - `>5,000` messages triggers `source.truncated=True`, `source.error="message-cap"`, `snapshot.truncated=True`, `snapshot.coverage="partial"`.
6. **`r2-scroll-baseline-red.log`** (on `a7e0cb58f`) → exit `1` (**FAIL**, reproduced R2: `shortWidth=300` pulled active row back from `500` to `100`, `offsets=[100,100]`).
7. **`r2-scroll-fixed-green.log`** (on `cbec8755e`) — Headless Chrome CDP probe executing extracted production `rowScrollers()`..`installRowScrolling()` → exit `0` (**PASS**: `shortWidth=300` → `[500,100]` with `activeRepo="a"`, `rowOffset=500`; `shortWidth=1000` → `[500,500]`; subsequent genuine user scroll of short row to `40` syncs both rows to `[40,40]`).
8. **`chrome-live-smoke.log`** (on `cbec8755e`) — Real Headless Chrome CDP against loopback `FlightdeckServer` (`127.0.0.1:8781`) → exit `0` (**PASS**):
   - `/timeline/`, `/flightdeck/timeline/`, and `/flightdeck/timeline` each rendered live 2026-12-03 T3 data (`35 prompts · 3 spawned · 5 unlinked child · 2 repos · 25 evidence-linked`) with `errors=[]`, `badResponses=[]`, `backdropFilter="blur(28px) saturate(1.45)"`, and `overviewHref="/flightdeck/"`.
   - Exercised row lock/unlock (`true -> false -> true`), search (`35 -> 0 -> 35`), and detail dialog (`open=true -> closed=true`) with distinct T3/native identity fields.
   - `/flightdeck/` existing overview rendered all 5 repo cards cleanly with `errors=[]`, `badResponses=[]`.

9. **`r4-unlinked-child-check.log`** (on `1a95f966d`) — AST check + isolated T3 SQLite fixture verifying explicit `unlinked_child` boolean (`t3:m-CU` → `True`, `t3:m-CA` → `False`, `t3:m-A` → `False`) + `manual_harness --check` + `gh777-inventory-ratchet.sh` → exit `0` (**PASS**).

Result: **PASS**.
