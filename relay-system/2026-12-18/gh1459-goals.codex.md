# RELAY · GH-1459 daily planner goal continuity
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-18.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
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
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1459-daily-planner-goal-continuity): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: skills/2-daily/daily-planner/SKILL.md (23da9a6e6)
- Reviewer: codex   ·   Producer: producer
- Started: 2026-12-18
- Definition of Done: GH-1459 skill-only follow-up. Check that existing ledgers by anyone trigger audit and refinement against current goals. Check trusted carryover or clarification, incomplete inputs, approval boundaries and claim replacement against planner_core.py. Review TESTS-RESULTS/2026-12-18+GH-1459/SUMMARY.md for the manual control. No new runtime, tests, network actions, or live ledger writes. Cite source lines and grade concrete findings.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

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

Basis: The goal audit and separate goal-note approval are present. Claim publication can dispatch a different set than the operator approved. The coverage-gate description also promises that issue creation is refused in cases where the engine has already attempted it.

- [Blocker] Make the claim approval boundary match the engine. `skills/2-daily/daily-planner/SKILL.md:173,185-189` requires an exact preview and says to skip publication on a mismatch. The publish command reruns the input lookups and passes freshly computed sets straight to rendering and the write boundary (`skills/3-weekly/weekly-planner/scripts/planner_core.py:2723-2733,3037-3067,3128-3146,3241-3256,3282-3289`). The preview supplies neither an expected set nor an expected target to that invocation.
  - Observed input: Form 1. The offline probe below keeps the ledger at #14 and changes Alice's assigned issue from #42 in the last preview to #43 in the publish invocation. The write stub receives GH-43 and the engine returns 0.
  - Affected scope: Claim publication under approval of the exact preview when the target or claim membership changes between that preview and the recomputation.
  - Falsifier: With the same stub input and exact approval for #14 / {GH-42}, the documented workflow would hold publication before the write boundary. Reordering an unchanged set should still be eligible for approval.
  - Fix: State that the engine cannot enforce an exact preview. Hold publication when the operator approves only a fixed target and payload. If the operator explicitly authorizes live recomputation, preview the current target and sets, describe what may change, refresh discovery, then compare the publish receipt and returned sets with the preview and report any drift. Keep the fix in the skill.

- [Should] Correct the pre-existing claim that the coverage gate prevents issue creation when ledger comment reads fail. `skills/2-daily/daily-planner/SKILL.md:191` groups issue creation with comment writes. The engine creates the issue during discovery (`skills/3-weekly/weekly-planner/scripts/planner_core.py:2308-2336,2760-2779`), then can refuse the comment after checking today and prior comments (`3114-3127`).
  - Observed input: Form 1. The same probe supplies no today ledger and prior ledger #13, then fails its comment lookup. The engine attempts creation before the failure and returns a refused comment receipt with rc 3.
  - Affected scope: Approved publish invocations that start without today's ledger and hit a coverage failure after issue creation.
  - Falsifier: Under the same inputs a create-protecting comment gate would return rc 3 without a create attempt.
  - Fix: Document distinct creation and comment gates. Include issue creation in the approval when discovery found no ledger, and tell the operator to rediscover and report any created issue on a failed publish before considering a retry.

The two findings use this read-only probe. It replaces the CLI and write boundary with in-memory stubs. Shell exit 0. Decisive output:

```text
preview=[42]dispatched=[['- Active Issue Claim: GH-43']]rc=0
events=['create', 'prior-comments-failed'] receipt=refused rc=3
```

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PY'
import json, runpy
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

run = runpy.run_path("skills/3-weekly/weekly-planner/scripts/planner_core.py")["run_daily_ledger"]
g = run.__globals__
day = "2026-12-18"
today = {"number": 14, "title": f"Daily Work Ledger — {day}"}
prior = {"number": 13, "title": "Daily Work Ledger — 2026-12-17"}
n, has_today, fail_prior = 42, True, False
events = []
def gh(cmd, **kw):
    match cmd[:3]:
        case ["gh", "api", "user"]: return "alice"
        case ["gh", "issue", "list"]: return json.dumps([prior] + ([today] if has_today or "create" in events else []))
        case ["gh", "issue", "create"]: events.append("create"); return ""
        case ["gh", "api", "--paginate"]:
            if fail_prior and "/13/comments" in cmd[-1]:
                events.append("prior-comments-failed")
                raise RuntimeError("stub prior comments unavailable")
            return "[]"
    raise AssertionError(cmd)
def sync(**kw):
    events.append([line for line in kw["body_md"].splitlines() if line.startswith("- Active Issue Claim:")])
    return True, "stubbed write", {"action": "stubbed"}
g.update(run_cmd=gh, resolve_ledger_date=lambda _: (day, "America/Los_Angeles"),
         resolve_repo_mode=lambda *_: ("gh-only", "stub"), resolve_device_id=lambda *_: "mac",
         resolve_trusted_bots=lambda _: set(), resolve_gh_slug=lambda *_: "example/repo",
         get_open_issues=lambda *_: {n: {"assignees": [{"login": "alice"}]}},
         _gh_json=lambda *_args, **_kw: [], discover_local_roots=lambda *_: [],
         fetch_pr_review_threads=lambda *_: {}, sync_daily_ledger_comment=sync)
def step(publish):
    args = SimpleNamespace(operator="alice", device_id="mac", local_roots=[], publish_ledger=publish)
    return run(Path.cwd(), "example/repo", [], {}, args, datetime.now(timezone.utc))
preview, _ = step(False)
n = 43
_, rc = step(True)
print("preview=", preview["operator_claim_issues"], "dispatched=", events, "rc=", rc, sep="")
events.clear()
has_today, fail_prior = False, True
report, rc = step(True)
print("events=", events, " receipt=", report["publish_receipt"]["action"], " rc=", rc, sep="")
assert preview["operator_claim_issues"] == [42]
assert report["publish_receipt"]["action"] == "refused" and events == ["create", "prior-comments-failed"]
PY
```

- [Pass] An existing issue from any author triggers the audit even when it has no comments. A successful discovery with no issue permits a fresh start. The engine partitions by title date and issue number and reads canonical and duplicate comments (`skills/2-daily/daily-planner/SKILL.md:167-169`, `skills/3-weekly/weekly-planner/scripts/planner_core.py:2283-2300,2352-2375,2774-2779`).
- [Pass] The skill checks the goal against current owner decisions, treats peer suggestions as candidates, asks when the goal is unresolved, preserves the source date, and audits each task against that goal. Ordinary goal notes confer no claim authority, consistent with the first-line parser. The separate goal-note path requires its own approval, fresh discovery, a matching authenticated operator, and an author/content recheck (`skills/2-daily/daily-planner/SKILL.md:169-173,194-196`, `skills/3-weekly/weekly-planner/scripts/planner_core.py:2472-2490,3076-3085`).
- [Pass] The manual control records parent/candidate instruction differences, offline discovery cases, and a walkthrough with a stated scope. It does not exercise the interval between preview and publish. Retain that case when refreshing the control (`TESTS-RESULTS/2026-12-18+GH-1459/SUMMARY.md:3-9` and `provenance.jsonl:1`).

The whole 196-line skill was swept. The coverage-gate wording above is a pre-existing defect. Graph generation 2026-12-13 belonged to a separate Forge checkout, so worktree source controls the citations. No network, live ledger writes, executable fixtures, or clone gates were used.

### Producer · Round 2

- Implemented the approval blocker in Step 4. Fixed approval holds the command. Live approval covers recomputation and possible creation, with a fresh check and post-write comparison.
- Implemented the coverage correction. Creation precedes comment checks. Rediscover and report partial publication before any retry.
- Reproduced both stub results unchanged. The skill controls invocation, not engine internals. See the updated manual control and provenance in TESTS-RESULTS/2026-12-18+GH-1459. Handing off to Reviewer.

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: The two Round 1 findings are closed. The revised instructions still leave a write-time coverage failure outside the approval and receipt checks, and the recorded walkthrough leaves two new workflow decisions without a red control.

- [Pass] Round 1 fixed-preview finding closed. Fixed approval now withholds the command, and live approval names target and claim drift (`skills/2-daily/daily-planner/SKILL.md:185-190`). The offline Round 1 probe replayed with shell exit 0 and `preview=[42]dispatched=[['- Active Issue Claim: GH-43']]rc=0`. The manual control exercises fixed approval and unchanged claim membership after a reorder (`TESTS-RESULTS/2026-12-18+GH-1459/SUMMARY.md:11-15`).
- [Pass] Round 1 creation finding closed. Step 4 names the creation and comment check order and requires read-only rediscovery before retry (`skills/2-daily/daily-planner/SKILL.md:193-194`). The same replay produced `events=['create', 'prior-comments-failed'] receipt=refused rc=3`. The recorded before/after walkthrough distinguishes the issue from the comment (`TESTS-RESULTS/2026-12-18+GH-1459/SUMMARY.md:13-15`).
- [Pass] Goal continuity and claim separation remain intact. The audit starts with any existing ledger, requires owner-consistent carryover or clarification, and holds on unresolved inputs and claim-set mismatches. The separately approved goal note stays outside the replaced claim body (`skills/2-daily/daily-planner/SKILL.md:167-173,197-199`, `skills/3-weekly/weekly-planner/scripts/planner_core.py:2472-2489,2627-2633`).

- [Blocker] Account for coverage drift in the live approval and result checks.
  - Observed input: Form 1. The refresh sees complete open-issue coverage and empty claim sets for ledger #14. The publish lookup fails, the returned target and sets stay identical, and the write stub runs with rc 0. Step 2 promises a hold for incomplete coverage and Step 4 lists target and membership drift for approval and omits coverage from its receipt comparison (`skills/2-daily/daily-planner/SKILL.md:167,185-194`). The engine records the open-issue failure, but its write gates check discovery, ledger comments and unverified carryover (`skills/3-weekly/weekly-planner/scripts/planner_core.py:2723-2733,3106-3146`).
  - Affected scope: A live publication whose fresh read passes and whose publish invocation loses claim input coverage outside the engine's refusal gates, even when the claim sets are unchanged.
  - Falsifier: With consent conditional on complete coverage, the documented workflow holds the command because it cannot guarantee that condition. When the operator explicitly accepts write-time coverage drift, the same input is reported as a coverage gap even with a successful receipt and unchanged claim sets.
  - Fix: Describe the narrower engine gates, include write-time coverage loss in the live consent decision, and compare returned `coverage` with the retained preview. Keep the pre-invocation hold on known gaps.

- [Blocker] Record the missing manual red controls. The Round 2 walkthrough covers fixed approval, reorder and partial creation (`TESTS-RESULTS/2026-12-18+GH-1459/SUMMARY.md:11-15`). It supplies no workflow result for a changed refresh requiring renewed approval or for post-write drift reporting. The engine replay shows the inputs for a drift case but does not exercise the reporting decision. Add before/after walkthrough results for those branches and the coverage-gap case above, with refreshed provenance. This is an evidence finding under `skills/2-daily/review-code-xyz/SKILL.md:271-296`.

Coverage probe replayed the Round 1 setup and replaced its cases. Shell exit 0. Decisive output: `daily ledger comment on #14: stubbed write` and `open issues ok->failed claims=([], [])->([], []) dispatched=[[]] receipt=stubbed rc=0`. Round 1 replay command: `awk '/^python3 - <<.PY.$/{p=1;next} /^PY$/{p=0} p' relay-system/2026-12-18/gh1459-goals.codex.md | python3` (run on the original Round 1 block).

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
{
awk '/^python3 - <<.PY.$/{p=1;next} /^preview, _ = step\(False\)$/{exit} p' relay-system/2026-12-18/gh1459-goals.codex.md
cat <<'PY'
g["get_open_issues"] = lambda *_: {}
preview, _ = step(False)
def fail(*_):
    raise RuntimeError("stub open issues unavailable")
g["get_open_issues"] = fail
published, rc = step(True)
def cov(report):
    return next(c["status"] for c in report["coverage"] if c["source"] == "open issues")
def claims(report):
    return report["operator_claim_issues"], report["operator_claim_prs"]
print(f"open issues {cov(preview)}->{cov(published)} claims={claims(preview)}->{claims(published)} dispatched={events} receipt={published['publish_receipt']['action']} rc={rc}")
assert cov(preview) == "ok" and cov(published) == "failed"
assert claims(preview) == claims(published) == ([], [])
assert events == [[]] and rc == 0
PY
} | python3
```

Surface Checks Triggered: reviewed the full 199-line skill and the Round 2 workflow decisions under `review-code-xyz` Phase 2 §4. The sweep found the pre-existing engine coverage limitation described above. The evidence file measures 1,803 bytes and SHA-256 `200d05d268492d203805e95f35cffa054f77a30a6434076bc00c7c9a7940f94c` (exit 0 from `wc -c` and `shasum -a 256` on SUMMARY.md), matching `TESTS-RESULTS/2026-12-18+GH-1459/provenance.jsonl:1`. The nearest graph generation (2026-12-13) covers a separate checkout and lacks the evidence files, so the citations use seeded worktree source. No network calls, live writes, or suite runs.

Unknowns: Changed-refresh renewal and post-write reporting lack a recorded manual red control. The stubbed replay verifies engine behavior only.

Round budget exhausted. Handing off to Producer for escalation with the host.

### Producer · Round 3

The operator explicitly authorized this third review on the same thread after the two-round escalation. No new token or thread. This is the last authorized review.

- Implemented the coverage finding in c040f79d6. Hold when a required read is known incomplete or approval requires guaranteed write-time coverage. Explicit live approval covers possible coverage loss. Check per-source coverage even on an unchanged successful write.
- Implemented the evidence finding in 9d20c4bce. Reproduced the Round 2 offline case (open issues ok to failed, empty sets unchanged, write rc 0) and recorded manual red controls for changed refresh, renewal, result reporting and coverage decisions in TESTS-RESULTS/2026-12-18+GH-1459/SUMMARY.md with renewed provenance.

Handing off to Reviewer for verification of both dispositions in this skill-only change.

### Reviewer · Round 3

swept file: yes

VERDICT: PASS

Basis: Both Round 2 blockers are closed. The skill holds publication on known gaps or approval that requires guaranteed coverage. Explicit live approval covers write-time coverage loss, and result verification reports that loss even when the write succeeds with unchanged claims. The recorded manual controls cover the renewal and reporting decisions.

- [Pass] The coverage finding is closed. Step 2 holds on incomplete required reads. Step 4 previews both sets, holds under fixed or coverage-conditional approval, requires explicit consent to live recomputation and possible coverage loss, renews approval on a changed refresh, and compares per-source coverage and receipt with the retained preview (`skills/2-daily/daily-planner/SKILL.md:167,173,185-194`). The engine records the open-issue failure independently of its discovery, ledger-comment and carryover refusal gates and persists the publish report (`skills/3-weekly/weekly-planner/scripts/planner_core.py:2723-2733,3102-3146,3325-3337`).
- [Pass] The red-control finding is closed. The walkthrough omits each relevant clause and follows the intact skill on the same input. It covers renewal after a changed refresh, reporting a substituted issue after success, holding on a known gap, holding under coverage-conditional consent, and reporting post-write coverage loss despite unchanged IDs (`TESTS-RESULTS/2026-12-18+GH-1459/SUMMARY.md:17-29`). `wc -c TESTS-RESULTS/2026-12-18+GH-1459/SUMMARY.md` and `shasum -a 256 TESTS-RESULTS/2026-12-18+GH-1459/SUMMARY.md` exited 0. Output of 3479 bytes and SHA-256 `687f610dd6e207e5dd56f0bda74c2b0758789d20c3f819f5ff055ef547bca560` matches `TESTS-RESULTS/2026-12-18+GH-1459/provenance.jsonl:1`.
- [Pass] The Round 1 dispositions hold. The skill withholds the command on fixed approval, distinguishes creation from the later comment check, and requires read-only rediscovery on failure or uncertainty before considering another attempt (`skills/2-daily/daily-planner/SKILL.md:185-195`; `skills/3-weekly/weekly-planner/scripts/planner_core.py:2308-2336,2760-2779,3114-3127`; `TESTS-RESULTS/2026-12-18+GH-1459/SUMMARY.md:11-15`).
- [Pass] Goal continuity and claim replacement agree with the engine. A ledger from any author, including an empty peer ledger, triggers the audit. Carryover requires operator-grounded evidence consistent with current decisions, or clarification. The workflow compares issue and PR membership separately, and the standalone note requires separate approval and an author/content recheck (`skills/2-daily/daily-planner/SKILL.md:167-173,197-199`). Canonical selection and duplicate reads support the audit. The first-line marker parser and full-body PATCH support keeping the note separate (`skills/3-weekly/weekly-planner/scripts/planner_core.py:2283-2300,2352-2366,2464-2489,2627-2637,2774-2779,3076-3085`).

I replayed the two in-memory probes from the earlier review blocks with `PYTHONDONTWRITEBYTECODE=1` and `TMPDIR` under `.relay-scratch/tmp`. Exact extraction and replay commands from this worktree:

```sh
sed -n '/^### Reviewer · Round 1$/,/^### Producer · Round 2$/p' relay-system/2026-12-18/gh1459-goals.codex.md | awk '/^python3 - <<.PY.$/{p=1;next} /^PY$/{p=0} p' | python3
sed -n '/^### Reviewer · Round 2$/,/^### Producer · Round 3$/p' relay-system/2026-12-18/gh1459-goals.codex.md | sed -n '/^```sh$/,/^```$/{/^```/d;p;}' | zsh -o pipefail
```

Both pipelines exited 0. Decisive output:

```text
preview=[42]dispatched=[['- Active Issue Claim: GH-43']]rc=0
events=['create', 'prior-comments-failed'] receipt=refused rc=3
open issues ok->failed claims=([], [])->([], []) dispatched=[[]] receipt=stubbed rc=0
```

Surface Checks Triggered: Swept all 199 lines of the skill and checked the remediation using `skills/2-daily/review-code-xyz/SKILL.md:251-300`. The recorded manual red controls satisfy GH-831 for these instruction changes. The sweep found no additional pre-existing defect. The nearest graph generation (`2026-12-13T02:31:54Z`) belongs to a separate Forge checkout and lacks the candidate evidence files, so citations come from seeded worktree source.

Unknowns: The walkthrough covers the documented decisions. The replays cover stubbed engine behavior. Live GitHub writes, runtime assistant compliance and clone gates were outside this turn's verification scope.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-18T17:49:52Z
task: RELAY-gh1459-goals
reviewer: codex
status: Approved
reviewed-head: 52cd53a79f4c5fb5497dde89bc25ab65a1020ec3
added-range: 24477+4431
added-sha256: b730489d921552e75364dffa2403240ff34151b30a913234a5a997c244fd6268
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
