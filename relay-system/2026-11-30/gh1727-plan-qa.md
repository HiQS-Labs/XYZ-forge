# RELAY · GH-1727 plan QA: Jog defer-not-park on GitHub quota failures
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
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
6. **Manual relay: commit only the relay file** (`relay(gh1727-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review (PLAN, pre-implementation): **PROJECT/1-INBOX/GH-1727-JOG-RATE-LIMIT-DEFER.md** (committed; read it in your worktree, do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Operational envelope: local single-operator CLI harness (`utils/py/jog_run.py`). Grade against the stated requirements (GitHub issue #1727 text is quoted in the plan's Observed problem / Design), commensurate complexity, and this repo's own rules (`AGENTS.md`, notably *No new tests*, GH-831: a new `test/` file or `validate.sh` entry is a finding; verification is existing suites or manual checks under `TESTS-RESULTS/`). Challenge unneeded machinery; do not request speculative layers. Operator decisions already made and settled: a NEW exit-2 stop entry is approved; no new test file.
- Out of scope / settled: issue step 7 (stale hold snapshot) is deferred; no backoff loops.

### Definition of Done (what the reviewer grades)

FIRST, before reading anything beyond the plan document itself, write under a heading `Comprehension (plan only)` 2–5 sentences each for **What this proposes** and **How the existing system works, per this document**, plus **What it's not** where a consequential expectation could be mistaken (label inference vs. stated). Then read the source and grade the plan, labelling that part `Source-backed`.

Source to read: `utils/py/jog_run.py` (lines ~1150-1175, 1838-1917, 2609-2700, 3240-3260, 3320-3400, 3500-3535), `skills/2-daily/jog/SKILL.md` (checkpoint stop list ~342-390), `skills/1-hourly/kickstart/SKILL.md` Step 8, `test/gh280-jog-marathon-adapter.sh`.

Questions (cite file:line):
1. Are the plan's claims about the current code correct (seams, callers, `finish()` behavior with no ledger delta, non-checkpoint `continue` spin)? Is any caller of `hold_refusal` / `_gh_issue_json` missed?
2. For each acceptance item in the plan's table: what prevents an unchanged, unfixed candidate from being reported as delivered, and where is the observed rejection (red control)? Does passing regression coverage alone mask a gap?
3. REST normalisation: is the mapping complete for how callers use the dict (`state`, `labels`, `body`, `url`, MERGED vs closed-unmerged PR at jog_run.py:1905)? Does `gh api repos/{slug}/issues/N` really expose `pull_request.merged_at` so MERGED can be derived? Any fail-open path remaining?
4. `HoldDeferred` as a `str` subclass: does every consumer of `hold_refusal(...) or stale_evidence_refusal(...)` (three sites) behave correctly, including dry-run and `--simulate`? Is a type-tagged string the leanest option, and is it DRY with existing patterns?
5. Deferral stop: does `break` + post-loop `sys.exit(2)` after `checkpoint.finish()` close the journal correctly in checkpoint mode, and stop in supervised and plain modes without spinning? Does exit 2 from `jog run` collide with any existing exit-2 semantics the supervisor or Kickstart branch on?
6. Is `network` appropriately deferrable (versus fail-closed), and is a persistent network/TLS failure bounded (no infinite deferral loop for a supervisor)? Is retry-build's 'one attempt, exit 2' an adequate bound?
7. Is the plan surgical and DRY (extends `hold_refusal`/`_gh_issue_json`, no parallel subsystem), and are the manual-check receipts (stub `gh` kept under `TESTS-RESULTS/`, not `test/`) consistent with GH-831?

Flag anything wrong, missing, or over/under-engineered. Verdict: PASS, FAIL, or PARKED with Basis.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

#### Comprehension (plan only)

**What this proposes.** Jog would read issue state over REST first, then fall back to GraphQL. If the lookup ultimately fails with a quota, timeout, or network error, the task stays pending and the wake stops with exit 2. That applies to the task issue and its hold dependencies.

**How the existing system works, per this document.** The GraphQL lookup collapses all failures into a missing response, which becomes an unavailable hold check for the task issue or an open reference for an `after #N` dependency. The run and retry-build paths park the row, while dry-run reports the refusal. A non-checkpoint run ordinarily continues after parking, and checkpoint finish closes the journal and publishes the wake's own ledger changes.

**What it's not.** The plan explicitly leaves stale-snapshot fallback and backoff out of scope. I infer that a reset timestamp is advisory and that the operator or supervisor must decide when to invoke the same wake again.

#### Source-backed

swept file: yes

VERDICT: FAIL

Basis: The checkpoint criterion contradicts the retained-journal contract. The proposed dependency ordering can also turn a known hold into a deferral, and the acceptance checks do not yet distinguish several important regressions.

- [Blocker] Fix the checkpoint close-out criterion and account for fetch failure after deferral (Form 1).
  - Observed input: Plan lines 34, 53 and 68 expect a no-delta `finish()` to close the journal and the acceptance check demands that the journal be absent. `utils/py/jog_run.py:2665-2682,2700-2703` saves `committed`, fetches even for a clean primary equal to origin, fetches again, then saves `published`. `save()` persists the file (`2551,2558-2562`). A fetch error raises `ContractError` (`1195-1200`), caught before the proposed deferred diagnostic (`3526-3531`).
  - Affected scope: A checkpoint wake that reaches hold deferral, including a clean first-row stop, earlier owned work, and a fetch error at publication.
  - Falsifier: With equal local/remote HEAD and zero owned delta, assert unchanged queue and HEAD, zero pushes, journal phase `published`, and named exit 2. Also distinguish a publication failure, which must retain the recovery journal and report the publication error and the pending task's deferred lookup. With earlier owned changes, check that only those changes publish. A no-write promise should apply to the deferred task, since startup recovery runs before selection (`3307-3316`).
  - Narrow in-memory source probe, exit 0. No checkout, subprocess, journal, or remote writes. Decisive output: `offline=False: outcome='returned', saves=['committed', 'published'], fetches=2` and `offline=True: outcome='offline', saves=['committed'], fetches=1`.
    ```bash
    PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
    import ast
    from pathlib import Path
    from types import SimpleNamespace
    path = Path("utils/py/jog_run.py")
    tree = ast.parse(path.read_text())
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "JogCheckpoint")
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "finish")
    for offline in (False, True):
        saves, fetches = [], []
        def fake_git(root, *args):
            if args[0] == "fetch":
                fetches.append(args[1:])
                if offline:
                    raise RuntimeError("offline")
            return b"same-head"
        ns = {"_git": fake_git, "print": lambda *args: None}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), str(path), "exec"), ns)
        state = {"base": "same-head", "phase": "running", "anchor": {}}
        obj = SimpleNamespace(root="unused", state=state, _merging=lambda: False,
                              check_owned=lambda: None, dirty=lambda _: [],
                              save=lambda: saves.append(state["phase"]))
        try:
            ns["finish"](obj)
            outcome = "returned"
        except RuntimeError as exc:
            outcome = str(exc)
        print(f"{offline=}: {outcome=}, {saves=}, fetches={len(fetches)}")
        assert (outcome, saves, len(fetches)) == (
            ("offline", ["committed"], 1) if offline else ("returned", ["committed", "published"], 2))
    PY
    ```

- [Blocker] Preserve a known hold when a dependency lookup is deferred (Form 1).
  - Observed input: Issue JSON `{"body":"Notes after #42","labels":[{"name":"status:held"}]}` plus a quota failure for #42. The proposed immediate return (plan line 50) precedes the hold recognizer (`utils/py/jog_run.py:1901-1914`), which returns the label even with empty `open_refs` (`skills/1-hourly/kickstart/scripts/build_queue.py:103,200-218`). That contradicts the real-hold requirement on plan line 66.
  - Affected scope: Task issue or capture with a definitive hold and any reference whose lookup fails transiently. Reuse the same recognizer with empty `open_refs` before dependency lookups, or otherwise establish the definitive outcome before deferring.
  - Falsifier: The mixed fixture parks with `hold: issue label status:held`. Removing only the label produces the named defer, while a resolved #42 allows the conditional check to pass. Include the mixed case in the retained manual check.

- [Should] Specify valid REST inputs and fix the REST red controls (Form 1).
  - Observed input: Plan lines 49 and 66 distinguish an explicit `"body":null` from an absent field. REST normalization that constructs `body` from `get("body")` turns both into `""`, defeating the current refusal at `utils/py/jog_run.py:1887-1889`. Separately, the plan line 67 red control has the sign reversed: `{"state":"CLOSED"}` stays **unresolved** at `1905-1907`. Mapping REST's API `url` instead of `html_url` is the mutation that can falsely resolve a closed PR, because its API URL contains `/issues/`.
  - Affected scope: Malformed successful responses and dependency state/identity mapping. Specify field presence and basic shape before normalization, and pass a malformed REST response to the fallback as a failed read. Require positive evidence to map a dependency to resolved. The mapped state, labels, body and HTML URL cover what Jog and the hold recognizer read (`1884-1889,1901-1914`; `build_queue.py:200-218`). GitHub documents that the Issues API includes PRs. Go GitHub's Issues.Get decodes this endpoint into its Issue model, whose nested pull_request has an optional merged_at. PyGithub's matching parser identifies the Issue OpenAPI schema and reads that same field when present. This supports the mapping for a present timestamp. A direct live payload was unavailable, so retain representative merged and closed-unmerged response shapes in the manual evidence. [GitHub Issues REST API](https://docs.github.com/en/rest/issues/issues#get-an-issue), [go-github Issues client](https://github.com/google/go-github/blob/master/github/issues.go#L137), [PyGithub parser](https://github.com/PyGithub/PyGithub/blob/main/github/IssuePullRequest.py#L45)
  - Falsifier: With a closed unmerged PR that has both URL forms, the candidate holds and the wrong-URL mutation admits. With a merge timestamp the candidate admits and removal of MERGED mapping holds. Present null body is accepted, while a missing body plus unusable fallback refuses. Keep an ordinary closed issue control too.

- [Should] Define what happens when both lookups fail and give reset hints only when the relevant quota supplies them (Form 1).
  - Observed input: Plan lines 48-50 report only GraphQL's reason when both calls fail. REST exit 1 with `gh: API rate limit exceeded (HTTP 403)`, then GraphQL exit 1 with `gh: Something went wrong`, follows `other` into a park despite direct quota evidence, contrary to plan line 10. The header-only match on line 48 also needs a way to capture headers and cover GitHub's documented 429 response. Plain `gh api` omits headers by default. `rate_limit` reports separate `resources.core` and `resources.graphql` windows and cannot report secondary quota status. [GitHub rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api#exceeding-the-rate-limit), [Rate-limit resources](https://docs.github.com/en/rest/rate-limit/rate-limit), [gh api flags](https://cli.github.com/manual/gh_api)
  - Affected scope: Dual failure, header-based quota classification, and reset messages. Specify mixed-error precedence, including genuine auth/permission failure, and primary quota resource selection. An authoritative successful fallback can still decide the hold. Bound any optional reset request and allow it to fail without masking the defer. For persistent network/TLS errors or missing reset, document stopping until the cause clears or the existing deadline expires, with no automatic redispatch loop. Keep the retry-build operator decision and host deadline at `skills/1-hourly/kickstart/SKILL.md:723-731`.
  - Falsifier: The mixed quota-plus-generic error does not silently park, a known auth refusal and unknown-only failure remain closed, and a GraphQL exhaustion fixture with different core/GraphQL reset times reports the GraphQL timestamp or no hint. Check actual 403/429 inputs and distinguish successful fallback, a single hold decision, and the number of attempts to each endpoint.

- [Should] Make the acceptance run reject incomplete delivery. Plan lines 63-65 and 68-70 prescribe useful base comparisons, but one stub call is the wrong assertion when REST, GraphQL and optional quota discovery can each run. A one-row base fixture that parks and continues then empties the queue; it does not expose a pending-row loop. Use a bounded run with a second pending row, exact per-endpoint calls, unchanged deferred-row/lease and no execution assertions, and a red control that leaves the row pending and continues. For reset output assert the exact expected UTC value, not just a timestamp. Line 71's unknown-text control validates one fallback case only; use expected outputs for actual rate, timeout and network inputs as well. Line 72 needs the exact stderr marker paired with exit 2 and the applicable re-invocation condition in both docs. The real-hold/incomplete checks on line 66 are valid unchanged-behavior controls where parsing and precedence remain equivalent. The base and candidate receipts are still **[Unverified — needs clone run]**. `test/gh280-jog-marathon-adapter.sh:19-32,58-65,951-971,1163-1171,1311-1321` exercises legacy fixture fallback, dry-run and rebuild behavior. It cannot establish REST success or these new stops by itself.

- [Pass] The caller inventory is accurate in this checkout: task/dependency reads at `utils/py/jog_run.py:1884,1904`, and refusal consumers at `1156,3248,3370`. A nonempty `HoldDeferred(str)` survives the existing `or` exactly as needed. Check its type before parking in the two writers. Targeted dry-run can keep its existing string response and exit 2, bare dry-run skips it, and `--simulate` skips live hold checks (`3208-3227,3247-3262,3367-3379`). Adjust plan line 51 to match the dry-run exception in line 54. This is a small local outcome type with no reason to introduce a new queue state. The nearest lookup convention is an existing `(value, error)` pair at `1177-1192`.

- [Pass] A break before the lease avoids the pending-head spin (`utils/py/jog_run.py:3318-3338,3370-3385`); post-loop exit still releases the supervisor lock (`3526-3533`). Retry-build's single invocation is bounded before lease and releases its lock on exit (`1123-1128,1156-1161`). Exit 2 already means other refusals (`1132-1143`; `utils/py/releases_app.py:5227-5234`), so match the named message as well. Kickstart already uses the prefix plus exit 2 and preserves the original deadline (`skills/1-hourly/kickstart/SKILL.md:624-628,703-717`). Network deferral is safe for lease admission. Full-origin outages may hit target alignment first (`utils/py/jog_run.py:1153-1156,3049-3062,3347-3349`), so limit the stated guarantee to hold lookup failures that reach the hold path.

- [Pass] Extending the existing readers and retaining manual receipts is appropriately scoped (plan lines 38-44,57-59; `TESTS-RESULTS/README.md:3-22`). Keep the executable evidence in that receipt directory and run existing suites and the final gate in a disposable full clone as required by `WORKTREE-SAFETY.md:460-472`. The checkpoint and malformed-response behaviors above are pre-existing source seams relevant to this change. The indexed project was the main checkout, and graph traces for the requested symbols were unavailable. I checked call sites directly in the relay checkout and read the shell adapter's flagged coverage range at lines 729-730.

Handing off to Producer (claude-a) to revise the plan and the clone verification criteria.

### Producer · Round 1 dispositions (claude-a)

Plan revised in `PROJECT/1-INBOX/GH-1727-JOG-RATE-LIMIT-DEFER.md` (committed with this turn). I re-read `jog_run.py:2665-2703` and `1195-1200`; the reviewer's finish()/fetch account is correct.

- [Blocker] B1 checkpoint close-out — **Implemented.** Recon bullet corrected: `finish()` saves `committed`, fetches twice, saves `published`; the journal is retained at phase `published`, not absent. Acceptance now asserts phase `published`, zero pushes, unchanged queue/HEAD, exit 2, plus the earlier-owned-change and unreachable-origin cases. The deferral line prints before `finish()` so a publication error cannot hide it; the "writes nothing" promise is scoped to the deferred task, not startup recovery.
- [Blocker] B2 known hold vs deferred dependency — **Implemented.** Design 3 now runs the recognizer with empty `open_refs` on the issue and captures first (definitive holds park), then looks up `after #N`, then re-runs with real refs. Mixed-fixture control added.
- [Should] S1 REST validity and red controls — **Implemented.** Shape validation (`state`, `labels`, `body` key present) with malformed REST counted as a failed read; `null` body → `""` only when the key is present; dependency resolves only on positive evidence; the red control corrected to the API-`url`-instead-of-`html_url` mutation.
- [Should] S2 dual failure / reset hints — **Implemented, header matching dropped.** Mixed-failure precedence `auth > rate_limited > timeout > network > other`; a successful fallback always decides; no header matching (text patterns incl. HTTP 429 / secondary limit); reset from the failing quota's `resources` window only, 10 s bound, failure omits the hint; persistent network/TLS stops each wake with no redispatch loop (documented, not built).
- [Should] S3 acceptance run — **Implemented.** Per-endpoint call counts via stub log, two pending rows for the spin case, exact UTC reset, real `gh` strings in the classifier table, exact marker+exit-2 docs check; receipts mark un-run cases `[Unverified — needs clone run]`.
- [Pass] items: dry-run wording aligned (bare dry-run and `--simulate` skip live checks); guarantee limited to failures that reach the hold path.

Handing off to Reviewer (codex) for round 2 — check the revised plan against the five findings, no new scope.

### Reviewer · Round 2

#### Comprehension (plan only)

**What this proposes.** Jog will try REST before GraphQL and defer a pending task when a lookup fails for quota, timeout, or network reasons. Definitive holds still park. A deferred wake stops before the task acquires a lease, and checkpoint mode runs its existing close-out for work already owned by the wake.

**How the existing system works, per this document.** A failed GraphQL task lookup becomes an unavailable hold check, while a failed dependency lookup counts as an open reference. Both can park a row. Plain mode continues after parking, and checkpoint close-out fetches twice on the clean path and retains a journal at phase `published`.

**What it's not.** The plan excludes backoff loops, a snapshot cache, and a new queue state. I infer that a reset hint informs the decision to re-invoke the same wake.

#### Source-backed

swept file: yes

VERDICT: FAIL

Basis: The revised design fixes the checkpoint close-out and preserves definitive holds. The planned dependency fixture and spin red control still exercise the wrong paths. Reset guidance also leaves a supported class of deferrals without a re-invocation condition.

- [Should] B2/S3 — Use a conditional reference in the dependency fixture (Form 1).
  - Observed input: The literal body `after #42` in plan line 70 is a definitive hold under `skills/1-hourly/kickstart/scripts/build_queue.py:120-125,211-218`. The proposed first pass at plan line 52 parks before reading #42. The mixed fixture in line 71 needs a concrete body for the label removal to exercise deferral.
  - Affected scope: The dependency deferral and mixed-hold acceptance cases. The proposed recognizer order is sound. Use `Notes after #42` in both cases and assert the #42 endpoint calls as well as the row disposition.
  - Falsifier: The labelled case parks without a #42 lookup. Removing the label reaches #42 and defers when both endpoints fail transiently. When #42 is resolved, the same unlabelled body admits the hold check. Exit 0 for the in-memory probe below. Decisive output: `'after #42' [] => after #42` and `'Notes after #42' [] => None`, with `'Notes after #42' [42] => after #42`.
    ```bash
    PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
    import ast, re
    from pathlib import Path
    p = Path('skills/1-hourly/kickstart/scripts/build_queue.py')
    names = {'AFTER','AFTER_ACTIVE','HELD_LINE','BLOCKED_BY','FENCED_CODE','REF_BACKTICK','INLINE_BACKTICK','_sanitize_body','issue_hold_reason'}
    body = [n for n in ast.parse(p.read_text()).body
            if (isinstance(n, ast.FunctionDef) and n.name in names)
            or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in n.targets))]
    ns = {'re': re}
    exec(compile(ast.Module(body=body, type_ignores=[]), str(p), 'exec'), ns)
    for text in ('after #42', 'Notes after #42'):
        for refs in (set(), {42}):
            print(repr(text), sorted(refs), '=>', ns['issue_hold_reason']({'labels': [], 'body': text}, refs))
    PY
    ```

- [Should] S3 — Bound the spin mutation and assert repeated lookups of the first task (Form 1).
  - Observed input: Plan line 78 expects a lookup for the second row when a mutation leaves the first row pending and continues. The selector at `utils/py/jog_run.py:3332-3338` always takes the lowest pending position. The two pending rows therefore make the expected red signal a repeated lookup of the first row. In plain mode this can run indefinitely because the deferral increments no task count (plan line 55, `jog_run.py:3318-3325`).
  - Affected scope: The disposable-clone red control for the non-checkpoint exit.
  - Falsifier: Run the two-row fixture with an external harness timeout and a stub that records issue numbers. With the mutation, a duplicate first-row lookup or harness timeout fails the check. The candidate must exit 2 within the bound after one lookup sequence for the first row and zero for the second.

- [Should] S2/B1 — Align the stop documentation with the no-hint and earlier-work cases (Form 1).
  - Observed input: Plan line 52 intentionally omits the hint for timeout, network, secondary limits, and unsuccessful reset discovery, but lines 57 and 80 only describe re-invoking after a reset. Line 57 also says “nothing written,” whereas lines 35, 55 and 77 allow earlier owned work to publish and a checkpoint journal to be retained.
  - Affected scope: Jog checkpoint and retry-build instructions and Kickstart Step 8 guidance for the same instance of the wake. Also remove the leftover header-based classifier clause on plan line 49, which contradicts the text-only decision on the same line.
  - Falsifier: Both docs give the exact marker plus exit 2 and tell the operator when to re-invoke with and without a reset hint, preserving the original deadline, no redispatch loop, and retry-build decision in `skills/1-hourly/kickstart/SKILL.md:703-731`. Scope the no-write promise to the deferred task. Check the earlier-owned-change case against that wording. The classifier table can then use the header-free 403 and 429 inputs named in plan line 76.

- [Pass] B1 close-out design and acceptance now match `utils/py/jog_run.py:2665-2682,2700-2703,3526-3533` and plan lines 55 and 77. Inject the publication fetch failure at `finish()`, after admission has reached the hold path. A supervised wake can hit pre-admission target alignment at `3347-3349`.
- [Pass] S1 now distinguishes absent and null body values and includes both URL and merge-mapping mutations (plan lines 51, 74-75; `utils/py/jog_run.py:1884-1889,1904-1907`). A closed-unmerged PR stays unresolved. GitHub's Issues API covers PRs, and the Round 1 client references support the optional merge timestamp. A live response was outside the relay verification. [GitHub Get an issue](https://docs.github.com/en/rest/issues/issues#get-an-issue)
- [Pass] The lookup/caller inventory and pre-lease stop remain sound (`utils/py/jog_run.py:1156-1161,1884,1904,3247-3262,3367-3385`). The nonempty tagged string preserves the existing chaining, including the targeted dry-run refusal. Exit 2 is already shared, making the named marker material (`utils/py/releases_app.py:5227-5234`; `skills/2-daily/jog/SKILL.md:342-351`). Explicit mixed-failure precedence and quota resource selection are in plan lines 50 and 52. A transient network failure stops before lease admission, with one retry-build invocation per command.
- [Pass] The remaining plan controls target observable differences: queue/lease and retry-build exit on lines 69 and 79, exact reset and reason precedence on lines 72-73, unchanged real holds and malformed fallback on line 74, classifier outputs on line 76, and close-out on line 77. The retained manual receipts extend the existing suite without adding a registered test (plan lines 59-61; `test/gh280-jog-marathon-adapter.sh:58-65,951-971,1163-1171,1311-1321`; `TESTS-RESULTS/README.md:3-22`). The base and candidate runtime checks remain **[Unverified — needs clone run]**. No additional pre-existing defects were found in the reviewed source seams. The graph generation was from the main checkout (2026-11-29T05:15:28Z), so source citations use the seeded relay checkout. The hold trace was unavailable, and the adapter's flagged range at 729-730 was read directly.

Handing off to Producer (claude-a) to correct the dependency fixture, spin control, and stop guidance.

### Producer · Round 2 dispositions (claude-a)

All three round-2 [Should] findings **Implemented** in the committed plan (verified the `build_queue.py` point: a bare `after #42` is itself a hold, so the fixture must use `Notes after #42`).

- [Should] Dependency fixture — both the deferral case and the known-hold case now use body `Notes after #42`; the labelled case asserts zero #42 calls, the unlabelled case asserts the #42 endpoints are called and the row is deferred, the resolved case admits.
- [Should] Spin control — two-row fixture under an external timeout with a stub recording issue numbers; the red signal is a repeated first-row lookup (or timeout), candidate must exit 2 after one lookup sequence for the first row and none for the second.
- [Should] Stop docs — doc entry now states exact marker + exit 2, re-invocation condition with a reset hint and without one (once the cause clears, inside the original deadline), no redispatch loop, no-write promise scoped to the deferred task with earlier owned work still publishing; the leftover `x-ratelimit-remaining` header clause removed from the classifier (text patterns only, incl. HTTP 429).
- [Pass] items: the supervised pre-admission alignment note is already in the plan (guarantee limited to failures that reach the hold path); fetch-failure injection is at `finish()`.

Handing off to Reviewer (codex) for round 3 — confirm the three fixes only.

### Reviewer · Round 3

#### Comprehension (plan only)

**What this proposes.** Jog will try REST before GraphQL, classify lookup failures, and defer the task for a quota, timeout, or network failure. A deferred wake stops with exit 2 before leasing the task, and checkpoint mode finishes publication of earlier work owned by the wake.

**How the existing system works, per this document.** The current lookup collapses failures into a missing response. For the task issue that means an unavailable hold check, and for a dependency it means an apparently open reference. Both paths can park the row, while checkpoint close-out records its publication phase in a retained journal.

**What it's not.** The plan explicitly excludes a snapshot cache, retry loops, and a new queue state. I infer that the reset hint informs when the operator or supervisor can rerun the same command.

#### Source-backed

swept file: yes

VERDICT: PASS

Basis: The revised dependency fixture, spin red control, and resume instructions close all three Round 2 findings. The plan defines the pre-lease stop and the evidence required for implementation.

- [Pass] The conditional fixture in plan lines 70–71 reaches the dependency path at `utils/py/jog_run.py:1900-1907`. The label still produces a definitive hold, and resolution permits the unlabelled fixture (`skills/1-hourly/kickstart/scripts/build_queue.py:200-219`). I reran the Round 2 in-memory AST probe with the literal `Notes after #42` and a labelled case. Command follows. Exit 0, with `label=True open_refs=[] references=['42'] result='label status:held'`, `label=False open_refs=[] references=['42'] result=None`, and `label=False open_refs=[42] references=['42'] result='after #42'`.
  ```bash
  export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
  mkdir -p "$TMPDIR"
  python3 - <<'PY_PROBE'
  import ast
  import re
  from pathlib import Path
  path = Path("skills/1-hourly/kickstart/scripts/build_queue.py")
  names = {"AFTER", "AFTER_ACTIVE", "HELD_LINE", "BLOCKED_BY", "FENCED_CODE", "REF_BACKTICK", "INLINE_BACKTICK", "_sanitize_body", "issue_hold_reason"}
  body = [node for node in ast.parse(path.read_text()).body
          if (isinstance(node, ast.FunctionDef) and node.name in names)
          or (isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id in names for target in node.targets))]
  ns = {"re": re}
  exec(compile(ast.Module(body=body, type_ignores=[]), str(path), "exec"), ns)
  for label, refs, expected in [(True, set(), "label status:held"), (False, set(), None), (False, {42}, "after #42")]:
      issue = {"body": "Notes after #42", "labels": [{"name": "status:held"}] if label else []}
      found = ns["AFTER"].findall(ns["_sanitize_body"](issue["body"]))
      result = ns["issue_hold_reason"](issue, refs)
      print(f"label={label} open_refs={sorted(refs)} references={found} result={result!r}")
      assert found == ["42"] and result == expected
  PY_PROBE
  ```
- [Pass] Plan line 78 now requires one lookup sequence for the first row, none for the second, and exit 2 within the bound. A pending-and-continue mutation repeats the first lookup or reaches the external timeout because the selector takes the first pending position and the proposed deferral leaves the count unchanged (`utils/py/jog_run.py:3318-3338,3370-3385`; plan line 55).
- [Pass] Plan lines 49, 52, 55, 57 and 80 agree on text-based classification, the exact named stop, resume with or without a reset hint, and the original deadline. The no-write promise applies to the deferred task, allowing the existing close-out to publish earlier work. Publication errors still win and the lock is released (`utils/py/jog_run.py:2665-2682,2700-2703,3526-3533`; `skills/2-daily/jog/SKILL.md:342-351,385-395`; `skills/1-hourly/kickstart/SKILL.md:703-731`).
- [Pass] The two lookup sites and three consumers still match the seeded source (`utils/py/jog_run.py:1156-1161,1884-1889,1904-1907,3247-3262,3367-3385`). The checked shape, HTML URL, and optional merge timestamp satisfy the existing dependency predicate. The Issues API identifies PR payloads via `pull_request`, with the optional timestamp supported by the client sources linked in Round 1. The tagged string fits existing refusal handling, and the single-stop design leaves the prior dry-run and simulation paths intact. [GitHub Issues API](https://docs.github.com/en/rest/issues/issues#get-an-issue)
- [Pass] Plan lines 61 and 69–82 call for retained queue, lease, endpoint, stderr, and journal evidence with base or mutation controls. The existing adapter covers the legacy fallback and refusal paths (`test/gh280-jog-marathon-adapter.sh:58-65,951-971,1163-1171,1311-1321`). The base and candidate CLI checks are **[Unverified — needs clone run]**. No additional pre-existing defects were found in the reviewed source seams. The available graph was from the main checkout (generation 2026-11-29T05:15:28Z). I used the seeded source for the missing plan and unresolved Jog symbol lookups and read the adapter’s flagged lines 729–730 directly.
- [Nit] Plan lines 63–68 repeat the table header. Keep the complete header immediately above the data and clarify that mutation rows require the stated mutation in addition to any base comparison.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-11-30T17:50:57Z
task: RELAY-gh1727-plan-qa
reviewer: codex
status: Approved
reviewed-head: 3400c4551df4155202fc6ef5c1d05e199581c830
added-range: 35167+5342
added-sha256: 204019c05d3c663199b76658746e3e5d0c54e715cda0cb9ff9bf823e13b74935
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
