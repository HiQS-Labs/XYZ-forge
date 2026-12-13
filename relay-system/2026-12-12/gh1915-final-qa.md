# RELAY · GH-1915 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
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
6. **Manual relay: commit only the relay file** (`relay(gh1915-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `skills/2-daily/merge-cleanup/SKILL.md`, `PROJECT/2-WORKING/GH-1915-MERGE-CLEANUP-PY39-POSTMERGE.md`, `TESTS-RESULTS/2026-12-12+GH-1915/README.md`
  The change is the diff from commit cd6d0df3d to HEAD: a new guard right after parse_args() in main() of the script, the corrected Prerequisites line in SKILL.md, the plan, and the evidence in the TESTS-RESULTS directory (README.md, probe-output.json, provenance.jsonl). Plan QA thread: relay-system/2026-12-12/gh1915-plan-qa.md (Approved round 1; two optional probe-wording nits adopted). Requirements: issue HiQS-Labs/XYZ-forge#1915 Acceptance.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: #1915 Acceptance: (1) under Python < 3.10 the script refuses before Phase 4/5 and before any remote write, dry-run and --execute alike, naming the interpreter and the PATH fix; (2) >= 3.10 unchanged; (3) covered by an existing suite or a recorded manual check, no new suite (GH-831).
- Operational envelope: a local operator CLI; one version comparison. Grade against stated requirements and commensurate complexity; no interpreter discovery, re-exec, flags, modules or tests are wanted.

## Review packet (author questions)
Evidence the author holds: red control (base `cd6d0df3d`, 3.9.6, `--scan-only`) enters PHASE 0 with no refusal; fixed script under 3.9 exits 2 with empty stdout and one stderr line naming the interpreter and `3.9.6`; same for `--execute --prs 999999999`; `--standalone` not refused by the new guard; 3.13 unchanged; `test/gh436-merge-cleanup.sh` 286 tests OK in a disposable clone. The final gate runs after approval, in a disposable push clone. Treat receipts as claims to check against the code, not as proof.
1. Does the implementation match the approved plan (placement after `parse_args()`, `--standalone` exemption, exit 2, message naming `sys.executable` and the version and the PATH fix)? Any other 3.9-fatal path before the guard?
2. Does each acceptance item hold? What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the observed rejection (cite `TESTS-RESULTS/2026-12-12+GH-1915/` rows)? Do the probes detect the failure (does row A really fail to refuse on base; do B/C really assert the diagnostic)?
3. Is the SKILL.md Prerequisites line accurate against the code and STANDALONE.md/README (any other doc that still says 3.9 for default mode)?
4. Is the change surgical and DRY: no new module, test, validate.sh entry or parallel writer? Does the diff contain accidental files (note `releases.db`/`releases.sql` carry the roadmap pickup row, and the plan doc, capture and relay threads are intentional)?
5. Is the persisted rating 70/72/50/88 still consistent with the evidence?
Give VERDICT (PASS/FAIL/PARKED), Basis, and the literal line `swept file: yes|no`.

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

Reviewed the complete script, skill, working plan and evidence README, plus the raw probe/provenance records. No additional blocking pre-existing defect was found in the reviewed files. This is source/manual-evidence approval, not a claim that the final gate has run.

- [Pass] The implementation follows the approved plan: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:4201-4209` places the version comparison immediately after parsing, returns 2 through existing `log_err`, exempts `--standalone`, and names `sys.executable`, the active version and the PATH remedy. It precedes check-closers, plan, policy/pin resolution and every later remote operation. The actual 3.9 probes below also demonstrate that imports and parser construction reach the guard without a 3.9 exception.
- [Pass] Independent narrow probe (no suite, fixture or Git command): after `export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"; mkdir -p "$TMPDIR"`, ran `/usr/bin/python3 -` with a Python harness calling `subprocess.run([sys.executable, str(Path('skills/2-daily/merge-cleanup/scripts/merge_cleanup.py').resolve()), '--primary', '/nonexistent-gh1915-review', *flags], capture_output=True, text=True)` for `flags=['--scan-only']` and `flags=['--execute','--prs','999999999']`. Harness asserted actual Python `(3,9)`, each return code 2, empty stdout, exactly one stderr line, and interpreter, `3.9.6`, and `first on PATH` in that line. Harness exit **0**; both child exits **2**; decisive stderr: `merge-cleanup: ERROR — merge-cleanup needs Python >= 3.10 (the post-merge reconcile fails on older versions, after the merge); this run is /Library/Developer/CommandLineTools/usr/bin/python3 3.9.6. Put a Python >= 3.10 python3 first on PATH (for example PATH="$HOME/.cache/xyz-forge-test-venv/bin:$PATH") and re-run. Only --standalone runs on 3.9.` No primary lookup or later mode ran.
- [Pass] Retained red/green evidence distinguishes the unfixed candidate: `TESTS-RESULTS/2026-12-12+GH-1915/README.md` rows A/B/C and `probe-output.json` named rows A/B/C show base stdout containing `PHASE 0` versus fixed empty stdout and the exact new diagnostic. The base cannot satisfy the B/C diagnostic assertions merely by exiting 2 for some unrelated reason. D records standalone continuing to its own `Python >= 3.9` prerequisites, E records help success, F records 3.13 reaching Phase 0. The comparison is false on >=3.10 and leaves the existing downstream flow intact (`merge_cleanup.py:4204`). `provenance.jsonl` final row records existing `test/gh436-merge-cleanup.sh`, exit 0, `Ran 286 tests in 362.050s, OK`; this is producer-recorded clone evidence, not a suite rerun by this reviewer. No later gate is assumed.
- [Pass] The prerequisite correction is consistent with `README.md:288`, `skills/2-daily/merge-cleanup/STANDALONE.md:27`, and `merge_cleanup.py:2044`. Search of the merge-cleanup directory found no remaining default-mode 3.9 prerequisite; the remaining 3.9 mentions describe standalone. The implementation adds no helper/module or parallel writer; manual evidence uses the existing GH-831 route. The source change is the minimal startup check described in the plan. The whole base-to-head changed-path inventory was not independently queried because this turn forbids Git; the packet explicitly declares ledger/intake/relay files intentional.
- [Pass] The retained 70/72/50/88 rationale remains proportionate (`PROJECT/2-WORKING/GH-1915-MERGE-CLEANUP-PY39-POSTMERGE.md`, “Rating”): stopped reconciliation after an irreversible merge, known recovery, one reported incident, neutral appeal, and a very small fix. No evidence here warrants changing those values.
- [Nit, optional] `TESTS-RESULTS/2026-12-12+GH-1915/provenance.jsonl:1` labels red-control A with candidate `commit: 14c3f5d70639`, while README row A explicitly identifies tested base `cd6d0df3d`. Prefer recording the actual tested base in that row (or separate candidate/tested revision fields). The README and raw Phase 0 output already disambiguate the red control, so this metadata clarification does not block this bounded fix.

**VERDICT: PASS**

**Basis:** The early guard meets the default-mode refusal requirement in both dry-run and execute, and independent actual-3.9 probes corroborate the retained evidence. Standalone keeps its established exception and >=3.10 skips the new branch. No blocking findings; final delivery/gate evidence remains the owning workflow's responsibility.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-12T23:51:35Z
task: RELAY-gh1915-final-qa
reviewer: codex
status: Approved
reviewed-head: f0e77f57ba42286b8c5e388aff7e6b846cb2e4ac
added-range: 11387+4568
added-sha256: 2cc17f0b34b51738be68e2f1ea8426742aca9fec87e19400e305d39115f11b21
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
