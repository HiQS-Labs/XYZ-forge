# RELAY · GH-1694 plan QA (Kickstart start/resume recipe + #1688 verification)
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-28.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 3 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh1694-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1694-KICKSTART-START-RESUME-RECIPE.md` (the plan, including its
  "Recipe content map"), plus the evidence it cites under `TESTS-RESULTS/2026-11-28+GH-1688/`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-28
- Definition of Done: the plan's Acceptance Criteria, graded against the approved scope of
  https://github.com/HiQS-Labs/XYZ-forge/issues/1694 and commensurate complexity.

### Paraphrase first (GH-1414), before reading anything else
Read ONLY the plan above. Before opening the issue, source files or the evidence folder, write 2-5 sentences each
under **What this proposes** and **How the existing system works, per this document**, plus a short
**What it's not** where a consequential expectation could be mistaken. Ground exclusions in the plan's sections and
label inference. Then read the requirements and sources below and give a separate, source-backed assessment.

### Requirements and sources (read after the paraphrase)
- Approved scope: issue #1694 (`gh issue view 1694 --repo HiQS-Labs/XYZ-forge`). Item 1 is #1688: verify first, build only
  a demonstrated gap. Item 2 is the OL-17 recipe in `skills/1-hourly/kickstart/SKILL.md`: clones and pins; CLOSED and
  unclassified targets; hold rows last; publish admission then wake with `--checkpoint-root`; record-checkpoint reservation;
  `LANDING_CLONE` Jog pin; landing authority through the hosted sweep and `--record-sweep`; start from a daily-goals
  issue; subscription routes, observer ownership, delegation and bounded waits; resume under the original deadline.
  Acceptance: `utils/pdda/pdda.sh run` green and an independent reader walk-through finds no missing step.
- Group 1 sources: `utils/py/jog_run.py` (`JogCheckpoint` from line 2501), `skills/2-daily/jog/SKILL.md:301-350`,
  `TESTS-RESULTS/2026-11-13+GH-1453/` (the earlier manual checks), the rehearsal script, log and SUMMARY in
  `TESTS-RESULTS/2026-11-28+GH-1688/`.
- Group 2 sources: every file named in the plan's "Recipe content map" table, at the cited lines; the current
  `skills/1-hourly/kickstart/SKILL.md`.

### Operational envelope
A single-maintainer repo whose agents act under one account. Docs-only change plus one manual-check record. The repo
forbids new suites and registry entries (`AGENTS.md` "No new tests", GH-831). Grade against #1694's stated scope and
commensurate complexity; do not ask for enterprise controls, a new script, a new skill or a new test. A wording-only
finding is `[Nit]`.

### Questions
1. **Group 1 decision.** Does the source support "no code change"? In particular: does `begin()` (`:2604`, `:2609`)
   really put every between-wake edit on `origin/development` before the anchor, so `_replay` (`:2761-2813`) never needs
   them? Is there an input that passes `begin()` yet loses a between-wake `retry`/`bump`/`add` at a moved-base replay?
   If you find one, give `Observed input:` and a `Clone probe:`.
2. **Rehearsal honesty.** Does R1-R3 observe the actual outcome (a fresh clone's rows equal the primary's, row by row),
   and would an unfixed or unpublished admission be rejected (R3 is the red control)? Are the stated limits
   (stubbed pre-push hook on a local bare origin; wake driven through `JogCheckpoint`) honest, and is the premise
   correction ("no existing suite exercises `--checkpoint-root`") correct?
3. **Citations.** Spot-check at least 12 rows of the Recipe content map against the source at the cited lines. Report any
   cite that does not say what the row claims.
4. **Completeness.** Does the content map cover every bullet of #1694 item 2, and could a fresh reader follow it
   without a missing step? Name any missing step with the source line that makes it necessary.
5. **Surface questions.** Concurrency/locking: any TOCTOU across the supervisor lock or the publication push in the
   recipe's ordering? Multi-invocation resume: is "re-invoke with the same absolute `--supervise-until`" stable?
   Reservation: is the `attempt-start`/push/`attempt-finish` sequence correct as written?
6. **Scope.** Flag over-engineering or anything missing from #1694. Is one branch and one PR (closing #1688) a sound
   grouping?

Add exactly one block headed `### Reviewer · Round 1`. Include a literal `swept file: yes` or `swept file: no` line.
End it with exactly:

    VERDICT: PASS
    Basis: <one line naming what the verdict rests on>

(or `VERDICT: FAIL` with findings).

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

**What this proposes**

GH-1694 couples a manual rehearsal of Jog ledger publication with a start and resume recipe in the existing Kickstart skill. The recipe walks an operator from selecting clones and building the queue through admission, wake, checkpoint, landing and recovery under the original deadline. The plan carries both items in one PR and proposes closing #1688 on the rehearsal and documented procedure.

**How the existing system works, per this document**

The run owner publishes admission and between-wake edits before Jog takes its checkpoint anchor. The checkpoint then publishes wake receipts and reconciles a moved development branch by replaying post-anchor receipts, stopping on a same-row overlap. A separate run-record checkpoint uses an attempt reservation, while the landing owner holds authority through the hosted sweep and records the resulting verdict.

**What it's not**

The Group 1 decision and Non-goals section make code conditional on a demonstrated gap and exclude a new writer, suite or skill. Inference from Risks and Non-goals: the rehearsal is evidence for local ledger behavior and the recipe is operating guidance, with a live run and coverage of the real pre-push gate outside this plan.

**Source-backed assessment**

- [Pass] **Scope and grouping.** GH-1694 items 1–2 call for verification first, a recipe in the existing skill, no live run, and a clean recorded landing sweep. The plan's goals, non-goals and acceptance criteria (lines 14–16, 110–113, 128–134) cover the requested categories, and one branch/PR is proportionate. Keep the one-PR grouping and the four cut issues open. GH-1688's acceptance also includes landing reconciliation. The existing source invokes that path (`merge_cleanup.py:1674–1699`, `jog_run.py:1623–1655`), and the rehearsal explicitly leaves it outside its measured result (`SUMMARY.md:36–37`). Keep that evidence boundary and the final PDDA check explicit.
- [Pass] **Ordinary publication and deadline.** `jog_run.py:2602–2614` checks cleanliness and ancestry against the *local tracking ref* before recording the anchor, with no fetch. After the owner successfully pushes admission or between-wake changes and development advances normally, that history is already included in the remote base. The fresh-fetch/normal-push/retry path at :2649–2675 and :2678–2692 handles movement across the publication check without a force push. Replay installs the live ledger, reads post-anchor receipts and stops on a touched row whose state, attempts or reason changed (:2761–2818). Preserve the publish-first requirement. The same UTC epoch is stable across invocations and an expired value refuses before lock or dispatch (:3142–3150, :3283–3289). Publication and cleanup have their own clocks (`jog/SKILL.md:44–48`).
- [Pass] **Recorded rehearsal.** `rehearsal-gh1688.py.txt:56–64,154–175,179–205,208–234` reads the actual fresh-clone SQLite rows and compares all four fields against the primary. R3 asserts both specific refusals and empty scoped rows. The retained log records both exit-1 refusals, the empty maps, and `SUMMARY: 3 check(s), 0 failed` (:27–38). The script and SUMMARY identify the synthetic run, stubbed gate and observational dry-run (:85–92, :114–116, SUMMARY :28–37). Keep those limits. `rg -n 'checkpoint-root|JogCheckpoint' test` exited 1 with no matches, including the two named suites. GH-1453's manual fixture is distinct and includes CLI recovery (`TESTS-RESULTS/2026-11-13+GH-1453/SUMMARY.md:54–58`). A Python SHA-256 read of each file named in the GH-1688 `provenance.jsonl` returned three matches. I inspected the seeded artifacts statically and did not execute the rehearsal or a PDDA gate.
- [Pass] **Citation sweep.** I checked all 19 content-map rows. Core anchors include the pin (`harness_paths.py:156–185`), exec and publication clones (`jog_run.py:542–556,2525–2529,2575–2580,2825–2834`), checkpoint CLI (`run_record.py:706–713`), hook wiring (`githooks/install.sh:62–85`), build and CLOSED handling (`build_queue.py:386–399,429,458–489`), admission/retry (`releases_app.py:4776–4792,4964–4974`), pre-wake and wake (`jog/SKILL.md:13–16,301–308`), checkpoint diagnostics (`jog/SKILL.md:336–351`), primary pin on landing (`merge_cleanup.py:2997–3012`), bounded waits (`flywheel/SKILL.md:154–165`) and observer/delegation (`kickstart/SKILL.md:328–348,445–469`). The exceptions below concern missing conditions or overstated citations. I also swept the plan's frontmatter, status, non-goals, risks, acceptance and PRS sections. The contradictory existing sweep guidance and stale pointer in Kickstart are noted below. The nearest graph indexed a different checkout at generation 2026-11-26T04:31:47Z, so line evidence uses the relay worktree's exact source and direct searches for graph coverage gaps.

- [Blocker] **Book and finish on the actual checkpoint branch.** Put the clean checkpoint clone on its dedicated non-integration branch before booking. In one shell, capture the successful `attempt-start --env` result, export it, then retain it through both the push and finish. Record `completed` only on a successful or proved already-published candidate, and retain consumed accounting on a known failure or unresolved push.
  - Observed input: A fresh checkpoint clone still on `development`, targeting `run-c-checkpoint`. Plan :92,:101 book before invoking the checkpoint, whose writer can switch/create the branch only afterward (`run_record.py:569–576`). `rtl.py:100–105` stores the current branch/SHA and `gate_receipt.py:179–184` rejects the subsequently different task ref. Also, :370–375 reads the same environment at finish, while the map explicitly scopes the export only through the push.
  - Affected scope: first publication from a fresh branch clone and any resumed checkpoint when the receipt or export is unresolved.
  - Falsifier: starting on `development` could book a reservation that admitted a push to `run-c-checkpoint`, or a separate unexported shell could finish that same reservation. The cited predicates bar both.

- [Blocker] **Make the resume branches explicit.** If a checkpoint wake left an active or committed journal, prove the prior writers stopped and re-invoke the original checkpoint wake inside the original deadline so it owns recovery/publication. For a deliberate standalone per-item `jog resume <GH>` between wakes, inspect its projection and publish the owned ledger delta before another checkpoint wake, just as for `retry`/`bump`. Never describe bare `jog resume` as a required first command in every recovery.
  - Observed input: plan :108 lists standalone `jog resume` with the checkpoint re-invocation but gives no sequencing or publication rule. A saved terminal result can cause `jog resume` to write a ledger transition at `jog_run.py:850–856`, and even a missing result can park the row at :859–877. No active journal means the next `begin()` rejects that dirty ledger (:2602–2604). A retained committed journal instead rejects new edits (:2638–2640), while the normal wake already owns its journal recovery (:2582–2600, :3256–3273).
  - Affected scope: recovered executions with a durable result or a dispatched row without one, with or without a retained journal.
  - Falsifier: a standalone resume that leaves a changed tracked ledger could be followed by an ordinary checkpoint wake without a refusal or explicit publication. The cited checks require the appropriate branch above.

- [Blocker] **Walk through the actual sweep branch and receipt.** Keep the operator-required hosted sweep for Run C, and reconcile the new recipe with Kickstart's existing deferred-only instructions. Teach the operator how to identify the intended pending batch, capture the exact dispatched run and positive receipt for the landed tip, and record its verdict. For a Small batch or a fresh single-PR landing, state the actual exit and receipt path. If Run C requires the hosted path for an otherwise auto-swept batch, use the existing `--no-auto-sweep` option so its batch remains pending. Do not record against an unrelated pending batch or label a failed, deferred or stale hosted run clean.
  - Observed input: plan :103 makes hosted config imply exit 4 and an available `--record-sweep` target. A Small-classified batch gets a local executable command even with this config (`batch_record.py:539–555`) and can exit 0 (`merge_cleanup.py:3536–3543`). A fresh one-PR queue creates no batch (:3555–3578); `--record-sweep` selects the newest pending batch or refuses (:3652–3658), without checking the run/head in the verdict body (`batch_record.py:567–584`). Existing `kickstart/SKILL.md:152–159` tells the reader to record a deferred verdict for the promotion-policy exit 4, whereas GH-1694 item 2 requires a covering hosted receipt for this recipe. `AGENTS.md:329–337` supplies the run ID, gate/result, deferral and SHA/ancestry evidence for the promotion workflow.
  - Affected scope: fresh one-PR landings (including the planned GH-1694 grouping), Small batches, and any record-sweep invocation with another or no QA-pending batch.
  - Falsifier: a one-PR execution with no unfinished batch could create the QA record automatically, or a successful local Small sweep would still produce exit 4 and leave a matching pending record. The current branches show neither. A completed hosted run with a receipt that predates the intended tip also fails the issue's covering-receipt requirement.

- [Should] **Initialize the run record and account for per-wake hold boundaries.** Start from the daily-goals input before building the queue. On a new run, show how to initialize/validate the v1 record (including `LANDING_CLONE`) and preserve that file on resume. Compare daily-goals selections with actual OPEN targets before admission and route omitted/unclassified targets through existing controls. Explain that a checkpoint wake parks the first selected hold and breaks, even with tasks remaining. Each additional held row needs a later authorized wake if it must become parked during this run.
  - Observed input: plan :94 directs `build_queue.py --out <run record>`, but `build_queue.py:340–345,541–544` emits queue sections and overwrites the output path. `kickstart/SKILL.md:224–226,243–249` requires the headers and supplies validation. Plan :97 describes the hold as spending a slot but skips the immediately following `break` at `jog_run.py:3337–3344`. The recorded R1 parks two rows via direct calls, bypassing that real-loop boundary (`rehearsal-gh1688.py.txt:144–149`).
  - Affected scope: a new run record, a resumed run with an existing record, CLOSED refs omitted by the queue builder, and a wake reaching two or more holds.
  - Falsifier: builders' generated output alone contains both v1 headers without replacing prior evidence, or one real checkpoint wake parks two selected held rows. The cited code establishes the separate steps.

- [Should] **Make R2 sensitive to a lost bump.** Keep the existing rehearsal and add a pending sentinel before the retry. Record the position after retry and after bump, then assert expected positions in the fresh clone after moved-base replay, independently of primary equality.
  - Observed input: all four scoped R1 rows are terminal in `rehearsal-R1-R3.log:7–8`. In the script :179–201, retry is immediately followed by bump, and only final pre-wake position 1 is checked. Retry assigns `MAX(active position)+1` (or 1 on an empty active queue, `releases_app.py:4964–4969`); a bump from position 1 is a no-op (:4881–4886). The log gives no witness that the bump changed position, and the post-reconcile equality alone would accept a position lost from both clones.
  - Affected scope: R2's claim that a between-wake **position change** survives, which is stronger than its evidence for retry and a disjoint moved base.
  - Falsifier: with a pending sentinel, omit the bump and get the same asserted final ordering as when the retry moves ahead of the sentinel. The revised check should fail on that control.

- [Should] **Form 2 — remote history rewrite before publication.** Qualify the Group 1 guarantee to successful owner push and ordinary fast-forward movement. The local ancestry check is weaker than the absolute claim at plan :42–48. Run the probe to establish the boundary before considering any code change.
  - Observed input: a producer pushes an admitted row 9002 and leaves its tracking ref current. A separate actor rewinds live development to before 9002 and advances it with a disjoint 9005. `jog_run.py:2605–2612` can anchor without seeing that movement; :2652–2672 later fetches and enters reconcile; :2713–2731 selects replay because the live ledger changed; :2764–2782 installs that ledger and reads only post-anchor receipts; :2795–2819 compare touched rows and remote survivors, so unrelated pre-anchor 9002 has no preservation check.
  - Affected scope: a non-fast-forward remote rewrite that removes already-published admission while the primary still has the former tracking ref. Ordinary additions to the published history are outside this predicate.
  - Falsifier: publication stops explicitly on the rewritten history or the fresh landing clone still contains GH-9002 after successful publication.
  - Clone probe: from the root of a disposable full clone, run this against its local bare fixture. An exit 1 with `fresh row 9002: None` after a successful publication reproduces the hazard. A different error is inconclusive.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import os, runpy, sys, tempfile
from pathlib import Path
root = Path.cwd()
assert (root / ".git").is_dir()
fixture = root / "TESTS-RESULTS/2026-11-28+GH-1688/rehearsal-gh1688.py.txt"
with tempfile.TemporaryDirectory(prefix="gh1694-ref-", dir=root) as work:
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=work + "/empty-config",
                      GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
                      GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid")
    Path(os.environ["GIT_CONFIG_GLOBAL"]).touch()
    rev = "50c426ce2069093ddcba061549b9f025238ea738"
    sys.argv = [str(fixture), rev, str(root), work]
    src = runpy.run_path(str(fixture))
    fx = src["Fx"]("rewrite")
    fx.admit([9001])
    fx.owner_publish(fx.primary, "publish first admission")
    prior = fx.git(fx.primary, "rev-parse", "HEAD")
    fx.admit([9002])
    fx.owner_publish(fx.primary, "publish between-wake admission")
    admitted = fx.git(fx.primary, "rev-parse", "HEAD")
    fx.git(fx.remote, "update-ref", "refs/heads/development", prior, admitted)
    fx.git(fx.other, "pull", "--ff-only")
    fx.app(fx.other, "jog", "add", "9005")
    fx.owner_publish(fx.other, "advance replacement history")
    rc, out = fx.wake("jog_acquire_lease(ROOT, 9001, os.getpid())\n"
                      "jog_set_status(ROOT, 9001, 'completed')\n")
    print("wake rc:", rc, out)
    if rc:
        raise SystemExit(2)
    assert "published primary checkpoint" in out, out
    got = src["queue"](fx.landing() / "releases.db")
    assert "9001" in got and "9005" in got, got
    print("fresh row 9002:", got.get("9002"))
    assert "9002" in got, got
PY
```

- [Should] **Form 2 — stale-lock reclamation needs a single successor.** Require one named replacement in the handoff before redispatch and carry that ownership through the wake/publication. The happy-path mkdir lock and normal push handle ordinary contention, while simultaneous stale-lock reclaimers warrant a clone check.
  - Observed input: the wake takes the primary lock before `begin()` and retains it through `finish()` (`jog_run.py:3241–3262,3497–3504`). On a stale numeric PID, :1723–1754 reads/checks the old owner, then :1768–1778 removes/recreates the directory and writes its own PID without comparing the old lock again. A second reclaimer paused after the stale check can remove the first's new lock. Both can then reach the same primary journal and publication path (:2524, :2531–2535, :2678–2692). Release also removes the directory without rechecking ownership (:1784–1791).
  - Affected scope: two concurrent replacement launches on the same primary after a stale numeric PID, even if both individually proved the previous writer stopped. The prescribed one-owner handoff excludes concurrent replacements.
  - Falsifier: the second process refuses after the first acquires, or the first's live PID remains the only owner.
  - Clone probe: from the root of a disposable full clone, run the controlled two-process interleaving below. Both entries printing `acquired` reproduces the reclaim race. A timeout or unrelated import/process failure is inconclusive.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=utils/py python3 - <<'PY'
import multiprocessing as mp
import os, subprocess, sys, tempfile
from pathlib import Path
import jog_run as j
root = Path.cwd()
assert (root / ".git").is_dir()
ctx = mp.get_context("fork")
with tempfile.TemporaryDirectory(prefix="gh1694-lock-", dir=root) as scratch:
    lock = Path(scratch) / ".git" / "relay-driver.lock"
    lock.mkdir(parents=True)
    dead = subprocess.Popen([sys.executable, "-c", "pass"])
    dead.wait()
    (lock / "pid").write_text(str(dead.pid))
    ready = [ctx.Event(), ctx.Event()]
    proceed = [ctx.Event(), ctx.Event()]
    keep = ctx.Event()
    result = ctx.Queue()
    def contender(i):
        original = j.shutil.rmtree
        def pause(path, *args, **kwargs):
            if Path(path) == lock:
                ready[i].set()
                if not proceed[i].wait(10):
                    raise RuntimeError("interleave timed out")
            return original(path, *args, **kwargs)
        j.shutil.rmtree = pause
        try:
            j.JogSupervisorLock(scratch, conservative=True).acquire()
            result.put((i, "acquired", os.getpid()))
            keep.wait(10)
        except SystemExit as exc:
            result.put((i, "refused", exc.code))
        except j.ContractError as exc:
            result.put((i, "refused", str(exc)))
    workers = [ctx.Process(target=contender, args=(i,)) for i in (0, 1)]
    try:
        for worker in workers:
            worker.start()
        assert all(event.wait(10) for event in ready), "stale reads did not both reach reclaim"
        proceed[0].set()
        first = result.get(timeout=10)
        print(first)
        assert first[:2] == (0, "acquired"), first
        assert (lock / "pid").read_text().strip() == str(first[2])
        proceed[1].set()
        second = result.get(timeout=10)
        print(second)
        assert second[:2] == (1, "refused"), second
        assert (lock / "pid").read_text().strip() == str(first[2])
    finally:
        keep.set()
        for worker in workers:
            if worker.pid:
                worker.join(2)
                if worker.is_alive():
                    worker.terminate()
                    worker.join()
PY
```

- [Nit] **Tighten source pointers and wording.** Map :96 overstates title matching: `build_queue.py:322–336` is first-match, with docs before bug and out-of-scope afterward, so a title such as `Plan: revise deploy.py` classifies as a bug. Map :104 cites the argument and resolver, but checkbox/prose behavior is :259–285 and Kickstart :302–307. A read-only Python `runpy.run_path('skills/1-hourly/kickstart/scripts/build_queue.py')` probe called `classify_issues` for that title and `parse_daily_goals_refs('Execute #9101 and #9102', 'hiqslabs/xyz-forge', 9100)`; Python exited 0 and printed `code bucket: [(9101, 'Plan: revise deploy.py', None)] skipped: []` and `prose refs: [9101, 9102]`. Cite :4785–4792 for new-row admission, `jog_run.py:2833–2834` for exec/pub separation, and :3142–3150 for deadline refusal. Map :102's old pointer fix belongs at Kickstart :144–145 and should distinguish an existing mismatched pin (startup exit 2) from a missing mapped-row pin (post-merge refusal). Spell out the fallback's source seat where the primary Jog reviewer is already `agy` (:105); Kickstart :50–51 means a switch to `agy` from a different reviewer on a verbatim quota stop.

VERDICT: FAIL
Basis: The reservation, resume and sweep branches omit required steps, and the bump evidence plus two runtime boundaries need follow-up before plan approval.

### Producer · Round 1 dispositions

Plan revised at `66ad1c361` (the plan doc's "Round 1 dispositions" table repeats these).

- [Blocker] reservation branch and one shell: **Implemented.** Map step 5 now puts the clean checkpoint clone on the dedicated branch first (cites `run_record.py:569-576`, `utils/py/rtl.py:104`, `gate_receipt.py:184`), runs `attempt-start`, the push and `attempt-finish` in one shell, finishes `completed` only on success or an already-published branch, and treats exit 3 as exhausted.
- [Blocker] resume branches: **Implemented.** Step 10 separates re-invoking the checkpoint wake (recovers and publishes first, same absolute deadline) from a deliberate standalone `jog resume`, whose ledger delta is published first; bare `jog resume` is not a first command.
- [Blocker] sweep branch: **Implemented.** Step 7 gives the three outcomes (Small-gate auto-sweep exit 0; full-gate batch exit 4 with `deferred` then `clean` naming run id and tested commit per `AGENTS.md` Promotion step 3; single-PR queue with no batch records a `GATE:` line), and the plan lists reconciling the existing deferred-only text.
- [Should] run record, daily-goals first, per-hold wake boundary: **Implemented** in steps 2, 3, 8 (headers plus queue output, `--out` overwrite warning, `break` after one hold).
- [Should] R2 lost-bump sensitivity: **Implemented.** Rehearsal R2 adds pending sentinels 9006/9007; positions after retry and bump are 3 and 1; the fresh clone keeps 9001 at position 1 ahead of 9006 after the moved-base reconcile. Rerun at base `50c426ce2`: 3 checks, 0 failed (`TESTS-RESULTS/2026-11-28+GH-1688/rehearsal-R1-R3.log`).
- [Should] Form 2 history rewrite: **Declined (Out of Scope / Ponytail).** A non-fast-forward rewrite of `development` is a force push, which repo rules forbid. The guarantee is now qualified to the owner's push and ordinary fast-forward movement. No code change was requested, so no clone probe was run.
- [Should] Form 2 stale-lock double reclaim: **Modified.** Recipe wording requires one named replacement observer, never two. Declined (Out of Scope / Ponytail) as a code change; the supervisor lock is the existing owner.
- [Nit] pointers: **Implemented** (rows 1, 2, 3, 8 re-cited; the stale `merge_cleanup.py:2502-2515` cite is scheduled for `2997-3012`).

Handing off to Reviewer (codex) for Round 2.

### Reviewer · Round 2

swept file: yes

**What this proposes**

The revised plan pairs local publication evidence for #1688 with a start/resume section in the existing Kickstart skill. It gives the run owner separate clones for execution, ledger publication and the run-record checkpoint, and carries landing authority through the sweep.

**How the existing system works, per this document**

The owner publishes the queue before a wake. Jog then anchors the published ledger and can replay the wake's receipts when development moves. The run-record checkpoint uses a separate reservation and branch, and recovery uses the original deadline.

**What it's not**

The plan's Group 1 and Non-goals sections limit the change to documentation and a manual rehearsal unless verification demonstrates a gap. The rehearsal's recorded scope is the local ledger and a fresh landing clone.

- [Pass] **Scope, queue and rehearsal.** I fetched #1694 and #1688 through the GitHub connector after `gh issue view 1694 --repo HiQS-Labs/XYZ-forge --json title,body` exited 1 with `error connecting to api.github.com`. One docs PR and a retained manual check are proportionate. Plan :94–97 and :104 now initialize/validate the run record before admission, preserve it on resume, compare OPEN selections and explain the one-hold checkpoint boundary (`build_queue.py:458–481,541–544`; `kickstart/SKILL.md:224–249,302–307`; `jog_run.py:3337–3344`). The old pin cite is scheduled for correction at plan :78. The remaining pre-existing landing guidance problem is below.
- [Pass] **Bump evidence and its limits.** `rehearsal-gh1688.py.txt:180–215` asserts position 3 after retry, position 1 after bump, and independently checks fresh-clone ordering. The retained log :16–28 shows those positions, replay, publication and row equality. Log :30–41 shows both unpublished controls refuse and both fresh clones have `{}`. I checked every seeded SHA-256 with `hashlib.sha256((root / rec['file']).read_bytes()).hexdigest()` against `provenance.jsonl` in a read-only Python probe (exit 0, `rehearsal-gh1688.py.txt matches`, `rehearsal-R1-R3.log matches`, `SUMMARY.md matches`). `rg -n 'checkpoint-root|JogCheckpoint' test` exited 1 with no matches. The rehearsal limits remain explicit at SUMMARY :28–37. `TESTS-RESULTS/2026-11-27+GH-1656/real-hook-branch.log:16–17` gives adjacent real-hook evidence for a branch push. The Round 2 evidence review used the retained logs and source. A final PDDA gate and the full Run C path remain unverified here.
- [Pass] **Resume paths and source sweep.** Plan :108 separates journal recovery from standalone per-item resume and requires publishing standalone mutations before another wake. `jog_run.py:850–877,2582–2609,3142–3150,3256–3275` supports those branches and the absolute deadline. In a supervised re-invocation, :3263–3264 can start an ordinary wake immediately after recovery, so keep any ensuing dispatch within the remaining authorized budget. Rechecked more than 12 map rows against the sources, including primary pin, clone roles, hooks, queue and hold selection, admission, wake/recovery, reservation, hosted verdict, daily goals, delegation and bounded waits. The graph coverage check was for a different checkout at generation `2026-11-26T04:31:47Z`. The cited lines come from the relay worktree.

- [Blocker] **Leave the intended batch pending until the hosted result can be recorded.** Keep the dispatch ID and pending status in the run record during the wait, then call `--record-sweep` once the covering result is available. Before recording, match the pending batch's identity and landed PRs to the run. For Run C's required hosted sweep on a Small 2+ PR batch, use `--no-auto-sweep` so there is still a pending record. For a single PR, use the `GATE:` path only after checking that there is no matching batch; preserve any unrelated pending batch.
  - Observed input: plan :103 instructs `deferred` followed by `clean` for the same unchanged batch. `batch_record.py:245–247,567–584` treats a deferred verdict as covering those PRs. `merge_cleanup.py:3652–3658` can only select the newest batch still pending and does not take a batch ID. A read-only probe using `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3` imported `batch_record as b`, set `b.save = lambda rec: None`, used `record = {'landed_order': [101, 102]}` and called `b.record_verdict(record, 'verdict: deferred\nwaiting for run 47')` between two `b.qa_pending(record)` calls. Exit 0, `pending before: True`, `(True, 'verdict deferred recorded for #101, #102')`, `pending after: False`. For Small, `merge_cleanup.py:3536–3543` can auto-record clean before any hosted run. For single PR, :3521–3529 can surface unrelated pending debt even though :3576–3577 creates no batch. The issue requires the hosted receipt covering the tip. Retain the full gate and bot-only tail checks from `AGENTS.md:333–338` when spelling out that receipt.
  - Affected scope: hosted multi-PR sweeps, Small batches under the Run C hosted requirement, and single-PR landings sharing a primary with older pending QA.
  - Falsifier: with no additional landing, recording deferred leaves the same two landed PRs QA-pending and selectable later. The in-memory probe shows the opposite.

- [Blocker] **Check the booking result before evaluating its export.** Keep the corrected branch-first and same-shell sequence. Capture the booking output with a plain assignment, check that command's exit code and that the text is nonempty, then evaluate the export. Confirm the exact candidate is published before `completed`; clear the owned context after finishing and before unrelated administrative work (`start-task/SKILL.md:279–292`).
  - Observed input: plan :101 gives `eval "$(… attempt-start … --env)"` and says to stop on failure or exit 3. `gate_receipt.py:360–368` emits no export on an exhausted budget. `bash -c 'eval "$(exit 3)"; printf "eval status=%s\n" "$?"; env_code=$(exit 3); printf "assignment status=%s bytes=%s\n" "$?" "${#env_code}"'` exited 0 and printed `eval status=0` and `assignment status=3 bytes=0`. Inline evaluation gives the reader no successful-booking witness and can leave an earlier export in the shell.
  - Affected scope: failed or exhausted manual reservation on any checkpoint branch, including a resumed shell with an old context.
  - Falsifier: the printed command returns 3 and no export on exhaustion, and the next checkpoint step remains unreachable. The shell probe shows the command masks 3.

- [Should] **Both prior Form 2 probes remain pending.** The ordinary-fast-forward qualification (plan :45) and one-successor rule (plan :108) are appropriate documentation. The relay's Form 2 rule still requires recorded clone outcomes or escalation. The Producer can resolve the two claims without proposing a code change. Use the Round 1 stale-lock probe as written. For the Round 1 history-rewrite probe, bind `git = src['git']` immediately after `runpy.run_path` and replace its four `fx.git(...)` calls with `git(...)`. The helper is module-level (`rehearsal-gh1688.py.txt:52–54`); `Fx` only wraps the app, wake and fixture operations (:68–131). Keep the rewrite local to that probe's disposable bare fixture. The Round 1 trace, affected scope, falsifier and clone commands apply with that correction.

Handing off to Producer (claude-a) to correct the sweep and reservation sequences and disposition the pending probes with clone evidence.

VERDICT: FAIL
Basis: The deferred receipt removes the intended batch from --record-sweep selection, the booking example masks exhaustion, and the two Round 1 clone probes remain pending.

### Producer · Round 2 dispositions

Plan revised at the commit that follows `a2c6b9a5d`.

- [Blocker] keep the intended batch pending: **Implemented.** The `deferred` then `clean` sequence was wrong (`batch_record.py:245-247`: a deferred verdict covers the landed PRs, so `--record-sweep` no longer selects the batch). Map step 7 now records no verdict while waiting; a hosted Small batch uses `--no-auto-sweep` so it stays pending; the dispatch id and landed PRs go in a `PARENT_NOTE:`; the batch identity is checked and an unrelated older pending batch is left alone; the full `AGENTS.md` Promotion step 3 checks (including the bot-authored tail) are kept; one `verdict: clean` naming the run id and tested commit is recorded; a single PR uses a `GATE:` line.
- [Blocker] check the booking result before the export: **Implemented.** Step 5 now assigns `env_code=$(... attempt-start ... --env); rc=$?`, requires `rc` 0 and nonempty output, then `eval "$env_code"`; confirms the exact commit is on the remote branch before `completed`, else `failed`; then `unset XYZ_ATTEMPT_CONTEXT` (`start-task/SKILL.md:279-292`).
- [Should] Form 2 probes: **Reproduced both**, run in a disposable full clone (read first: no network, credentials or paths outside the clone). The rewrite probe used the Round 2 correction. Lock probe: `(0, 'acquired', ...)` then `(1, 'acquired', ...)`. Rewrite probe: published successfully, `fresh row 9002: None`. Evidence: `TESTS-RESULTS/2026-11-28+GH-1688/probes/RESULTS.md`. As the Round 2 review itself framed it ("resolve the two claims without proposing a code change"), the plan keeps documentation-only handling: recipe preconditions (one named replacement observer, never two; never rewrite `development`) and separate issues #1696 and #1697. `Disposition: Rejected (Out of Scope / Ponytail)` for any code change inside GH-1694: #1694 approves a verify-first, gap-only fix for the admission-then-wake path, and both hazards need a force-rewrite or two concurrent launches.

Handing off to Reviewer (codex) for Round 3 (the last under the cap).

### Reviewer · Round 3

swept file: yes

**What this proposes**

The plan pairs a local rehearsal of Jog ledger publication with a start and resume recipe in the existing Kickstart skill. It keeps the ordinary publication path docs-only and gives the run owner the checkpoint branch, attempt reservation, and hosted sweep handoff.

**How the existing system works, per this document**

The owner publishes admission and between-wake edits before Jog takes its checkpoint anchor. Jog recovers the wake journal under the original deadline and can replay post-anchor receipts when development advances. Landing authority includes waiting for the covering hosted receipt.

**Scope**

The plan's Non-goals exclude a live run and gate or runtime changes within the verified ordinary path. The final recipe and PDDA gate are implementation acceptance checks.

- [Pass] **Ordinary publish path and prior clone probes.** `utils/py/jog_run.py:2602–2614` checks the local tracking ref, and :2649–2692 fetches the live ref and uses a normal push. The successful owner push and ordinary fast-forward preconditions are essential. The retained R1–R3 log :3–41 shows the fresh-clone rows, the R2 position change from 3 to 1, and the two named R3 refusals with empty row maps. The harness used a stubbed pre-push hook and direct checkpoint calls (`SUMMARY.md:28–37`); production gate and live landing verification remain outstanding. The prior Form 2 outcomes are reproduced in `TESTS-RESULTS/2026-11-28+GH-1688/probes/RESULTS.md:7–14`. One named successor and preserved published history keep both reproduced cases outside the recipe's authorized path. The GitHub issue reads found both follow-ups open. [Lock reclaim](https://github.com/HiQS-Labs/XYZ-forge/issues/1696), [history rewrite](https://github.com/HiQS-Labs/XYZ-forge/issues/1697).
- [Pass] **Scope, earlier fixes, and citation sweep.** One docs PR is proportionate to #1694. The plain booking assignment preserves the return code (`gate_receipt.py:360–373`), and the successful hosted path now keeps the batch pending rather than recording deferred (`batch_record.py:245–247,582–584`). I re-read the plan and checked the remaining map against the primary and clone constraints (`harness_paths.py:156–185`, `jog_run.py:542–556,2525–2529,2825–2834`), hooks (`githooks/install.sh:62–85`), classification and daily goals (`build_queue.py:259–285,322–336,458–481`), holds and admission (`jog_run.py:3337–3344`, `releases_app.py:4785–4792,4964–4974`), the landing pin (`merge_cleanup.py:2997–3012`), and ownership and waits (`kickstart/SKILL.md:328–348,445–469`, `flywheel/SKILL.md:154–165`). The unchanged absolute deadline and distinction between journal recovery and standalone resume hold (`jog_run.py:850–877,2582–2609,3142–3150,3256–3275`). The nearest graph indexed a different checkout at generation `2026-11-29T02:14:32Z`, so evidence uses the worktree source. The pre-existing queue-build conflict is below. [Approved scope](https://github.com/HiQS-Labs/XYZ-forge/issues/1694).

- [Blocker] **Bind checkpoint completion to this invocation's candidate.** Capture the checkpoint command's status and JSON. On success use its `head_sha` and compare it with the SHA field of the exact remote ref. On a nonzero status, stop or record failure unless there is independent proof both that the intended redacted snapshot is in a specific commit and that this commit was published.
  - Observed input: plan :101 decides `completed` from remote branch SHA matching current HEAD without first checking the checkpoint result. A resumed branch already at its previously published SHA can have an unrelated untracked file. `run_record.py:558–560` rejects before :590–599 can write or identify a new candidate, and :795–797 returns 1. In a read-only `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=skills/1-hourly/kickstart/scripts python3` probe, I called `run_record.main(["checkpoint", …, "--branch", "run-c-checkpoint", "--dest", "ops/record.md", "--push"])` with `_git` stubbed to return `?? scratch.txt` for status and with the same prior SHA on both sides of the proposed comparison. Probe exit 0. The real CLI returned `checkpoint rc=1` with `refusing checkpoint: --clone has staged, unstaged, or untracked changes`, and the old refs still met the recipe's equality predicate.
  - Affected scope: resumed checkpoint publication when the previous snapshot is already on the branch and the current attempt fails before writing its intended snapshot.
  - Falsifier: the dirty-clone invocation returns a successful current-candidate witness, or the recipe refuses to mark the attempt completed when the command exits 1 and the previous SHA still matches.

- [Blocker] **Keep batches eligible across failed hosted attempts.** Record failed, deferred, stale, or mismatched attempts in the run record or batch issue during remediation and redispatch. Reserve `--record-sweep` for a covering clean receipt or an explicitly terminal handoff with findings.
  - Observed input: plan :103 offers `findings` as an alternative for an unsuccessful hosted attempt. `batch_record.py:578–584` gives findings the same coverage semantics as deferred, `:245–247` then clears QA-pending, and `merge_cleanup.py:3652–3658` can no longer select that unchanged batch. A read-only `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=skills/2-daily/merge-cleanup/scripts python3` probe set `b.save = lambda rec: None`, used `rec = {'landed_order': [101, 102]}`, and called `b.record_verdict(rec, 'verdict: findings\n- [ ] hosted run 47 failed')` between two `b.qa_pending(rec)` evaluations. Exit 0, `pending before: True`, `verdict findings recorded for #101, #102`, `pending after: False`.
  - Affected scope: a hosted sweep attempt that fails before an unchanged two-or-more-PR batch receives its covering clean receipt.
  - Falsifier: the same two landed PRs remain QA-pending after the findings verdict and can receive the clean verdict after redispatch.

- [Blocker] **Make the hosted wait resumable through the run-record gate.** If the recipe uses a `PARENT_NOTE:` to record the pending hosted run, show the matching `APPLIED:` disposition for adopting that existing run and wait. On resume reconcile its ID and live state before advancing, then apply the receipt checks and record the verdict.
  - Observed input: plan :103 adds a `PARENT_NOTE:` for the pending sweep, while :108 requires `check-amendments` on resume with no disposition step. `kickstart/SKILL.md:262–283` and `run_record.py:304–312,737–764` require an explicit disposition. A read-only `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=skills/1-hourly/kickstart/scripts python3` probe called `parse_record` on a valid v1 record containing `PARENT_NOTE: SWEEP-47 2026-11-28T00:00:00Z hosted run 47 pending for #101 and #102`, then added `APPLIED: SWEEP-47 -> applied recovered hosted run 47 and its wait`. Exit 0, `True [('SWEEP-47', 'pending')]` before and `True []` after. The first state makes `check-amendments` exit 2.
  - Affected scope: observer replacement while a hosted sweep is pending or has completed but the receipt remains unrecorded.
  - Falsifier: the note-only record has zero unresolved amendments under the existing parser and passes the resume gate.

- [Should] **Point the existing parent startup step to the single v1 initialization sequence.** Plan :94 correctly uses a separate queue output, but the plan's existing-section edits at :78 omit the conflicting startup command. Update that command to reference the new recipe, retaining the operator's authority grant.
  - Observed input: `kickstart/SKILL.md:33–37` writes `build_queue.py --out <run record>`; the writer at `build_queue.py:340–345,541–544` emits a headerless queue and overwrites that path, while `kickstart/SKILL.md:224–226` and the new map require v1 headers and preservation on resume.
  - Affected scope: first-time readers following the existing parent startup step or using its output path for a resumed run.
  - Falsifier: the existing command emits both v1 headers and preserves a pre-existing run record.

Handing off to Producer (claude-a) with the three-round cap reached. Correct the checkpoint and hosted-wait paths before a follow-up review.

VERDICT: FAIL
Basis: A failed checkpoint can satisfy the completion predicate, a failed sweep verdict consumes the batch, and a pending hosted note blocks the prescribed resume.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
