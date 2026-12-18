# RELAY · GH-1957 final QA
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
6. **Manual relay: commit only the relay file** (`relay(gh-1957-final-qa): <role> r<N>`); no push.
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
- Definition of Done: Final QA of GH-1957. Review committed diff vs 50ddc0d49, PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md, skills/3-weekly/task-sync (core.py, CLI, adapter comment and skill instructions), TESTS-RESULTS/2026-12-18+GH-1957/manual.md and provenance. Grade against the approved plan and actual request: MM-DD Ddd English local activity stamp, explain whether reruns synthesize recent prompts. No summary change, deployment or native writes. Assess whole issue coverage explicitly, stable migration, existing writer reuse, rating, scope, changed behavior and red controls. GH-831 manual checks only. Commensurate local utility. Classified gate follows QA. No external calls or suites. Write only this thread. Keep review concise.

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

VERDICT: PASS

Basis: I swept the four changed task-sync files, the plan and the evidence. I compared the committed trees at `50ddc0d49` and `f72bf2fd8` using the local object store and matched the reviewed source to the worktree. The graph indexes the primary checkout at generation `2026-12-13T02:31:54Z`, so the findings use the seeded source. The display format and the newer-prompts answer cover the issue as captured in the relay and approved plan. I found one pre-existing help omission below. The classified gate remains pending. This review used offline source, retained receipts and non-mutating probes.

- [Pass] All seven adapter selections reuse the existing shared parser/formatter and writer or proposal path. The fixed English weekday and date come from one localized datetime. Date-only and Antigravity slash migration, the reserved exact token, longer words and empty bases follow the plan (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:35-58`, `skills/3-weekly/task-sync/scripts/core.py:18-34,73-94`, `skills/3-weekly/task-sync/scripts/task_sync.py:38-65,134-167`, `skills/3-weekly/task-sync/scripts/adapters/antigravity.py:236-249,300-321,340-344`). Core probe, with bytecode disabled and TMPDIR under relay scratch, exited 0 and printed `['12-18 Fri', 'Review', 'Review', '', 'Fri Review', 'Friday Review', 'Fri Review']`:
  ```sh
  PYTHONPATH=skills/3-weekly/task-sync/scripts python3 -B -c 'from datetime import datetime; from core import clean_base, local_stamp; d=datetime(2026,12,18); s=local_stamp(d); got=[s]+[clean_base(t,slash_stamps=True) for t in ("12-17 Review","12-17 Thu Review","12-18 Fri","12/17 Fri Review","12-17 Friday Review",s+" Fri Review")]; print(repr(got)); assert got == ["12-18 Fri","Review","Review","","Fri Review","Friday Review","Fri Review"]'
  ```
- [Pass] Reruns refresh the activity stamp without synthesizing recent prompts for titled sessions. Eligible ZCode rows and untitled local Claude keep their existing summary request paths. The plan explicitly accepts ZCode setting the override on migration and losing the next request if the heartbeat is interrupted before summarizing (`skills/3-weekly/task-sync/SKILL.md:26-43,475-484`, `skills/3-weekly/task-sync/scripts/adapters/zcode.py:249-262,291-313`, `skills/3-weekly/task-sync/scripts/adapters/claude.py:232-251`, `TESTS-RESULTS/2026-12-18+GH-1957/manual.md:70-101`). Desktop compares local MM-DD from proposal activity, forwards MM-DD alone and requires a unique raw, date-only or weekday-stamped sweeper (`skills/3-weekly/task-sync/SKILL.md:351-358,372-379,397-405`, `skills/3-weekly/task-sync/scripts/adapters/claude.py:425-441`). The Desktop receipt is an instruction walkthrough.
- [Pass] The retained baseline receipts distinguish the Friday formatter miss from weekday text left by the parser. The candidate receipts assert a swept row, exact old/new text, an unchanged carry-forward, the local Thursday-to-Friday move and the 502/503 UTF-16 boundary. The provenance names both revisions and separates the Desktop walkthrough from executable checks (`TESTS-RESULTS/2026-12-18+GH-1957/manual.md:3-12,24-67,103-115`, `TESTS-RESULTS/2026-12-18+GH-1957/provenance.jsonl:1-5`, `skills/3-weekly/task-sync/scripts/adapters/t3.py:72-97`). No new suite is in the diff. An independent in-memory T3 probe using the command below exited 0. Its decisive output was `[(1, 0, [('12-17 Thu Review', 16)]), (1, 0, []), (1, 0, [('12-18 Fri Review', 16)]), (1, 0, [('12-18 Fri xxxxxx', 512)]), (0, 1, [])]`.
  ```sh
  PYTHONPATH=skills/3-weekly/task-sync/scripts python3 -B -c 'from datetime import datetime; from types import SimpleNamespace as NS; from adapters.t3 import preview; early="2026-12-18T07:59:59Z"; late="2026-12-18T08:00:00Z"; clock=datetime.fromisoformat("2026-12-20T00:00:00+00:00"); run=lambda title,at: preview(NS(list_threads=lambda **kw:dict(ok=True,complete=True,captured_at=clock.isoformat(),threads=[dict(environmentId="E",threadId="T",title=title)]),read_thread=lambda *ids:dict(ok=True,complete=True,title=title,userActivity=at,runActivity=None)),now=clock,timezone="America/Los_Angeles",self_id="S",hours=42); cases=[run("12-17 Review",early),run("12-17 Thu Review",early),run("12-17 Thu Review",late),run("x"*500+"😀",late),run("x"*501+"😀",late)]; print([(r["swept"],r["skipped"],[(p["new"][:16],len(p["new"].encode("utf-16-le"))//2) for p in r["renamed"]]) for r in cases]); assert [[p["new"] for p in r["renamed"]] for r in cases]==[["12-17 Thu Review"],[],["12-18 Fri Review"],["12-18 Fri "+"x"*500+"😀"],[]] and [(r["swept"],r["skipped"]) for r in cases]==[(1,0)]*4+[(0,1)]'
  ```
- [Pass] Effort 1, complexity 1 and risk 2 fit the shared source edit and Easy pre-rollout revert. The plan makes applied-title recovery conditional on private old/new pairs, since the heartbeat receipt retains counts. The committed PRS delta records GH-1957 intake and the in-progress transition, with rating 25/12/50/90. The feature diff has no new scheduler, deployment or native writer (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:10-16,37-44,84-89`, `skills/3-weekly/task-sync/scripts/core.py:145-167`, `releases.sql:1190,5284-5286,7516-7517`). The edited skill description is 442 characters and 67 words (`skills/3-weekly/task-sync/SKILL.md:3-8`). The command below exited 0 with `442 67`.
  ```sh
  python3 -B -c 'from pathlib import Path; s=Path("skills/3-weekly/task-sync/SKILL.md").read_text(); d=" ".join(x.strip() for x in s.split("description: >-\n",1)[1].split("\nwhen_to_use:",1)[0].splitlines()); print(len(d),len(d.split())); assert 0<len(d)<=1024 and len(d.split())<=150'
  ```
- [Nit] The pre-existing CLI help banner omits T3 even though it is an accepted adapter and has its own flags. Include T3 in the banner when next editing it (`skills/3-weekly/task-sync/scripts/task_sync.py:38-40,170-190`).

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-18T18:03:55Z
task: RELAY-gh1957-final
reviewer: codex
status: Approved
reviewed-head: f72bf2fd83500f6c2a92b501279cbe1698b8f23f
added-range: 10178+5938
added-sha256: cd20bcb7fdeb96ad62c06734f517a9650be67838f827c3f571da765cb5f25877
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
