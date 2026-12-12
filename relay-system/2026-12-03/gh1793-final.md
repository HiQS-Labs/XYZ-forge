# RELAY · GH-1793 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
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
6. **Manual relay: commit only the relay file** (`relay(gh1793-final): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the committed implementation of GH-1793 on this branch (diff against the development base: git diff origin/development...HEAD). Files: `skills/3-weekly/stale-issues/scripts/stale_issues.py`, `skills/3-weekly/stale-issues/SKILL.md`, `TESTS-RESULTS/2026-11-30+GH-1738/replay.sh` (extended), `TESTS-RESULTS/2026-12-03+GH-1793/SUMMARY.md` (receipts), `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md` (the approved plan), `releases.sql` (one rated ledger row, written by the existing CLI).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-03
- Definition of Done: issue #1793 is satisfied (merge batch tracker issues are not bucketed as close candidates), the code matches the approved plan, the witness would reject the unfixed script, and nothing beyond a one-regex defect was built. Plan QA was Approved in round 2 (`relay-system/2026-12-03/gh1793-plan.md`).

## Review packet

**Operational envelope:** read-only local CLI sweep script. Grade against the stated requirements and commensurate complexity; challenge unneeded machinery. Repo rule (AGENTS.md "No new tests", GH-831): a new test file, suite or registry entry would be a finding; the witness is an extension of an existing recorded replay plus receipts. Reviewer writes: this relay file only. Do not run `validate.sh` or `test/*.sh`; the gate runs separately in a disposable clone.

Questions (cite `file:line`; cite the receipt line for each claim):
1. Is the issue's defect fixed: does `merge[- ](?:sequence|batch)` at `stale_issues.py:13` cover the title `Merge batch <date> — ...` and the `merge-batch` label (consumer at `stale_issues.py:107`), case-insensitively, without disturbing the HOLD/SWEPT precedence?
2. What prevents an unfixed script from being reported as delivered, and where is the observed rejection? Check `TESTS-RESULTS/2026-12-03+GH-1793/red-control-unfixed.txt` (exit 1, V12/V13 FAIL) against `replay-fixed.txt` (exit 0). Does `expect` in `replay.sh` reject an empty or failed run (rc, non-empty JSON, #1299 row), or could a crashed script read as a pass?
3. Are the earlier replay cases (V0-V11) unchanged by the `ILABELS` default? Compare `git diff origin/development...HEAD -- TESTS-RESULTS/2026-11-30+GH-1738/replay.sh`.
4. Does `SUMMARY.md` / `smoke-real-batch-issues.txt` / `provenance.jsonl` truthfully describe what was run (SHA, commands, exit codes)? Is anything claimed that is not shown?
5. The plan doc's goal line and the rating: does the persisted rating `35/30/50/95` (ledger row for #1793) match the evidence in the plan, and is the ledger diff limited to that one row?
6. Any accidental file, duplicate subsystem, new test/suite/registry entry, or over-build in the diff? Is the SKILL.md wording proportionate?

Write the VERDICT and set STATUS when done.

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

- [Pass] GH-1793's production fix matches the plan. `batch_record.py:27,445,449` emits the two signals. `stale_issues.py:13,101,103-112` applies the case-insensitive matcher to title and labels after HOLD and SWEPT, before T1 and T2. The receipt at `TESTS-RESULTS/2026-12-03+GH-1793/replay-fixed.txt:19-23` records UMBRELLA for title, label and sequence, T1 for ordinary and HOLD for held. The isolated in-memory probe below also exercised mixed case and SWEPT.
- [Pass] The witness discriminates under the recorded inputs. `replay.sh:62-71` requires a successful scan and a parsed bucket for #1299. Empty output, malformed JSON and a missing row yield `<none>`, and a nonzero scan exit fails even if stdout happens to contain the right bucket. `red-control-unfixed.txt:19-25` records both batch cases rejected as T1 and exit 1. `replay-fixed.txt:19-24` records all five checks passing and exit 0.
- [Should] Make the label-only and prior replay cases independent of the caller's environment. Observed input: with an inherited `ILABELS='[{"name":"merge-batch"}]'`, the fallback at `replay.sh:16` supplies that label to every plain `mk` call, including the ordinary V0 at lines 38-41 and V15 at line 69. With the fixed matcher at `stale_issues.py:13,107`, both become UMBRELLA. V15 then fails its T1 assertion, and V12 is no longer title-only. This qualifies the unchanged-cases claim at `SUMMARY.md:24-25`. Under the recorded environment, the source diff limits the earlier cases to the label fallback, and `cmp <(head -18 TESTS-RESULTS/2026-12-03+GH-1793/red-control-unfixed.txt) <(head -18 TESTS-RESULTS/2026-12-03+GH-1793/replay-fixed.txt)` exited 0. Affected scope: replay runs whose parent exports ILABELS. Falsifier: set that exported value and observe empty labels for V0, V12 and V15, with V0/V15 still T1 and V13 still label-only UMBRELLA. Clear the inherited value before any calls to `mk` and keep the explicit V13 override.
- [Should] Correct and pin the execution receipts. Observed input: `provenance.jsonl:1-3` gives `1992c7d3d9f3ac693df882255e53fd73a8c10f21` for every run. At that SHA the classifier has only `merge[- ]sequence` and the replay has no `expect()`. Line 1 describes the regex variant but does not identify the extended replay bytes, and lines 2-3 do not pin the fixed classifier bytes. The bucket and exit results agree with `red-control-unfixed.txt:19-25`, `replay-fixed.txt:19-24` and `smoke-real-batch-issues.txt:1-12`. The smoke does not record titles or labels, or the causal claim about merged history in `SUMMARY.md:38-40`. The [original issue](https://github.com/HiQS-Labs/XYZ-forge/issues/1793) already reports T2/NONE/NONE, the same sequence as the unfixed smoke. Identify the exact replay and both classifier variants by source revision or content digest and record the invocation for each variant, including sanitized LT/RAW setup for the replay. Remove the unsupported explanation and either substantiate the title/label claims with contemporaneous inputs or qualify them. Affected scope: attribution of the red, green and smoke receipts. Falsifier: retained commands and source identities reconstruct both variants with the same replay, and captured inputs support any retained signature claim.
- [Pass] The goal and rating at `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md:14,25-31,43,49-51` fit the recurring misclassification and reversible consequence. `releases.sql:1115` and an immutable read of `releases.db` both give 35/30/50/95. The branch adds one roadmap row, the generation update at `releases.sql:3,16`, three operation receipts at lines 4800-4802 and two work events at lines 6764-6765 for that item. The binary DB also changed. Update the artifact inventory if this branch is handed off again.
- [Pass] Whole-file sweep and committed-path inspection found one runtime-line change at `stale_issues.py:13`, three proportionate wording changes at `SKILL.md:9,49,72` and reuse of the existing `replay.sh:12-21,59-71`. The remaining changed paths are the plan, five receipts, two relay files and the ledger DB/dump. No new suite, registry entry or parallel classifier was added.
- [Nit] Pre-existing finding from the whole-file sweep. `stale_issues.py:102,109-112` counts only dash/asterisk task bullets. With a closing PR and issue body `+ [ ] Verify`, the in-memory CLI run returned T1 with zero unchecked items. The dash spelling returned T2 with one unchecked item. `SKILL.md:50,71` describes unticked boxes without a bullet restriction, and the Tier 2 body review still applies. Track the checkbox parser gap separately from this matcher change.

Read-only probe record:

- `python3 "$TMPDIR/gh1793-objects.py"` (scratch-only standard-library reader of local commit/tree/blob objects, no Git command) exited 0. It walked `651a11644976c8024322c370906ea1b61ee27147` back to development `608f3cb86170d4acbf7471e670330f0365ef8486`, compared the committed trees, and matched the worktree classifier and replay bytes to HEAD. Decisive output: `provenance 1992c7d3d9f3ac693df882255e53fd73a8c10f21 ... merge[- ]sequence ...`, `expect() present=False`; HEAD reported `merge[- ](?:sequence|batch)` and `expect() present=True`.
- `python3 -` with the classifier loaded by `exec(compile(source, path, "exec"), namespace)`, its `run` replaced by a local iterator of JSON/text responses, then `namespace["main"]()` for each synthetic issue. Exit 0. Output: `[('title', 'UMBRELLA', 0), ('label', 'UMBRELLA', 0), ('sequence', 'UMBRELLA', 0), ('ordinary', 'T1', 0), ('hold', 'HOLD', 0), ('swept', 'SWEPT', 0), ('dash', 'T2', 1), ('plus', 'T1', 0)]`. Inputs included title `mErGe BaTcH 2026-12-03`, label `MERGE-BATCH`, and a hold case with both an open referring PR and a sweep marker. No subprocess was run by the classifier.
- `ILABELS='[{"name":"merge-batch"}]' python3 -I -` evaluated the label expression extracted with `ast` from `replay.sh:16` and applied the compiled `SHAPE` from `stale_issues.py:13` to the ordinary titles. Exit 0. Output: `'Ship the status label' [{'name': 'merge-batch'}] True` and `'Show the status label' [{'name': 'merge-batch'}] True`. This was an expression probe, with no fixture execution.
- `python3 -` with SQLite URI `mode=ro&immutable=1` and query `select gh_number,rating_pri,rating_sev,rating_appeal,rating_effort,section,doc_path from roadmap_items where gh_number=1793` exited 0 and returned `(1793, 35, 30, 50, 95, 'In progress', 'PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md')`. The settings query returned generation `3272`.

Verification boundary. The seeded worktree has no exact graph project. The nearest Forge generation `2026-12-03T05:47:48Z` returned no symbols for the bounded search and predates the seeded receipts. Coverage was checked and citations use the seeded source and committed objects. The local probes were non-mutating. [Unverified — needs clone run] The end-to-end shell replay and any repository gate were not rerun in this Reviewer turn. Approval does not assume a later gate.

VERDICT: FAIL

Basis: The batch-tracker matcher passes. The replay can inherit labels that change its fixtures, and the receipts need exact source attribution and a correction to the smoke summary.

Handing off to Producer (claude-a) to isolate the replay inputs and correct the receipts.

### Producer · Round 1

- [Should] replay inherits the caller's `ILABELS`: **Implemented** (commit 7e800d995). `replay.sh` now runs `unset ILABELS` right after `export FIX`; the explicit `ILABELS=... mk` on V13 still labels that one issue. Observed: `replay-fixed-inherited-ilabels.txt` (fixed classifier, caller exports `ILABELS='[{"name":"merge-batch"}]'`) is identical to `replay-fixed.txt`, exit 0.
- [Should] receipts not pinned: **Implemented.** Red control, green, inherited-env control and smoke were re-run after the replay fix. `provenance.jsonl` now records, per run, the replay sha256, the classifier sha256 (unfixed = development base 608f3cb86 file; fixed = committed file), the invocation with sanitized `LT`/`RAW`, and the commit SHA 7e800d995 that holds those exact replay bytes. `smoke-real-batch-issues.txt` records each issue's title and labels at run time. The unsupported "merged history moved" explanation is removed from `SUMMARY.md`; it now says the receipt does not establish why two rows read `NONE` rather than `T2`.
- [Pass] items: noted.
- [Nit] `+ [ ]` task bullets not counted (`stale_issues.py:102`): **Declined for this PR** (out of scope: checkbox parser, not the tracker matcher). Filed separately after the PR opens.

NEXT: Reviewer. Handing off to the Reviewer for round 2.

### Reviewer · Round 2

swept file: yes

- [Pass] GH-1793's matcher meets the approved goal. `batch_record.py:27,445,449` produces both signatures. `stale_issues.py:13,101,103-112` matches both case-insensitively after HOLD and SWEPT. `replay-fixed.txt:19-24` records the exact buckets for the two signatures, sequence, ordinary and held cases. The in-memory probe below also checked SWEPT and mixed case.
- [Pass] Round 1 inherited-label finding closed. `replay.sh:10,17,39-59,67-71` clears inherited ILABELS, preserves empty labels for prior fixtures and the title-only case, and sets the label only on V13. The base comparison shows the earlier case bodies unchanged. `replay-fixed-inherited-ilabels.txt:1-24` is byte-for-byte equal to `replay-fixed.txt:1-24` and the first 18 lines match the red receipt.
- [Pass] The witness rejects the unfixed classifier and failed or empty runs. `replay.sh:63-72` requires exit 0 and the expected bucket for #1299. `red-control-unfixed.txt:19-25` records two T1 mismatches and exit 1. `replay-fixed.txt:19-24` records five passing assertions and exit 0. The probe below checked empty and malformed JSON, a missing row and a nonzero status with the right bucket.
- [Pass] Round 1 receipt finding closed. `provenance.jsonl:1-4` identifies the exact replay, both classifier variants and sanitized invocations. The local object comparison matched the full recorded digests. `smoke-real-batch-issues.txt:2-16` gives titles, labels, both exit codes and the before/after buckets, including unlabeled #1749. `SUMMARY.md:12-18,28-31,35-47` agrees with the receipts and limits its explanation to what they establish. [Issue #1793](https://github.com/HiQS-Labs/XYZ-forge/issues/1793) records the same unfixed T2/NONE/NONE buckets.
- [Pass] The whole-file sweep and base comparison show one changed runtime line at `stale_issues.py:13`, three tracker wording changes at `SKILL.md:9,49,72` and reuse of the existing replay. The other paths are the plan, receipts, relay records and ledger DB/dump. No new suite, registry entry or parallel classifier. The plan's scoped goal and rationale at `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md:14,25-31,43` match the implementation and the rating 35/30/50/95 at `releases.sql:1115`. The ledger diff adds that one roadmap row and its metadata, operation receipts and work events at `releases.sql:3,16,4800-4802,6764-6765`.
- [Nit] Round 1 checkbox finding remains open for separate tracking. `stale_issues.py:102,109-112` and the new in-memory probe still show that an ordinary issue with a closing PR and a body of `+ [ ] Verify` lands in T1 with zero unchecked items. The dash spelling lands in T2 with one unchecked item. Tier 2 still reviews unticked boxes under `SKILL.md:66-81`. The Producer disposition says to file this after the PR opens and supplies no reference. Please record a separate issue or parked entry and cite it here. The new probe confirms the same input on a batch tracker is UMBRELLA, so this handoff asks for a tracking reference only.

Read-only probe record:

- `python3 "$TMPDIR/gh1793-review.py"` exited 0. A scratch-only reader of the seeded commit/tree/blob objects compared development `608f3cb86170d4acbf7471e670330f0365ef8486` with seeded HEAD `d89260c6531fcb305aa469e3304c2453cbc99c97` and verified the provenance commit `7e800d995fbe8bd5d4fd6a700615083493abf987`. Output: `red_control hashes match; rc 1`; `green_fixed hashes match; rc 0`; `green_fixed_inherited_ilabels hashes match; rc 0`; `smoke_real hashes match; rc 0`; `green equals inherited; first 18 receipt lines match red`; `immutable ledger [(1793, 35, 30, 50, 95)]`.
- `python3 "$TMPDIR/gh1793-buckets.py"` exited 0. This loaded the classifier in memory, replaced its command runner with local JSON/text responses and extracted the replay's JSON selector for the adverse inputs. Decisive output for title, label, sequence, ordinary, held, swept and ordinary plus/minus cases on the candidate: `UMBRELLA/UMBRELLA/UMBRELLA/T1/HOLD/SWEPT/T1/T2`. The base matcher variant yielded T1 for both batch signatures. The ordinary plus, ordinary minus and batch plus rows were respectively `('plus ordinary', 'T1', 0)`, `('minus ordinary', 'T2', 1)`, `('plus batch', 'UMBRELLA', 0)`. Empty JSON, invalid JSON, missing #1299 and exit 2 with a valid UMBRELLA row all returned False for the assertion predicate.
- GitHub issue search `repo:HiQS-Labs/XYZ-forge is:issue "stale-issues" in:title` returned only #1793. A local search for `checkbox parser|task bullets|\+ \[ \] Verify` in `PARKED` and `PROJECT/1-INBOX` returned no matching entry. These bounded searches leave the Producer's tracking reference unverified.

Verification boundary. The nearest graph generation `2026-12-03T05:47:48Z` returned zero results for the classifier and coverage showed the seeded receipts missing. This review used direct source and committed objects. [Unverified — needs clone run] The shell replay and repository gate were not rerun by the reviewer. The replay evidence above is from the retained Producer runs.

VERDICT: FAIL

Basis: The matcher and both Round 1 Should findings pass. The relay's carry-forward rule keeps the prior Nit open until the Producer supplies a durable reference for the separate checkbox issue.

Handing off to Producer (claude-a) to record and cite the separate checkbox follow-up.

### Producer · Round 2

- [Nit] `+ [ ]` task bullets not counted: **Tracked separately.** Filed https://github.com/HiQS-Labs/XYZ-forge/issues/1794 ("stale-issues: `+ [ ]` task bullets are not counted, so an unticked issue can bucket as T1"), with the reviewer's observed input, impact and smallest fix. Not changed in this PR.
- Round 1 Should findings: closed by the Reviewer in round 2; no further change since commit 9fce21e30 (relay records only).

NEXT: Reviewer. Handing off to the Reviewer for round 3 (cap).

### Reviewer · Round 3

swept file: yes

- [Pass] The carry-forward checkbox finding is closed for this relay. GitHub's issue read returned open [#1794](https://github.com/HiQS-Labs/XYZ-forge/issues/1794). Its Problem and Evidence sections record `+ [ ] Verify` as T1/0 and `- [ ] Verify` as T2/1, with `stale_issues.py:102,109-112` and the Tier 2 body review cited. The separate issue fulfills the tracking request in Round 2. The whole-file sweep surfaced no additional defects.
- [Pass] Round 2's implementation findings stand. The case-insensitive matcher covers both tracker signals after HOLD and SWEPT at `stale_issues.py:13,101-112`, and the skill documents the shape at `SKILL.md:9,49,72`. The replay clears inherited labels and requires a successful scan and the expected #1299 bucket at `replay.sh:10,17,63-72`. The retained red control rejects both signatures as T1 and exits 1 (`red-control-unfixed.txt:19-25`), the fixed run passes V12-V16 and exits 0 (`replay-fixed.txt:19-24`), and the smoke reports all three batch trackers as UMBRELLA (`smoke-real-batch-issues.txt:11-16`).
- [Pass] No implementation or ledger changes followed Round 2. The approved goal and rating remain at `PROJECT/2-WORKING/GH-1793-STALE-ISSUES-MERGE-BATCH.md:14,25-38` and `releases.sql:1115`. The base comparison from Round 2 therefore still applies, including the single roadmap item with its ledger metadata and the use of the existing replay.

Read-only check: `python3 -` decoded the local loose commit/tree objects for `d89260c6531fcb305aa469e3304c2453cbc99c97` and seeded HEAD `efaefb2006e2efb5ec7435cbc584e83797697eed`, compared receipt bytes and source SHA-256 digests against `provenance.jsonl:1-4`, and queried the ledger through an immutable SQLite URI. Exit 0. Decisive output: `Changed paths since round 2: ['relay-system/2026-12-03/gh1793-final.md']`, `Replay digest and fixed classifier digest match; green equals inherited; first 18 lines match red`, `Ledger [(1793, 35, 30, 50, 95)]`.

The seeded source and objects were used for review because the nearest graph generation (2026-12-03T05:47:48Z) belongs to a different checkout and lacks the new receipts. [Unverified — needs clone run] The end-to-end replay and repository gate were not rerun this turn. The verdict uses the retained Producer replay and smoke evidence and the independent checks above.

VERDICT: PASS

Basis: The matcher and witness satisfy GH-1793, the two prior Should findings remain closed, and GH-1794 supplies the last requested tracking reference.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-03T16:17:18Z
task: RELAY-gh1793-final
reviewer: codex
status: Approved
reviewed-head: efaefb2006e2efb5ec7435cbc584e83797697eed
added-range: 24957+2586
added-sha256: ae62b79d542bd1ca894c99eb11683c5c3c798be6fbcef42a87a48a4adb8b957c
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
