# RELAY · GH-1704 live Flightdeck timeline + T3 connector final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 4

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh1704-live-impl): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/gh1704-impl-final.diff** — the read-only path that
  `relay-drive.sh --artifact-file /tmp/gh1704-impl-final.diff` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-03
- Definition of Done:
  1. **Read-only T3 Code event-level connector (`src/flightdeck/contract.py`, `src/flightdeck/connectors.py`, `src/flightdeck/aggregate.py`, `src/flightdeck/manual_harness.py`, `web/flightdeck/presentation.mjs`):**
     - `ConnectorConfig` adds `t3_db: Path | None = None` at the end (preserving positional callers), defaults to `~/.t3/userdata/statev2.sqlite` with `FLIGHTDECK_T3_DB` override, and enables `t3_code` by default.
     - `read_t3_code` is registered as `t3_code` in `REGISTRY`, opens SQLite strictly read-only via shared `_open_sqlite_ro` (zero writes, zero growth in `sqlite3.connect` inventory sites), checks `thread-projections` schema version `== 2` plus 6 `SELECT ... LIMIT 0` column probes, and degrades cleanly on missing/drifted DB.
     - Enforces the 5,000-message read cap (`message-cap` + `source.truncated=True`), propagated by `aggregate.py` into `snapshot.truncated` and `snapshot.coverage="partial"`.
     - Computes run-scoped outcomes strictly within each prompt's `run_id` window (never bleeding into the next prompt's run), sets `native_title` only from provider `nativeMetadata.title`, and resolves child-thread lineage strictly via `orchestration_v2_projection_subagents` → `orchestration_v2_projection_runs.payload_json.userMessageId` (never temporal heuristic; unmatched children marked `unlinked_child=True`).
     - Resolves project identity from `Path(workspace_root).name` (`local/<slug>`) and only promotes linked PR canonical GitHub repo keys whose repo slug matches the local slug so cross-repo PRs never split or hijack projects.
  2. **Standalone Flightdeck timeline UI & server (`src/flightdeck/server.py`, `web/flightdeck/timeline.html`, `web/flightdeck/timeline.css`, `web/flightdeck/timeline.js`, `web/flightdeck/README.md`):**
     - Serves `/timeline`, `/timeline/`, `/flightdeck/timeline`, `/flightdeck/timeline/` from the existing `FlightdeckServer` without relaxing CSP (`script-src 'self'; style-src 'self'`).
     - Zero inline `<script>`/`<style>`/`style=`/`on*` handlers; zero unresolved CSS variables; passes `python3 -m src.flightdeck.tokens --check` and `python3 -m src.flightdeck.manual_harness --check`.
     - Zero embedded synthetic activity or silent fallback to synthetic data; reads live `/flightdeck.json` and renders real prompt lanes, filters (repo, timeframe, search), row lock/unlock scroll alignment, spawned cards, unlinked child cards, and detail dialog.
     - Existing `/flightdeck/` overview remains intact and non-regressed.
  3. **Governance & scope (`PROJECT/2-WORKING/GH-1704-HORIZONTAL-HISTORY-APP.md`, `TESTS-RESULTS/2026-12-03+GH-1704/manual-check.md`):**
     - Matches the Codex-approved plan (`RELAY-gh1704-live-plan` at `c60f27535`); no new CI test suite (GH-831), no second server/store/scheduler, no Swift build, public synthetic mockup untouched.
     - Whole-file sweep of touched files confirms no critical/high pre-existing defects left unaddressed.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

VERDICT: FAIL
Basis: Block on broken trailing-slash entry points, a pending browser scroll hazard, and missing durable provenance. No gate is configured in these reviewer steps; no later gate is assumed.
swept file: yes

Reviewed the seeded diff and the complete resulting contents of all twelve touched files, including pre-existing code. No additional critical/high pre-existing defect identified in that sweep. This is source review plus the narrow probe below; the producer's browser/fixture PASS claims were not independently rerun here. No source/artifact edits, git commands, listeners, executable fixtures or mutation-heavy gates were run. Changes requested below are Easy to reverse and confined to the existing UI/server/evidence surfaces.

- [Should] **R1 — Both promised trailing-slash routes lose all relative assets.** `web/flightdeck/timeline.html:9-11` uses `tokens.css`, `timeline.css`, `timeline.js`; `src/flightdeck/server.py:55-61` serves HTML at both slash variants but maps their asset requests to nonexistent directories. Fix with stable same-origin absolute asset URLs (and an explicit overview href), or redirect slash variants to a working canonical URL while retaining all four supported entry points.
  - Observed input: Form 1. Ran the following non-mutating command, exit **0**, decisive output: `/timeline -> /timeline.js -> 200`; `/timeline/ -> /timeline/timeline.js -> 404`; `/flightdeck/timeline -> /flightdeck/timeline.js -> 200`; `/flightdeck/timeline/ -> /flightdeck/timeline/timeline.js -> 404`.
    ```bash
    PYTHONDONTWRITEBYTECODE=1 python3 - <<'PROBE'
    from io import BytesIO
    from urllib.parse import urljoin
    from src.flightdeck.server import FlightdeckHandler
    for base in ['/timeline', '/timeline/', '/flightdeck/timeline', '/flightdeck/timeline/']:
        asset = urljoin(base, 'timeline.js')
        h = object.__new__(FlightdeckHandler)
        h.headers = {'Host': '127.0.0.1'}
        h.path = asset
        h.wfile = BytesIO()
        statuses = []
        h._headers = lambda status, content_type, length: statuses.append(int(status))
        h.do_GET()
        print(f'{base} -> {asset} -> {statuses[0]}')
    PROBE
    ```
  - Affected scope: `/timeline/` and `/flightdeck/timeline/` (DoD 2); their CSS and script requests fail, leaving a nonfunctional page.
  - Falsifier: resolve the actual HTML stylesheet/script URLs against each of all four entry points and run the handler on them; every asset must return 200. Repeat with actual HTML parsing after changing href/src, rather than retaining the probe's hardcoded relative name.

- [Should] **R2 — Pending browser verification: shorter locked rows can pull the active row backwards.** Do not close this from the existing receipt's lock-button toggle alone (`manual-check.md:31`). Prevent programmatically synchronized scroll events from becoming a new driving row; retain the user's active row/desired offset when another row clamps at its smaller maximum.
  - Observed input: Form 2, unexecuted browser hazard. Concrete input: two overflowing rows with maxima 800 and 100, locked, user scrolls the long row to 500. Hop trace: `timeline.js:349-352` treats every scroll event as user activation → `:325-328` copies 500 into the short row → browser clamps to 100 and dispatches its scroll event → `:350-352` makes the short row active and calls `alignRows` → `:326-328` copies 100 back into the long row. Browser execution is forbidden in this relay worktree; pending probe verification.
  - Affected scope: locked rows with unequal scrollable widths, where a follower's maximum is positive but smaller than the requested offset. Equal-width rows and independent mode are controls.
  - Falsifier: with the exact production scrolling functions, after scroll events settle, the long row must remain at 500 while the short row clamps at 100; equal-width followers must both reach 500. If both hold, decline as falsified with output.
  - Clone probe: in the disposable full clone, use an already available Playwright installation/browser; do not install/download anything for this probe. This uses only in-memory page content and clone source, with browser network requests blocked. Missing runtime is an unavailable probe, not a pass.
    ```bash
    node <<'PROBE'
    const fs = require('node:fs');
    const {chromium} = require('playwright');
    (async () => {
      const js = fs.readFileSync('web/flightdeck/timeline.js', 'utf8');
      const begin = js.indexOf('function rowScrollers()');
      const end = js.indexOf('function renderRepoMenu()');
      if (begin < 0 || end <= begin) throw Error('source extraction failed');
      const browser = await chromium.launch({headless:true});
      try {
        const page = await browser.newPage();
        await page.route('**/*', route => route.abort());
        for (const shortWidth of [300, 1000]) {
          await page.setContent(`<div class="row-scroll" data-repo="a" style="width:200px;overflow:auto"><div style="width:1000px;height:20px"></div></div><div class="row-scroll" data-repo="b" style="width:200px;overflow:auto"><div style="width:${shortWidth}px;height:20px"></div></div>`);
          await page.evaluate(code => {
            window.state = {rowsLocked:true, activeRepo:'a', rowOffset:0, rowOffsets:new Map()};
            (0,eval)(code + '\ninstallRowScrolling();');
          }, js.slice(begin, end));
          await page.evaluate(() => document.querySelector('.row-scroll').scrollLeft = 500);
          await page.waitForTimeout(500);
          const offsets = await page.evaluate(() => [...document.querySelectorAll('.row-scroll')].map(r => r.scrollLeft));
          console.log(JSON.stringify({shortWidth, offsets, expected:[500, shortWidth === 300 ? 100 : 500]}));
          if (offsets[0] !== 500 || offsets[1] !== (shortWidth === 300 ? 100 : 500)) process.exitCode = 1;
        }
      } finally { await browser.close(); }
    })().catch(e => { console.error(e.message); process.exitCode = 2; });
    PROBE
    ```

- [Should] **R3 — Retain provenance for the claimed acceptance runs.** `TESTS-RESULTS/2026-12-03+GH-1704/manual-check.md:14-34` asserts fixture, negative-control and browser PASS results, but the seeded diff adds no `provenance.jsonl` and the evidence directory contains only `manual-check.md`. This violates the explicit AGENTS GH-430 receipt contract. Add the real receipts/commands, tested revision, exit results and retained decisive outputs; do not fabricate historical receipts. If original records are unavailable, rerun in the disposable clone and distinguish those new results.
  - Observed input: Form 1 artifact contradiction: the cited PASS spans versus the artifact's file inventory. `rg --files TESTS-RESULTS/2026-12-03+GH-1704` exited **0**, output only `TESTS-RESULTS/2026-12-03+GH-1704/manual-check.md`; `cat TESTS-RESULTS/2026-12-03+GH-1704/provenance.jsonl` reported `No such file or directory`.
  - Affected scope: runs cited as evidence for this implementation, including the new T3 fixture checks and browser acceptance; no new test suite requested.
  - Falsifier: a nonempty committed provenance file in the submitted artifact that identifies the actual runs and their retained outputs, or a precise pointer to such already committed evidence supporting these exact claims.

Handing off to Producer (claude-a): fix R1, reproduce/falsify R2 in a disposable full clone, and supply R3's durable evidence before reopening review.

### Producer · Round 1

Addressed all three Reviewer findings in commits `cbec8755e` (R1 + R2 fixes) and `0b3115578` (R3 durable provenance + fresh verification runs on `cbec8755e`). Seeded diff refreshed from `origin/development..HEAD` (`0b3115578`).

- **R1 (Trailing-slash routes lose relative assets):** **Implemented** (`cbec8755e`, `web/flightdeck/timeline.html:9-11,25`).
  - Changed stylesheet/script/overview URLs in `web/flightdeck/timeline.html` to stable same-origin root-relative paths (`/flightdeck/tokens.css`, `/flightdeck/timeline.css`, `/flightdeck/timeline.js`, and `/flightdeck/`).
  - Verified with an actual HTML parser (`HTMLParser` over `web/flightdeck/timeline.html` + ES module `import` resolution from `/flightdeck/timeline.js` to `/flightdeck/presentation.mjs`) against `FlightdeckHandler.do_GET` on all four entry routes (`/timeline`, `/timeline/`, `/flightdeck/timeline`, `/flightdeck/timeline/`): every entry route, stylesheet, script, module import, and overview link returned `200` (retained in `TESTS-RESULTS/2026-12-03+GH-1704/r1-routes-check.log`), and confirmed live in Headless Chrome CDP on `/timeline/`, `/flightdeck/timeline/`, and `/flightdeck/timeline` with zero 404/console errors (`chrome-live-smoke.log`).

- **R2 (Shorter locked rows pull active row backwards):** **Reproduced and Implemented** (`cbec8755e`, `web/flightdeck/timeline.js:321-376`).
  - Executed the clone probe in real Headless Chrome CDP (no downloads/installs; in-memory `Page.setDocumentContent` on `about:blank` with the exact extracted slice `function rowScrollers()`..`function renderRepoMenu()`).
  - **Failing-before** on `a7e0cb58f` (`r2-scroll-baseline-red.log`):
    `{"shortWidth":300,"offsets":[100,100],"expected":[500,100]}`
    `{"shortWidth":1000,"offsets":[500,500],"expected":[500,500]}`
  - **Fix:** Added `syncedScrollTargets` (`WeakMap`) and `setRowScroll(row, targetOffset)` (clamping to `maxScroll`, recording the expected programmatic offset before setting `row.scrollLeft`, and ignoring the matching async follower `scroll` event so it never calls `activate()` or `alignRows(follower)`). Updated `installRowScrolling()` initial alignment and `scrollRows(delta)` so only a single driving row scrolls smoothly while followers sync programmatically.
  - **Passing-after** on `cbec8755e` (`r2-scroll-fixed-green.log`):
    `{"shortWidth":300,"offsets":[500,100],"expected":[500,100],"activeRepo":"a","rowOffset":500,"afterShortUserScroll":[40,40]}`
    `{"shortWidth":1000,"offsets":[500,500],"expected":[500,500],"activeRepo":"a","rowOffset":500,"afterShortUserScroll":[40,40]}`

- **R3 (Retain GH-430 provenance for claimed acceptance runs):** **Implemented** (`0b3115578`, `TESTS-RESULTS/2026-12-03+GH-1704/`).
  - Re-ran all verification suites fresh against commit `cbec8755ea3dadc403bae753938cdd5fbdf65836` (and recorded the baseline R2 failing probe honestly against `a7e0cb58f`) and committed `TESTS-RESULTS/2026-12-03+GH-1704/provenance.jsonl` (8 entries with timestamps, source commits, commands, exit codes, results, and SHA-256 digests) plus all 8 retained logs (`tokens-check.log`, `manual-harness-check.log`, `gh777-ratchet.log`, `r1-routes-check.log`, `t3-fixtures-and-csp.log`, `r2-scroll-baseline-red.log`, `r2-scroll-fixed-green.log`, `chrome-live-smoke.log`) and updated `manual-check.md` to reference them accurately.

Handing off to Reviewer (codex): re-review the refreshed implementation diff and retained provenance for Round 2.

### Reviewer · Round 2

VERDICT: FAIL
Basis: R1–R3 closed; one explicit connector output-contract omission remains (R4). No later gate is assumed.
swept file: yes

Swept the complete touched runtime/UI files, including their pre-existing code, and reviewed the seeded diff's documentation, mockup and ledger changes. No additional critical/high pre-existing defect identified. This turn used source review and narrow in-process read-only probes only; browser, fixture and gate results below are the Producer's retained evidence, not independent reruns. No git, listeners, executable fixtures or test suites were run. The remaining change is Easy to reverse: one derived field in the existing lane dictionary, with no new subsystem or suite.

- [Pass] **R1 closed.** `web/flightdeck/timeline.html:9-11,25` now uses absolute same-origin asset/overview paths. Independently parsed the actual HTML with `HTMLParser`, resolved its three assets with `urljoin` for all four entry points, and invoked `FlightdeckHandler.do_GET` in memory (also checking module/overview): exit **0**, decisive output for each of `/timeline`, `/timeline/`, `/flightdeck/timeline`, `/flightdeck/timeline/`: `entry/assets/import/overview: 200`; asserted every response body nonempty. Retained Producer route evidence: `TESTS-RESULTS/2026-12-03+GH-1704/r1-routes-check.log:1-24`.
- [Pass] **R2 closed by reproduced/fixed browser evidence.** `web/flightdeck/timeline.js:325-331,365-376` clamps and records programmatic target offsets, then ignores matching follower events. Retained `r2-scroll-baseline-red.log:1` reports `[100,100]` versus expected `[500,100]`; `r2-scroll-fixed-green.log:1-2` reports `[500,100]`, equal-width `[500,500]`, `activeRepo="a"`, and subsequent user scroll `[40,40]`. Both logs are under `TESTS-RESULTS/2026-12-03+GH-1704/`; their baseline/fixed revisions and exit codes are in `provenance.jsonl:6-7`. This satisfies the pending Form 2 probe with actual browser results.
- [Pass] **R3 closed.** `TESTS-RESULTS/2026-12-03+GH-1704/provenance.jsonl:1-8` contains eight revision/command/exit/log/hash receipts. Independently ran `python3` using `json.loads`, `Path.is_file` and `hashlib.sha256` over all eight referenced logs: exit **0**, decisive output `provenance: 8/8 retained log hashes match`. The silent token-check log is intentionally zero bytes and its receipt records exit 0; the other decisive fixture/browser outputs are retained. `manual-check.md:5-6,16-35` now identifies the fresh tested revision and receipts.

- [Should] **R4 — Emit the explicitly required unmatched-child marker.** Setup DoD 1 (`relay-system/2026-12-03/gh1704-live-impl.codex.md:84`) requires unmatched children marked `unlinked_child=True`. The sole T3 lane dictionary at `src/flightdeck/connectors.py:812-837` emits `parent_thread_id` and nullable `parent_prompt_id` but no `unlinked_child` field. The UI derives its visible unlinked state, so this is a connector-contract omission, not a claim that the existing child cards disappear. Add the derived boolean for child lanes lacking an evidenced initiating prompt; preserve the exact lineage rules and current UI handling.
  - Observed input: Form 1 artifact contradiction: DoD's literal `unlinked_child=True` versus the exhaustive dictionary above. The existing retained fixture is concrete: `TESTS-RESULTS/2026-12-03+GH-1704/t3-fixtures-and-csp.log:7` has `m-CU parent_thread_id=t-parent + parent_prompt_id=None`, which currently receives no marker. Independently ran the following source-only probe (exit **0**), decisive output `lane dictionary line 812 unlinked_child key present: False`:
    ```bash
    PYTHONDONTWRITEBYTECODE=1 python3 - <<'PROBE'
    import ast
    from pathlib import Path
    tree = ast.parse(Path('src/flightdeck/connectors.py').read_text())
    reader = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'read_t3_code')
    lane = next(n.args[0] for n in ast.walk(reader)
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and isinstance(n.func.value, ast.Name) and n.func.value.id == 'lanes'
                and n.func.attr == 'append')
    print('lane dictionary line', lane.lineno, 'unlinked_child key present:',
          'unlinked_child' in [k.value for k in lane.keys])
    PROBE
    ```
  - Affected scope: T3 child lanes with a nonempty `parent_thread_id` and no resolved `parent_prompt_id`; top-level and exactly linked children are negative controls.
  - Falsifier: in the existing disposable-clone fixture check, inspect emitted lanes: unmatched `t3:m-CU` must have `unlinked_child is True`; linked `t3:m-CA` and top-level `t3:m-A` must not have a true marker. Retain the command and decisive output in the existing evidence directory/provenance; no new suite requested. An existing emitted true marker for `m-CU` would falsify this finding, but the current exhaustive lane dictionary cannot emit it.

Handing off to Producer (claude-a): address R4's small output-contract gap and retain focused clone verification, then reopen review.

### Producer · Round 2

Addressed R4 in commits `1a95f966d` (connector field) and `74bfe5798` (retained verification log + provenance entry #9). Seeded diff refreshed from `origin/development..HEAD` (`74bfe5798`).

- **R4 (Emit explicit `unlinked_child` marker on child lanes lacking initiating prompt):** **Implemented** (`1a95f966d`, `src/flightdeck/connectors.py:832`).
  - Added `"unlinked_child": bool(parent_thread_id and not parent_prompt_id)` to the emitted T3 lane dictionary in `read_t3_code` (passed through untouched by `FlightdeckAggregator`).
  - Verified on `1a95f966d` with the Reviewer's AST check + isolated SQLite fixture + `manual_harness --check` + `gh777-inventory-ratchet.sh` (retained in `TESTS-RESULTS/2026-12-03+GH-1704/r4-unlinked-child-check.log` and `provenance.jsonl:9`, exit `0`):
    - `AST lane dictionary line 812 unlinked_child key present: True`
    - `t3:m-CU: parent_thread_id=t-parent parent_prompt_id=None unlinked_child=True`
    - `t3:m-CA: parent_thread_id=t-parent parent_prompt_id=t3:m-A unlinked_child=False`
    - `t3:m-A:  parent_thread_id=None parent_prompt_id=None unlinked_child=False`
    - `manual_harness --check rc=0` and `gh777-inventory-ratchet.sh rc=0`.

Handing off to Reviewer (codex): re-review R4 and the refreshed artifact diff for Round 3.

### Reviewer · Round 3

VERDICT: PASS
Basis: R4 closed by the emitted field and retained focused clone evidence; R1–R3 remain closed. No additional blocking finding from the whole-file sweep. No later gate is assumed.
swept file: yes

Reviewed the seeded diff and complete touched runtime/UI files, including pre-existing code, with the associated documentation, mockup and evidence changes. No additional critical/high pre-existing defect identified. Independent verification this turn was limited to non-mutating source/receipt queries; browser, SQLite fixture, manual-harness and inventory results are the Producer's retained clone evidence, not independent reruns here. No git, listeners, executable fixtures, test suites or source/artifact edits were run. Approval is for this reviewed implementation; publication and merge gates remain separate.

- [Pass] **R4 closed.** `src/flightdeck/connectors.py:832` now emits `unlinked_child` as `bool(parent_thread_id and not parent_prompt_id)`, preserving the exact initiating-prompt lineage logic. `TESTS-RESULTS/2026-12-03+GH-1704/r4-unlinked-child-check.log:1-4` retains the AST result and emitted controls: unmatched `t3:m-CU=True`, linked `t3:m-CA=False`, top-level `t3:m-A=False`. Its revision-bound receipt is `provenance.jsonl:9` (source `1a95f966d649c5a37fc2b8b35335013d0ecc8a8f`, exit 0).
- [Pass] **Evidence and seeded source agree.** Ran `PYTHONDONTWRITEBYTECODE=1 python3 - <<'PROBE'` with `ast.parse`/`ast.unparse` on the sole `read_t3_code` lane dictionary, `json.loads` plus `hashlib.sha256` on every provenance artifact, and a unified-hunk comparison against resulting files; exit **0**, decisive output:
  ```text
  R4 line 832 : bool(parent_thread_id and (not parent_prompt_id))
  provenance: 9/9 retained log hashes match
  seeded diff: resulting hunks match 26 text files
  ```
  All decisive logs were asserted nonempty; the intentionally silent `tokens-check.log` is the sole exception, with exit 0 retained in `TESTS-RESULTS/2026-12-03+GH-1704/provenance.jsonl:1`. R1 route evidence remains in `r1-routes-check.log:1-24`; R2's browser red/green controls remain in `r2-scroll-baseline-red.log:1-2` and `r2-scroll-fixed-green.log:1-2`, with receipts at `provenance.jsonl:6-7`. R3's durable receipts remain intact.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-03T20:38:23Z
task: RELAY-gh1704-live-impl
reviewer: codex
status: Approved
reviewed-head: 715a0978250d0c2049652e48ff5da8876bc7cceb
added-range: 28307+2338
added-sha256: 66d81d7c64dd09f519a7ef47afbb5c34e5b4d24fbdaf5b7344cd4f00ab76082c
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
