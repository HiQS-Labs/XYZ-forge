# RELAY · GH-1957 Desktop follow-up plan
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-18.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1957-desktop-follow-up-plan): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-18
- Definition of Done: New PR review scope after approved weekday implementation at 02855bca9. Review only the Desktop follow-up in this plan. First read the plan alone, without author history, and record What this proposes and How the existing system works, per this document (2-5 sentences each), What it’s not with any inferences. Then label source-backed review against skills/3-weekly/task-sync/SKILL.md Desktop steps and scripts/adapters/claude.py Desktop planner. Validate cross-year stale weekday prevention, recipient identity and coordinated rollout, minimal scope, falsification and rollback, unchanged rating and GH-831 manual checks. No external calls or suites, only relay writes. Be concise.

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

### Round 1 · Reviewer · codex

swept file: yes

**What this proposes.** The Desktop sweep and its interactive sweeper will compare full local dates before writing, and declines will carry a `YYYY-MM-DD` date. The existing scheduled prompt will bind forwarding to the sweeper's provisioned session ID. Each device will upgrade and roll back its two prompts together.

**How the existing system works, per the plan.** The planner already formats titles from localized activity, and Desktop accepts activity of any age. The native sweep compares only month and day and finds the decline recipient by title. The same month and day can recur on a different weekday, and a different session can acquire the routing title.

**What it's not.** The plan limits the work to Desktop's date checks, forwarding and rollout. The title format and summary, pin, eligibility and scheduler behavior stay as specified. I infer that the planner's raw `activity_at` can be reused and that the schedule itself stays in place.

**Source-backed review**

- [Pass] The stated cross-year defect is real. `skills/3-weekly/task-sync/scripts/adapters/claude.py:415-441` permits any age and returns the original activity timestamp alongside the formatted title. `skills/3-weekly/task-sync/SKILL.md:351-358,398-404` reduces both write checks to MM-DD. The probe below gives equal month/day and unequal full dates for the LA 2025/2026 input. The proposed year, midnight, later-same-day and legacy payload cases cover the intended date contract in `PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:76-86`.
- [Should] Specify one local-zone contract for the planner, direct recheck and sweeper, and make the direct recheck fail closed if the proposed stamp disagrees with the date used for that write. This can stay in the skill and reuse the existing proposal and title. Add a mixed-zone red control.
  - Observed input: `PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:83-86` compares two localized raw timestamps. The planner formats `new` under its process zone (`skills/3-weekly/task-sync/scripts/adapters/claude.py:40-45,425-441`, `skills/3-weekly/task-sync/scripts/core.py:32-34,50-52`). With a synthetic `2025-12-19T02:00:00Z` row, LA planning produced `12-18 Thu Review notes`. Rechecking both timestamps in UTC accepted the full-date predicate even though the expected UTC stamp was `12-19 Fri`. This measures the predicate and real planner output offline.
  - Affected scope: Desktop proposals whose activity falls on a different local date between planner and write-check contexts.
  - Falsifier: Use that exact row with LA at planning and UTC at recheck. If the documented workflow either pins all stages to LA or rejects the proposal before a title write or decline forward, the stale write path is absent. Later activity on Dec 18 in the same LA zone should still pass.
  - Probe command and result:

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
PYTHONPATH=skills/3-weekly/task-sync/scripts python3 - <<'PY'
import json, os, tempfile, time
from adapters.claude import ClaudeDesktopAdapter, _iso_to_local
from core import local_stamp
def zone(tz):
    os.environ["TZ"] = tz
    time.tzset()
def date(iso):
    return _iso_to_local(iso).date()
at = "2025-12-19T02:00:00Z"
zone("America/Los_Angeles")
with tempfile.NamedTemporaryFile(mode="w") as f:
    json.dump({"captured_at": time.time(), "sessions": [
        {"sessionId": "s", "title": "Review notes", "lastActivityAt": at,
         "isArchived": False, "isRunning": False}]}, f)
    f.flush()
    p = ClaudeDesktopAdapter(f.name, "self").sweep(pin=False)["renamed"][0]
a, b = date(at), date("2026-12-19T02:00:00Z")
print("cross-year:", p["new"], b, a.strftime("%m-%d") == b.strftime("%m-%d"), a == b)
assert a.strftime("%m-%d") == b.strftime("%m-%d") and a != b
zone("UTC")
expected = local_stamp(_iso_to_local(at))
print("zone mismatch:", p["new"], date(p["activity_at"]) == date(at), expected)
assert p["new"] == "12-18 Thu Review notes" and date(p["activity_at"]) == date(at) and expected == "12-19 Fri"
PY
```

  Exit 0. Decisive output:
```text
cross-year: 12-18 Thu Review notes 2026-12-18 True False
zone mismatch: 12-18 Thu Review notes True 12-19 Fri
```

- [Pass] Exact provisioned ID addresses the singleton impostor allowed by `skills/3-weekly/task-sync/SKILL.md:372-379`. The existing setup starts the interactive session and seeds its prompt (`skills/3-weekly/task-sync/SKILL.md:389-395,434-446`). The plan reuses that setup and names impostor, duplicate-title, archived/missing-ID and renamed-genuine cases (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:87-90`).
- [Should] Give upgrade and downgrade an observable per-device stop and resume check. Pause the schedule and wait for active runs and delivered or queued sweeper turns to finish or be cancelled before replacing prompts or reconciling titles. Before resuming, read back the deployed skill, scheduled prompt and intended sweeper binding, and check that the two prompts expect the same payload. If the restored pair uses title routing, verify the genuine ID is the sole eligible title match and record that legacy routing resumes only if that check passes.
  - Observed input: `PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:91-95` mentions draining old forwards on upgrade and reconciling titles before rollback, while `skills/3-weekly/task-sync/SKILL.md:375-376` counts a queued send as forwarded and `skills/3-weekly/task-sync/SKILL.md:398-405` puts the write and receipt in the receiver turn. A queued forward is a concrete state where the sender's success count leaves the rename receipt outstanding.
  - Affected scope: Per-device cutovers with a running sender or delivered but unfinished forward, and rollback to the title-routed pair.
  - Falsifier: In the offline migration walkthrough, pause with one queued forward and no receipt. The procedure must hold reconciliation and resume until the queue is resolved, then hold resume on a mismatched prompt pair or wrong recipient.
- [Pass] The plan retains the recorded rating fields and original rationale (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:9-16,103-108`). The costly case is rollback after deployment, and the plan limits this PR to offline work (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:91-96`). It calls for manual red controls and a recorded walkthrough with no added suites, consistent with `AGENTS.md:143-146,181-185`.

The whole plan was swept. The pre-existing Desktop date and title-routing defects are identified above. The only indexed Forge checkout available was a different checkout with a 2026-12-13 generation, so the evidence cites the seeded worktree directly. Native delivery and prompt migration were reviewed from source and plan text. No native run or suite was used.

VERDICT: FAIL  
Basis: The plan covers the stated fixed-zone cross-year case and recipient identity. It still needs a date guard consistent with the planner's stamp and explicit quiescence and readiness checks for prompt cutover in both directions.

### Producer · Round 2

Accepted both Should findings. Desktop follow-up steps 1 and 3 add proposed prefix
consistency in the current device zone, a mixed-zone control, quiescence and paired
readback on both cutovers including legacy identity checks. Review this revised
plan only. Keep the assessment concise. No external calls or writes outside this thread.

### Round 2 · Reviewer · codex

swept file: yes

**What this proposes.** Both Desktop write paths will check the full local activity date and the proposed month, day and weekday. The scheduled task will forward declines to the provisioned sweeper ID. Each Mac will pause, drain and verify the prompt pair during upgrade and rollback.

**How the existing system works, per the plan.** The planner accepts activity of any age and stamps titles with the local weekday. The Desktop write paths compare month and day alone, and the sender finds the sweeper by title.

**Scope and inference.** The plan keeps the existing title format, scheduler, writer and store. I infer that the raw proposal timestamp and private rename receipts are reused.

**Source-backed review**

- [Pass] Round 1 date finding closed. The plan requires one device zone, full dates and matching prefixes at both writes (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:83-90`). The current adapter localizes the timestamp and returns both the formatted title and raw activity (`skills/3-weekly/task-sync/scripts/adapters/claude.py:40-45,415-441`, `skills/3-weekly/task-sync/scripts/core.py:32-34,50-52`). The offline probe below replays the old direct guard and models the specified replacement. It rejects the year rollover and the mixed-zone prefix even when both dates compare equal, and accepts later activity on the same local day.
- [Pass] Round 1 cutover finding closed at plan level. A queued send counts as forwarded while the receiver owns the rename receipt (`skills/3-weekly/task-sync/SKILL.md:372-379,398-407`). The revised plan holds both cutovers on outstanding or unknown work, requires readback and payload agreement before resume, and requires the sole eligible rollback title match to be the genuine ID. The private per-ID rollback evidence and current-title guard are described at `PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:39-44,95-106` and `skills/3-weekly/task-sync/SKILL.md:359-362`.
- [Pass] Scope and rating. The provisioned-ID lookup reuses the existing per-device task and interactive sweeper, with controls for impostor, duplicate title, missing or archived ID and renamed genuine ID (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:76-81,91-94`, `skills/3-weekly/task-sync/SKILL.md:389-395,434-446`). The rating fields and rationale carry forward (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:9-16,113-118`).

**Surface Checks Triggered.** Under review-code-xyz Phase 2 §4, the date delta has year, midnight, legacy-payload, same-day and mixed-zone manual controls. The cutover delta has queued-forward, prompt-mismatch and sole-impostor walkthroughs (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:83-90,100-106`). The implementation review still needs the recorded outcomes with provenance under `TESTS-RESULTS/` per `AGENTS.md:140-146,181-186`.

Offline date probe, exit 0:

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR" || exit
PYTHONPATH=skills/3-weekly/task-sync/scripts python3 - <<'PY'
import json, os, tempfile, time
from adapters.claude import ClaudeDesktopAdapter, _iso_to_local
from core import local_stamp

def zone(name):
    os.environ["TZ"] = name
    time.tzset()

activity = "2025-12-19T02:00:00Z"
zone("America/Los_Angeles")
with tempfile.NamedTemporaryFile(mode="w") as f:
    json.dump({"captured_at": time.time(), "sessions": [
        {"sessionId": "s", "title": "Review notes", "lastActivityAt": activity,
         "isArchived": False, "isRunning": False}]}, f)
    f.flush()
    p, = ClaudeDesktopAdapter(f.name, "self").sweep(pin=False)["renamed"]
assert p["new"] == "12-18 Thu Review notes"
for name, tz, fresh, want in [
    ("cross-year", "America/Los_Angeles", "2026-12-19T02:00:00Z", (True, False, False)),
    ("local-midnight", "America/Los_Angeles", "2025-12-19T08:00:00Z", (False, False, False)),
    ("later-same-day", "America/Los_Angeles", "2025-12-19T03:00:00Z", (True, True, True)),
    ("mixed-zone", "UTC", activity, (True, True, False)),
]:
    zone(tz)
    proposed, current = map(_iso_to_local, (p["activity_at"], fresh))
    old = proposed.strftime("%m-%d") == current.strftime("%m-%d")
    same_date = proposed.date() == current.date()
    guard = same_date and p["new"].startswith(local_stamp(current) + " ")
    print(name, old, same_date, guard)
    assert (old, same_date, guard) == want
PY
```

```text
cross-year True False False
local-midnight False False False
later-same-day True True True
mixed-zone True True False
```

**Unknowns.** The probe models the planned predicate. Native forwarding, the legacy payload rejection and prompt cutover remain implementation checks. No suites or live actions ran. The available Forge index is from a different checkout (generation 2026-12-13), so citations come from the seeded files. The full plan sweep found no additional pre-existing defect within the Desktop follow-up scope.

VERDICT: PASS  
Basis: Both prior findings are resolved in the revised plan, with specific manual controls for the changed behavior. Approval covers the plan.


### Attestation · relay-drive — 2026-12-18T18:21:33Z
task: RELAY-gh1957-desktop-plan
reviewer: codex
status: Approved
reviewed-head: 83a8b90330fd5b1144e0dfab194f614e1d4aaea8
added-range: 17608+5092
added-sha256: 06ddc3d5c1d67d1bad44b1faf1491e379fd6d921fef0530826c70e614cc0007e
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
