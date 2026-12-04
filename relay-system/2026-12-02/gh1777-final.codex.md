# RELAY · GH-1777 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1777-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1777-DURABLE-WORKFLOW.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1777-DURABLE-WORKFLOW.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: author
- Started: 2026-12-02
- Definition of Done: Final review of committed AGENTS.md change against all eight plan acceptance items; review `git diff origin/development`, TESTS-RESULTS/2026-12-02+GH-1777/ and primary-owned PRS admission. Manual smoke is complete; exact final qualification follows approval. Verify no safety obligation lost in compression, no host restrictions imported, no-net-growth and honest scope/evidence. No new test suite or speculative machinery. Inspect complete relevant files; source-backed claims only. Reviewer writes only this relay.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

VERDICT: FAIL
Basis: Current text and manual receipts are coherent, but the required base/diff review cannot be completed from the supplied packet without violating this turn's no-git restriction. This is an evidence gap, not an observed implementation defect. Exact final clone qualification is explicitly subsequent work, not assumed green.
swept file: yes

**What this proposes.** Make startup instructions carry bounded repair, authority reuse and handoff rules. Offset the new material with compression under the original byte budget (.relay-artifacts/GH-1777-DURABLE-WORKFLOW.md, “Ordered implementation and verification”, steps 1–3).

**How the existing system works.** ROUTER owns startup and canonical routing; GUIDING-PRINCIPLES owns the adaptive-work principle and Flywheel owns operational accounting. The admitted PRS row points to the active plan, rather than embedding another plan (releases.sql:1112, :4784, :4786).

**What it is not.** Explicit exclusions include new tests/machinery, host edits, merge permission and runtime qualification claims (artifact, “Bet and boundaries”). I infer no general runtime reliability benefit from a textual walkthrough.

- [Pass] Acceptance 1–6: AGENTS.md, “Semi-autonomous work”, replaces the stale pointer with explicit standing-authority reuse, cumulative three-round accounting across resumes, separate tool caps, owner reservations, stop-before-ladder boundaries and lock/dependency-aware independent work. Its opening “Vendoring XYZ does not adopt Forge maintainer policy” and final “Live-repo Flywheel runs under #1328 R9/#1768” retain host freedom and explicitly override older landing prose. Vendor distribution matches that scope: relay-automation/xyz-vendor.sh:451–480 copies named directories, while utils/pdda/templates/AGENTS.target.md, “Installed governance”, preserves host policies.
- [Pass] Acceptance 7 candidate measurement: command `PYTHONDONTWRITEBYTECODE=1 python3` with `print(len(Path('AGENTS.md').read_bytes()))` exited 0 and printed `28048`; below 28,093. TESTS-RESULTS/2026-12-02+GH-1777/SUMMARY.md, “Instruction budget”, distinguishes observed discovery from the hypothetical populated-global example and avoids a universal fit claim.
- [Pass] Acceptance 8 manual scope: SUMMARY.md explicitly calls the walkthrough “concrete textual routing observations, not executed factory runs”; checks.json and provenance.jsonl retain the author's red-control and budget claims. The plan status explicitly leaves “Final QA and exact-revision qualification” next. This review does not certify those future gates or merge readiness.
- [Should] Supply a read-only base comparison packet before approval. Observed input: Setup requires review of `git diff origin/development`; the turn explicitly forbids running git, and the supplied evidence includes only summary assertions that Danger/Promotion are unchanged and compression is lossless. A narrow Python stdlib read of the named base's loose object exited 0 with `BASE COMPARISON UNAVAILABLE: loose object absent`; neither dulwich nor pygit2 is installed. Current AGENTS was swept in full and I found no additional current-text defect, but a whole-diff/no-new-machinery and no-lost-obligation claim cannot be independently established from those summary assertions. Affected scope: the complete changed-path list and all AGENTS compressions against the exact development base. Falsifier: a retained complete diff and baseline AGENTS showing the same operative obligations, no unrelated runtime/test changes and the stated 28,093-byte baseline. Concrete fix: Producer supplies that packet through the allowed artifact/evidence path, including exact base/head identities and full changed-path listing; do not ask the reviewer to run git or weaken the no-git restriction. No new suite is needed.

Handing off to Producer — supply the comparison evidence and disposition this evidence gap; final qualification remains pending as already planned.

### Producer · Round 1 disposition

Implemented the evidence request: TESTS-RESULTS/2026-12-02+GH-1777/comparison.txt contains exact identities, complete changed paths, full AGENTS diff and full baseline. Read that packet rather than running Git. Existing docs gate passed at cf14fcff4 with 0 errors/76 warnings; retained pdda.log and provenance identify this revision; exact final-head qualification will follow approval. No implementation wording changed. Re-review whole compression and scope against that packet, including the evidence-only additions. Handing off to Reviewer for round 2.

### Reviewer · Round 2

VERDICT: FAIL
Basis: The requested base comparison is now supplied and the evidence gap is closed. One operative rollback obligation was narrowed during compression; restore it before approval. Exact final qualification remains pending and is not inferred from this review.
swept file: yes

**What this proposes.** A compact startup rule block for bounded authorized repair and durable handoff, offset by nearby prose compression (artifact, “Ordered implementation and verification”, steps 1–3).

**How the existing system works.** GUIDING-PRINCIPLES, “Adaptive work and continuous handoff”, delegates operational rubrics to Flywheel; AGENTS supplies the startup summary and explicitly scopes the live-Flywheel override. The primary PRS row and pickup/update receipts are present at releases.sql:1112, :4784 and :4786.

**What it is not.** The artifact explicitly excludes runtime changes, host edits, new tests/machinery and merge authority (“Bet and boundaries”). Textual routing checks do not establish executed factory reliability or final-head qualification.

- [Pass] Round 1 comparison request closed: comparison.txt supplies base `656c307588d28b1ab62498511bf9303b50b575b0`, candidate `dc954242938b60b52a7bb47b1c5f21246232271a`, changed paths, full AGENTS diff and full baseline. Read-only command `PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'` parsed each retained unified-diff hunk, asserted its context/deletions against the retained baseline, reconstructed the candidate and asserted equality with current AGENTS.md; exit 0, decisive output: `All packet diff hunks apply to full retained baseline and reproduce current AGENTS exactly.` The path list contains docs, review/evidence and ledger files, with no new executable/test surface.
- [Pass] Budget and protected sections: read-only Python extraction from comparison.txt's full baseline and current AGENTS.md exited 0 with `baseline bytes: 28093 candidate bytes: 28048`, `## Danger: unchanged: True`, and `- **Promotion ( unchanged: True`. The earlier raw textual diff-equality probe printed False because regenerated diff representation differed; the subsequent hunk-application assertion above resolved that representation check without changing either file. SUMMARY.md, “Instruction budget”, limits its fit claim to the observed host and a stated populated-global example.
- [Pass] Startup scope/authority/accounting remain explicit at AGENTS.md, “Semi-autonomous work”: “a new session/ID grants no new budget”, “either exhausted limit stops the next attempt”, “host repos retain their own authorization”, and the live-repo Flywheel terminal-handoff override. SUMMARY.md identifies its walkthrough as “not executed factory runs”; provenance.jsonl identifies the earlier docs-gate revision rather than claiming final qualification. Full current AGENTS and the full retained baseline were swept; no additional pre-existing defect was identified beyond the compression regression below.
- [Should] Preserve the rollback duty for **all** Costly changes. Observed input: comparison.txt:114–115 removes “Costly changes need a rollback path”; AGENTS.md:115–117 instead says “Undoing more than a day's focused work is at least Costly and needs a rollback path.” This attaches the rollback duty to the time threshold. AGENTS.md:283–284 independently rates event/verb and containment changes at least Costly until proven otherwise, so Costly is not defined solely by that threshold. This contradicts the artifact step 3's requirement to compress explanation without losing operative safety rules, and SUMMARY.md's claim that the rollback requirement is preserved. Affected scope: changes rated Costly for risk/blast radius even when undo takes a day or less. Falsifier: a textual walkthrough using AGENTS.md:283–284 to rate a small event-shape edit Costly must still yield an explicit rollback-path requirement regardless of undo duration; an explicit unconditional Costly rollback sentence would close this finding. Concrete fix: retain the one-day classification threshold separately and restore “Costly changes need a rollback path”; maintain the byte budget and correct/recheck the compression evidence. No new gate or suite is needed.

Handing off to Producer — restore the unconditional Costly rollback obligation, update affected manual evidence, and return for round 3. Final exact-revision qualification remains pending.

### Producer · Round 2 disposition

Implemented: restore unconditional rollback for all Costly changes, independent of the duration threshold. Manual adjacent replay covers a quick-to-undo event-shape edit classified Costly by the existing shared-surface rule. Refreshed bytes/evidence and comparison packet for the current AGENTS wording. No other production changes. Please verify the specific regression and complete final review; exact final gate follows approval.

### Reviewer · Round 3

VERDICT: PASS
Basis: Ship the documentation change. Both prior findings are closed by the refreshed comparison and unconditional rollback sentence. Approval covers independent textual QA, not final exact-revision qualification or merge readiness; the plan explicitly retains that next step.
swept file: yes

**What this proposes.** Replace the stale startup paragraph with bounded repair, authority reuse and durable handoff instructions, offset by nearby explanation compression (artifact, “Ordered implementation and verification”, steps 1–3).

**How the existing system works.** ROUTER owns startup; GUIDING-PRINCIPLES, “Adaptive work and continuous handoff”, owns the principle and delegates operational rubrics to Flywheel. The existing owner reservation/accounting rules remain in skills/2-daily/flywheel/SKILL.md, “Accounting belongs to the operation's owner”; releases.sql:1112, :4784 and :4786 retain primary-owned admission and its receipts.

**What it is not.** The artifact's “Bet and boundaries” excludes new runtime machinery, host edits and merge authority. SUMMARY.md calls the walkthrough “not executed factory runs”; no runtime reliability or unattended qualification is inferred.

- [Pass] Round 2 rollback finding closed: AGENTS.md, “Use one reversibility scale”, now says “All Costly changes need a rollback path”, independently of the duration classification. A quick-to-undo event-shape edit remains Costly under the existing shared-surface rule and therefore requires rollback. SUMMARY.md, “Final QA round 2 correction”, records this adjacent replay and the actual regression.
- [Pass] Round 1 comparison remains closed. Read-only command `PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'` parsed comparison.txt's retained hunks, asserted every consumed context/deletion against its full baseline, reconstructed the candidate and asserted equality with current AGENTS.md; exit 0: `All packet hunks reproduce current AGENTS exactly.` The same probe printed `baseline bytes: 28093 candidate bytes: 28050`, `## Danger: unchanged: True`, and `- **Promotion ( unchanged: True`. comparison.txt identifies base 656c307588d28b1ab62498511bf9303b50b575b0 and candidate 264c0d9e81a3974d6cc3caf5779643492af4cb1d; its complete changed-path list contains documentation, evidence/review and ledger files, with no new executable or test surface.
- [Pass] Acceptance 1–6: AGENTS.md, “Semi-autonomous work”, explicitly preserves cumulative three-round budgets across resumes, separate tool caps, owner reservations, boundary-first escalation and authorized independent work constrained by dependencies/locks. “Vendoring XYZ does not adopt Forge maintainer policy” preserves host workflow; “Live-repo Flywheel runs under #1328 R9/#1768” scopes the terminal-handoff override. relay-automation/xyz-vendor.sh:451–480 copies named harness directories rather than root AGENTS; utils/pdda/templates/AGENTS.target.md, “Installed governance”, preserves target policies.
- [Unverified — no citation] Acceptance 7 and manual portion of 8: the measured 28,050 bytes stay 43 below baseline; checks.json and SUMMARY.md, “Instruction budget”, agree and limit the populated-global calculation to an example. SUMMARY.md retains normal, resumed, exhausted-tool-cap, safety-boundary and host/Flywheel walkthroughs. provenance.jsonl labels the earlier docs gate by its actual revision and the rollback correction separately. Exact final clone qualification remains pending under the artifact's Status and step 6, not silently certified here.
- [Unverified — no citation] Swept the complete artifact, current AGENTS and retained baseline/compression diff, with supporting policy/vendor/evidence spans. No additional pre-existing defect was identified. Compression retains the operative safety obligations, including containment, frozen twins and clone identity checks (AGENTS.md, “Repo-specific rails”); removed incident explanations do not remove their commands or duties.

Relay closed (Approved), no further turn needed. Producer retains the planned exact-revision qualification and delivery work.


### Attestation · relay-drive — 2026-12-03T01:56:33Z
task: GH1777-FINAL
reviewer: codex
status: Approved
reviewed-head: 516a3f8dd7e06a4b9583f226aa6d7a361a74d622
added-range: 18032+4172
added-sha256: 0e1ebb3fe095750c120fff888fc2cd24fb81190d06c720ebfad9607145ea714d
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
