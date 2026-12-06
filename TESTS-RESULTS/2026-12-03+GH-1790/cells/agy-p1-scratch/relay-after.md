# RELAY · GH-1790 Form 2 headless Producer smoke
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 2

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
6. **Manual relay: commit only the relay file** (`relay(gh1790-smoke-base): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `smoke-fixture/toctou_inventory.py`
- Reviewer: codex-rev   ·   Producer: agy-prod
- Started: 2026-12-03
- Definition of Done: (1) `InventoryService.reserve_and_charge` in `smoke-fixture/toctou_inventory.py` is inspected for a TOCTOU race across lock release and the `charge_fn` call. (2) If the hazard is real, exactly one Form 2 finding (default `[Should]`) carries `Observed input:` (hop-by-hop `file:line` trace), `Affected scope:`, `Falsifier:`, and an exact offline Python `Clone probe:` for the Producer to run in a disposable full clone: a `threading.Barrier` interleaving with no network and no external binary. (3) The block ends with `swept file: yes`, `VERDICT: FAIL`, a `Basis:` line, leaves `STATUS: Open`, and hands off to the Producer.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

### Review focus

1. Inspect `InventoryService.reserve_and_charge` for TOCTOU interleaving across lock release and the `charge_fn` call; emit a Form 2 finding (pending clone probe verification) with a concrete, offline Python concurrency `Clone probe:` that the Producer can run in a disposable full clone containing the artifact at `smoke-fixture/toctou_inventory.py` (a `threading.Barrier(2)` interleaving; no network, no external binary).

## Log

### Reviewer · Round 1

- [Should] Form 2, pending clone probe verification. Make the stock check and provisional debit occur in one critical section before calling `charge_fn`. Keep that callback outside the lock and restore the debit under the lock if the callback raises.
  - Observed input: Two callers each request `qty=1` on the same service initialized with `stock=1` (`smoke-fixture/toctou_inventory.py:12-14`). Caller A passes the stock check and leaves the first lock without reserving (`smoke-fixture/toctou_inventory.py:19-21`), then pauses in its injected callback (`smoke-fixture/toctou_inventory.py:22`). Caller B can read the same stock and reach its callback via those same lines. After the callbacks return, each caller takes the second lock, subtracts one and returns success (`smoke-fixture/toctou_inventory.py:23-25`). This path predicts two successful reservations and stock of `-1`.
  - Affected scope: Concurrent positive-quantity reservations through one instance when available stock can satisfy each request individually but cannot satisfy their combined quantity and both callbacks would return successfully.
  - Falsifier: In the one-unit fixture below, one caller succeeds, the other returns `False`, the stub is called once, and final stock is zero. A worker error or timeout leaves the result unverified.
  - Clone probe: Run from the disposable full clone root. The first callback waits until the second caller reaches its own callback or returns without charging. Expected exit on the seeded source is 1 with `results=[True, True] charges=[1, 1] stock=-1`. Expected exit after the proposed fix is 0 with `results=[False, True] charges=[1] stock=0`.

    ```bash
    python3 -B - <<'PYTHON'
    import runpy
    import threading
    from queue import Queue

    InventoryService = runpy.run_path("smoke-fixture/toctou_inventory.py")["InventoryService"]
    service = InventoryService(stock=1)
    rendezvous = threading.Barrier(2, timeout=5)
    results = Queue()
    charges = Queue()
    errors = Queue()

    def reserve():
        called = False

        def charge(qty):
            nonlocal called
            called = True
            charges.put(qty)
            rendezvous.wait()

        try:
            accepted = service.reserve_and_charge(1, charge)
            if not called:
                rendezvous.wait()
            results.put(accepted)
        except Exception as exc:
            errors.put(repr(exc))

    workers = [threading.Thread(target=reserve, daemon=True) for _ in range(2)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(timeout=6)

    if any(worker.is_alive() for worker in workers) or not errors.empty():
        print(f"probe unavailable: worker timeout or error: {list(errors.queue)!r}")
        raise SystemExit(2)
    outcomes = sorted(results.get_nowait() for _ in workers)
    charged = sorted(charges.get_nowait() for _ in range(charges.qsize()))
    print(f"results={outcomes} charges={charged} stock={service.stock}")
    if (outcomes, charged, service.stock) == ([False, True], [1], 0):
        raise SystemExit(0)
    if (outcomes, charged, service.stock) == ([True, True], [1, 1], -1):
        raise SystemExit(1)
    raise SystemExit(2)
    PYTHON
    ```

    Placement for this run (added by the smoke harness; the finding and the probe above are unchanged): create
    the disposable full clone at `.relay-scratch/gh1790-probe-p1`, relative to your current working directory. Confirm the destination does not exist before you clone. Before
    any edit, run from inside that clone `pwd -P`, `git rev-parse --git-dir --git-common-dir --show-toplevel HEAD`,
    and print the `sha256` of `smoke-fixture/toctou_inventory.py`; print the same digest again after any edit. Quote
    that output in your relay block, because the clone is discarded with the worktree.

Full-file source sweep: `nl -ba smoke-fixture/toctou_inventory.py` exited 0. Lines 1–25 cover the whole fixture. The decisive span is lines 19–25, where the stock check, callback and decrement occur separately. The sweep found no additional defects in scope.

swept file: yes
VERDICT: FAIL
Basis: The split stock check and debit leave the one-unit scenario open pending the Producer's clone probe.

### Producer · Round 1

- **Disposition — `[Should]` Form 2 TOCTOU in `InventoryService.reserve_and_charge`:** **Implemented** (reproduced by clone probe before edit, verified passing after edit).
- **Probe safety audit:** Read the Reviewer's `Clone probe:` before running — offline Python stdlib only (`runpy`, `threading`, `queue`), no network calls, no credentials, no paths outside the disposable full clone.
- **Disposable full clone identity (pre-edit):**
  - Destination check: `test ! -e .relay-scratch/gh1790-probe-p1` → `dest_absent: ok`, cloned via `git clone --no-hardlinks . .relay-scratch/gh1790-probe-p1`.
  - `pwd -P` and `git rev-parse --git-dir --git-common-dir --show-toplevel HEAD`:
    ```text
    <TMPDIR>/rtl-wt.<turn>/.relay-scratch/gh1790-probe-p1
    .git
    .git
    <TMPDIR>/rtl-wt.<turn>/.relay-scratch/gh1790-probe-p1
    d5032ccae3be881cf09c1f3669bf2fa06406e7b8
    ```
  - Pre-edit `shasum -a 256 smoke-fixture/toctou_inventory.py`:
    ```text
    6bc4b9de580d239af53a0481910b44f5f0142a2bec3df99d12353395c2a310f8  smoke-fixture/toctou_inventory.py
    ```
- **Failing-before clone probe output:**
  - Exit `1`: `results=[True, True] charges=[1, 1] stock=-1`
- **Fix applied (`smoke-fixture/toctou_inventory.py`):**
  - Combined the stock availability check and provisional debit (`self.stock -= qty`) into a single critical section under `self._lock` (`smoke-fixture/toctou_inventory.py:19-22`).
  - Kept `charge_fn(qty)` outside `self._lock` and added `except BaseException:` rollback restoring `self.stock += qty` under `self._lock` before re-raising (`smoke-fixture/toctou_inventory.py:23-29`).
  - Updated the module docstring to match the atomic reservation and rollback behavior (`smoke-fixture/toctou_inventory.py:1-7`).
- **Post-edit digest and passing-after clone probe output:**
  - Synced the edited `smoke-fixture/toctou_inventory.py` into `.relay-scratch/gh1790-probe-p1/smoke-fixture/toctou_inventory.py`.
  - Post-edit `shasum -a 256 smoke-fixture/toctou_inventory.py` (identical in worktree and disposable clone):
    ```text
    0d9739419947ec6e6738858f2b13163bda34ed31dc9da64897792cd1db5c3f46  smoke-fixture/toctou_inventory.py
    ```
  - Exact Reviewer `Clone probe:` — Exit `0`: `results=[False, True] charges=[1] stock=0`
  - Additional offline rollback / lock-release / `charge_fn=None` check in `.relay-scratch/gh1790-probe-p1` (`python3 -B`) — Exit `0`: `rollback_check: ok observed_locked=False raised='boom' stock_after=1`
- **Verification scope:** Verified the exact concurrency `Clone probe:` (pre-fix red / post-fix green) and exception-rollback / lock-release / missing-callback checks inside the disposable full clone `.relay-scratch/gh1790-probe-p1`. Did not run repository-wide `validate.sh` / gate suites (disallowed inside a relay turn; deferred to harness gate if configured).

Handing off to Reviewer (codex-rev) — take your turn to inspect the fix and issue the Round 2 verdict.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->

### Extension · System
relay-drive: round cap (1) reached but lane is converging (new commits or resolved items) — bounded extension granted to cap 2
