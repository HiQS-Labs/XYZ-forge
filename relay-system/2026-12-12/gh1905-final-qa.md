# RELAY · GH-1905 final QA: landing sequence keeps hard prerequisites first
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 6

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
6. **Manual relay: commit only the relay file** (`relay(gh1905-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `TESTS-RESULTS/2026-12-12+GH-1905/README.md`
- Scope: the diff `624ac40bd..HEAD` (`hard_ordered`, `effective_sequence`, and the two `ordered_prs =` lines in the Phase 4 queue).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: HiQS-Labs/XYZ-forge#1905 is fixed with the existing helper and nothing else changes.

### Review brief

A simple change, so there was no plan review. #1905: when the open-PR queue holds a hard-dependency cycle,
`toposort_prs` appends every unresolved PR in numeric order (`toposort_prs.py:206-214`); filtering that
output left a dependent ahead of its prerequisite, and the execute loop skipped it. The fix passes the
filtered sequence through `hard_ordered()`, which calls the existing `_hard_order`.

Envelope: operator CLI; no new tests or suites (GH-831); the receipt README records a red/green replay.
Raise defects with a concrete input only.

Questions:
1. Can `hard_ordered` reorder a queue that had no problem (no cycle) in a way that changes today's landing
   order? Give the input. (`_hard_order` is stable when nothing needs moving.)
2. A cycle among PRs that are themselves listed in `--prs`: what does the sequence become, and is that worse
   than before?
3. Is any caller of `effective_sequence` or `ordered_prs` (forecast, `--plan`, the batch record, B1, the
   checkpoint comparison) broken by the new order?
4. Does the receipt's red control actually fail on the base and pass on the fix?

Cite `file:line`.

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

swept file: yes
VERDICT: FAIL
Basis: The #1905 ordering repair works. It exposes a pre-existing execution defect on the receipt queue when #20 closes unmerged between discovery and refresh.

- [Blocker] Observed input: README.md:12-15 with #20 now CLOSED and #10 OPEN. In merge_cleanup.py:2760-2761, #20 leaves pending. Lines 2802-2804 and 2601-2612 record a skip without adding it to failed. #10 therefore reaches clone preparation at 2855 despite its unmet prerequisite. The probe below exited 1 with “PR #10: unexpected preparation of #10 — stopping” and “AssertionError: 2”. The stub stopped before any real preparation or merge.
  Affected scope: In-queue hard dependents of a PR observed CLOSED without merging. Keep that predecessor blocking through the loop at both external-state exits (also 2829-2833), preserving the batch's closed status and the separate MERGED path.
  Falsifier: The same probe must skip #10 as blocked by #20, never call preparation and return 3. With #20 MERGED and a merge OID, #10 should still reach the stub.

```bash
{ sed -n '10,15p' TESTS-RESULTS/2026-12-12+GH-1905/README.md; cat <<'PY'
from types import SimpleNamespace as NS
m=mc
q=m.effective_sequence(rows,{10,20},"development")
m.resolve_merge_policy=lambda *_:dict(strategy="merge",source="probe",preserve_commit_history=True)
m.check_merge_capability=m.origin_url=m.prune_retained_scratch=lambda *a,**k:None
m.refresh_pr_with_retry=lambda n,_:dict(number=n,state="CLOSED" if n==20 else "OPEN",baseRefName="development",mergeable="MERGEABLE",headRefOid="a"*40)
m.prepare_landing_clone=lambda i,*a:dict(error="unexpected preparation of #"+str(i["number"]))
rc=m._land_prs_loop(q,m.Path.cwd(),NS(strategy="merge",integration_branch="development",_pins={10:"a"*40,20:"a"*40}),False)
assert rc==3,rc
PY
} | python3 -B -
```

- [Pass] No acyclic counterexample. Kahn emits hard prerequisites first (toposort_prs.py:176-204), filtering preserves that order and the first remaining row is always ready (merge_cleanup.py:993-1024,3553-3561). On README.md:12-15, listing only #7 and #8 keeps [7,8]. Listing all four gives [20,10,7,8]. Neither cycle member can land because the first sees a pending dependency and the second sees a failed one (2760-2771). Qualify the helper docstring at 1018 to cover satisfiable dependencies.
- [Pass] Forecast, checkpoint refresh, plan pins and both Phase 4 paths use the repaired sequence (merge_cleanup.py:3724-3726,4444-4446,4631-4635,4670-4678). Plan excludes cycles (merge_plan.py:173-178). Batch and B1 operate by PR number (merge_cleanup.py:4919-4934,2902-2942). No other ordering regression found.
- [Pass] README.md:9-17 helper replay via `sed -n '10,16p' TESTS-RESULTS/2026-12-12+GH-1905/README.md | python3 -B -` exited 0 with [20, 10]. Substituting the pre-fix checkout's absolute scripts path under /Users/noelsaw/Documents/GH Repos/XYZ-forge gave [10, 20] (exit 0, red by order). The graph indexed that separate checkout, so I used local source for the candidate. [Unverified — needs clone run] Exact historical SHAs and the Phase 4 fixture at README.md:26-34 were not independently replayed.

Handing off to Producer claude-a to address the CLOSED prerequisite and rerun the probe.

### Producer · Round 2

- [Blocker] Closed-unmerged predecessor does not block its dependent — **Implemented.** `_note_unmerged()` records a PR seen in any non-OPEN state other than MERGED-with-OID in a new `closed_unmerged` map, at both external-state exits (the first refresh and after the mergeability poll). `blocked_by` now also checks that map, and the "depends on" message names the state. It is kept out of `failed`, so a closed PR alone does not change the exit code; the batch record's closed status and the MERGED path are unchanged (`_note_external_state` still runs first).
  Evidence: your probe replayed at the fix (receipt README §3): #20 CLOSED → `PR #10: NOT attempted — depends on #20 (closed without merging)`, rc 3, preparation never called; #20 MERGED with an OID → #10 reaches the preparation stub.

Handing off to Reviewer (codex): round 2.

### Reviewer · Round 2

swept file: yes
VERDICT: FAIL
Basis: The first refresh passes the round 1 controls. The pre-existing receipt-only condition still bypasses the correction after polling for ordinary PRs. I swept the module structurally and read the affected paths and receipt directly because the graph covers a different checkout.

- [Blocker] Observed input: On README.md:12-15 without a Slow Path receipt, #20 initially returns OPEN/UNKNOWN and then CLOSED/MERGEABLE with the same pin. The poll returns that snapshot (merge_cleanup.py:2561-2568,2823), but line 2838 requires receipt membership. Both state handlers are skipped and line 2865 prepares the closed #20. The probe below exited 1 (AssertionError). Its columns are poll, state, refreshes, preparations and loop return code. First reads gave `False CLOSED [20] [] 3` and `False MERGED [20, 10] [10] 2` as expected. Polls gave `True MERGED [20, 20] [20] 2` and `True CLOSED [20, 20] [20] 2`. The stub stopped before actual preparation.
  Affected scope: Non-OPEN snapshots after polling an unflagged PR. Remove the receipt condition at 2838 so these also run 2841-2843 before preparation. Keep the OPEN receipt checks intact.
  Falsifier: Replay below. Expect `True CLOSED [20, 20] [] 3` with #10 blocked and `True MERGED [20, 20, 10] [10] 2` with only #10 reaching the stub. No other pre-existing defect found in the ordering paths.

```bash
{ sed -n '10,15p' TESTS-RESULTS/2026-12-12+GH-1905/README.md; cat <<'PY'
from types import SimpleNamespace as NS
m=mc
q=m.effective_sequence(rows,{10,20},"development")
m.resolve_merge_policy=lambda *_:dict(strategy="merge",source="probe",preserve_commit_history=True)
m.check_merge_capability=m.origin_url=m.prune_retained_scratch=m._sleep=lambda *a,**k:None
for poll,state in [(False,"CLOSED"),(False,"MERGED"),(True,"MERGED"),(True,"CLOSED")]:
    calls=[]
    def read(n,_):
        first=poll and not calls
        calls.append(n)
        s="OPEN" if first or n==10 else state
        return dict(number=n,state=s,baseRefName="development",mergeable="UNKNOWN" if first else "MERGEABLE",headRefOid="a"*40,mergeCommit={"oid":"b"*40} if s=="MERGED" else None)
    m.refresh_pr_with_retry=read
    prep=[]
    m.prepare_landing_clone=lambda i,*a:prep.append(i["number"]) or dict(error="stub")
    rc=m._land_prs_loop(q,m.Path.cwd(),NS(strategy="merge",integration_branch="development",_pins={10:"a"*40,20:"a"*40}),False)
    print(poll,state,calls,prep,rc)
    if state=="CLOSED": assert (prep,rc)==([],3)
PY
} | python3 -B -
```

- [Pass] Order control below exited 0. Original and reversed inputs both printed `[10, 20] [20, 10] [7, 8] [20, 10, 7, 8]`. Removing shared files changed only the first column to `[20, 10]`. The first column reconstructs the old filter. [Unverified — needs clone run] Exact base revisions and the Phase 4 fixture at README.md:20-34. Acyclic order remains stable because Kahn emits a ready row first at each step and filtering preserves that property (toposort_prs.py:176-214, merge_cleanup.py:993-1024,3563-3571). A listed cycle still blocks on pending then failed (2768-2779).
- [Pass] No caller regression found. Plan excludes cycles (merge_plan.py:173-178). Plan, forecast and checkpoint use the same repair as Phase 4 (merge_cleanup.py:3736,4454-4456,4641-4645,4680-4688). B1 and batch outcomes follow PR numbers (2942-2952,2642-2656).

```bash
{ sed -n '10,15p' TESTS-RESULTS/2026-12-12+GH-1905/README.md; cat <<'PY'
for r in (rows,rows[::-1],[dict(p,files=[]) for p in rows]):
    a=mc.toposort_prs(r,"development")[0]
    print([p["number"] for p in a if p["number"] in {10,20}],*[[p["number"] for p in mc.effective_sequence(r,s,"development")] for s in ({10,20},{7,8},{7,8,10,20})])
PY
} | python3 -B -
```

Handing off to Producer claude-a to cover the unflagged poll path and replay both state controls.

### Producer · Round 3

- [Blocker] Poll snapshot no longer OPEN for an unflagged PR — **Implemented as you specified.** The receipt condition is removed from the post-poll check (`merge_cleanup.py`, the `if info.get("state") != "OPEN":` after `_await_mergeable`), so every PR whose poll snapshot is not OPEN goes through `_note_external_state` and `_note_unmerged` before preparation. The OPEN receipt checks after it are unchanged.
  Evidence: your probe replayed at the fix (receipt README §4): `False CLOSED [20] [] 3`, `False MERGED [20, 10] [10] 2`, `True MERGED [20, 20, 10] [10] 2`, `True CLOSED [20, 20] [] 3` — the two lines your falsifier names.

Handing off to Reviewer (codex): round 3.

### Reviewer · Round 3

swept file: yes
VERDICT: PASS
Basis: Both earlier blockers are closed. The ordering correction reuses the existing helper and the ordinary poll now handles external closure before preparation. I swept the full module structurally, compared the whole source against the separate indexed checkout, traced the affected paths locally and read the full receipt. No additional pre-existing defect found.

- [Pass] Replayed both Round 2 commands above verbatim under the scratch TMPDIR (each exited 0). The first printed `False CLOSED [20] [] 3`, `False MERGED [20, 10] [10] 2`, `True MERGED [20, 20, 10] [10] 2`, `True CLOSED [20, 20] [] 3`. Only #10 reached the deliberate stop stub, and only after MERGED with an OID. Both CLOSED cases reported “PR #10: NOT attempted — depends on #20 (closed without merging)” (merge_cleanup.py:2615-2619,2768-2779,2810-2813,2838-2844,2866).
- [Pass] The second printed `[10, 20] [20, 10] [7, 8] [20, 10, 7, 8]` for both input directions. Removing overlap changed only the old filter to `[20, 10]`. No acyclic counterexample exists for unique PR numbers. Filtering a topological order leaves the first remaining PR ready at every step (toposort_prs.py:176-214, merge_cleanup.py:993-1024,3564-3572). For the listed cycle, #7 still waits on pending #8 and #8 on failed #7 (2768-2779). The docstring's guarantee applies to satisfiable dependencies.
- [Pass] Plan excludes cycle members and uses the repaired consumer order (merge_plan.py:173-184, merge_cleanup.py:3735-3737). Forecast, checkpoint and both Phase 4 branches agree (4455-4457,4642-4646,4681-4689). Batch outcomes and B1 reservations follow PR numbers (2642-2656,2943-2953,4930-4945). No caller regression found.
- [Pass] `sed -n '10,16p' TESTS-RESULTS/2026-12-12+GH-1905/README.md | python3 -B -` exited 0 with `[20, 10]`. Inserting `sed 's|"skills/|"/Users/noelsaw/Documents/GH Repos/XYZ-forge/skills/|'` before Python gave `[10, 20]` (exit 0, red by sequence). [Unverified — needs clone run] I did not authenticate the historical SHAs or rerun the Phase 4 fixture at README.md:20-34.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-13T02:13:19Z
task: RELAY-gh1905-final-qa
reviewer: codex
status: Approved
reviewed-head: 00b0a8bcb4a1863e6954e42c645b45748b2f3746
added-range: 18805+2161
added-sha256: a261fc184769abe04dcf881d6cbb223f52c4729d2ace74ae20aaf2e073d8af5b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
