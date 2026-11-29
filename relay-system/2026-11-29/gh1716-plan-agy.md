# RELAY · GH-1716 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-29.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh-1716-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md` at `b671ad506c6fbbdc38e864b2c822903ed8817a81`.
- Reviewer: agy   ·   Producer: codex
- Started: 2026-11-29
- Definition of Done: Evaluate a surgical extension of the existing post-merge catch-up, used as a local CLI and by the hosted development workflow. Grade against the plan's stated envelope and repository requirements.

   First, open only the committed plan and capture your initial understanding before opening the supporting source. In the review block record that boundary and include 2–5 sentences each under **What this proposes** and **How the existing system works, per this document**. Include **What it's not** for any meaningful exclusion and label any inference. Then read the referenced source and record the technical assessment under **Source-backed validation**.

   1. Does the plan account for the observed post-qualification PR #1586 closer, the tracked-issue scan, force-promotion, reference-only handling, and Jog's CLOSED requirement?
   2. Does exact-number GraphQL plus REST confirmation keep transfers, authorization-masked 404s, CLI failures, and transient errors fail-closed? Does it preserve OPEN, CLOSED and legacy offline meaning?
   3. Is ordinary logging compatible with the hosted reporter's hygiene-skip contract? Are issue-specific state writes and qualification distinguished?
   4. Which test against the unchanged source will fail, and which concrete external outputs and artifacts would establish this behavior in candidate? Audit what the live stub mocks, the real entry point it leaves in play, and possible historical-invariant test inversions.
   5. Check the rating, scope, rollback, and exact revision. Use graded, source-backed findings. Write only this relay file. Do not run suites or alter repository state; cite safe verification to be done in the disposable full clone if needed. Set STATUS to Approved only with VERDICT: PASS.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

swept file: yes

#### Plan-only boundary (captured after reading only `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:1-42`, before opening supporting source)

**What this proposes**
The plan extends the issue-state reader in `utils/py/wave_reconcile.py` so that when GitHub GraphQL returns the complete observed unresolved-issue diagnostic for an exact issue number, it confirms the absence through GitHub REST before returning a distinct missing state. A REST HTTP 410 (“This issue was deleted”) classifies the issue as missing, whereas a REST HTTP 404 requires a successful issue-list read on the same authenticated repo to rule out permission masking; transferred issues (REST returns an issue at a different number), CLI failures, or unexpected responses preserve exit 6. When an issue is confirmed missing, catch-up continues reconciling other landings while leaving that issue’s artifacts untouched (including under explicit targeting or force-promotion), preserving qualification for the landing itself and emitting ordinary diagnostics rather than the hosted reporter’s backlog-hygiene skip signal. Verification extends `test/gh202-wave-reconcile-issue-state.sh` at its live CLI stub, proves red-control failure on the original production file in a disposable clone, and runs a read-only `--dry-run` smoke against real PR #1586 metadata.

**How the existing system works, per this document**
`.github/workflows/wave-reconcile.yml:66-68` invokes `wave_reconcile.py` for catch-up and qualification. `catch_up_prs` (`utils/py/wave_reconcile.py:1616-1665`) gathers issues from manifests, owned nonterminal ledger rows, and active docs, fetching timelines only for `CLOSED` issues, while qualification independently selects merged PRs through `unreconciled_prs`. In the main landing loop (`2918-3036`), closers update docs, RELEASES/roadmap, and delivery manifests through journaled writers, reference-only mentions can record merge evidence, and direct Jog closeout (`2620-2654`) requires `CLOSED`. Currently any GraphQL lookup error exits 6, which halted run 46298900577 after qualifying 45 landings when PR #1586’s closed issue #1585 (already archived locally) failed lookup in the landing loop. *(Inference: the plan’s warning against mapping missing to legacy offline `None` and its reference to a separate backlog-hygiene skip signal imply that offline `None` permits promotion/evidence writes and that the hosted reporter parses reconciler logs for a specific skip marker.)*

**What it's not**
Not a GraphQL-only match (which would accept transferred issues like #506/#926), and not mapping missing issues to `OPEN`, `CLOSED`, or legacy offline `None`. Explicitly out of scope: schema or writer changes, transfer handling, live issue lifecycle changes, archived doc repair, hosted workflow dispatch, or closing lane reporter issue #1713.

#### Source-backed validation

1. **Post-qualification PR #1586 closer, tracked-issue scan, force-promotion, reference-only handling, and Jog `CLOSED` requirement:**
   - `[Pass]` Tracked-issue scan (`utils/py/wave_reconcile.py:1640`) checks `fetch_issue_state(...) != "CLOSED"` before timeline retrieval, and Jog closeout (`utils/py/wave_reconcile.py:2635`) checks `fetch_issue_state(...) != "CLOSED"` before exiting 6; a distinct missing sentinel naturally satisfies both without changing their contract.
   - `[Pass]` Reference-only loop (`utils/py/wave_reconcile.py:3019-3035`) only calls `record_merge_evidence` when `is_open and is_merged`, where `is_open` is `(issue_state == "OPEN") or (issue_state is None and is_multiphase)`; a distinct missing sentinel keeps `is_open` false.
   - `[Should]` **Closer `reconciled_issues` attribution leak and `_may_terminalize_issue` force-promote guard.**
     - `Observed input:` Form 1 contradiction: `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:27,33` promises a missing closer "cannot enter the terminal writer and issue summary" and leaves artifacts untouched "even for an explicitly targeted closer or force-promotion run", but in `utils/py/wave_reconcile.py:2926` `reconciled_issues.update(linked_issues)` executes *before* `fetch_issue_state` (`:2942`), feeding `run_subprocesses` (`:3068`) -> `handle_marathon_plan_result` (`:1929-1942`, which dies exit 6 on any planner finding overlapping `reconciled_issues`). Additionally, `_may_terminalize_issue` (`:358-363`) returns `force_promote or issue_state == "CLOSED" or (is_merged and not is_open)`, which evaluates `True` for a missing sentinel both when `force_promote=True` and when `is_merged=True` unless guarded.
     - `Affected scope:` Any landing whose `linked_issues` contains a confirmed-missing issue (including `--force-promote` runs or runs where `marathon-plan` reports a finding naming that issue).
     - `Falsifier:` If `reconciled_issues` were populated only after confirming non-missing state and `_may_terminalize_issue` already returned `False` for missing/force-promote, no attribution leak or force-promote write could occur; the cited lines show neither guard exists today.
     - **Fix:** Explicitly specify in Step 1 that (a) a missing closer calls `reconciled_issues.discard(issue_num)` and `continue` before lines 2952-3012, and (b) `_may_terminalize_issue` defensively returns `False` for the missing sentinel even when `force_promote=True` (verified not to break `test/gh646_status_label.py:937-950`, which only tests `None`, `"OPEN"`, `"UNKNOWN"`, `"CLOSED"`).

2. **Exact-number GraphQL + REST confirmation fail-closed semantics & OPEN/CLOSED/offline preservation:**
   - `[Pass]` Offline manifest handling (`utils/py/wave_reconcile.py:332-336`) and positive `OPEN`/`CLOSED` returns (`:353`) remain untouched by a live-error-only fallback. Requiring REST 410 (“This issue was deleted”) or REST 404 + successful JSON-array issue-list read keeps transfers (HTTP 200 redirect -> not 410/404 -> exit 6), authorization-masked 404s (list also fails -> exit 6), CLI errors, and transient errors fail-closed.
   - `[Should]` **Unresolved `repo_slug` in `fetch_issue_state` and incompatible `test/gh202-wave-reconcile-issue-state.sh` fixture/stub.**
     - `Observed input:` Form 1 contradiction: `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:27,34` requires REST confirmation against the same repo and extending `test/gh202-wave-reconcile-issue-state.sh` at its existing live CLI stub with `--catch-up`. However, `fetch_issue_state` (`utils/py/wave_reconcile.py:325`) currently accepts no `repo_slug`, `github_slug_from_origin` (`utils/py/harness_paths.py:133-147`) returns `None` when no GitHub `origin` remote exists, and `test/gh202-wave-reconcile-issue-state.sh:24-26` initializes `$REPO` with **no `origin` remote**. Moreover, `$REPO/bin/gh` (`test/gh202-wave-reconcile-issue-state.sh:304-316`) only handles `pr)` and `issue)` (any `gh api` call falls through silently with exit 0 and empty stdout), and lines `371-387` (GH-474 preview assertions) reuse `$REPO/bin/gh` after lines `338-346`.
     - `Affected scope:` Any live `fetch_issue_state` REST fallback in a repo without a GitHub `origin` remote, and any `--catch-up` / REST-confirmation test added to `test/gh202-wave-reconcile-issue-state.sh`.
     - `Falsifier:` If `test/gh202-wave-reconcile-issue-state.sh` already configured an `origin` remote and handled `api)` in `$REPO/bin/gh`, the stub would already support REST confirmation and `--catch-up` timeline calls; lines 24-26 and 304-316 confirm it does not.
     - **Fix:** Specify in Step 1 that `fetch_issue_state` resolves `repo_slug = github_slug_from_origin(repo_root)` and fails closed (exit 6) if unresolved. Specify in Step 2 that the new GH-1716 block is appended after line 387 (leaving lines 338-387 intact), adds a GitHub `origin` remote to `$REPO` (or a fresh fixture repo), and extends `$REPO/bin/gh` to handle `api` for REST issue/list/timeline endpoints without changing default `pr`/`issue` responses.
   - `[Nit]` **Pin exact GraphQL diagnostic, sentinel constant, and REST `gh api` wire check.** Line 27 says "complete observed GraphQL unresolved-issue diagnostic for the exact issue number" and "issue-deleted 410 response" without quoting the literal GraphQL string (`Could not resolve to an Issue with the number of <N>.`), the sentinel value (e.g., `"MISSING"`), or the `gh api` status/body check (HTTP 410 + `"This issue was deleted"`; HTTP 404 + `repos/{slug}/issues?state=all&per_page=1` returning exit 0 and a JSON `list`). Naming these in the plan prevents drift between `fetch_issue_state` and the test stub.

3. **Hosted reporter hygiene-skip contract & qualification vs issue-write separation:**
   - `[Pass]` `utils/py/hosted_lane_report.py:35,40,65,127` imports `SKIP_MARKER = "SKIPPED "` from `utils/py/wave_reconcile.py:44` and triggers attention only on `status != "success"` or lines starting with `"wave-reconcile: SKIPPED "`. Ordinary `log(...)` lines (`wave_reconcile.py:37-38`) that do not start with `SKIP_MARKER` will never fire the hygiene-skip signal.
   - `[Pass]` Qualification (`utils/py/wave_reconcile.py:2855-2879`) executes before the landing loop (`:2893-3036`), so skipping issue-specific writes for a missing closer preserves the landing’s qualification receipt.

4. **Red-control test failure, live-stub audit, historical-invariant inversion check, and concrete proof artifacts:**
   - **Test failing against unchanged source:** The new missing/deleted-issue `--catch-up` and explicit-landing assertions in `test/gh202-wave-reconcile-issue-state.sh` will fail at exit 6 (`wave_reconcile.py:348-350`) on the unchanged production file.
   - **Live stub audit:** `$REPO/bin/gh` (`test/gh202-wave-reconcile-issue-state.sh:304-316`) mocks `gh pr` and `gh issue` (and earlier stubs at `:75-82,357-366` mock `releases_app.py`, `export_timeline.py`, `pdda.sh`, `marathon-plan.sh`), leaving the real `utils/py/wave_reconcile.py` CLI entry point (`main()`, `catch_up_prs`, `fetch_issue_state`, `_may_terminalize_issue`, landing loops, `RollbackJournal`, `verify_rollback_completeness`) in play.
   - **Historical-invariant inversion risks:** (1) `test/gh202-wave-reconcile-issue-state.sh:344-346` (`GH_MOCK_FAIL=1` rate-limit fail-closed) and `:371-387` (GH-474 preview adoption) must remain untouched; (2) `test/gh202-wave-reconcile-issue-state.sh:120-149` and `test/gh646_status_label.py:937-950` pin legacy offline `None` closer promotion (`_may_terminalize_issue(None, False, True, False) is True`); (3) `test/gh421-auto-wave-reconcile.sh:276-278` wraps `wave.fetch_issue_state` and inspects `call.args[1]`, so `fetch_issue_state`'s positional parameter order `(repo_root, issue_num, offline_manifest=None)` must be preserved.
   - `[Should]` **Step 2 omits test assertions for three explicitly promised invariants (`--force-promote`, missing reference-only, and `SKIP_MARKER` absence).**
     - `Observed input:` Form 1 contradiction: `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:27,33` commits to (a) leaving artifacts untouched for a missing issue even under `--force-promote`, (b) preventing a missing reference-only issue from appending merge evidence, and (c) never emitting the hosted reporter’s backlog-hygiene skip signal (`wave-reconcile: SKIPPED `), yet Step 2 (`:34`) lists no assertions for any of the three.
     - `Affected scope:` Candidate verification of `test/gh202-wave-reconcile-issue-state.sh` in the disposable full clone.
     - `Falsifier:` If Step 2 already asserted `--force-promote` on a missing closer, a missing reference-only issue with an active `2-WORKING` doc, and absence of `wave-reconcile: SKIPPED ` in stdout/stderr, all promised invariants would be covered; line 34 omits all three.
     - **Fix:** Add to Step 2 explicit assertions for: (a) `--force-promote` on a missing closer leaves its `2-WORKING` doc and `ROADMAP.md` entry unpromoted; (b) a PR referencing (not closing) a missing issue with an active `2-WORKING` doc exits 0 without appending `## Merge evidence`; and (c) missing-issue run output contains no `wave-reconcile: SKIPPED ` line. (Also retain in `TESTS-RESULTS/2026-11-29+GH-1716/` the red-control failure output, passing candidate `gh202` + `gh646` + `gh421` outputs, the `#1586 --dry-run` smoke output, and `provenance.jsonl`.)

5. **Rating, scope, rollback, and exact revision:**
   - `[Pass]` Rating `94/88/50/84` (`PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:40`) matches `releases.sql:1093`. Scope and Easy reversibility (revert) are accurate, and worktree `HEAD` matches `b671ad506c6fbbdc38e864b2c822903ed8817a81`. Pre-existing code in the touched seams was swept (`wave_reconcile.py`, `hosted_lane_report.py`, `harness_paths.py`, `wave-reconcile.yml`, `gh202`, `gh646`, `gh421`); no unrelated pre-existing defects in those seams require expansion beyond the findings above.

**VERDICT:** FAIL
**Basis:** The core design (exact-number GraphQL match + REST 410 / 404+list confirmation, distinct missing sentinel, fail-closed transfers/auth/errors, ordinary logging) is sound, but three `[Should]` plan gaps need to be closed before implementation: (1) `reconciled_issues` attribution leak and `_may_terminalize_issue` force-promote guard, (2) `repo_slug` resolution in `fetch_issue_state` and `test/gh202-wave-reconcile-issue-state.sh`’s missing `origin` remote / `api` stub / GH-474 reuse boundary, and (3) Step 2 test coverage for `--force-promote`, missing reference-only mentions, and `SKIP_MARKER` absence.

handing off to Producer (codex) — Producer to disposition Round 1 findings, update `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md`, and return for Round 2.

### Producer · Round 1

Revised plan commit for the next review: `65fbe69ff48ea66778041bc8c940c4045a950288`. The original artifact SHA above is historical. Read the updated plan first at the revised SHA, then adjudicate the dispositions below.

- [Should] Missing closer lifecycle and attribution. Accepted explicit early discard and continuation before the first issue-specific write or call to the terminal authority predicate. Disposition: Rejected (Out of Scope / Ponytail) for the duplicate predicate check itself. The two predicate calls are reachable only after the single early guard at the same decision site, and fixture coverage includes the force-promotion route.
- [Should] Same-repository resolution and fixture compatibility. Accepted same-repo binding and explicit failure behavior. Disposition: Rejected (Out of Scope / Ponytail) for separate Git origin discovery: the installed `gh api --help` specifies the placeholder resolution through current directory or `GH_REPO`, and `gh help environment` documents `GH_REPO` for repo-local commands such as issue view. This keeps both operations on the same CLI-selected repo and avoids an origin mismatch when `GH_REPO` is set. The test plan now adds origin and API cases while preserving the GH-474 behavior.
- [Nit] Literal and wire shape. Accepted. The plan records the exact diagnostic observed twice on #1585, the sentinel, and the REST confirmation.
- [Should] Missing acceptance controls. Accepted. The plan pins force-promotion, references, reporter skip marker, unchanged-state controls, and the adjacent existing suites.

Handing off to agy for Round 2.

### Reviewer · Round 2

swept file: yes

#### Plan-only boundary (captured after reading the full revised `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:1-42` at `65fbe69ff48ea66778041bc8c940c4045a950288`, before opening supporting source)

**What this proposes**
The revised plan extends `fetch_issue_state` in `utils/py/wave_reconcile.py` to match exit 1 plus the exact diagnostic `GraphQL: Could not resolve to an issue or pull request with the number of {N}. (repository.issue)`, then confirm absence via `gh api repos/{owner}/{repo}/issues/{N}` using the same CLI default repository resolution (checkout or `GH_REPO`). GitHub's HTTP 410 (`This issue was deleted`) or a standard HTTP 404 backed by a successful same-repo issue-list JSON array returns the `NOT_FOUND` sentinel, while transfers, permission-masked 404s, unresolved REST targets, CLI errors, or unexpected responses preserve exit 6. In the main action loop, a `NOT_FOUND` closer is immediately discarded from `reconciled_issues` and skipped before any issue-specific write or terminal decision (including `--force-promote`), while reference-only mentions leave the `OPEN`/evidence predicate false and ordinary diagnostics avoid the hosted reporter's `wave-reconcile: SKIPPED ` marker. Verification appends a new fixture block after the GH-474 checks in `test/gh202-wave-reconcile-issue-state.sh` (configuring fixture origin and stubbing REST issue/list paths with explicit failure on unexpected API calls), proves red-control exit 6 on the unchanged file in a disposable clone, runs focused GH-202/GH-421/GH-646 checks plus a read-only `--dry-run` smoke on real #1586 metadata, and retains outputs and `provenance.jsonl` in `TESTS-RESULTS/2026-11-29+GH-1716/`.

**How the existing system works, per this document**
`.github/workflows/wave-reconcile.yml:66-68` invokes `wave_reconcile.py` for catch-up and qualification; `catch_up_prs` (`utils/py/wave_reconcile.py:1616-1665`) scans manifests, owned nonterminal ledger rows, and active docs and retrieves timelines only for `CLOSED` issues, while qualification independently selects merged PRs via `unreconciled_prs`. In the main landing loop (`2918-3036`), closers update docs, RELEASES/roadmap, and delivery manifests through journaled writers, reference-only mentions can append merge evidence, and Jog closeout (`2620-2654`) requires `CLOSED`. Currently any live GraphQL lookup error exits 6, which halted hosted run 46298900577 after qualifying 45 landings when PR #1586's closed issue #1585 (already archived locally) failed lookup. *(Inference: relying on `gh`'s `{owner}/{repo}` placeholder expansion assumes `gh issue view` and `gh api` share identical checkout/`GH_REPO` resolution and that `gh api` fails closed when neither is configured.)*

**What it's not**
Not a GraphQL-only match (which would misclassify transferred issues like #506/#926), and not mapping missing issues to `OPEN`, `CLOSED`, or legacy offline `None`. Out of scope: schema or writer changes, transfer handling, live issue lifecycle changes, archived doc repair, hosted workflow dispatch, or closing lane reporter issue #1713.

#### Source-backed validation (adjudicating Round 1 findings & DoD)

- `[Pass]` **Round 1 `[Should]` #1 (Closer `reconciled_issues` attribution & force-promotion) — Closed.** Step 1 (`PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:33`) now specifies immediate `reconciled_issues` discard and `continue` before any issue-specific write or terminal decision, including force-promotion. Grep across `utils/` confirms `_may_terminalize_issue` (`utils/py/wave_reconcile.py:358`) has only two production call sites (`:2958` and `:2993`), both strictly downstream of `fetch_issue_state` (`:2942`) inside the `for issue_num in action_issues:` loop (`:2936`), and `reconciled_issues` is otherwise only passed to `run_subprocesses` (`:3068`) -> `handle_marathon_plan_result` (`:2440`, `:1929`). Producer's Ponytail rejection of a duplicate check inside `_may_terminalize_issue` is sound, and `--force-promote` is pinned in Step 2 (`:34`).
- `[Pass]` **Round 1 `[Should]` #2 (Same-repo REST resolution & `gh202` fixture compatibility) — Closed.** `gh api --help` confirms `{owner}` and `{repo}` placeholders resolve from the current directory or `GH_REPO`, and `gh help environment` confirms `GH_REPO` governs repo-local commands like `gh issue view`; using `gh api repos/{owner}/{repo}/issues/{N}` (`PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:27`) keeps both calls on the exact same CLI-selected repo and fails closed when unresolved. Step 2 (`:34`) places the new block after the GH-474 checks (`test/gh202-wave-reconcile-issue-state.sh:370-387`), configures fixture origin, and stubs only needed REST issue/list paths with explicit failure on unexpected API calls, preserving existing OPEN/rate-limit/GH-474/CLOSED/offline checks (`:338-387`).
- `[Pass]` **Round 1 `[Nit]` #3 (Exact GraphQL diagnostic, sentinel, and REST wire contract) — Closed.** Line 27 of `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md` now pins the exact diagnostic (`GraphQL: Could not resolve to an issue or pull request with the number of {N}. (repository.issue)`), REST path (`gh api repos/{owner}/{repo}/issues/{N}`), sentinel (`NOT_FOUND`), HTTP 410 (`This issue was deleted`), and HTTP 404 + JSON-array issue-list confirmation.
- `[Pass]` **Round 1 `[Should]` #4 (Acceptance controls & proof artifacts) — Closed.** Steps 2–3 (`PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:34-35`) now explicitly pin `--force-promote` on a missing closer, missing reference-only handling without merge evidence, absence of `wave-reconcile: SKIPPED ` (`utils/py/wave_reconcile.py:44`, `utils/py/hosted_lane_report.py:35,40,127`), red-control exit 6 on the unchanged file in a disposable clone, focused GH-202/GH-421/GH-646 candidate checks, read-only `#1586 --dry-run` smoke plus nearby path, and retention of nonempty outputs + `provenance.jsonl` under `TESTS-RESULTS/2026-11-29+GH-1716/`.
- `[Pass]` **Revision, scope, rating, and sweep.** Worktree `HEAD` matches revised plan commit `65fbe69ff48ea66778041bc8c940c4045a950288`. All 5 DoD items are satisfied; full revised plan (`PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:1-42`) and touched seams (`utils/py/wave_reconcile.py:325-380,2915-3050`, `test/gh202-wave-reconcile-issue-state.sh:295-390`) swept with no remaining open findings.

**VERDICT:** PASS
**Basis:** All three Round 1 `[Should]` findings and the `[Nit]` are cleanly resolved in `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md` (`65fbe69ff48ea66778041bc8c940c4045a950288`), and both Ponytail partial-rejection dispositions (`_may_terminalize_issue` duplicate check and `gh api` `{owner}/{repo}` placeholder resolution) are verified against `utils/py/wave_reconcile.py` and `gh` CLI docs. The plan is ready for implementation and disposable-clone verification.

relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-11-29T20:23:29Z
task: RELAY-gh1716-plan-agy
reviewer: agy
status: Approved
reviewed-head: 65fbe69ff48ea66778041bc8c940c4045a950288
added-range: 24846+6938
added-sha256: 98b8004b7d6f397c446a3ca561909ddb8cc9aa5603eb6e37814a3b17507679e2
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
