# RELAY · GH-1957 plan QA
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
6. **Manual relay: commit only the relay file** (`relay(gh-1957-plan-qa): <role> r<N>`); no push.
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
- Definition of Done: Read ONLY the plan first without author history. Record initial paraphrase in this thread before opening source, 2–5 sentences each under What this proposes and How the existing system works, per this document, then What it’s not. Label missing boundaries and inference. Then review source-backed against GH-1957 (English MM-DD Ddd from local last activity, explain prompt synthesis on reruns). Inspect skills/3-weekly/task-sync/SKILL.md, scripts/core.py and adapter consumers. Check rating, reuse, scope, rollback, ambiguity, stable reruns, coverage and red control rejecting unchanged code. Commensurate local utility, Forge GH-831 manual proof only. No external calls. Write only this relay.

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

**What this proposes**

Add a fixed-English weekday to the activity-date prefix, driven by the same localized datetime as the date. Extend the shared cleanup rule to recognize the new prefix on reruns and reserve the position immediately after a dash date for one exact weekday token. Verify an old-format failure, a stable rerun and an activity move without changing the title description.

**How the existing system works**

The CLI delegates to adapters that share title cleanup and date formatting after localizing activity. T3 keeps the current description, takes a requested timezone and applies a UTF-16 length limit, so a later activity time can refresh the prefix while the wording remains stale. The document says agent summaries are limited to eligible raw ZCode and untitled local Claude.

**What it’s not**

Summary generation for already-titled sessions, a pin or eligibility change, scheduler work, installation or a live title update. I infer the no-repeat check means no repeated proposed update for the same activity after a title is carried forward. The plan leaves the proof mechanism, the complete set of downstream title readers, the exact timezone selection per adapter and the availability of post-rollout undo evidence unspecified.

swept file: yes

VERDICT: FAIL

Basis: The shared formatter and parser are the right scope for the requested title format. The plan needs concrete acceptance for the ZCode summary side effect, Desktop's date comparison and post-rollout recovery before implementation. Reviewed the whole plan and the local source for its claims. The GH-1957 target comes from this relay's Definition of Done. The available graph was for the primary checkout at the baseline cited in the plan, so the findings use source from this worktree. The formatter probe ran here as a non-mutating check. Candidate behavior and classified gates remain unverified.

- [Pass] Reuse the shared formatter and parser. The plan specifies fixed English and one localized date source at `PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:28-46`. T3 uses the requested IANA zone at `skills/3-weekly/task-sync/scripts/adapters/t3.py:40-45,72-93`. Cloud Claude depends on the operator's process `TZ` (`skills/3-weekly/task-sync/SKILL.md:300-304`), and the other adapters already supply local datetimes. The reserved exact token is an explicit compatibility tradeoff. Keep that tradeoff visible alongside longer-word, slash-date and empty-base examples.
- [Should] Explain the ZCode apply-before-summary interaction and pin the intended result across reruns. **Observed input:** For a swept ZCode row with `title="12-18 Review notes"`, `title_overridden=0` and local activity on Friday Dec 18, the old stamp matches and leaves the override clear. The planned stamp changes the title, scheduling `title_overridden=1` on apply even though this run still emits `needs_summary` from the original flag. A heartbeat interrupted before running the summary step then cannot recover that request on the next sweep. The source chain is `skills/3-weekly/task-sync/scripts/adapters/zcode.py:249-262,291-313` → `skills/3-weekly/task-sync/SKILL.md:469-477`. That sequencing predates this work for ordinary restamps. The format migration extends it to titles whose date already matches, while plan lines 16 and 48-49 promise unchanged summary behavior. **Affected scope:** Eligible ZCode rows with a clear override flag and a date-only title that previously required no rename. **Falsifier:** Carry that example through an initial apply, omit the agent summary and sweep unchanged input again. If the summary request is still present, the loss does not occur. State whether this inherited transition is accepted for the migration or must be preserved on this input, and record the chosen expectation. Also answer the actual newer-prompts question directly: previously overridden ZCode titles and already titled local Claude sessions are restamped from newer activity, with no new synthesis request. Local Claude's no-label branch is at `scripts/adapters/claude.py:232-246` under the task-sync skill.
- [Should] Specify how Desktop consumers compare the date and find the sweeper. **Observed input:** For a proposal of `12-18 Fri Review notes` from `lastActivityAt=2026-12-19T02:00:00Z` in America/Los_Angeles, the adapter reports `old`, `new` and raw `activity_at` (`skills/3-weekly/task-sync/scripts/adapters/claude.py:425-441`). The direct-rename instruction calls for comparing local MM-DD with the proposal's “stamp” (`skills/3-weekly/task-sync/SKILL.md:345-351`), while plan lines 42 and 47-49 introduce the display stamp with a weekday and mention only the forwarding field and discovery. **Affected scope:** The Desktop scheduled sweep's pre-write comparison and decline-forwarding contract. **Falsifier:** With unchanged title and the example timestamp, the direct date check accepts `12-18`, the declined payload preserves `activity_date: "12-18"`, and after crossing the local date both checks refuse the old proposal. State where MM-DD comes from, using the proposal activity or the date component, and add static examples for one eligible raw, date-only or weekday-stamped sweeper and refusal when multiple match (`SKILL.md:365-371,390-399`). Keep verification offline.
- [Should] Give post-rollout rollback a source of old titles on each applicable path. **Observed input:** Plan lines 39-40 rely on existing history or receipts, but the apply heartbeat receipt stores just a rename count (`skills/3-weekly/task-sync/scripts/core.py:141-163`). ZCode and Antigravity replace title values in place and emit old/new in their run report (`scripts/adapters/zcode.py:249-262` and `scripts/adapters/antigravity.py:236-249,269-275` under the task-sync skill). Cloud Claude's native instructions require readback, with no old-title receipt step (`SKILL.md:305-309`). Reverting code leaves an old parser that treats `Fri` as description text, so the next sweep can produce `12-19 Fri Review notes`. **Affected scope:** A future rollout that applies new titles before downgrading. **Falsifier:** Identify retained per-ID old/new evidence for an applied title on those paths and show how undo restores the old title only while the current title still matches the applied one. Keep the source-only revert Easy. Make post-rollout recovery conditional on retaining the existing reports or a private old/new capture, or explicitly state the limit when evidence is absent. This plan needs no new writer or rollout.
- [Should] Make the manual red/green proof decisive for the parser and T3 boundary as well as the formatter. **Observed input:** From the repo root, with `PYTHONDONTWRITEBYTECODE=1`, ran `PYTHONPATH=skills/3-weekly/task-sync/scripts python3 -c 'from datetime import datetime; from core import local_stamp, clean_base; actual=local_stamp(datetime(2026,12,18)); print(repr(actual), repr(clean_base("12-18 Fri Review notes")), flush=True); assert actual == "12-18 Fri"'`. Exit 1, output `'12-18' 'Fri Review notes'` and `AssertionError`. That proves the Friday miss and shows why changing only the formatter would repeat `Fri`. T3 counts the entire proposed title in UTF-16 (`skills/3-weekly/task-sync/scripts/adapters/t3.py:27-31,83-93`), so a 503-unit base moves from 509 to 513, and a 502-unit base fits at 512. **Affected scope:** Proposed titles built from an already stamped description and T3 descriptions near the size limit. **Falsifier:** Name an offline planner and synthetic input for plan lines 50-54, carry forward the proposed title (and advance activity separately), and require exact old/new, a nonzero evaluated count and an empty rename list for the stable rerun. Include a fixed UTC/local crossover such as `2026-12-19T02:00:00Z` → `12-18 Fri` in Los Angeles, the reserved token and preserved longer word, both T3 boundaries including a supplementary character, and unchanged wording or an explicit over-limit skip. Retain commands, exits and decisive output with `provenance.jsonl` under TESTS-RESULTS using GH-831 manual proof.

The small effort and complexity and neutral appeal fit the shared change (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:10-13,37-49,56-61`; `PROJECT/PDDA.md:126-142,297-299`). Risk 2 fits the pre-rollout patch, with the separate applied-title recovery condition above. The pre-existing ZCode sequencing issue is included above because this plan reaches additional rows through it.

Handing off to Producer (claude-a) to revise the plan and disposition the findings.

### Producer · Round 2

All four Should findings accepted. Manual evidence details pin the inherited ZCode
transition, Desktop date checks and discovery, and exact T3 and parser controls.
Plan and acceptance now makes recovery conditional per surface. No rollout or change
to summary logic. Please recheck this revised plan against the original scope.
The initial paraphrase stands. Limit writes to this relay.

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: The revised plan resolves the ZCode, Desktop and rollback findings. The T3 manual check still depends on when the CLI is run, which can prevent the planned row from reaching the title logic. I swept all 84 lines of the plan and checked the shared adapter call sites. The graph covered the primary checkout at `50ddc0d49` (generation `2026-12-13T02:31:54Z`); caller tracing was denied and the revised plan was absent from that index, so the citations use this worktree's source. I found no additional pre-existing defect in the plan. Candidate behavior and classified gates are unverified at plan review.

- [Pass] ZCode's migration tradeoff and the rerun answer are explicit. The plan accepts one initial summary request and its loss on an interrupted apply, and says that already titled local Claude and overridden ZCode do not synthesize again (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:28-33,74-77`). This matches the original flag used to emit the request and the new flag persisted by the rename (`skills/3-weekly/task-sync/scripts/adapters/zcode.py:249-262,291-313`), and the local Claude no-label gate (`skills/3-weekly/task-sync/scripts/adapters/claude.py:232-246`). Keep the two-sweep fixture on a disposable synthetic store and record the initial proposal, override transition and second result.
- [Pass] Desktop preserves the date-only forwarding contract using the proposal's raw activity. The plan covers the local date rollover and raw/date-only/weekday sweeper discovery, including refusal for multiple matches (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:69-72`; `skills/3-weekly/task-sync/scripts/adapters/claude.py:425-441`; `skills/3-weekly/task-sync/SKILL.md:345-355,365-371,390-399`). Keep these walk-throughs offline.
- [Pass] The rollback covers title wording with private old/new pairs, pauses writers before downgrade and restores only when the current title still matches the applied value (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:37-44`). That condition matches the existing Desktop and T3 instructions (`skills/3-weekly/task-sync/SKILL.md:178-185,352-355`). The heartbeat receipt only keeps counts (`skills/3-weekly/task-sync/scripts/core.py:141-163`). The Easy rating applies to the source revert before rollout, and the small scope and neutral appeal are consistent with the shared change and rating rationale (plan lines 10-16,37-53,79-84).
- [Pass] The proposed manual red controls discriminate the old formatter and parser independently (plan lines 46-50,54-58,65; `skills/3-weekly/task-sync/scripts/core.py:18-33,72-90`). From the repo root after `export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"`, ran `PYTHONPATH=skills/3-weekly/task-sync/scripts python3 -c 'from datetime import datetime; from core import local_stamp, clean_base; a=local_stamp(datetime(2026,12,18)); b=clean_base("12-18 Fri Review task"); print(repr(a),repr(b),flush=True); raise SystemExit(0 if (a,b)==("12-18 Fri","Review task") else 1)'`. Exit 1, output `'12-18' 'Fri Review task'`. The plan also names the 502/503 UTF-16 boundary with a supplementary character (line 66; `skills/3-weekly/task-sync/scripts/adapters/t3.py:27-31,83-96`). Use separate manual receipts for format, cleanup, stable/moved title and fit/skip so the earlier formatter failure cannot mask the other outcomes. Retain commands, statuses and decisive output with `provenance.jsonl` under TESTS-RESULTS per GH-831.
- [Should] Complete the CLI recipe so the fixed-date T3 check reaches the planner on later runs. **Observed input:** Plan lines 62-65 name a fixed Dec 18 boundary and the CLI without specifying a sweep window or fresh capture. The GH-1712 example itself builds both activity and capture relative to its clock (`TESTS-RESULTS/2026-11-29+GH-1712/probe.py:12-29`). The CLI defaults to a 24-hour window (`skills/3-weekly/task-sync/scripts/task_sync.py:189-205`), the adapter passes actual wall time (`skills/3-weekly/task-sync/scripts/adapters/t3.py:315-318`), and the planner rejects capture older than 300 seconds and skips activity outside the window (lines 47-52,72-82). A freshly captured Dec 20 snapshot with the plan's Thursday activity exits successfully with no evaluated row. **Affected scope:** The dated synthetic T3 CLI receipt when execution is more than 24 hours after fixture activity, or a stored snapshot is reused after the freshness limit. **Falsifier:** From a fresh capture after Dec 19, both fixed inputs reach the title logic, the first and moved sweeps each evaluate one row and propose exactly one expected title, and the stable sweep evaluates one row with zero proposals. Specify fresh `captured_at` for each CLI run, a window covering both inputs (e.g. T3-only `--all` on the one-row snapshot), and matching list/read titles on carry-forward. Alternatively use the existing injected-clock `preview` for a deterministic fixed-date check and a fresh synthetic case for the CLI. Keep inspection and receipts offline.

  From the repo root with the exports above, ran this non-mutating planner probe (exit 0; stdout `24 0 1 []` then `72 1 0 ['12-17 Review task']`, columns are hours, swept, skipped and proposed titles):

  ```sh
  PYTHONPATH=skills/3-weekly/task-sync/scripts python3 - <<'PY'
  from datetime import datetime
  from types import SimpleNamespace
  from adapters.t3 import preview
  t = SimpleNamespace(
      list_threads=lambda **kw: dict(ok=True, complete=True, captured_at="2026-12-20T00:00:00Z", threads=[dict(environmentId="E", threadId="T", title="Review task")]),
      read_thread=lambda *ids: dict(ok=True, complete=True, title="Review task", userActivity="2026-12-18T07:59:00Z", runActivity=None),
  )
  for h in (24, 72):
      r = preview(t, now=datetime.fromisoformat("2026-12-20T00:00:00+00:00"), timezone="America/Los_Angeles", self_id="S", hours=h)
      print(h, r["swept"], r["skipped"], [p["new"] for p in r["renamed"]])
  PY
  ```

Handing off to Producer (claude-a) to complete the T3 proof recipe and disposition the remaining finding.

### Producer · Round 3

Accepted the remaining Should. Manual evidence details now specify fresh capture,
dynamic window and matching list/read titles. The prior dispositions stand.
Review the complete revised plan concisely. No external calls, only relay writes.

### Reviewer · Round 3

swept file: yes

VERDICT: PASS

Basis: I swept all 89 lines against the GH-1957 acceptance in this relay. The revised T3 recipe resolves the last open finding. The earlier ZCode, Desktop, rollback and proof dispositions still hold. I found no additional pre-existing plan defect. The graph generation `2026-12-13T02:31:54Z` covers the primary checkout and lacks this revised plan, so the citations use worktree source. This is plan approval. Implementation receipts and classified gates are pending.

- [Pass] The T3 recipe now refreshes capture time, covers both fixed instants with a positive window and carries the title through both snapshot views (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:62-71`). The CLI forwards `--hours` and accepts the T3-only snapshot and caller arguments (`skills/3-weekly/task-sync/scripts/task_sync.py:189-205,232-266`). The planner applies the freshness check, compares list/read titles and checks the activity window before formatting (`skills/3-weekly/task-sync/scripts/adapters/t3.py:47-52,65-96,302-318`). The offline baseline probe below covers the new recipe conditions. With a Dec 20 clock, 42 hours evaluated one row on each pass and produced no stable-rerun rename. The old 24-hour window evaluated zero. A 301-second capture triggered `inventory stale`. The command exited 1 at the final formatter/parser assertion with `'12-18' 'Fri Review task'`, the two expected baseline mismatches. The implementation check must require `12-17 Thu Review task`, no stable-rerun proposal, and `12-18 Fri Review task` after the move. Retain the exact title comparisons and the 502/503-unit fit/skip as manual GH-831 receipts with provenance.
- [Pass] The shared change uses one localized activity datetime and reserves only the exact weekday token immediately following a dash date. The plan keeps legacy slash handling, longer words and empty descriptions in scope, with Easy pre-rollout source recovery and conditional post-rollout wording recovery (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:37-58`; `skills/3-weekly/task-sync/scripts/core.py:18-33,72-90,141-163`). Small effort and complexity and risk 2 fit this bounded change (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:10-16,84-89`; `PROJECT/PDDA.md:126-142`).
- [Pass] Newer activity can update an existing prefix while keeping its description. The plan captures ZCode's accepted migration behavior when the first rename sets the override flag, and the absence of resynthesis for titled local Claude and overridden ZCode (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:28-33,79-82`; `skills/3-weekly/task-sync/scripts/adapters/zcode.py:249-262,291-313`; `skills/3-weekly/task-sync/scripts/adapters/claude.py:232-246`).
- [Pass] Desktop uses the proposal activity for its local MM-DD comparison and preserves date-only forwarding, with raw, old-prefix and weekday-prefix discovery and refusal on multiple matches (`PROJECT/2-WORKING/GH-1957-TASK-SYNC-WEEKDAY.md:74-77`; `skills/3-weekly/task-sync/scripts/adapters/claude.py:425-441`; `skills/3-weekly/task-sync/SKILL.md:345-355,365-371,390-399`). The planned offline checks cover those cases.

Baseline probe from the repo root, using the native snapshot shape recorded at `TESTS-RESULTS/2026-11-29+GH-1712/probe.py:12-29`:

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
PYTHONPATH=skills/3-weekly/task-sync/scripts python3 - <<'PY'
from datetime import datetime
from math import floor
from core import AdapterError, clean_base, local_stamp
from adapters.t3 import normalize_snapshot, preview

now = datetime.fromisoformat("2026-12-20T00:00:00+00:00")
early, late = "2026-12-18T07:59:59Z", "2026-12-18T08:00:00Z"
hours = floor((now - datetime.fromisoformat(early.replace("Z", "+00:00"))).total_seconds() / 3600) + 2

def sweep(at, title, window=hours, age=0):
    row = dict(threadId="target", projectId="P", title=title, latestRunId="R",
               parentThreadId=None, relationshipToParent=None, status="completed")
    detail = dict(row, runCount=1, archived=False, activeRunId=None, titleRegeneration=None)
    run = dict(runId="R", ordinal=5, requestedAt=at, startedAt=at, completedAt=at)
    item = dict(position=0, type="user_message", visibility="local", sourceThreadId="target", updatedAt=at)
    listing = dict(request=dict(environmentId="E", includeSubagents=False, cursor=0, projectId="P"),
                   response=dict(projectId="P", currentThreadId="self", total=1, threads=[row], nextCursor=None))
    read = dict(request=dict(environmentId="E", threadId="target", view="messages", limit=100, maxCharsPerItem=1, runLimit=5),
                response=dict(thread=detail, recentRuns=[run], items=[item], nextPosition=0, hasMore=False))
    snap = dict(captured_at=now.timestamp() - age, environment_id="E", selected_thread_ids=["target"],
                list_pages=[listing], reads={"target": [read]})
    r = preview(normalize_snapshot(snap, "self"), now=now, timezone="America/Los_Angeles",
                self_id="self", hours=window)
    return r["swept"], r["skipped"], [(p["old"], p["new"]) for p in r["renamed"]]

raw = "Review task"
first = sweep(early, raw)
carried = first[2][0][1]
stable, moved = sweep(early, carried), sweep(late, carried)
default = sweep(early, raw, window=24)
print(hours, first, stable, moved, default)
assert (first, stable, moved, default) == (
    (1, 0, [(raw, "12-17 Review task")]), (1, 0, []),
    (1, 0, [("12-17 Review task", "12-18 Review task")]), (0, 1, []))
try:
    sweep(early, raw, age=301)
except AdapterError as exc:
    print("stale:", str(exc))
else:
    raise AssertionError("stale capture accepted")
fmt, base = local_stamp(datetime(2026, 12, 18)), clean_base("12-18 Fri Review task")
print("unchanged formatter/parser:", repr(fmt), repr(base))
assert (fmt, base) == ("12-18 Fri", "Review task")
PY
```

Decisive output, exit 1 at the expected final assertion:

```text
42 (1, 0, [('Review task', '12-17 Review task')]) (1, 0, []) (1, 0, [('12-17 Review task', '12-18 Review task')]) (0, 1, [])
stale: inventory stale
unchanged formatter/parser: '12-18' 'Fri Review task'
AssertionError
```

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-18T17:59:14Z
task: RELAY-gh1957-plan
reviewer: codex
status: Approved
reviewed-head: 4167d987d63c4aafc9fb78a2ddd6819321333f8c
added-range: 25482+6242
added-sha256: a48dbf47647548c6bc8cf8ab990834ec31efc1449ed2f107ac439c04ff7cec94
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
