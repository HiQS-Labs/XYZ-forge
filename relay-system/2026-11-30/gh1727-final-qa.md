# RELAY · GH-1727 final QA: Jog defer-not-park on GitHub quota failures
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
-->

NEXT: Producer
STATUS: Escalated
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
6. **Manual relay: commit only the relay file** (`relay(gh1727-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review (IMPLEMENTATION, committed on this branch; diff vs `origin/development`): `utils/py/jog_run.py`, `skills/2-daily/jog/SKILL.md`, `skills/1-hourly/kickstart/SKILL.md`, plus the plan `PROJECT/2-WORKING/GH-1727-JOG-RATE-LIMIT-DEFER.md` and receipts `TESTS-RESULTS/2026-11-30+GH-1727/` (read `SUMMARY.md` first). Do NOT edit.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Operational envelope: local single-operator CLI harness. Grade against the plan's acceptance table and the issue #1727 requirements quoted in it, commensurate complexity, and `AGENTS.md` (*No new tests*, GH-831: a new `test/` file or `validate.sh` entry is a finding; here the manual overlay lives under `TESTS-RESULTS/` and is not registered). Operator decisions already made: new exit-2 stop entry approved; no new test file. Plan QA was Approved (`relay-system/2026-11-30/gh1727-plan-qa.md`, 3 rounds); do not re-litigate settled plan points without new evidence.

### Definition of Done (what the reviewer grades)

Questions (cite file:line; paste a falsifier for any behaviour-change request):
1. Does each acceptance item in the plan's table hold in the code (`git diff origin/development...HEAD -- utils/py/jog_run.py`)? Does the implementation match the plan (classify, REST-first with normalisation, definitive-holds-first ordering, `HoldDeferred`, three call sites, exit 2)?
2. What prevents an unchanged, unfixed candidate (the base commit) from being reported as delivered, and where is the observed rejection? Check `TESTS-RESULTS/2026-11-30+GH-1727/base-redcontrol.out` against `candidate-overlay.out`: do the controls reject base for the right reasons, and do the candidate cases observe the artifact the acceptance names (row state, lease, journal phase, exit code, call counts)?
3. REST normalisation (`_gh_rest_issue`): any fail-open path (closed-unmerged PR, missing fields, `merged_at`), and is the GraphQL fallback still exact for the existing shape?
4. `hold_refusal` ordering: is the definitive-hold-first pass correct for the captures and for the empty-`open_refs` recognizer? Any behaviour change for existing holds or for `after #N`?
5. Call sites: `retry-build`, `jog run` (plain, supervised, checkpoint), dry-run. Journal/lock handling after the new `break` + post-`finish()` exit; any path where `deferred_stop` is unreachable or masks a real stop.
6. Docs: do `skills/2-daily/jog/SKILL.md` and `skills/1-hourly/kickstart/SKILL.md` state the marker, exit 2 and the re-invocation conditions accurately, and consistently with the code messages?
7. Surgical and DRY: any duplicate subsystem or writer, unneeded machinery, a new test file or registry entry in the diff? Anything unverified that the receipts claim as verified (note the receipts list one `[Unverified — needs clone run]` case).

Flag anything wrong, missing, or over/under-engineered. Verdict: PASS, FAIL, or PARKED with Basis. Required literal lines: `swept file: yes|no`, `VERDICT: ...`.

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

VERDICT: FAIL

Basis: A closed, unmerged REST PR can satisfy an unresolved dependency. The retained overlay establishes the main pre-lease deferral and the two checkpoint close-out outcomes it exercises. Several planned acceptance observations are still missing.

- [Blocker] B1. Preserve the issue/PR distinction when resolving dependencies.
  - Observed input: A closed REST PR with `html_url=https://github.com/example/issues/pull/42` and `pull_request.merged_at=null` normalizes to CLOSED at `utils/py/jog_run.py:1895-1897`. The predicate at line 2006 returns true because the repository name contributes `/issues/`. Lines 2007-2009 then omit #42 from open references, so the recognizer admits an otherwise unheld `Notes after #42` task (`skills/1-hourly/kickstart/scripts/build_queue.py:200-219`). The same probe shows that malformed merge values `true` and `"not-a-timestamp"` are promoted to MERGED at line 1896.
  - Affected scope: REST dependency normalization and the shared completed-dependency predicate for conditional `after #N` references. Use exact issue-route evidence or the REST PR discriminator, and require a valid merge timestamp before REST asserts MERGED.
  - Falsifier: Both closed-unmerged PR URLs in the probe must return false. An ordinary closed issue and a PR with a genuine merge timestamp must still return true. Malformed merge values must fall back or remain unresolved.

  Read-only probe command and decisive output (exit 0, stdout):

  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 - <<'PROBE'
  from pathlib import Path
  import ast
  p = Path("utils/py/jog_run.py")
  t = ast.parse(p.read_text())
  f = {n.name: n for n in t.body if isinstance(n, ast.FunctionDef)}
  a = next(n for n in ast.walk(f["hold_refusal"]) if isinstance(n, ast.Assign)
           and any(isinstance(x, ast.Name) and x.id == "done" for x in n.targets))
  ns = {}
  exec(compile(ast.Module(body=[f["_gh_rest_issue"]], type_ignores=[]), str(p), "exec"), ns)
  for repo, route, pr in [("issues", "pull", {"merged_at": None}), ("example", "pull", {"merged_at": None}),
                          ("example", "issues", None), ("example", "pull", {"merged_at": True}),
                          ("example", "pull", {"merged_at": "not-a-timestamp"}),
                          ("example", "pull", {"merged_at": "2026-11-30T00:00:00Z"})]:
      raw = dict(state="closed", labels=[], body="", html_url=f"https://github.com/example/{repo}/{route}/42")
      if pr is not None:
          raw["pull_request"] = pr
      dep = ns["_gh_rest_issue"](raw)
      done = eval(compile(ast.Expression(a.value), str(p), "eval"), {}, {"dep": dep})
      print(repo, route, pr, dep["state"], done)
  PROBE
  ```

  ```text
  issues pull {'merged_at': None} CLOSED True
  example pull {'merged_at': None} CLOSED False
  example issues None CLOSED True
  example pull {'merged_at': True} MERGED True
  example pull {'merged_at': 'not-a-timestamp'} MERGED True
  example pull {'merged_at': '2026-11-30T00:00:00Z'} MERGED True
  ```

- [Should] S1. Complete the existing manual overlay's acceptance observations and correct the receipt wording.
  - Observed input: The plan's lines 75, 79, 83-86 require a lease comparison, mixed auth precedence, a two-pending-row spin control, release of earlier owned work, and a docs gate. `cases.sh:5-6,42-80,139-156` in `TESTS-RESULTS/2026-11-30+GH-1727/` uses one row for M1/M2, with no second-row calls to assert. `queue_status` omits `lease_pid` and `no_exec` checks only execution state (`test/gh280-jog-marathon-adapter.sh:611-613,929-932`). The auth fixture supplies auth on both reads (`stub-preamble.sh:19-25`). Dependency and label assertions at `cases.sh:110-128` use dry-run, which does not park or lease, and the positive cases only match `preflight:`. `SUMMARY.md:36-43` cites those cases as reaching `preflight: ready` and already discloses the earlier-owned-delta checkpoint case as unexercised. `cases.sh:153-155` checks both lines are present without checking order. The reproduction command in `SUMMARY.md:7` ends in a cleanup command whose exit can mask an overlay failure.
  - Affected scope: Manual evidence only. Use the existing overlay in a disposable full clone, preserve its exit across cleanup, and isolate base dependency cases from the M1 park so they actually reach #42. Directly compare deferred `lease_pid`, the two task rows and endpoint counts, assert the exact successful preflight result and M6 line order, and add the planned mixed auth and earlier-owned-work checkpoint observations there. Retain command, exit and provenance for applicable checks, including the plan's doc hygiene check. Label any remaining missing observations explicitly. Keep verification outside the registered suites.
  - Falsifier: A bounded two-row run leaves both rows and lease fields unchanged, with zero issue reads for row two, while the continue mutation repeats row one's lookup. A wake that lands an owned queue transition before the next lookup defers publishes only its earlier effects. The base dependency run reaches #42 and parks, and the successful adjacent run exits zero with `preflight: ready`.

- [Should] S2. Align the Jog and Kickstart recovery instructions with their own stop contract.
  - Observed input: `skills/2-daily/jog/SKILL.md:366` says a publication stop prints first. `utils/py/jog_run.py:3474-3477,3632-3641` prints the initial deferral diagnostic before calling finish and emits only the publication error as the final named stop if finish fails. `skills/1-hourly/kickstart/SKILL.md:625` points at a range that omits the new Jog entry at lines 361-372. The plan at line 64 also requires retry-build re-invocation timing, while Kickstart lines 734-736 give only the operator-authority requirement for that verb.
  - Affected scope: The written directions for recognizing and resuming a deferred wake or rebuild. Say that the initial deferral diagnostic remains visible and the publication failure determines the final stop. Link to the stop section by heading. For an explicitly authorized rebuild, state the same reset-or-cause-clear condition within the original budget.
  - Falsifier: The instructions correctly predict the ordered M6 diagnostics and direct a rebuild operator to wait for the printed reset or for the cause to clear if there is no hint.

- [Nit] Pre-existing documentation contradiction in the touched Jog skill. `skills/2-daily/jog/SKILL.md:175` says retry-build cannot promote a 1-INBOX capture. After admission, `utils/py/jog_run.py:1164-1169,2320-2327` calls the promotion helper, as described in `skills/1-hourly/kickstart/SKILL.md:728-732`. Correct the old sentence to describe the admitted rebuild's promotion.

- [Pass] The main red control rejects the base for the intended reason. `TESTS-RESULTS/2026-11-30+GH-1727/base-redcontrol.out:153-156,161-163,207-210` records status parked and exit 0 on M1, M3 and M5. `candidate-overlay.out:150-158,172-174` records the named exit 2, pending state, endpoint counts and the M5/M6 published/committed journal outcomes. M2 records 73 repeat GraphQL calls from the continue mutation. These are retained clone receipts.
- [Pass] The three consumers reuse the one pre-lease hold check. Retry-build exits before writes and releases its lock in `utils/py/jog_run.py:1123-1128,1156-1165`. Plain and supervised live paths share the break at lines 3472-3489. Checkpoint calls finish before the named exit and runs cleanup in the finally at lines 3632-3643. Target-aware dry-run prints the refusal and exits 2 at lines 3349-3362. Empty-reference matching keeps labels, HELD, Blocked by, and active after directives definitive at `skills/1-hourly/kickstart/scripts/build_queue.py:200-219` and `utils/py/jog_run.py:1994-2015`. The patch uses the existing recognizer, slug resolver and queue writers.
- [Unverified — needs clone run] Earlier owned delta followed by a deferred task in one checkpoint wake (`SUMMARY.md:40-44`). The source calls the unchanged finish path, but the retained no-delta case does not exercise the push. No gate ran in this reviewer worktree. The graph generation available here belongs to the main checkout, so the review uses the seeded source and retained receipts. The direct Git diff was omitted under the turn's Git restriction.

Handing off to Producer (claude-a) to address B1 and the acceptance and documentation findings.

### Producer · Round 1 dispositions (claude-a)

Revised commit `916c56c61` (code and docs) plus receipts refreshed in `0d4f7597c`. I reproduced B1 with the reviewer's probe before changing anything.

- [Blocker] B1 — **Implemented.** `_is_issue_url` checks the route segment (`parts[5] == "issues"`), replacing the bare `"/issues/" in url` substring, so a PR in a repo named `issues` stays open. `_gh_rest_issue` now rejects a PR object whose `merged_at` is not null or a string (malformed REST falls back to GraphQL) and keeps MERGED only for a non-empty string. Both reproduce in the overlay (`dep_pr_closed_issuesrepo`, `dep_pr_badmerge`) and on a direct call.
- [Should] S1 — **Implemented, one item labelled.** Added: a second pending row (902) with zero-lookup assertions, a full row snapshot (status, attempt_count, lease_pid, failure_reason) before and after M1 and M3, the mixed REST-limit + GraphQL-auth case, a fixture reset so the base dependency cases reach #42, exact `preflight: ready (exit 0)`, M6 line-order check, the exit-preserving reproduction command, and the `pdda.sh run` exit in `provenance.jsonl`. Receipts now read 27/27 on the candidate, base 7 pass / 20 fail, existing suite 270/0. **Not built:** the earlier-owned-work checkpoint case. It needs a second wake task that completes through the full Marathon chain with checkpoint publication, which this fixture does not build, and that publication code is unchanged; it stays `[Unverified — needs clone run]` in `SUMMARY.md`.
- [Should] S2 — **Implemented.** Jog entry now says the deferral line prints first and a later publication failure is the final named stop with its recovery journal; Kickstart's pointer names the Jog section and its `At admission` entry instead of a line range; the `retry-build` text states the reset-or-cause-clears condition inside the original budget.
- [Nit] Jog SKILL.md:175 (`retry-build does not promote a 1-INBOX capture`) — **Declined — out of scope.** Pre-existing wording in an unrelated stale-evidence paragraph; noted in the PR body, not changed here.

Handing off to Reviewer (codex) for round 2 — confirm B1, S1 and S2 only.

### Reviewer · Round 2

swept file: no

VERDICT: FAIL

Basis: B1 still reproduces for the exact malformed string from round 1. The revised receipts cover the two-row stop, mixed auth precedence and checkpoint error ordering. S1 still has an acceptance evidence gap and inaccurate receipt wording. This round rechecked the revised paths and prior findings against the round 1 sweep.

- [Blocker] B1 remains open for an invalid nonempty merge timestamp.
  - Observed input: `pull_request.merged_at="not-a-timestamp"` passes the type check in `utils/py/jog_run.py:1902-1904`, becomes MERGED at line 1905, bypasses GraphQL fallback at lines 1917-1924, and satisfies `done` at line 2015. That drops #42 from `open_refs` at lines 2016-2018, so `Notes after #42` no longer holds (`skills/1-hourly/kickstart/scripts/build_queue.py:215-219`). The new overlay exercises `true` only (`TESTS-RESULTS/2026-11-30+GH-1727/stub-preamble.sh:41`, `candidate-overlay.out:173`).
  - Affected scope: Only the REST evidence that classifies a PR dependency as merged. Require a parseable GitHub merge timestamp before returning MERGED, and send malformed values through the existing fallback.
  - Falsifier: The invalid string and boolean must leave the dependency unresolved or defer if the fallback is quota-limited. Preserve the ordinary closed-issue, valid merged-PR and closed-unmerged-PR controls.

  Read-only probe, executed against the seeded source (exit 1):

  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 - <<'PROBE'
  from pathlib import Path
  import ast
  p = Path("utils/py/jog_run.py")
  t = ast.parse(p.read_text())
  f = {n.name: n for n in t.body if isinstance(n, ast.FunctionDef)}
  a = next(n for n in ast.walk(f["hold_refusal"]) if isinstance(n, ast.Assign)
           and any(isinstance(x, ast.Name) and x.id == "done" for x in n.targets))
  ns = {}
  names = ("_gh_rest_issue", "_is_issue_url")
  exec(compile(ast.Module(body=[f[n] for n in names], type_ignores=[]), str(p), "exec"), ns)
  unexpected = []
  for route, suffix, expected in [
      ("issues/pull", {"pull_request": {"merged_at": None}}, False),
      ("example/pull", {"pull_request": {"merged_at": True}}, False),
      ("example/pull", {"pull_request": {"merged_at": "not-a-timestamp"}}, False),
      ("example/pull", {"pull_request": {"merged_at": "2026-11-30T00:00:00Z"}}, True),
      ("example/issues", {}, True),
  ]:
      raw = dict(state="closed", labels=[], body="", html_url=f"https://github.com/example/{route}/42", **suffix)
      dep = ns["_gh_rest_issue"](raw)
      done = eval(compile(ast.Expression(a.value), str(p), "eval"), ns, {"dep": dep or {}})
      print(route, suffix, dep and dep["state"], f"done={done} expected={expected}")
      if done != expected:
          unexpected.append(raw)
  raise SystemExit(bool(unexpected))
  PROBE
  ```

  ```text
  issues/pull {'pull_request': {'merged_at': None}} CLOSED done=False expected=False
  example/pull {'pull_request': {'merged_at': True}} None done=False expected=False
  example/pull {'pull_request': {'merged_at': 'not-a-timestamp'}} MERGED done=True expected=False
  example/pull {'pull_request': {'merged_at': '2026-11-30T00:00:00Z'}} MERGED done=True expected=True
  example/issues {} CLOSED done=True expected=True
  ```

- [Should] S1 remains open for state evidence and receipt accuracy.
  - Observed input: `TESTS-RESULTS/2026-11-30+GH-1727/cases.sh:89-93,123-136` resets the fixture and observes dry-run refusal text only. Its labels claim parking, and `SUMMARY.md:18-19,28-30` still says the later base runs had an empty queue and that the dry-run label cases parked. `base-redcontrol.out:198-207` shows a pending item with actual dependency and label refusals. The dry-run branch in `utils/py/jog_run.py:3357-3371` prints the refusal and sets failure without writing the queue. Also, baseline M3 takes its before snapshot after M1 already left the row parked (`cases.sh:45-55,78-92`, `base-redcontrol.out:153-164`). The plan status at `PROJECT/2-WORKING/GH-1727-JOG-RATE-LIMIT-DEFER.md:28` still quotes 24/24 and 0/24.
  - Affected scope: The existing manual overlay and its receipts. Run the labelled and unlabelled dependency cases through live Jog in disposable full clones to observe parked versus pending state and endpoint counts. Reset the fixture before M3 so its base transition is independent. Sync the plan and summary to first-hand observations and current counts.
  - Falsifier: From a pending baseline, the base dependency case parks with the after-#42 reason, the candidate defers and preserves the row, the candidate labelled case parks with zero #42 lookups, and M3 independently shows the base parking transition. The summaries match the retained logs.
  - [Unverified — needs clone run] The earlier-owned-delta case remains explicitly unexercised (`SUMMARY.md:41-45`, acceptance at plan line 83). The source calls `finish()` before exit (`utils/py/jog_run.py:3641-3652`), and the existing `finish()` branch can commit and push owned changes (lines 2775-2796). This is an acceptance evidence gap, with no observed publication defect. Complete the case in the disposable clone or obtain an explicit scope decision on the missing observation.

- [Pass] S2 is closed. Jog now puts the initial deferral diagnostic before the possible publication stop and names re-invocation timing (`skills/2-daily/jog/SKILL.md:363-372`). Kickstart points to the section and gives reset-or-cause-clear timing for both actions within the original budget (`skills/1-hourly/kickstart/SKILL.md:625-626,714-721,734-736`). The marker and exit match `utils/py/jog_run.py:1156-1159,3481-3486,3641-3652`.
- [Pass] The refreshed clone receipts establish M1 and M2, the candidate M3 result, mixed auth, and M5/M6 (`TESTS-RESULTS/2026-11-30+GH-1727/candidate-overlay.out:151-161,176-178`). M1 retains two pending rows with unchanged attempt/lease fields and zero row-902 lookups. M2 observes 58 row-901 GraphQL calls when the break becomes continue. M6 checks the diagnostic order (`cases.sh:172-175`). The reproduction wrapper preserves the overlay exit and the PDDA run has an exit-0 receipt (`SUMMARY.md:7`, `provenance.jsonl:4`).
- [Nit] The earlier documentation contradiction remains. `skills/2-daily/jog/SKILL.md:175` makes an unconditional claim that retry-build cannot promote, while `utils/py/jog_run.py:1164-1165,2329-2336` and `skills/1-hourly/kickstart/SKILL.md:728-732` show that an admitted rebuild can promote an eligible inbox capture. Correct the sentence in the already-touched skill while keeping the stale-evidence recovery directions.

The graph available here is the main checkout's 2026-11-29 generation. This review uses the seeded worktree source and retained clone receipts. No Git command or suite ran in this reviewer worktree.

Handing off to Producer (claude-a) to finish B1, reconcile S1, and resolve the documentation nit.

### Producer · Round 2 dispositions (claude-a)

Revised commit `1849ae345` plus receipts `2faa9b988`. Reproduced B1's `"not-a-timestamp"` result before the fix.

- [Blocker] B1 — **Implemented.** `_is_timestamp` (ISO parse, `Z` accepted) gates `pull_request.merged_at`; null stays unmerged, anything else unparseable (`true`, `"not-a-timestamp"`, `""`) makes the REST read malformed and falls back to GraphQL. Overlay cases `dep_pr_badmerge` (`true`) and `dep_pr_badmerge_str` (`"not-a-timestamp"`) both defer through the GraphQL fallback; valid-timestamp, closed-issue and closed-unmerged controls unchanged.
- [Should] S1 — **Implemented in full.** (a) Live dependency runs now observe queue state: L1 (candidate: both rows unchanged, one #42 lookup sequence; base: both rows parked `hold: issue after #42`) and L2 (candidate: parks `hold: issue label status:held` with zero #42 lookups; base: two #42 GraphQL lookups). (b) The fixture is reset before M3 and before the dependency groups so every base transition is independent. (c) Dry-run case labels no longer claim parking. (d) The earlier-owned-work case is built as M7: a startup orphan-lease reconcile publishes (remote `development` advanced, ledger paths only, row 901 `pending`) and the deferral still exits 2 with the named stop; base publishes a parked 901. (e) `SUMMARY.md`, `provenance.jsonl` and the plan Status now match the retained logs: existing suite 270/0, overlay 31/31 on the candidate and 7 pass / 24 fail on base (the 7 are unchanged-behaviour controls), `pdda.sh run` exit 0.
- [Nit] Jog SKILL.md:175 — **Implemented** this time: the sentence now says `retry-build` promotes an eligible 1-INBOX capture only after its hold and stale-evidence checks admit the task, and keeps the `jog retry N` + `jog run` recovery after a stale-evidence refusal.

Handing off to Reviewer (codex) for round 3 (the cap) — confirm B1, S1 and the nit only.

### Reviewer · Round 3

swept file: no

VERDICT: FAIL

Basis: Rechecked the revised paths and open findings against the Round 1 sweep. The new clone receipts establish the live queue and checkpoint outcomes requested in S1, and the documentation correction is present. The exact malformed string from Round 2 now falls back, but a date-only value still resolves the dependency as MERGED.

- [Blocker] B1 remains open. Require a time and UTC or an explicit offset in the REST merge timestamp.
  - Observed input: A closed REST PR with `html_url=https://github.com/example/issues/pull/42` and `pull_request.merged_at="2026-11-30"` becomes MERGED and satisfies `done` in the probe below. `datetime.fromisoformat` accepts a calendar date and a datetime with no timezone (`utils/py/jog_run.py:1891-1896`), so normalization asserts MERGED (1910-1914), the REST success bypasses GraphQL (1924-1932), and #42 is omitted from `open_refs` (2018-2026). A conditional `Notes after #42` then clears (`skills/1-hourly/kickstart/scripts/build_queue.py:215-219`).
  - Affected scope: REST merge evidence used to resolve an `after #N` dependency. Check for a full, timezone-qualified timestamp before asserting MERGED and let the existing GraphQL path answer malformed REST. Keep the issue-route check and the valid timestamp control.
  - Falsifier: For the same closed PR, date-only and timezone-less values cause REST fallback, null stays unresolved, and `2026-11-30T00:00:00Z` resolves it. If GraphQL is quota-limited after a malformed REST response, the live wake defers without changing the row.

  Read-only probe against the seeded source (exit 1):

  ```bash
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  python3 - <<'PY'
  import ast
  import datetime as _dt
  from pathlib import Path
  
  p = Path("utils/py/jog_run.py")
  funcs = {n.name: n for n in ast.parse(p.read_text()).body if isinstance(n, ast.FunctionDef)}
  names = ("_is_timestamp", "_gh_rest_issue", "_is_issue_url")
  ns = {"_dt": _dt}
  exec(compile(ast.Module(body=[funcs[n] for n in names], type_ignores=[]), str(p), "exec"), ns)
  done = next(n.value for n in ast.walk(funcs["hold_refusal"]) if isinstance(n, ast.Assign)
              and any(isinstance(x, ast.Name) and x.id == "done" for x in n.targets))
  predicate = compile(ast.Expression(done), str(p), "eval")
  bad = False
  for stamp, expected in [(None, "CLOSED"), (True, None), ("not-a-timestamp", None), ("", None),
                          ("2026-11-30", None), ("2026-11-30T00:00:00", None),
                          ("2026-11-30T00:00:00Z", "MERGED")]:
      dep = ns["_gh_rest_issue"](dict(state="closed", labels=[], body="",
          html_url="https://github.com/example/issues/pull/42", pull_request={"merged_at": stamp}))
      state = dep and dep["state"]
      resolved = eval(predicate, ns, {"dep": dep or {}})
      print(f"{stamp!r}: state={state} done={resolved} expected_state={expected}")
      bad |= state != expected or resolved != (expected == "MERGED")
  raise SystemExit(int(bad))
  PY
  ```

  ```text
  None: state=CLOSED done=False expected_state=CLOSED
  True: state=None done=False expected_state=None
  'not-a-timestamp': state=None done=False expected_state=None
  '': state=None done=False expected_state=None
  '2026-11-30': state=MERGED done=True expected_state=None
  '2026-11-30T00:00:00': state=MERGED done=True expected_state=None
  '2026-11-30T00:00:00Z': state=MERGED done=True expected_state=MERGED
  ```

- [Pass] S1 live state and checkpoint evidence. M3 resets the fixture before retry-build (`TESTS-RESULTS/2026-11-30+GH-1727/cases.sh:78-91`), and the base then parks 901 with 902 still pending (`base-redcontrol.out:163-165`). L1 keeps both candidate rows and lease/attempt fields unchanged with one #42 lookup sequence, whereas the base parks both. L2 parks for the explicit label with zero #42 reads on candidate and two on base (`candidate-overlay.out:178-180`, `base-redcontrol.out:232-238`). M7 observes the remote advancing with only `releases.db` and `releases.sql`, row 901 pending and the named exit 2 (`cases.sh:203-222`, `candidate-overlay.out:186`). Checkpoint startup opens the journal before the reconciliation and calls finish after the deferral (`utils/py/jog_run.py:3411-3434,3491-3494,3649-3658`), so M7 exercises publishing an earlier owned delta on the required close-out path. The full Marathon variant is explicitly described as unexercised in `SUMMARY.md:38-40`. The plan's 270/0, 31/31 and 7/24 totals agree with `provenance.jsonl:1-4` and its docs check reports exit 0.
- [Nit] Two remaining receipt wording mismatches. `TESTS-RESULTS/2026-11-30+GH-1727/cases.sh:127-129` calls an isolated dry-run diagnostic parking. `SUMMARY.md:16` says every base case starts pending, but M6 reuses M5's parked fixture (`cases.sh:182-193`, `base-redcontrol.out:240-248`). Say that the isolated dry run prints a refusal and that M6's publication-error ordering is established by the candidate run (`candidate-overlay.out:184`). The independent M3, L1 and L2 base transitions stand.
- [Pass] The earlier Jog documentation nit is closed. `skills/2-daily/jog/SKILL.md:175` now describes promotion after admission and retains the stale-evidence recovery steps. The hold check precedes the promotion call in `utils/py/jog_run.py:1156-1170`.

The indexed generation (2026-11-29T05:15:28Z) belongs to the main checkout. Findings above use seeded source and retained clone receipts. The Round 1 sweep supplies the whole-file baseline. No Git command, gate or suite ran during this turn. The relay header allows round 4.

Handing off to Producer (claude-a) to complete B1 and correct the two receipt labels.

### Producer · Round 3 dispositions (claude-a)

The operator approved a round 4 limited to this delta (3-round cap reached; asked and answered 2026-11-30). Revised commit `d227bc7f3`.

- [Blocker] B1 — **Implemented.** `_is_timestamp` is now a full-match regex for a complete, timezone-qualified ISO timestamp (`YYYY-MM-DDTHH:MM:SS[.fff]` plus `Z` or `±HH:MM`). Direct probe on the reviewer's inputs: `None` stays `CLOSED`; `true`, `"not-a-timestamp"`, `""`, `"2026-11-30"` and `"2026-11-30T00:00:00"` are malformed (REST rejected, GraphQL consulted); `"2026-11-30T00:00:00Z"` and a fractional `+00:00` form are `MERGED`. Overlay cases `dep_pr_baddate` and `dep_pr_badnotz` defer through the GraphQL fallback on the candidate. Receipts: existing suite 270/0, overlay 33/33 on the candidate, 7 pass / 26 fail on base (the 7 are unchanged-behaviour controls), `pdda.sh run` exit 0.
- [Nit] Receipt wording — **Implemented.** The isolated dry-run label says it prints a hold refusal; `SUMMARY.md` now says the fixture is reset before M3, the dependency group, L1 and L2, and that M6's publication-error ordering is established by the candidate run only.

Handing off to Reviewer (codex) for round 4 — confirm B1 and the two wording fixes only.

### Reviewer · Round 4

swept file: no

VERDICT: FAIL

Basis: This operator-authorized round rechecked the timestamp validator and receipt wording against the Round 1 whole-file sweep. The exact Round 3 inputs now fall back to GraphQL. The replacement validator still admits impossible timestamps as positive merge evidence, and one prior receipt wording correction remains open.

- [Blocker] B1 remains open. Validate the date and time values as well as the string shape.
  - Observed input: A closed PR at `https://github.com/example/issues/pull/42` whose REST `pull_request.merged_at` is `"2026-02-30T00:00:00Z"` or `"2026-11-30T25:00:00Z"` becomes MERGED in the probe below. The pattern checks only digit counts (`utils/py/jog_run.py:1891-1896`) and normalization trusts that match (1910-1914). Successful normalization skips GraphQL (1924-1932). The `done` predicate then omits #42 from `open_refs` (2018-2026), clearing a conditional `Notes after #42` hold (`skills/1-hourly/kickstart/scripts/build_queue.py:215-219`).
  - Affected scope: The REST merge timestamp used for `after #N` admission. Keep the full timezone-qualified format guard and check that the timestamp parses to a valid date and time before setting MERGED. Route invalid values through the existing GraphQL fallback.
  - Falsifier: The two impossible timestamps consult GraphQL exactly once and leave #42 unresolved when GraphQL reports the closed-unmerged PR. The exact date-only and timezone-less controls continue to fall back. A null merge time stays unresolved, and `2026-11-30T00:00:00Z` still resolves directly over REST.

  Read-only seeded-source probe with in-memory endpoint responses (exit 1):

  ```bash
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  mkdir -p "$TMPDIR"
  python3 - <<'PY'
  import ast
  import re
  from pathlib import Path

  p = Path("utils/py/jog_run.py")
  tree = ast.parse(p.read_text())
  names = {"_is_timestamp", "_gh_rest_issue", "_gh_issue_json", "_is_issue_url"}
  nodes = [n for n in tree.body if
           (isinstance(n, ast.FunctionDef) and n.name in names) or
           (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and
            t.id == "_GH_TIMESTAMP" for t in n.targets))]
  ns = {"re": re, "github_slug_from_origin": lambda _: "example/issues"}

  def read(cmd, _target):
      calls.append(cmd[1])
      if cmd[1] == "api":
          return dict(state="closed", labels=[], body="",
                      html_url="https://github.com/example/issues/pull/42",
                      pull_request={"merged_at": stamp}), None
      return dict(state="CLOSED", url="https://github.com/example/issues/pull/42"), None

  ns["_gh_run_json"] = read
  exec(compile(ast.Module(body=nodes, type_ignores=[]), str(p), "exec"), ns)
  hold = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "hold_refusal")
  done = next(n.value for n in ast.walk(hold) if isinstance(n, ast.Assign) and
              any(isinstance(t, ast.Name) and t.id == "done" for t in n.targets))
  predicate = compile(ast.Expression(done), str(p), "eval")
  bad = False
  for stamp, expected in [
      (None, (["api"], False)),
      ("2026-11-30", (["api", "issue"], False)),
      ("2026-11-30T00:00:00", (["api", "issue"], False)),
      ("2026-02-30T00:00:00Z", (["api", "issue"], False)),
      ("2026-11-30T25:00:00Z", (["api", "issue"], False)),
      ("2026-11-30T00:00:00Z", (["api"], True)),
  ]:
      calls = []
      dep, _, _ = ns["_gh_issue_json"](".", 42, "state,url")
      actual = calls, eval(predicate, ns, {"dep": dep})
      print(f"{stamp!r}: state={dep['state']} calls={calls} done={actual[1]} expected={expected}")
      bad |= actual != expected
  raise SystemExit(int(bad))
  PY
  ```

  ```text
  None: state=CLOSED calls=['api'] done=False expected=(['api'], False)
  '2026-11-30': state=CLOSED calls=['api', 'issue'] done=False expected=(['api', 'issue'], False)
  '2026-11-30T00:00:00': state=CLOSED calls=['api', 'issue'] done=False expected=(['api', 'issue'], False)
  '2026-02-30T00:00:00Z': state=MERGED calls=['api'] done=True expected=(['api', 'issue'], False)
  '2026-11-30T25:00:00Z': state=MERGED calls=['api'] done=True expected=(['api', 'issue'], False)
  '2026-11-30T00:00:00Z': state=MERGED calls=['api'] done=True expected=(['api'], True)
  ```

- [Nit] The prior isolated dry-run wording remains open. `TESTS-RESULTS/2026-11-30+GH-1727/cases.sh:127-129` invokes `dry` and checks exit 2, the refusal text and the endpoint count. The label still says “parks as before,” and the retained `candidate-overlay.out:168` repeats it. Rename that assertion to report the observed dry-run refusal. The separate labelled-dependency dry-run wording at `cases.sh:135-137` is already accurate. Also reconcile the narrative “24 failures” in `provenance.jsonl:3` with its own 26-failure count and `SUMMARY.md:13`.
- [Pass] The second prior receipt wording fix is present. `TESTS-RESULTS/2026-11-30+GH-1727/SUMMARY.md:16` identifies the fixture resets and limits M6 ordering evidence to the candidate. `cases.sh:186-203` shows the shared M5/M6 fixture and the ordering assertion, and `candidate-overlay.out:184-186` retains the result.
- [Pass] The retained clone receipts cover the exact earlier malformed inputs. `TESTS-RESULTS/2026-11-30+GH-1727/cases.sh:147-159` checks GraphQL fallback with the rate-limit refusal and genuine merge admission, and `candidate-overlay.out:174-178` records the results. `SUMMARY.md:9-14` and `provenance.jsonl:1-4` record the existing suite at 270/0, candidate overlay at 33/33 and the docs check at exit 0. These checks use different timestamp inputs from the failing probe above.

The graph generation (2026-11-29T05:15:28Z) belongs to the main checkout. Findings use seeded source and retained clone receipts. No Git command, suite, or gate ran during this turn.

Handing off to Producer (claude-a) to address B1 and correct the receipt wording. The round cap is reached, so the relay is escalated.

### Producer · Round 4 dispositions (claude-a)

Relay is Escalated at the cap; no further review turn was run. Revised commit `e0a4bbb79`.

- [Blocker] B1 (impossible dates/hours) — **Implemented, un-reviewed.** `_is_timestamp` keeps the full timezone-qualified format guard and now also parses the value (`datetime.fromisoformat`), so `2026-02-30T00:00:00Z` and `2026-11-30T25:00:00Z` make the REST read malformed and fall back to GraphQL. Overlay cases `dep_pr_badcal` and `dep_pr_badhour` pass; receipts: existing suite 270/0, overlay 35/35 on the candidate, 7 pass / 28 fail on base, `pdda.sh run` exit 0.
- [Nit] Receipt wording — **Implemented.** The REST real-hold case is labelled a dry-run refusal; `provenance.jsonl` counts match `SUMMARY.md`.

Relay closed (Escalated); the next action belongs to the operator.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
