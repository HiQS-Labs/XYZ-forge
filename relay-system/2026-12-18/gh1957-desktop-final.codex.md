# RELAY · GH-1957 Desktop follow-up QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-18.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh-1957-desktop-follow-up-qa): <role> r<N>`); no push.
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
- Definition of Done: Final independent QA of post-PR Desktop follow-up vs 02855bca9, PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md and skills/3-weekly/task-sync/SKILL.md, TESTS-RESULTS/2026-12-18+GH-1957/manual.md and provenance. Check full local dates and stamp consistency, stable same-day activity, provisioned recipient ID and rollout/downgrade order. Confirm overall GH-1957 coverage, unchanged rating, minimal reuse, offline red controls and no new suites per GH-831. No live calls. Review implementation and instructions, no changes outside this relay. Keep concise.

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

- [Pass] Full local dates and stamp consistency at both writers. Desktop still passes through the raw activity and uses shared `clean_base` and `local_stamp` (`skills/3-weekly/task-sync/scripts/adapters/claude.py:415-441`). The direct guard and forwarded `activity_date` are at `skills/3-weekly/task-sync/SKILL.md:341-361`, and the receiver check is at `skills/3-weekly/task-sync/SKILL.md:400-409`. The 02855bca9 MM-DD guard accepts the cross-year Thursday-to-Friday input. The new checks reject it, local midnight, a legacy MM-DD payload and the LA-to-UTC stamp mismatch, and accept later same-day activity (`TESTS-RESULTS/2026-12-18+GH-1957/manual.md:127-160`).
- [Pass] Only the provisioned, non-archived, non-self inventory ID receives declines. Missing or invalid bindings fail closed. Same-title impostors and renames cannot redirect forwarding (`skills/3-weekly/task-sync/SKILL.md:375-382,392-398,444-450`, `TESTS-RESULTS/2026-12-18+GH-1957/manual.md:161-164`).
- [Pass] Both cutovers pause and drain before prompt, planner or title changes. Upgrade binds the replacement before resuming. Downgrade restores titles only while they still match the applied records and checks the genuine ID is the sole legacy match. Both require prompt/date-format readback and readiness (`skills/3-weekly/task-sync/SKILL.md:452-464`, `TESTS-RESULTS/2026-12-18+GH-1957/manual.md:165-171`).
- [Pass] Comparing the local commit trees for `02855bca9` and `2b5d64dfe`, the changed paths are the plan, skill, manual evidence, provenance and two relay records. The adapter, shared formatter, release ratings and suite registry have identical tree entries. The plan retains complexity 1, risk 2 and effort 1 (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:9-16,113-118`). The existing T3/core and ZCode controls and the new Desktop CLI receipt and instruction walkthrough are recorded separately (`TESTS-RESULTS/2026-12-18+GH-1957/manual.md:6-101,117-171`, `TESTS-RESULTS/2026-12-18+GH-1957/provenance.jsonl:1-7`).

Independent non-mutating probe against the seeded Desktop adapter and shared formatter (`skills/3-weekly/task-sync/scripts/adapters/claude.py:435-441`, `skills/3-weekly/task-sync/scripts/core.py:32-34,73-94`). The direct and forwarded checks below model the documented guards.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
PYTHONPATH=skills/3-weekly/task-sync/scripts python3 -B - <<'PY'
import json, os, tempfile, time
from adapters.claude import ClaudeDesktopAdapter, _iso_to_local
from core import local_stamp
def zone(name):
    os.environ['TZ'] = name
    time.tzset()
at = '2025-12-19T02:00:00+00:00'
row = dict(sessionId='target', title='Review billing', lastActivityAt=at,
           isRunning=False, isArchived=False)
zone('America/Los_Angeles')
with tempfile.NamedTemporaryFile(mode='w') as f:
    def plan():
        f.seek(0)
        f.truncate()
        json.dump(dict(captured_at=time.time(), sessions=[row]), f)
        f.flush()
        return ClaudeDesktopAdapter(f.name, 'self').sweep(pin=False)
    proposal, = plan()['renamed']
    assert proposal['new'] == '12-18 Thu Review billing'
    row.update(title=proposal['new'], lastActivityAt='2025-12-19T07:59:59+00:00', isRunning=True)
    assert plan()['renamed'] == []
    print('same-day rerun: no rename')
for name, tz, fresh, want in [
    ('same-day', 'America/Los_Angeles', row['lastActivityAt'], (True, True, True)),
    ('midnight', 'America/Los_Angeles', '2025-12-19T08:00:00+00:00', (False, False, False)),
    ('cross-year', 'America/Los_Angeles', '2026-12-19T02:00:00+00:00', (True, False, False)),
    ('zone-change', 'UTC', at, (True, False, False)),
]:
    zone(tz)
    planned, current = map(_iso_to_local, (proposal['activity_at'], fresh))
    legacy = planned.strftime('%m-%d') == current.strftime('%m-%d')
    stamp = proposal['new'].startswith(local_stamp(current) + ' ')
    direct = planned.date() == current.date() and stamp
    forwarded = current.date().isoformat() == '2025-12-18' and stamp
    assert (legacy, direct, forwarded) == want
    assert current.date().isoformat() != '12-18'
    print(name, legacy, direct, forwarded)
PY
```

Exit 0. Columns are legacy, direct and forwarded.

```text
same-day rerun: no rename
same-day True True True
midnight False False False
cross-year True False False
zone-change True False False
```

The full plan and skill sweep found no additional pre-existing defect in scope. The available graph index covers a different checkout, so the seeded files and local commit trees supply the evidence. Native delivery and cutover were reviewed offline. No live action or suite was run.

VERDICT: PASS  
Basis: The seeded follow-up meets the date, identity and coordinated cutover contract and retains the broader GH-1957 coverage and ratings. The offline evidence supports approval without a later gate.


### Attestation · relay-drive — 2026-12-18T18:25:38Z
task: RELAY-gh1957-desktop-final
reviewer: codex
status: Approved
reviewed-head: 2b5d64dfe69cccd79a0b9d42dc666a4687ceae9b
added-range: 10032+4909
added-sha256: f0c33f538d5b8400335fa38bf8869987c1a8a5b238c69cc1c593d1832761d7e2
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
