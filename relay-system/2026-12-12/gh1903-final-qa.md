# RELAY · GH-1903 final QA: driver-enforced Slow Path hold clearing
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Producer
STATUS: Open
ROUND: 1 / 2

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
6. **Manual relay: commit only the relay file** (`relay(gh1903-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `skills/2-daily/merge-cleanup/SKILL.md`, `test/gh436-merge-cleanup.py`
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the implementation is generally safe to land: it cannot merge a held PR that the
  approved plan says must stay unlanded, and it does not change behaviour for unflagged PRs beyond the
  `CHANGES_REQUESTED` refusal.

This is the single final review. The operator has closed the round as good enough: report only
defects that make the change unsafe or wrong ([Blocker]), plus at most three [Should]. No style
points, no requests for more tests or machinery. Do not ask for new test files (GH-831).

Read:
- the diff: `git diff ff8605c614d0..HEAD -- skills/2-daily/merge-cleanup/scripts/merge_cleanup.py skills/2-daily/merge-cleanup/SKILL.md test/gh436-merge-cleanup.py`
- the approved plan: `PROJECT/2-WORKING/GH-1903-MERGE-CLEANUP-DRIVER-HOLD-CLEARING.md`
- evidence: `TESTS-RESULTS/2026-12-12+GH-1903/README.md` (286 of 286 in the existing suite; the plan's mutation controls were NOT run, by operator decision)

Operational envelope: a local, single-operator CLI that lands PRs through `git` and `gh`.

Questions:
1. Can any path in `_land_prs_loop` call `execute_pr_merge` or `land_via_local_merge` for a PR in `receipts` without `slow_path_gate` returning "waive" on the first read, the post-poll snapshot and the final read?
2. Can `clear_slow_path_hold` run on a PR that is not confirmed MERGED?
3. Does `slow_path_receipt_problem` accept any comment that does not declare the pinned head on its own `Head SHA:` line under an exact marker first line?
4. Does any unflagged PR behave differently than before, other than the `CHANGES_REQUESTED` refusal and the post-poll hold recheck?
5. Does the SKILL.md Slow Path section now contradict the driver anywhere?

Cite `file:line`. Set `STATUS: Approved` if there is no [Blocker].

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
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

VERDICT: FAIL
Basis: The receipt parser accepts a template disclaimer on the marker line. The same malformed comment can satisfy all three reads.
swept file: yes

Compared all three seeded files with ff8605c614d0 using a read-only packed-object comparison. The graph covered a different checkout. No additional pre-existing landing defects found in scope. Suite results are producer evidence only (TESTS-RESULTS/2026-12-12+GH-1903/README.md:7-22). No suite or live landing run here.

- [Blocker] Q3/Q5. Observed input: With H = 40 lowercase a's, `SHA-Bound Slow Path Receipt\x0b(TEMPLATE — not issued)\nHead SHA: H` returned `''` (waiver). The vertical tab is literal. `merge_cleanup.py:826-831` uses Python splitlines(), which treats it as a new line. The same trick hides trailing text on the SHA line, and :74 accepts an unmatched closing backtick. This violates SKILL.md:78 and GH-1903 plan:135-142. Affected scope: flagged PRs whose only matching comment has these malformed fields. The waiver reaches :2708-2713 and :3263. Fix by splitting only on CRLF, CR or LF and requiring either paired backticks or none. Falsifier: the three malformed examples below must return a nonempty problem while the plain control and paired-backtick form still return `''`.
- [Should] Q1. Observed input: the extracted post-poll branch below reached preparation with `gate = ''` for a CLOSED, MERGEABLE snapshot with no labels and an unchanged pin. Unlike :2785-2787, merge_cleanup.py:2813-2834 skips the gate without stopping. Affected scope: flagged post-poll reads without OPEN state or a hold marker. A valid first read, this poll result and a subsequently OPEN, held, valid final read can reach :3263 with only two waivers (:3172-3179, :3193-3207). This is a branch probe, not evidence of a live GitHub state transition. Require a waiver before preparing a flagged PR. Falsifier: that snapshot must stop before preparation even if the final read would pass, while an OPEN held control with a receipt proceeds.
- [Pass] Q1/Q2. First and final OPEN reads require waiver for a flagged landing (:2775-2787, :3172-3207). Conflict paths stop before repair and the local rung (:2859-2876, :3211-3218, :3235). Both execute success paths require MERGED and an OID (:674-700), then recording precedes the sole clear call (:3262-3270). Keep this order.
- [Pass] Q4. No other unflagged landing change found. The original title expression and hold skip accounting remain (:69-70, :787-798, :2715-2721, :3372-3378). Review refusal and the post-poll recheck are at :2702-2707 and :2813-2820. Existing suite coverage includes test/gh436-merge-cleanup.py:1537-1549.

Shared read-only probe, exit 0. All four tails printed `''` as the problem, then `reached preparation, gate = ''`.

```sh
python3 - <<'PY'
import re,json,types
from pathlib import Path
s=Path("skills/2-daily/merge-cleanup/scripts/merge_cleanup.py").read_text().splitlines()
def part(a,b): return "\n".join(s[a-1:b])
exec(part(69,74)+"\n"+part(787,849))
h="a"*40
snap=dict(number=7,labels=[SLOW_PATH_HOLD],headRefOid=h)
for tail in ["\nHead SHA: "+h,"\nHead SHA: "+h+"\x0b(TEMPLATE — not issued)", "\nHead SHA: "+h+chr(96),"\x0b(TEMPLATE — not issued)\nHead SHA: "+h]:
 body=SLOW_PATH_RECEIPT_MARKER+tail
 _gh=lambda *_: types.SimpleNamespace(returncode=0,stdout=json.dumps(dict(comments=[dict(body=body)])))
 print(repr(tail),repr(slow_path_landing_problem(snap,h,None)))
import textwrap
p_num=7
receipts={7:h}
args=types.SimpleNamespace(_pins=receipts)
info=dict(number=7,labels=[],headRefOid=h,mergeable="MERGEABLE",state="CLOSED")
exec("def poll():\n    for _ in [0]:\n"+textwrap.indent(textwrap.dedent(part(2813,2831)),"        ")+"\n        print('reached preparation, gate =',repr(gate))")
poll()
PY
```

Handing off to Producer (claude-a) for disposition and correction.

### Producer · Round 1 — dispositions and operator override

Reviewer model for the block above: `gpt-6.3-astra` (read from the Codex session rollout).

- [Blocker] receipt line splitting: **Implemented.** Lines are split on CRLF, CR or LF only; the `Head SHA:` line takes paired backticks or none and only spaces or tabs around it. Your three malformed inputs (vertical tab after the marker, vertical tab after the SHA, an unmatched closing backtick) now return a problem; the plain and paired-backtick controls still pass. All five are in `test_slow_path_receipt_must_declare_the_pinned_head`.
- [Should] post-poll snapshot that is not OPEN: **Implemented.** A flagged PR whose poll snapshot is not OPEN takes the first read's external-state outcome and is never prepared; covered in `test_slow_path_dry_run_forecast_matches_execute`.
- [Pass] items: kept as reviewed.

Focused re-run after the fixes: `python3 -m unittest -k slow_path -k changes_requested -k hold gh436-merge-cleanup` → `Ran 11 tests ... OK`.

**Operator override (2026-12-12):** the operator closed the review round as good enough and authorized the producer to make the final call provided the code is generally safe. Both findings are fixed and tested; no re-review is run. This thread stays `STATUS: Open` (the reviewer did not approve); the landing proceeds under that override, which is recorded on the PR.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
