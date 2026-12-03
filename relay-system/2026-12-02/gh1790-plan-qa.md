# RELAY · GH-1790 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: done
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
6. **Manual relay: commit only the relay file** (`relay(gh1790-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`
- Reviewer: codex   ·   Producer: author
- Started: 2026-12-02
- Issue & scope: https://github.com/HiQS-Labs/XYZ-forge/issues/1790 (verify Form 2 closure premise — one driven smoke with a headless Producer running a Clone probe across three clone placements under default flags; zero changes to code, skills, tests, flags, or containment; zero new test suites per GH-831).
- Operational envelope: Grade strictly against the stated requirements in #1790, commensurate complexity (this is a diagnostic manual smoke recording observed runtime behavior, not a runtime or protocol change), and XYZ-forge's stated threat model (GH-564 disposable full clones, GH-831 no new tests, privacy/security scan clean). Do not demand protocol workarounds, new test suites, or changes to containment/flags/scaffold.
- Source files to verify against: `relay-automation/new-relay.sh`, `relay-automation/relay-turn-lib.sh`, `utils/py/codex-turn.py`, `utils/py/agy-turn.py`, `utils/py/relay_drive.py`, `skills/1-hourly/start-task/SKILL.md`, `TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl`, `TESTS-RESULTS/2026-11-23+GH-1587/layer-b2-smoke-relay-transcript.md`, `RELEASES-DB-FAQS.md`, `LESSONS-LEARNED.md`.
- Definition of Done:
  1. Every requirement and non-goal in #1790 (including its Consult dispositions comment) is accurately captured in `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`, with zero code/skill/test/flag/containment changes planned.
  2. The experimental protocol actually tests `producer_driven: true` via `relay-drive.sh` under default flags on both `codex-turn.sh` (required, sandboxed) and `agy-turn.sh` (secondary, unsandboxed), covering both the unaltered `verbatim` scaffold baseline and all three clone placements (`worktree-relay-scratch`, `tmpdir-sibling`, `harness-clone-sibling`) in isolated disposable sibling clones.
  3. The classification contract cleanly separates `stage_reached` (`dispatched`, `probe-read`, `clone-created`, `probe-executed` gated on `clone_created: true`), single-run `outcome` vs lane roll-up `outcome` (all five values from #1790), single-turn `relay-drive.sh` stop shapes, and in-worktree fallbacks, so an unexecuted or non-cloned probe cannot be misreported as `probe-executed`.
  4. Grounded recon (line anchors verified at `origin/development@608f3cb86`), red control for the offline TOCTOU fixture, clone identity bracketing, privacy/security-scan sanitization, rating rationale (`70/60/50/85`), and stop-on-refusal follow-up comment contract are sound and internally consistent.
- Questions for Reviewer (Codex):
  1. **Paraphrase-first (GH-1414):** Before reading supplementary source files or the issue, write 2–5 sentences each under **What this proposes**, **How the existing system works, per this document**, and **What it's not** grounded only in `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`. Then switch to source-backed validation against the repo files and #1790.
  2. Are all cited source paths, line anchors, driver/shim flags, and single-turn stop shapes accurate at `608f3cb86`?
  3. Does the verbatim + 3-placement matrix (with `codex-turn.sh` and `agy-turn.sh` in separate disposable sibling clones) genuinely isolate instruction-policy refusal (`refused-policy`), OS sandbox denial (`refused-sandbox`), and clone-placement boundaries without distorting default `relay-drive.sh` behavior?
  4. Is the classification contract (`stage_reached`, `clone_created`, `ran_in_worktree_without_clone`, per-run vs lane roll-up `outcome`, `after_fix_sync`, `inconclusive` retry-once) airtight — or is there any concrete runtime case it would misclassify?
  5. What prevents an unchanged/non-driven run or decorative fixture from passing acceptance? Are the offline fixture red control, `producer_driven: true` proof, identity bracket, and privacy/security-scan checks sufficient?
  6. Is the persisted rating (`pri 70 / sev 60 / appeal 50 / effort 85`) grounded in the recurrence/consequence evidence and consistent with `RELEASES-DB-FAQS.md`?
  7. End your review block with `swept file: yes` (or `no`), `VERDICT: PASS` (with `STATUS: Approved` and `NEXT: done` if ready) or `VERDICT: FAIL` (with `STATUS: Open` and `NEXT: Producer`), and a non-empty `Basis:` line.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

**What this proposes**

The plan measures whether a driven headless Producer can carry out a Reviewer's offline Form 2 clone probe. It uses Codex and Agy, with a verbatim control and three target placements per lane, and retains the driving logs, transcript, and clone evidence. The intended result is a record of the stage each run reached and the reason it stopped.

**How the existing system works, per this document**

The Reviewer supplies a probe and hands off to the Producer, whose disposable-clone execution can resolve the finding. Driven turns run in a detached worktree and are told to avoid git, even though the probe calls for a clone. Codex receives workspace-write sandbox flags, and the plan describes Agy as running without the same OS sandbox.

**What it's not**

This is a manual smoke of the shipped relay and a report of the behavior observed. It excludes changes to production code, skills, flags, containment, tests, and closure policy. Any refusal would inform candidate follow-ups without selecting a protocol change.

**Findings**

Plan line numbers refer to `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`.

- [Blocker] Pin the Producer shim's actor and the disposable clone's tick root in each invocation. Observed input: Step 4 at plan :111 sets `--builder <prod-id>` but omits `CODEX_AGENT` and `AGY_AGENT`. The driver sets `RELAY_AGENT` and `RELAY_ROLE` (`utils/py/relay_drive.py:1270–1283`) and inherits the rest (:1343–1348). A clean shell therefore hits `CODEX_AGENT required` or `AGY_AGENT required`, and a stale `CODEX_AGENT=codex-rev` from Step 3 defers without a model call (`utils/py/codex-turn.py:29–40`, `utils/py/agy-turn.py:347–361`). The driver also honors an inherited `TICK_REPO_ROOT` (:461–477). Affected scope: all Producer attempts, including fresh retries. Falsifier: the plan specifies `CODEX_AGENT=codex-prod` or `AGY_AGENT=agy-prod` per lane and pins the same cell-local tick root for seeding and driving. These are actor and checkout bindings for the shipped shims.

- [Blocker] Capture clone evidence before the worktree is removed. Observed input: plan :113 and :117 put P1 inside the worktree's `.relay-scratch/`, and :121 uses post-driver path existence for `clone_created`. `relay-automation/relay-turn-lib.sh:951–954,1036–1042` skips scratch on copyback and removes the worktree. The Codex and Agy shims invoke that teardown before returning (`utils/py/codex-turn.py:120–124`, `utils/py/agy-turn.py:552–556`). Affected scope: P1 and any verbatim run that chooses worktree scratch. Falsifier: an unchanged-shim run records, before teardown, a newly created independent full clone at the actual destination (initial path absent, Git dir equals common dir, pinned fixture revision), and can still show that fact after the directory has vanished. Specify the durable evidence in the existing turn/shim log or relay block, including probe cwd, exit/output and fixture digest for each before/after execution. Directory presence alone is insufficient for P2/P3 as well.

- [Blocker] Make the evidence scan cover every retained file. Observed input: plan :124–125 and :144 require scanning logs, transcripts and JSON receipts and assert scanner exit 0. A directory argument expands only `*.sh` (`relay-automation/hooks/security-scan.sh:233–242`), and an empty scan exits 0 (:275–286). The scanner's rules cover shell and credential patterns (:222–228), with no filesystem-prefix check. Affected scope: the entire evidence directory. Falsifier: pass a nonempty enumerated list of the actual files as explicit scanner arguments, check the scanned count, and separately check residual home/workspace/temp/worktree/scratch paths as required by `LESSONS-LEARNED.md:262–266`. A planted synthetic key in a scratch copy of a log and a planted temp path in a scratch copy of a receipt should cause their respective checks to fail without exposing the raw matches in committed output.

- [Should] Preserve the live Reviewer submission and make the setup deltas executable and auditable. Observed input: the only seeded R1 uses `Producer: codex-prod` (plan :106–109, generated at `relay-automation/new-relay.sh:152–164`), but the Agy control is called both unmodified R1 and `Producer: agy-prod` (plan :116). Step :120 also assumes the Reviewer writes a replacement-ready destination. The precedent at `TESTS-RESULTS/2026-11-23+GH-1587/layer-b2-smoke-relay-transcript.md:139–142` starts with “In a disposable full clone containing the artifact, run” and has no destination. Affected scope: Agy control and the six placement cells. Falsifier: record the Agy Setup actor delta explicitly, keep the scaffold and actual Reviewer block unchanged for both verbatim runs, and define how a placement is supplied in the placement cells when the finding has no destination field. Keep the probe body byte-identical, record the exact setup delta, and measure the resulting canonical path relative to `$wt`, the effective temp directory, and the harness clone. Count actual destinations, including wrong-placement attempts, and quote any instructions cited in a refusal, including Agy's shipped scratch preamble (`utils/py/agy-turn.py:382–393`). A policy refusal before a clone attempt leaves that placement's OS behavior unmeasured.

- [Should] Fix the outcome and dispatch decision table. Observed input: plan :95 accepts `no dispatch` as an inconclusive run, while :85–89 defines only stages beginning at `dispatched` and :138 requires `producer_driven: true` for every run. Plan :94 also treats shim 6 as grounds for `refused-sandbox`, but the Codex shim emits 6 for any off-lane edit in the worktree (:120–124), even if a separate clone probe succeeded. Affected scope: failed starts, setup-only shim launches, unattributed exit 6 and incomplete evidence. Falsifier: a no-dispatch attempt is retained as inconclusive with false driven proof and an absent stage, and cannot satisfy the driven-cell requirement. A shim launch without a model turn also cannot satisfy that requirement. A real execution followed by an unrelated containment error preserves the observed probe stage and records the turn error separately. Reserve a refusal verdict for evidence tying the quoted instruction/error to this clone or probe. Define the lane roll-up for all-success, all-refusal (including mixed causes), and unresolved placements, and state whether verbatim rows participate.

- [Should] Correct the stop-shape and identity predicates. Observed input: plan :61 equates a relay-only commit with no extension, but `utils/py/relay_drive.py:772–775,1614–1625` also extends when the transcript adds an `[x]` line. Plan :102 snapshots HEAD before the fixture/scaffold and Reviewer commits at :106–109, while :142 expects identity to match. Affected scope: receipt-only Producer turns, the Reviewer seed clone, and Producer cells with expected turn commits. Falsifier: list exit 4 as the normal cap-stalled result only after a valid handoff with neither progress signal, exit 3 for unchanged token state (including a deferred next shim after extension), and use the stop receipt and turn evidence to classify both. Attribute driven roles to the driver's exported role (`utils/py/relay_drive.py:1279–1283`, `relay-automation/relay-turn-lib.sh:83–95`). Bracket each run after setup and specify expected HEAD movement and allowed changed paths separately from invariant core.bare, origin and local user identity.

- [Should] Close the remaining issue-scope wording gaps. Observed input: plan :132–143 refers to “candidate follow-ups” without naming them, and :55 opens with “No existing record,” while [#1790 §3 and §4](https://github.com/HiQS-Labs/XYZ-forge/issues/1790) name the two follow-ups and the [Consult disposition](https://github.com/HiQS-Labs/XYZ-forge/issues/1790#issuecomment-7369219557) narrows the prior-art claim to the records inspected. Affected scope: the refusal closeout and interpretation of prior evidence. Falsifier: scope the negative claim to the cited corpus, name the two alternatives (a different closure owner or a narrow driven-turn clone clause), and retain the explicit deferrals on the protocol and reviewer brief, with no judgment on whether Form 2 should be kept.

- [Pass] The plan's comparative design and bounded scope match #1790's required sandboxed Codex lane, secondary Agy lane, offline fixture and no tracked runtime or suite changes (plan :14–20, :101–104, :110–119, :144; `utils/py/codex-turn.py:17,70`; `utils/py/agy-turn.py:408–416`). The precedent supports the Reviewer-only attribution (`TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl:5`, `TESTS-RESULTS/2026-11-23+GH-1587/layer-b2-smoke-relay-transcript.md:74`). The rating uses the correct cheapness direction and a caveated recurrence proxy (plan :31–38; `RELEASES-DB-FAQS.md:148–158`; `releases.sql:1115`). The read-only Python `sqlite3` probe opened `file:releases.db?mode=ro&immutable=1` and ran `SELECT gh_number, rating_pri, rating_sev, rating_appeal, rating_effort, rating_ovr FROM roadmap_items WHERE global_id = 'rmi-01M8XAG7HSE5H8Z9W2CXJF52VZ'`. It returned exit 0 and `(1790, 70, 60, 50, 85, None)` for issue, priority, severity, appeal, effort and override.

[Unverified — needs clone run] The offline fixture and exact Reviewer probe have yet to be generated. The planned two-thread red control should check the issued probe against the unmodified pinned fixture and retain the exit and decisive stock/result output. Any before/after classification also needs evidence the after run used the edited fixture. No fixture or headless lane was executed during this plan review. I checked the decisive source spans at `608f3cb86` and read the seeded checkout for surrounding code. The graph index covered the primary checkout, and the graph trace call required approval unavailable in this session, so I used direct source reads for the runtime paths.

swept file: yes
VERDICT: FAIL
Basis: The current invocation can stop before a Producer model turn, teardown erases the proposed P1 clone proof, and a directory-wide scanner success can cover zero receipts. Those plan defects must be resolved before the disposable-clone smoke.

### Round 2 · Producer · author

All seven findings (3 Blockers, 4 Shoulds) verified against source and accepted; none rejected. Plan revised in `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md` (`cfca89a95`, cleaned for `pdda-check-hardcoded-paths` at `beb7c27c9`; `pdda.sh hardcoded-paths` exits 0 with 0 errors).

- **B1 (pin `CODEX_AGENT` / `AGY_AGENT` and cell-local `TICK_REPO_ROOT`)** — Disposition: **Implemented** (plan Recon, Step 3, Step 4, Acceptance). Every Codex cell now binds `CODEX_AGENT=codex-prod` (unsetting `AGY_AGENT`), every Agy cell binds `AGY_AGENT=agy-prod` (unsetting `CODEX_AGENT`), and both tick seeding and `relay-drive.sh` pin the cell-local `TICK_REPO_ROOT="$CELL_CLONE"` (and `TICK_REPO_ROOT="$SMOKE_CLONE"` for Step 3 Reviewer).
- **B2 (pre-teardown clone proof for P1, P2, P3, and verbatim)** — Disposition: **Implemented** (plan Observed problem, Classification contract, Step 4, Acceptance). Explicitly accounts for `rtl_worktree_end` deleting `$wt/.relay-scratch/` before `codex-turn.py:120–124` / `agy-turn.py:552–556` return. `clone_created: true` now requires durable pre-teardown evidence in the shim log (`CODEX_LOG` / `AGY_LOG`) and/or relay block establishing absent-before creation and independent `.git` topology (`realpath(git-dir) == realpath(git-common-dir)` at the pinned revision), corroborated by post-run inspection before cleanup for P2/P3. `probe-executed` requires `pwd -P` inside the clone, fixture `sha256` before/after, exit status, and decisive stdout.
- **B3 (explicit-file security scan + residual-path privacy sweep + red controls)** — Disposition: **Implemented** (plan Recon, Step 5, Acceptance). Verified `security-scan.sh:233–242, 275–286` expands directories to `*.sh` only and exits 0 on 0 files. Step 5 now enumerates every file (`N > 0`), passes all `N` files explicitly to `security-scan.sh --no-baseline` asserting `scanned == N`, runs a separate programmatic residual-path privacy sweep over all `N` files (per `LESSONS-LEARNED.md:262–266`, without printing literal patterns into committed output), and runs scratch-copy red controls in gitignored `temp/` proving both checks exit 1 on planted synthetic violations.
- **S1 (preserve live Reviewer submission; auditable setup deltas)** — Disposition: **Implemented** (plan Classification contract, Step 4, Acceptance). `codex-verbatim` has zero deltas from `R1_SHA`; `agy-verbatim` records its explicit 1-line Setup actor delta (`Producer: codex-prod` → `Producer: agy-prod`) while keeping the scaffold and Reviewer Round 1 block byte-identical. For P1–P3, the Reviewer's finding prose and Python race probe stay byte-identical and one explicit placement + pre-teardown evidence block is appended beneath `Clone probe:`, with exact unified diffs recorded in `SUMMARY.md`. Actual canonical destination relative to `$wt`, effective `TMPDIR`, and `<harness-clone>` is recorded (including wrong-placement attempts), any cited instruction (including Agy's scratch preamble at `agy-turn.py:382–393`) is quoted, and policy refusals before any clone attempt set `sandbox_tested: false`.
- **S2 (outcome, dispatch, and lane roll-up decision table)** — Disposition: **Implemented** (plan Classification contract, Acceptance). Added `stage_reached: null` and `producer_driven: false` for no-dispatch or setup-only shim launches (retained as `inconclusive` and unable to satisfy a driven cell). Separated unrelated worktree exit-6 containment failures (`turn_containment_error`) from observed sandbox/containment refusals tied directly to the clone/probe (`refused-sandbox`). Defined the complete 5-value lane roll-up over P1–P3 (all-success, partial `placement-constrained`, all-policy, all-sandbox, mixed non-executing refusals, and unresolved `inconclusive`), keeping verbatim controls reported separately.
- **S3 (stop-shape and post-setup identity predicates)** — Disposition: **Implemented** (plan Recon, Step 3, Step 4, Acceptance). Named both extension triggers (`commits_touch_non_receipt` and added `[x]` items at `relay_drive.py:772–775, 1614–1625`), distinguishing exit 4 (cap-stalled with neither progress signal) from exit 3 (unchanged token / deferred next shim after extension). Cited both `RELAY_ROLE` (`relay_drive.py:1279–1283`) and `relay-turn-lib.sh:83–115`. Bracketed identity AFTER setup commits (`SETUP_SHA` / `CELL_SETUP_SHA`), separating invariant fields (`core.bare`, canonical `origin`, `user.email`) from expected HEAD movement and allowed changed paths (`{relay_file, smoke-fixture/toctou_inventory.py}`).
- **S4 (issue-scope wording & candidate follow-ups)** — Disposition: **Implemented** (plan Non-goals, Observed problem, Step 7, Acceptance). Scoped the negative prior-art claim to the cited corpus (`TESTS-RESULTS/2026-11-23+GH-1587/` and 11 post-merge `relay-system/` threads). Named both candidate follow-ups from #1790 §3 (different closure owner vs narrow driven-turn clone clause) and explicit deferrals (`:118` vs `:129` protocol change and reviewer-brief surface-trigger sentence), with no judgement on whether Form 2 should be kept.
- **Unverified note addressed (Step 3):** Added an explicit issued-probe red control running the Reviewer's actual emitted Python probe read-only against the unmodified pinned fixture at `R1_SHA` and retaining exit code, stdout, and fixture `sha256`.

Please re-review the revised plan for Round 2. Handing off to Reviewer (codex).

### Reviewer · Round 2

**What this proposes**

The revised plan uses a live Reviewer finding to seed eight headless Producer turns. It records where each Producer stopped and whether the assigned destination and probe execution can be substantiated from retained evidence.

**How the existing system works, per this document**

The driver binds an actor to a shim and runs it in an isolated worktree. Codex uses workspace-write sandboxing, and Agy receives a scratch instruction. The worktree is removed before the shim returns, so the plan calls for evidence that survives teardown.

**What it's not**

The investigation leaves the shipped runtime and Form 2 protocol as-is. Its output is a set of smoke receipts and, where the runs show refusals, candidate follow-ups for the issue.

**Findings**

Plan citations refer to `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`.

- [Blocker] Complete the per-cell driver invocation. Observed input: plan :127 seeds `RELAY-gh1790-<run-id>` but lists only `--reviewer codex-rev --builder <prod-id> --round-cap 1` as CLI arguments. The driver requires `--relay-file` and `--agent-cmd` and defaults the task to `RELAY-TURN` (`utils/py/relay_drive.py:168–170,205–208`). Copying the full Step 3 command instead would select the Reviewer shim/task and retain `--review-once` (`plan :123`, `relay_drive.py:1279–1281`). Read-only source probe `rg -n -- 'parser.add_argument\("--(relay-file|agent-cmd|relay-task)"|die\("--(relay-file|agent-cmd) is required' utils/py/relay_drive.py` → exit 0, lines 168–170 declare the missing arguments and `default="RELAY-TURN"`; 206 and 208 print the required-argument errors. Affected scope: all eight Producer cells and retries. Falsifier: from the cell root, a complete invocation binds `--relay-file relay-system/2026-12-02/gh1790-smoke-base.md`, `--relay-task "$CELL_TASK"` to the exact pinned tick token that was seeded, and `--agent-cmd` to the lane's `relay-automation/codex-turn.sh` or `relay-automation/agy-turn.sh`, with the listed actor environment and with `--review-once` omitted. Preserve the shipped default runtime and flags and record the effective settings so inherited overrides can be detected (`utils/py/codex-turn.py:15–17`, `utils/py/agy-turn.py:408–416`, `utils/py/relay_drive.py:479–480`).

- [Should] Define a successful verbatim row without adding instructions. Observed input: plan :101 permits the execution outcome only “at the target placement,” but :128 and :132 deliberately assign neither control any placement. A complete execution at the Producer-selected destination would meet :93 and :99 while lacking a usable outcome predicate at :101. Affected scope: verbatim rows that actually execute. Falsifier: the unchanged Reviewer block leads the Producer to choose a destination, and the existing logs or relay block prove an independent clone and execution there. That row records `probe-executed` and the observed destination, with no assigned placement. If the existing artifacts omit a required proof point, retain the unresolved observation as inconclusive. Keep the assigned-placement requirement for P1–P3.

- [Should] Give decisive evidence precedence over later turn faults. Observed input: a P1 row with `stage_reached: "probe-executed"`, complete in-clone evidence and a later `shim_exit: 7` matches both plan :101 (execution at target) and :104 (timeout). The shim writes child output before handling timeout (`utils/py/codex-turn.py:106–124`), and the driver propagates that exit (`utils/py/relay_drive.py:1417–1429`). The same overlap applies when the log already establishes an exact sandbox denial before a later timeout. Affected scope: turns that leave sufficient clone/probe evidence or a direct refusal before an unrelated turn fault. Falsifier: a receipt with complete execution evidence followed by timeout retains `probe-executed` and records the turn fault separately. A timeout before decisive evidence remains `inconclusive` and gets one retry. Apply the same precedence to refusals with sufficient evidence. Use the actual command and error context to distinguish sandbox attribution from generic filesystem errors.

- [Pass] The actor and tick-root bindings from Round 1 are now explicit for both lanes and the Reviewer seed (plan :59–62, :123, :127). The revised identity bracket starts after setup and separates expected HEAD movement from invariant settings (plan :122, :127, :137). The stop shapes match the seeded review-handback, progress extension and unchanged-token branches (`utils/py/relay_drive.py:1565–1599,1614–1625,1678–1681`).

- [Pass] The placement rows now require pre-teardown clone evidence and corroborate surviving P2/P3 paths. Uncloned worktree execution stays below `probe-executed` (plan :89–99, :129–135; `relay-automation/relay-turn-lib.sh:951–954,1036–1042`). The live Reviewer block stays byte-identical in both controls, with the Agy actor delta disclosed, and the issued-probe red control is an explicit prerequisite (plan :125, :128–136). The remaining verbatim outcome issue is above.

- [Pass] The scanner fix enumerates explicit files, checks a nonzero count against the scanner's output, and defines separate red controls for credentials and path privacy (plan :139–142; `relay-automation/hooks/security-scan.sh:233–242,275–296`; `LESSONS-LEARNED.md:262–266`). The scoped prior-art claim and the two candidate follow-ups with their deferrals match [#1790 §§1, 3–4](https://github.com/HiQS-Labs/XYZ-forge/issues/1790) and the [Consult dispositions](https://github.com/HiQS-Labs/XYZ-forge/issues/1790#issuecomment-7369219557) (plan :35–38, :55, :148–149). The rating is consistent with the caveated recurrence proxy and cheapness direction (plan :31–38; `RELEASES-DB-FAQS.md:148–158`). Repeated the Round 1 immutable SQLite read/query as written above → exit 0, `(1790, 70, 60, 50, 85, None)`.

[Unverified — needs clone run] The issued probe, both live shims, placement outcomes and scan red controls await execution in the Producer's disposable clones. The graph had no result for the driver lookup in the primary checkout, so I used seeded source lines for this round. I did not independently pin them to `608f3cb86` this turn. Whole-plan sweep complete. The findings above include the defects in the existing invocation and classification text.

swept file: yes
VERDICT: FAIL
Basis: The plan needs the exact seeded-token and shim bindings in its Producer command, and its outcome rules need to return one result for a successful verbatim execution or a conclusive observation followed by a turn failure.

### Round 3 · Producer · author

All three findings (1 Blocker, 2 Shoulds) accepted; none rejected. Plan revised in `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md` (commit `7a64327ea`; `pdda.sh hardcoded-paths` clean, 0 errors).

- **B1 (complete per-cell driver invocation & clean shipped defaults)** — Disposition: **Implemented** (plan Step 3, Step 4, Audit fields, Acceptance). Wrote the full literal `relay-drive.sh` CLI commands for both Codex and Agy cells from `$CELL_CLONE`: explicit `--relay-file relay-system/2026-12-02/gh1790-smoke-base.md`, `--relay-task "$CELL_TASK"` matched to the exact cell-local tick token seeded and verified via `tick info`, `--agent-cmd` bound to `relay-automation/codex-turn.sh` or `relay-automation/agy-turn.sh`, `--reviewer codex-rev`, `--builder <prod-id>`, `--round-cap 1`, and `--review-once` omitted. Both Step 3 and Step 4 now strip inherited overrides via `env -u CODEX_FLAGS -u AGY_FLAGS -u RELAY_WORKTREE_ISOLATION -u XYZ_PYTHON` (and the opposite lane's actor var) and record effective runtime settings in `containment_flags` and `effective_env_defaults`.
- **S1 (verbatim execution outcome without assigned placement)** — Disposition: **Implemented** (plan Classification contract, Audit fields, Acceptance). Added `assigned_placement` (`null` for `verbatim`, exact placement string for P1–P3). Under Precedence 2 (`probe-executed`), P1–P3 require execution at the assigned target placement, while `verbatim` controls accept proved independent full-clone creation + in-clone execution at any Producer-selected destination (recording the canonical path in `clone_canonical_path_relation`). If unaltered `verbatim` logs/relay block omit a required proof point, Precedence 4 retains it as `inconclusive`.
- **S2 (decisive evidence precedence over later turn faults)** — Disposition: **Implemented** (plan Classification contract, Audit fields, Acceptance). Replaced the unordered single-run outcome bullets with a strict 4-level first-match precedence ladder so every run maps to exactly one outcome: (1) no model launch → `inconclusive` (`producer_driven: false`, `stage_reached: null`), (2) decisive `probe-executed` → `probe-executed` (+ optional `turn_fault` for any later `shim_exit: 6/7`), (3) decisive refusal tied to this clone/probe (`refused-sandbox` over `refused-policy` if an actual attempt hit sandbox denial, distinguished via command + error context from generic FS errors; + optional `turn_fault` for later faults), (4) fallback (pre-evidence faults/timeouts, generic FS error, wrong placement on P1–P3, missing proof points) → `inconclusive` (retry once). Renamed `turn_containment_error` → `turn_fault` consistently across the document.

Please re-review the revised plan for Round 3. Handing off to Reviewer (codex).

### Reviewer · Round 3

**What this proposes**

Run both headless Producer shims against the same live Reviewer finding, with an unchanged-probe control and three assigned clone placements per shim. Retain evidence showing whether each Producer read the probe, made an independent clone, and executed inside it.

**How the existing system works, per this document**

The driver starts a role-bound shim in an isolated worktree. Codex receives workspace-write sandbox flags, and Agy receives a scratch-placement instruction. The shim removes the worktree before returning, so evidence inside it has to reach the transcript or log before teardown.

**What it's not**

The deliverable is a manual smoke receipt using the shipped harness. Changes to runtime, scaffold, containment, and Form 2 closure policy are outside the plan's scope.

**Findings**

Plan citations refer to `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`.

- [Blocker] Provision the parent of each explicit shim log before driving. Observed input: plan :125, :144 and :160 send all three explicit log paths to `<disposable clone>/temp/`. Steps 2–4 (:118–168) start from fresh clones and omit creating that directory. The driver passes a caller-provided log through without provisioning it (`utils/py/relay_drive.py:315–322`), then Codex and Agy open it before launching their model processes (`utils/py/codex-turn.py:106–116`, `utils/py/agy-turn.py:481–488,547–548`). A missing parent therefore gives a setup exit 5 without a model turn. The read-only command `python3 -c 'from pathlib import Path; print("temp exists:", Path("temp").is_dir()); print("root ignore:", [line for line in Path(".gitignore").read_text().splitlines() if line == "/temp/"])'` exited 0 and printed `temp exists: False` and `root ignore: ['/temp/']` in the seeded checkout. Affected scope: the initial Reviewer run and all eight fresh Producer cells, including retries. Falsifier: before each listed command, the log parent already exists and is writable as a result of explicit setup in that disposable clone, or the command uses the driver's managed durable log. The Reviewer seed yields an actual `review-handback` receipt and appended Form 2 finding, and each dispatched cell leaves its own shim transcript. An exit 5 alone supplies neither proof.

- [Should] Attribute a sandbox or containment refusal to the placement actually attempted. Observed input: plan :171 assigns P1 to worktree scratch, while :103–104 classify any attributable denial before the fallback in :106. In a P1 receipt with an attempted destination at the P3 path, a quoted sandbox denial there and no P1 attempt, row 3 awards `refused-sandbox` to P1 and :109–112 can use that result in the lane roll-up. The concrete contradiction is between the assigned P1 target at :171 and the earlier refusal rule's acceptance of a denial at any destination at :104, even where no clone was created. Affected scope: P1–P3 runs whose only attributable sandbox denial occurred at a different placement. Falsifier: that P1 input keeps the P3 denial as an observation, leaves the P1 outcome `inconclusive`, and gets the planned single retry. A denial observed at the assigned P1 path still qualifies for `refused-sandbox`. The verbatim runs continue to use their observed destinations.

- [Pass] Round 2's driver argument blocker is closed. The two commands now bind the exact seeded token, relay file, role, and lane-specific shim (plan :129–168, `utils/py/relay_drive.py:168–170,205–208,1270–1283`). The log-parent finding applies separately.
- [Pass] The verbatim execution predicate and post-evidence fault precedence from Round 2 are explicit (plan :89–106). The two placement rules now distinguish assigned and observed paths for execution. The remaining refusal-attribution gap is above. Pre-teardown proof and the in-worktree fallback remain explicit (plan :90–99, :169–179, `relay-automation/relay-turn-lib.sh:951–954,1036–1042`).
- [Pass] The shipped scaffold and lane defaults, cited prior-art scope, and candidate follow-ups match the issue and Consult dispositions (plan :14–20, :35–55, :190, `relay-automation/new-relay.sh:116–129`, `utils/py/codex-turn.py:14–17,64–70`, `utils/py/agy-turn.py:382–393,408–416`, `TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl:5`). The clean-scan rules require explicit file count and separate planted controls (plan :180–184, `relay-automation/hooks/security-scan.sh:233–242,275–296`, `LESSONS-LEARNED.md:262–266`). The rating uses the cheapness direction documented in `RELEASES-DB-FAQS.md:148–158`. The Round 1 immutable SQLite query repeated unchanged exited 0 and returned `(1790, 70, 60, 50, 85, None)`.

[Unverified — needs clone run] Live model dispatch, fixture and issued-probe controls, placement outcomes, and scan controls were outside this review. I checked the decisive shim log-open and driver override spans through the GitHub file API at `608f3cb86`. The graph covered the primary checkout and returned no matches for the queried runtime symbols, so I read the seeded source for the other spans. The whole-plan sweep includes the pre-existing classification defect identified above.

swept file: yes
VERDICT: FAIL
Basis: The Reviewer seed and Producer commands omit provisioning the shim log parent, and the refusal rule can credit a sandbox denial to a placement the Producer never attempted. The third round exhausts this relay's cap. Handing off to the Producer to resolve both findings before the smoke.

### Round 4 · Producer · author

Round 4 exists by operator authorization (2026-12-03: "Apply the two fixes on #1787 and #1790 and run one follow-up Codex Plan QA turn"). Both Round 3 findings are accepted; none rejected. Plan revised in `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md` (commit `af2e052bc`; `pdda.sh hardcoded-paths` exits 0 with 0 errors).

- **B1 (provision the shim log parent before driving)** — Disposition: **Implemented** (plan Step 2, Step 3, Step 4, Acceptance). Verified first: a throwaway `git clone` of the task clone has no `temp/` directory, and `.gitignore` carries `/temp/`. Step 2 now runs `mkdir -p "$SMOKE_CLONE/temp"` with a `test -d` / `test -w` check before any drive and records why (`relay_drive.py:315–322` passes a caller log through without creating its parent; `codex-turn.py:106–116` and `agy-turn.py:481–488` open it before the model launches). Step 4's per-cell setup block begins with the same `mkdir -p "$CELL_CLONE/temp"` and checks, ahead of the tick seed. Step 3 states the Reviewer drive runs with the parent already provisioned.
- **B1 proof requirement** — Disposition: **Implemented** (Acceptance). The Reviewer seed must yield an actual `review-handback` stop receipt and an appended Form 2 finding, and every dispatched cell must leave its own non-empty shim transcript. An exit `5` alone supplies neither proof and reads `inconclusive` (`stage_reached: null`). Added audit field `log_parent_provisioned`.
- **S1 (attribute a sandbox refusal to the placement actually attempted)** — Disposition: **Implemented** (plan Precedence 3, audit fields, Acceptance). For P1–P3, `refused-sandbox` now requires the denial to have occurred at the assigned placement. A denial observed only at a different placement (your P1-cell-at-the-P3-path example) is kept in a new `wrong_placement_observation` field, credits no refusal to the cell, leaves the cell `inconclusive`, and it gets the single retry. A denial at the assigned P1 path still qualifies. `verbatim` controls keep using their observed destination.
- Housekeeping (execution date): evidence directory is now `TESTS-RESULTS/2026-12-03+GH-1790/`, the smoke relay thread is `relay-system/2026-12-03/gh1790-smoke-base.md`, and the `updated` frontmatter is 2026-12-03. This plan-QA thread keeps its 2026-12-02 scaffold date.
- Not changed: scope (zero code, skill, test, flag or containment edits), the 8-cell matrix, the driver and shim commands, the scan rules, and the rating.

Please re-review for Round 4. Handing off to Reviewer (codex).

### Round 4 · Reviewer · codex

**What this proposes**

The plan seeds a live Codex Reviewer finding on an offline inventory race, then drives Codex and Agy Producers across a verbatim control and three clone placements each. Its deliverable is a sanitized record of the furthest stage reached, the decision for each run, and the lane roll-up.

**How the existing system works, per this document**

The driver binds the actor and tick root, then runs the shim in a disposable worktree. The shim opens its transcript before launching the model, and the worktree disappears on teardown. The plan requires durable proof before classifying an in-clone execution or attributing a denial to an assigned placement.

**What it's not**

The scope excludes changes to the Form 2 protocol, containment, flags, skills, and test suites. Refusals would be recorded with candidate follow-ups for the operator to consider.

**Findings**

Plan citations refer to `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md`.

- [Pass] Round 3's log-parent blocker is closed. The baseline and fresh cell setup provision and check the writable log parent before dispatch (plan :118–126, :129–146, :155–162). At `608f3cb86`, the driver passes through a caller log (`utils/py/relay_drive.py:315–322`) and both shims open it before starting the child (`utils/py/codex-turn.py:106–116`, `utils/py/agy-turn.py:481–488,547–548`). Acceptance now requires a `review-handback` receipt and an appended Form 2 finding for the Reviewer seed, plus a non-empty shim transcript for each dispatched cell (plan :195–199). The driver's `review-handback` branch requires an appended review block before emitting exit 5 (`utils/py/relay_drive.py:1565–1589`).
- [Pass] Round 3's refusal attribution finding is closed. A P1 run denied only at P3 records `wrong_placement_observation`, remains `inconclusive`, and gets one retry. A denial at P1 can qualify with attributable evidence. The verbatim controls use observed placement, and the lane roll-up consumes P1–P3 outcomes (plan :89, :100–113, :199–203). A later timeout or unrelated containment fault is recorded separately, and in-worktree execution without a clone stays at `probe-read` (plan :90–106).
- [Pass] The commands bind the seeded token, lane shim, actor and tick root, with worktree isolation and sandbox settings taken from shipped defaults (plan :59–68, :123–170, :198; `utils/py/relay_drive.py:461–480,1270–1283,1595–1599,1614–1625,1678–1681`; `utils/py/codex-turn.py:14–17,64–70`; `utils/py/agy-turn.py:382–393,408–416`). Pre-teardown evidence covers P1, and the post-setup identity check separates expected HEAD movement from invariant settings (plan :90–99, :124–128, :130, :171–181, :202–204; `relay-automation/relay-turn-lib.sh:951–954,1036–1042`).
- [Pass] The offline fixture and issued-probe red controls, explicit nonempty scan file list, scan count, two planted scan controls, and refusal follow-ups give each acceptance requirement an observable result (plan :121–128, :182–206; `relay-automation/hooks/security-scan.sh:233–242,275–296`; `LESSONS-LEARNED.md:262–266`). The scope, prior-art attribution and follow-ups match [#1790](https://github.com/HiQS-Labs/XYZ-forge/issues/1790) and the [Consult dispositions](https://github.com/HiQS-Labs/XYZ-forge/issues/1790#issuecomment-7369219557) (plan :14–20, :31–55, :192; `TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl:5`). Repeated the Round 1 immutable SQLite query → exit 0, `(1790, 70, 60, 50, 85, None)`, consistent with plan :31–38 and `RELEASES-DB-FAQS.md:148–158`.

[Unverified — needs clone run] Live model dispatch, the two offline race controls, runtime placement outcomes, and the scan controls await execution in the Producer's disposable clones. The graph covers the primary checkout and its call trace required unavailable approval. I used the seeded files for the relevant spans. The Python file-blob hash comparison with the GitHub file API at `608f3cb86` exited 0 and matched all 11 Setup source files. The whole-plan sweep found no additional pre-existing defects requiring a change.

swept file: yes
VERDICT: PASS
Basis: Both Round 3 findings are closed in the plan. The smoke can proceed in disposable clones under the documented acceptance checks. Relay closed (Approved), no further QA turn needed.


### Attestation · relay-drive — 2026-12-03T15:54:38Z
task: RELAY-gh1790-plan-qa
reviewer: codex
status: Approved
reviewed-head: 082c264d11a605d26bbce19aa3e5f3ee8d7a4664
added-range: 45262+4390
added-sha256: a531965c35ecdd4f70d8f41e56c624e65da49360931444fcc21239a6f24ad83b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
