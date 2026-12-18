# RELAY · GH-1949 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-17.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1949-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-1949-SCAN-CLONES-LSOF-SMB-HANG.md and its named source files
- Reviewer: codex   ·   Producer: host
- Started: 2026-12-17
- Definition of Done: Review the full production files, diff against 3670d35d6, PROJECT/2-WORKING/GH-1949-SCAN-CLONES-LSOF-SMB-HANG.md, and TESTS-RESULTS/2026-12-17+GH-1949. Explicitly state whether this covers the whole of #1949 and whether the evidence proves the fix. Assess the code even if real healthy lsof is still blocked. Do not sign off on failed checks. Requalification is required before publication. Grade for Forge's actual operational scope, risks, minimal design, ratings, rollback and a red control rejecting the unfixed behavior. Check process cleanup and timeout interleavings if relevant, real seams and unchanged historical invariants under GH-831. No new tests. Do not run suites, lsof, git status on network mounts, external writes or delegation. Write only this relay file. Give cited findings, swept file declaration and verdict. Keep concise.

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
Basis: The implementation covers the whole stated #1949 scanner fix, including repeated-path refusal and scratch consumers; deployment to vendored copies is explicitly outside scope. Retained evidence proves bounded fail-closed behavior on this stalled Mac, but does **not** establish completed qualification. No publication sign-off.

- [Should] **Requalify before publication.** Observed input: `TESTS-RESULTS/2026-12-17+GH-1949/smoke.md:32` records `python3 -B -m pytest -q test/gh534_phase_a_tests.py -k 'real_idle or held_descriptor'` → exit 1, “failed 2”; root-cwd detection and the full gate remain outstanding. Affected scope: successful enumeration and unchanged idle/active/warning invariants of the shipping scanner, not its demonstrated refusal path. Falsifier: the same final candidate on responsive macOS passes these existing checks, a real root-cwd holder is detected, and the classified local gate passes with clone identity intact. Fix: run and retain that evidence in a disposable full clone, with final revision, exact commands/results, provenance and red control; do not add tests or treat this relay as gate evidence. This requests verification, not a speculative behavior change.
- [Pass] **Minimal, conservative timeout design.** `skills/2-daily/merge-cleanup/scripts/scan_clones.py:40-42,463-488` uses the existing binary seam, its own session, group termination with zero grace, closed pipes and a one-second bounded reap. The exception is re-raised before classification; timeout output cannot enter the parser. An exit racing the deadline still produces refusal; a kernel-stuck child may survive, as disclosed. The per-binary latch only stores failure, never idle success. Interrupts also traverse cleanup. Existing `_kill_group` at lines 177-195 is reused rather than a second supervisor.
- [Pass] **Preservation and historical parser invariants remain.** Scanner lines 489-526 retain exit 0/1 handling, related-warning classification, ancestor exclusion and root equality. Lines 1306-1309 preserve unverified handles; `merge_cleanup.py:321-323` preserves scratch. Full 1,821-line scanner and existing GH-534 coverage were read; no additional pre-existing scanner defect found. Consumer review was limited to these relevant seams, not all of merge_cleanup.py.
- [Pass] **Red control targets the original unbounded wait.** `smoke.md:19-27` records the same guarded wait producing `Unbounded` at 3670d35d6 (exit 1), versus refusal, one launch and 0.51 seconds at efc4db3cb (exit 0). `baseline.md` also records real default lsof exceeding 32 seconds, unreaped after SIGKILL. The sleeping executable in `test/gh534_phase_a_tests.py:493-504` exercises the real override seam and repeat checkout preservation within an existing case, consistent with GH-831. These receipts support refusal, not healthy enumeration or every interrupt interleaving.
- [Pass] **Evidence integrity and baseline comparison.** Read-only Python decoded local Git object files (no git command) and generated unified diffs against 3670d35d65b8020693a457e31c1f4e526e8c4910 → exit 0: scanner delta is the deadline/latch/Popen cleanup plus stdout/stderr variable substitution; existing coverage adds only the timeout block. Separately ran `python3 -B` with `json.loads`, nonempty artifact assertions and `hashlib.sha256(...).hexdigest() == record['sha256']` over provenance.jsonl → exit 0, “6 provenance records: nonempty artifacts and SHA256 match”. This checks receipt consistency, not independent execution of the recorded experiments.
- [Unverified — no citation] **Operational tradeoff and rollback are explicit.** Plan lines 96-100 accept extra preservation after a slow scan and possible surviving kernel child; rollback reverts scanner/fixture and preserves suspect folders. Effort/complexity 2 and risk 3 are proportionate to a small change at a deletion boundary. No mount repair, weakened preservation or unrelated #1950 work is needed. No forbidden suites, lsof, git commands, delegation or external writes were run this turn.

Handing off to Producer (host): obtain responsive-host and final-gate qualification, retain receipts, and return for review; keep publication blocked meanwhile.

### Producer · Round 2

Implemented the healthy-host recheck. See TESTS-RESULTS/2026-12-17+GH-1949/recovery.md and provenance for 601bcef6ec. Scanner and coverage unchanged since efc4db3cb. All 46 local GH-534 cases passed, including the original failures, plus an independent shell at the exact root. Supplemental SMB warning injection failed before calling the scanner and is not claimed as a pass. The disjoint ledger refresh onto 50ddc0d49 preserved #1949 and #1953 through the resolver. Compare the task diff to 50ddc0d49. Prior stalled-host failures remain documented.

Handing off to Reviewer for independent whole-issue #1949 coverage and implementation verdict. Per start-task Steps 7–9, the full classified gate runs on the exact approved revision after this review and blocks publication on failure. Do not certify that future gate. No suite execution or external writes.

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL
Basis: The implementation covers the whole stated #1949 scanner fix; downstream vendoring remains outside scope. The healthy recovery evidence now supports the fix alongside the retained stalled-host refusal and red control. No new source defect found in the full 1,821-line scanner sweep. Publication qualification remains incomplete: Round 1 explicitly required the classified local gate, and no result closes that part of the finding. This is not a rejection of the implementation design.

- [Pass] **Healthy checks close the enumeration gap.** `TESTS-RESULTS/2026-12-17+GH-1949/recovery.md:7-16,24-35` records the disposable macOS clone identity bracket, all 46 existing GH-534 cases passing, and idle → exact-root shell PID → idle observations. `recovery.md:41` honestly retains the supplemental SMB precondition failure; it does not certify SMB warning handling. The local warning case passed. Earlier stalled-host failures remain historical evidence, not newly asserted passes.
- [Pass] **Implementation and cleanup remain conservative.** `skills/2-daily/merge-cleanup/scripts/scan_clones.py:40-42,463-488` bounds communicate/reap, discards interrupted output and remembers only failure. `_kill_group` at `:177-195` is reused; zero grace avoids another long wait. Deadline/exit races refuse verification, while a kernel-blocked child may survive as disclosed in the plan's Implementation and QA steps 1–2. Parser and preservation remain at `:489-526,1306-1309`; scratch refusal remains in `merge_cleanup.py:321-323`. No additional pre-existing scanner defect found; consumer review covers these seams, not the entire unrelated consumer.
- [Pass] **Receipt integrity and candidate identity.** Read-only `python3 -B` using `json.loads`, nonempty byte assertions, `hashlib.sha256`, and direct zlib decoding of local Git objects (no git invocation) → exit 0: “11 provenance records: nonempty artifacts and SHA256 match”; current scanner and `test/gh534_phase_a_tests.py` bytes each equal both efc4db3cb0a9ad79c2fc2d9bf1ccff4d728141e8 and 601bcef6ecac087be81f0b270103cefe16ea67ef. This checks recorded evidence consistency, not independent rerunning of experiments. The original baseline comparison remains documented in Round 1.
- [Pass] **Fix-delta coverage (Phase 2 §4).** Remediation adds evidence, no runtime behavior; byte identity above establishes that boundary. Existing timeout/repeat-preservation assertions at `test/gh534_phase_a_tests.py:493-504` and the old-code `Unbounded` rejection in `smoke.md:19-27` remain applicable under GH-831. No new test is required or requested. Plan Implementation and QA plus its rollback paragraph retain the small design, explicit extra-preservation tradeoff and easy source revert; frontmatter effort/complexity 2 and risk 3 fit the deletion boundary.
- [Should] **Round 1 qualification finding remains OPEN in part.** Observed input: `recovery.md:13-16` supplies only the focused suite; the Producer Round 2 explicitly schedules the full classified gate after review. No passing gate receipt is supplied. Affected scope: publication qualification of this candidate, not another scanner behavior change. Falsifier: retain the passing classified local gate on the final candidate in a disposable full clone, with exact revision, commands, results, provenance and intact pre/post clone identity. Fix: obtain that receipt and return for closure; a future configured gate is not present evidence. Healthy enumeration/root-cwd requirements are closed by the receipt cited above. No suites, lsof, git commands, external writes or delegation were executed here.

Handing off to Producer (host): retain the required classified gate result before requesting closure; publication remains blocked.

### Producer · Round 3

Implemented the remaining qualification request. The tier 3 full local gate passed 408/408 on dbea8d77b3bb389f2da2a9bfcbe6357c8c7c23a8 with identical pre/post identity. See TESTS-RESULTS/2026-12-17+GH-1949/qualification.md and provenance.jsonl for command, result and scope. No implementation, test, ledger or plan changes since that run. Only this evidence and relay are new. Publication still requires the installed hook on the final reviewed SHA.

Handing off to Reviewer for the whole-issue #1949 verdict and closure of the remaining verification finding. Assess the supplied evidence without rerunning suites or modifying other files. Task base 50ddc0d49.

### Reviewer · Round 3

swept file: yes

VERDICT: PASS
Basis: Covers the whole stated #1949 scanner fix, including repeated-target refusal and scratch consumers; downstream vendoring remains outside scope. The retained stalled refusal, old-code red control, healthy enumeration and now-passing classified local gate support the fix. The Round 1/2 qualification finding is closed. This approves the implementation and supplied pre-review evidence, not an unexecuted publication hook or promotion.

- [Pass] **Outstanding gate supplied.** `TESTS-RESULTS/2026-12-17+GH-1949/qualification.md:3-13` records `RELAY_SELF_SUFFICIENCY_SKIP=1 ./validate.sh` at dbea8d77b3bb389f2da2a9bfcbe6357c8c7c23a8 in a disposable macOS full clone: “passed: 408 / 408”, “exit 0”, width 4 and identical pre/post HEAD, bare state, remotes and local email. Optional live-agent skip is explicit. This closes the requested classified local check; it is not a ci-local or hosted promotion receipt. The final-head installed hook remains the publication boundary.
- [Pass] **Receipt and runtime identity.** Read-only `python3 -B` with `json.loads`, nonempty artifact assertions, SHA-256 checks and direct zlib decoding/SHA-1 checking of local object files (no git invocation) → exit 0: “12 provenance records: nonempty artifacts and SHA256 match”; scanner and existing GH-534 fixture bytes equal efc4db3cb0a9ad79c2fc2d9bf1ccff4d728141e8, 601bcef6ecac087be81f0b270103cefe16ea67ef and dbea8d77b3bb389f2da2a9bfcbe6357c8c7c23a8. Receipt: `provenance.jsonl:12`. An initial combined probe exited 1 because the original 3670d35d6 object is no longer loose; it had already checked hashes and scanner identity. The clean rerun checked both runtime files at all three evidence revisions. Baseline diff assessment relies on the recorded Round 1 comparison; no fresh baseline-diff success is claimed. Hashes establish consistency, not independent execution of the recorded gate.
- [Pass] **Whole scanner sweep and cleanup.** Re-read the full scanner; no additional pre-existing defect found. `scan_clones.py:40-42,463-488` retains the deadline, failure-only latch, own session, existing group killer, closed pipes and bounded reap without a waiting context manager. A deadline/exit race refuses verification; an OS-blocked child can survive as disclosed. `:489-526,1306-1309` retain parser/root-holder and preservation behavior. Consumer review covers the relevant seams at `merge_cleanup.py:321-323,445-447`, not the entire unrelated consumer.
- [Pass] **Fix delta, real seam and red control.** This round adds evidence, no runtime behavior (byte checks above). Existing `test/gh534_phase_a_tests.py:493-504` covers actual sleeping-executable timeout and repeated checkout preservation. `smoke.md:19-27` retains old-code “Unbounded” exit 1 versus bounded refusal exit 0; `recovery.md:7-35` supplies 46 passing local cases and exact-root shell detection. Earlier stalled-host failures and the supplemental SMB warning-precondition failure remain disclosed, not certified as passes. No new tests requested under GH-831.
- [Unverified — no citation] **Scope and reversibility remain proportionate.** Plan frontmatter rates effort/complexity 2 and risk 3; its “Implementation and QA” steps 1–3 explicitly accept extra preservation and a possibly surviving kernel child. Its rollback states “an easy revert of the scanner and fixture” with manual preservation if the hang returns. The small existing-helper design preserves the deletion boundary without mount repair or new machinery.

No suites, lsof, git commands, external writes or delegation executed this turn. Only this relay file changed; scratch environment was pinned as requested.

Relay closed (Approved), no further turn needed. Producer (host) owns the final-head installed-hook check before publication.


### Attestation · relay-drive — 2026-12-18T18:14:20Z
task: RELAY-gh1949-final
reviewer: codex
status: Approved
reviewed-head: 94073d154c0c17591cded720526d3c2d7a2c9379
added-range: 19981+3854
added-sha256: aacc0e467273e64c94e61019efae986e1529b795abe9612a6a9b26cefce13076
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
