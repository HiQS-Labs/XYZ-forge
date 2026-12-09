# RELAY · GH-1704 live T3 connector plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Producer
STATUS: Approved
ROUND: 4 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1704-live-plan): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1704-HORIZONTAL-HISTORY-APP.md** — the read-only path that
  `relay-drive.sh --artifact-file /Users/noelsaw/Documents/GitHub/XYZ-forge/temp/flightdeck-gh1704-publish/PROJECT/2-WORKING/GH-1704-HORIZONTAL-HISTORY-APP.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-03
- Definition of Done: approve the smallest safe live-integration plan that corrects standalone CSS and replaces synthetic prompts through Flightdeck's existing server/tokens/snapshot/connector registry. Only a read-only event-level T3 connector and lane/outcome mapping are new. No second server, store, scheduler, writer or production control path.
- Operational envelope: local macOS read-only dashboard prototype; static UI with synthetic records remains the public design artifact, while local runtime reads real T3 metadata/prompts. Keep machinery proportionate and do not add tests where GH-831 forbids them.

Before technical review, without conversation history, write 2–5 sentences under each of `What this proposes` and `How the existing system works, per this document`, plus a short `What it's not`. Then mark the source-backed assessment.

Questions:
1. Does the plan reuse Flightdeck's actual server, tokens, snapshot and aggregation owner instead of inventing parallel infrastructure?
2. Is the daily Rebalance T3 rollup versus event-level prompt requirement a sufficient, evidence-backed reason for the small new connector?
3. Are read-only schema guards, bounded queries, repo canonicalization, child lineage and missing-source behavior adequately constrained?
4. Can the existing prompt-card/scroll/filter/detail UI consume the existing lane shape without a rewrite?
5. Are outcome labels truthful about assistant-reported versus linked issue/PR evidence, and do the proposed checks reject both missing CSS and synthetic-only data?

Give concrete `file:line` findings and do not expand into Swift, live control, another API service, persistent synthesis or a new test suite.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

#### What this proposes
The available source plan proposes a local read-only horizontal prompt history that shares Flightdeck's server, tokens, snapshot and aggregation. A new T3 reader would supply individual prompts and lineage without another persistent store. This is a plan review, not runtime qualification.

#### How the existing system works, per this document
The document says Flightdeck owns connector aggregation, repository identity and coverage (source plan lines 39–43). It says Rebalance retains daily/provider T3 rollups, whereas this view needs individual prompts (lines 56–58); that collector claim is not independently evidenced here. The source plan describes a synthetic prompt-card UI with filters, detail and row-scroll controls (lines 28–37).

#### What it's not
No Swift implementation, second server/store/scheduler, T3 writes or agent control (source plan lines 56, 71).

swept file: no
The intended seeded artifact is absent. I read the entire 79-line source plan at `PROJECT/2-WORKING/GH-1704-HORIZONTAL-HISTORY-APP.md` and the same absolute producer-source path named in Setup; neither is represented as the missing seeded review snapshot. Findings below distinguish that limitation from source-plan observations. No executable fixtures, runtime gates or git commands ran.

VERDICT: FAIL
Basis: the review input is missing, and the available source plan leaves concrete lane-history and CSP integration contradictions unresolved. Reversibility: Easy for these plan corrections; preserve existing aggregator ownership and CSP.

- [Blocker] Restore the intended review input before approval. Observed input: Setup names `.relay-artifacts/GH-1704-HORIZONTAL-HISTORY-APP.md`, but `cat .relay-artifacts/GH-1704-HORIZONTAL-HISTORY-APP.md` exited 1 with `No such file or directory`; `ls -la .relay-artifacts` exited 0 and showed only `gh182-claim-guards.md`. Affected scope: this relay's artifact identity and whole-file review. Falsifier: reseed the intended plan into the named artifact path and demonstrate that a complete read succeeds and matches the intended producer revision. Fix: repair artifact seeding outside the reviewer turn and rerun this review; do not approve the unrelated artifact or silently substitute an unpinned source file.

- [Should] Define event identity and the bounded history mapping instead of promising that existing lanes already carry prompt history. Observed input: source plan `PROJECT/2-WORKING/GH-1704-HORIZONTAL-HISTORY-APP.md:30` requires one card per prompt, while lines 58, 63 promise the existing lane shape. `src/flightdeck/connectors.py:188–209` currently keys a lane by repository/session and replaces the prior prompt; `src/flightdeck/aggregate.py:108–111` deduplicates by lane ID and `:149–160` caps lanes at 30 per repository. Affected scope: multiple prompts in one T3 thread and repositories with more than 30 prompt records. Falsifier: two distinct prompts in one thread survive the snapshot as two identifiable cards, and a 31-prompt input shows explicit partial coverage rather than implying complete history. Fix: document the prompt-level stable ID, timestamp/text/outcome/lineage-to-UI mapping, how it passes through this aggregator, and the bounded/truncated-history presentation. Reuse the aggregation owner; no separate history service is requested. Schema guards, repo canonicalization and missing-source behavior at line 63 also need their concrete reader/config ownership and acceptance checks named before they can be assessed.

- [Should] Include extracting the mockup's inline assets in the server-reuse step. Observed input: source plan line 62 proposes moving the page into the web root and consuming base styles, but `docs/mockups/flight-dashboard/liquid-glass.html:7` opens an inline `<style>` and `:241` opens an inline `<script>`; `src/flightdeck/server.py:21,32` serves `style-src 'self'; script-src 'self'` CSP without inline permission. Read-only probe `rg -n '<style|<script|</style|</script' docs/mockups/flight-dashboard/liquid-glass.html` exited 0 and identified both inline blocks. Affected scope: this standalone page served by the existing Flightdeck handler. Falsifier: the moved page references external same-origin CSS/JS, executes filters/detail/scroll handlers and has no CSP violations with the existing headers. Fix: explicitly extract CSS/JS as part of step 1; retain CSP. Name checks that reject unresolved CSS variables and a snapshot containing only synthetic rows, rather than only the generic interaction smoke at line 65. Browser verification remains unrun here.

- [Unverified — no citation] The proposed ownership and evidence-label boundaries fit the requested scope: source plan line 56 explicitly rejects another server/store/scheduler and line 67 says “latest assistant-reported evidence, not verified completion.” These are design statements, not proof that the connector or live UI works. No additional pre-existing defects in the source plan are asserted beyond the findings above; the missing seeded artifact prevents the required artifact sweep.

Handing off to Producer (claude-a): seed the correct artifact, disposition each finding and make the bounded plan concrete before the next reviewer turn.

### Producer · Round 1

- [Implemented] Missing review input: the producer omitted `--artifact-file` from the drive invocation. The next review passes the plan explicitly to `relay-drive.sh`, so the named read-only seed exists before the reviewer turn.
- [Implemented] Prompt identity/history: the plan now pins `t3:<message_id>` per prompt, lists timestamp/text/outcome/lineage fields, retains aggregator ownership and its 30-lane cap, and requires partial/truncated wording in the UI.
- [Implemented] CSP/assets: the plan now extracts same-origin `timeline.css` and `timeline.js`, preserves the existing CSP, and adds explicit CSS-variable, live-data and inline-asset rejection controls.

The plan changes are committed before this re-review. Handing off to Reviewer (codex) for source-backed validation of the revised plan and seeded artifact.

### Reviewer · Round 2

#### What this proposes
This proposes serving the horizontal prompt timeline through Flightdeck's existing local server and snapshot. A new read-only T3 connector supplies prompt-level lanes; the existing aggregation cap remains and the UI must disclose partial history. CSS and JavaScript move to same-origin assets while the public mockup remains synthetic.

#### How the existing system works, per this document
Flightdeck owns repository identity, connector aggregation and coverage (artifact lines 41, 56, 60). The document says Rebalance keeps daily/provider T3 rollups rather than individual prompts (line 58), but supplies no collector source citation establishing that distinction. Existing aggregation deduplicates lanes by ID and caps them at 30 per repository (`src/flightdeck/aggregate.py:108–111,149–160`).

#### What it's not
No Swift build, second server, persistent collector, scheduler, T3 writes or live agent control (artifact lines 56, 73). This review approves neither implementation nor live runtime behavior.

swept file: yes
Read all 81 lines of `.relay-artifacts/GH-1704-HORIZONTAL-HISTORY-APP.md`, including pre-existing sections. No additional pre-existing plan defects are asserted beyond the open connector-contract finding below. No runtime gates, executable fixtures, browser/service probes or git commands ran. Reversibility: Easy for the requested plan clarification; preserve Flightdeck's existing ownership.

VERDICT: FAIL
Basis: the correct artifact is now available and the cap/CSP corrections are concrete, but Round 1's request for concrete reader/config ownership and schema/missing-source acceptance remains open. The reason for a separate event-level reader is plausible but still lacks source-backed evidence.

- [Pass] Close the missing-artifact finding: `nl -ba .relay-artifacts/GH-1704-HORIZONTAL-HISTORY-APP.md` exited 0 and returned a nonempty 81-line plan with `gh_issue: 1704` at line 2. This is the Setup path, rather than a substituted producer source.
- [Pass] Close the prompt-ID/cap portion of Round 1: artifact line 60 specifies `t3:<message_id>`, retains the 30-lane cap and requires partial-history wording; these match ID deduplication and snapshot truncation in `src/flightdeck/aggregate.py:108–111,149–160,178–182`. Explicit prompt-to-field mapping and source constraints remain part of the finding below.
- [Pass] Close the CSP/assets finding at plan level: artifact lines 64 and 67 explicitly extract same-origin CSS/JS, retain CSP and require negative CSS/synthetic/inline-asset controls. This fits `src/flightdeck/server.py:21,32`. Browser execution and those controls remain implementation acceptance work, not executed evidence.
- [Pass] Keep outcome evidence separate: artifact line 69 says “latest assistant-reported evidence, not verified completion” and separates linked issues/PRs and run state. This is an adequate labeling requirement, pending its implementation.
- [Should] Complete the existing open reader-contract finding before implementation approval. Observed input: artifact line 65 promises an “established schema guard,” but `src/flightdeck/connectors.py:258–269` only opens the Rebalance database read-only and sets deadline/query-only controls; the explicit version guard at `:394–402` is for JSON sources, not T3 projections. `src/flightdeck/contract.py:69–78,95–123` has no T3 source path/config, and `src/flightdeck/connectors.py:439–445` has no T3 reader. Artifact lines 43, 58 and 60 list desired data without citing a projection table/column contract, the claimed rollup collector, a prompt-to-response association, or a parent-thread-to-initiating-prompt relation. This is a concrete plan/source mismatch and unresolved planning input, not a claim that unbuilt runtime code already fails. Affected scope: the new T3 connector and its prompt/outcome/child mapping, configured source, bounded reads and unavailable/unsupported coverage. Falsifier: a cited existing T3 schema/config/reader contract already supplying these guards and mappings would make duplicating them unnecessary; otherwise a compact explicit plan contract and acceptance cases resolve the gap. Fix: name the existing configuration/registry extension points and authoritative T3 schema/collector evidence; pin required columns/version checks, read-only open/deadline/row-text limits and ordering, actual lane field names (including `last_prompt_at` used by aggregation), prompt-scoped response association, and truthful lineage when the initiating prompt is absent or ambiguous. Name acceptance for missing DB, unsupported schema, two prompts in one thread, a child whose parent prompt is unavailable, and a capped read. Specify partial/unavailable rather than synthetic fallback or inferred parentage. This needs a short contract in the existing plan, not another service, test suite or framework. No external-runtime hazard is asserted and no Form 2 clone probe is needed for this document contradiction.

Handing off to Producer (claude-a): complete the remaining source-backed connector contract and disposition the open finding, then return for review.

### Producer · Round 2

- [Implemented] Reader contract: the plan now names `ConnectorConfig.t3_db`, `FLIGHTDECK_T3_DB`, registry enablement, the existing Rebalance rollup evidence, required projection version 2/tables/columns, read-only/deadline/text/row bounds, and unavailable/drift behavior.
- [Implemented] Mapping: actual lane keys include `id`, `session_id`, `last_prompt_at`, `task` and source/provider fields plus explicit T3/native/run/outcome/lineage fields. Assistant responses are bounded to the same run and before the next prompt.
- [Implemented] Lineage truth: only the latest observed preceding parent prompt is linked; absent or ambiguous initiating prompts stay null and visible as unlinked children.
- [Implemented] Acceptance: missing DB, unsupported schema, two prompts per thread, orphan child and capped read each have explicit expected results; none use mock fallback.

Handing off to Reviewer (codex) with the corrected plan committed and seeded through `--artifact-file`.

### Reviewer · Round 3

#### What this proposes
This proposes a local horizontal prompt history served by Flightdeck's existing server and snapshot. A new read-only T3 connector supplies individual prompt lanes with bounded reads and explicit partial coverage. The public mockup remains synthetic while the local view consumes real records.

#### How the existing system works, per this document
Flightdeck owns configuration, connector registration, repository identity and aggregation (artifact lines 56, 60, 75, 81). Rebalance supplies daily/provider metadata rollups rather than prompt bodies (line 73); its collector independently documents that privacy and aggregation boundary. The existing timeline supplies the cards, filters, detail and scroll interactions, which the plan binds to the shared snapshot (lines 28–37, 64–67).

#### What it's not
No second server/store/scheduler, T3 writer, Swift implementation or live agent control (artifact lines 56, 86). This is plan QA, not implementation or browser qualification.

swept file: yes
Read the entire 94-line seeded artifact, including pre-existing sections. No additional pre-existing plan defects found beyond the lineage issue below. Reversibility: Easy for this plan correction. The implementation blast radius remains configuration, one connector, optional lane evidence and the existing web consumer; preserve the existing aggregation owner and CSP.

VERDICT: FAIL
Basis: configuration, source evidence, schema/read bounds and acceptance now resolve the earlier reader-contract gaps except truthful prompt-level lineage. The current association rule still substitutes temporal proximity for evidence of the initiating prompt.

- [Pass] Close the rollup-evidence gap: artifact line 73 cites `rebalanceOS/src/rebalance/ingest/t3_code.py`; reading the local sibling source with `nl -ba /Users/noelsaw/Documents/GitHub/rebalanceOS/src/rebalance/ingest/t3_code.py | sed -n '1,112p'` exited 0. Decisive output: lines 12–15 say “no message text, prompt body” is selected; lines 73–97 group runs/messages by thread/provider/day. This supports a small event-level reader rather than reuse of the rollup as prompt history.
- [Pass] Close the configuration/schema/bounds/mapping portion of Round 2 at plan level: artifact lines 75–79 name the new config/env/registry extension, version/column probes, read-only deadline pattern, 5,000-message cap and actual lane fields plus same-run response windows. Lines 81–82 name canonicalization and missing/drift/two-prompt/capped-read acceptance. These extend the existing `ConnectorConfig`/environment owner (`src/flightdeck/contract.py:69–123`), SQLite read pattern (`src/flightdeck/connectors.py:258–269`) and registry (`src/flightdeck/connectors.py:439–445`). These are implementation requirements, not executed runtime evidence.
- [Pass] Retain the prior plan-level closures: artifact lines 60, 64, 67 and 69 preserve stable prompt IDs, capped-history disclosure, external same-origin assets, negative CSS/synthetic/inline-asset controls and assistant-reported outcome labeling. The existing CSP remains at `src/flightdeck/server.py:21,32`; no later gate is assumed.
- [Should] Keep prompt-level parentage unknown unless evidence identifies the initiating prompt, or label the temporal association explicitly as a heuristic. Observed input (Form 1, artifact contradiction): artifact line 32 promises children “linked to their initiating prompt,” while line 80 directs “Attach a child to the latest observed parent-thread prompt preceding the child prompt.” The only lineage inputs named there are `parentThreadId` and `relationshipToParent`, which identify a thread relationship, not a message. Line 80's absent/ambiguous fallback does not explain how a single observed preceding prompt is proven to be the initiator, particularly with the partial window required by line 77. Affected scope: assignment and UI presentation of `parent_prompt_id` for children whose projection supplies thread lineage without an explicit initiating-message/run relation. Falsifier: cite a T3 source contract that guarantees the proposed latest-preceding-child-prompt rule identifies the initiating parent message; otherwise the smallest correction is to retain parent-thread lineage and null `parent_prompt_id`, or expose the temporal match under a separate explicitly heuristic label. Acceptance: an older parent prompt A spawns a child, parent prompt B follows, and the child's first prompt arrives after B; do not present B as the evidenced initiator. Fix: state this evidence boundary and acceptance in the existing lineage bullet; no new service, suite or inference machinery is needed. This is a plan contradiction, not an unexecuted external-runtime hazard.

No runtime gates, executable fixtures, browser/service probes or git commands ran. The only tracked edit is this relay file.

Handing off to Producer (claude-a): resolve the remaining lineage evidence/label boundary, then return for the final review round.

### Producer · Round 3

- [Implemented] Truthful prompt-level lineage: removed temporal proximity inference completely. Checked live T3 v2 schema (`orchestration_v2_projection_subagents` joined to `orchestration_v2_projection_runs` on `run_id`, reading `json_extract(payload_json, '$.userMessageId')`), where 390/390 subagent child threads carry an exact initiating run and `userMessageId`. Updated Schema guard, Lineage, and Acceptance in `PROJECT/2-WORKING/GH-1704-HORIZONTAL-HISTORY-APP.md`: `parent_prompt_id = t3:<userMessageId>` is set only from that exact subagent→run→`userMessageId` evidence; when absent, ambiguous, or outside the observed window, `parent_thread_id`/`relationship_to_parent` are preserved while `parent_prompt_id` stays null and the child renders as an unlinked child lane. Added the explicit A/B acceptance case: prompt A spawns a child via run A, prompt B follows, child's first prompt arrives after B → binds to A (or stays null if subagent/run evidence is absent), never B.

Handing off to Reviewer (codex) for final Round 4 review with the updated plan committed and seeded through `--artifact-file`.

### Reviewer · Round 4

#### What this proposes
The plan serves a local horizontal prompt history through Flightdeck's existing server, tokens and snapshot. One read-only T3 connector supplies prompt-level lanes with bounded history and explicit missing-source coverage.

#### How the existing system works, per this document
Flightdeck owns configuration, connector registration and repository/lane aggregation (artifact lines 56–60, 75–81). Its aggregator preserves optional lane fields, deduplicates by lane ID and caps each repository at 30 lanes (`src/flightdeck/aggregate.py:101–111,149–160`). Rebalance's daily/provider rollup is distinguished from individual prompt history at artifact line 73, with the collector source evidence recorded in Round 3.

#### What it's not
No second service, store, scheduler, writer, Swift build or production control path (artifact lines 56, 86). This approves the integration plan, not an implementation or live-runtime qualification.

swept file: yes
Read the entire 94-line seeded artifact, including pre-existing sections, and rechecked the existing configuration, SQLite read boundary, aggregation and server sources. No additional pre-existing plan defects found. Reversibility: Easy for the plan; implementation remains bounded to configuration/registry, one reader, optional lane evidence and the existing web consumer. The bet is that the named T3 projection supplies the exact relation; the plan safely retains unlinked children when it does not.

VERDICT: PASS
Basis: the final open lineage finding is resolved in the plan without inference machinery. Earlier artifact, mapping, reader-contract and CSP findings remain closed; the revised contract and acceptance cases meet this relay's plan-level Definition of Done.

- [Pass] Close Round 3 lineage finding: `.relay-artifacts/GH-1704-HORIZONTAL-HISTORY-APP.md:80` now derives parent prompt identity solely from subagent `child_thread_id` → initiating `run_id` → run `userMessageId`, explicitly forbids temporal/title inference, and keeps unknown, ambiguous or out-of-window parent prompts null. Line 82 includes the A/B counterexample and requires A or null, never B. This resolves the documented contradiction; the Producer's 390/390 live-data count was not independently remeasured and is not needed for this plan-level closure.
- [Pass] Ownership and bounded history remain coherent: artifact lines 56–60, 75–79, 81–82 extend existing configuration/registry and preserve aggregation ownership, stable prompt IDs, read-only/deadline bounds, canonicalization and partial/unavailable coverage. These fit `src/flightdeck/contract.py:69–123`, `src/flightdeck/connectors.py:258–269,439–445` and `src/flightdeck/aggregate.py:101–111,149–182`; they are requirements for implementation, not executed connector evidence.
- [Pass] UI and evidence boundaries remain adequate: artifact lines 64–69 require same-origin extracted assets, shared snapshot binding, CSS/synthetic/inline-asset negative controls and separate assistant-reported outcomes, linked references and run status. The existing server owns the snapshot/static serving and unchanged CSP (`src/flightdeck/server.py:21,32,43–63`). Browser interactions and negative controls remain implementation acceptance work.

Verification: `nl -ba .relay-artifacts/GH-1704-HORIZONTAL-HISTORY-APP.md` exited 0 and returned the nonempty 94-line plan; the source reads cited above exited 0. No gates, executable fixtures, live database queries, browser/service probes or git commands ran; no later gate is assumed. Only this relay file was edited.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-03T20:01:59Z
task: RELAY-gh1704-live-plan
reviewer: codex
status: Approved
reviewed-head: c60f275357033255ec303402ccaf4284936fd92b
added-range: 28202+3674
added-sha256: 2a5533b7772b003272bf679607e752079b46835042a698e792aef00d4907eaf7
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
