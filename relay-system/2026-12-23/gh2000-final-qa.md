# RELAY · GH-2000 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-23.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh-2000-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: skills/3-weekly/radar/SKILL.md (diff against c8531ce5c), with TESTS-RESULTS/2026-12-23+GH-2000/SUMMARY.md
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-23
- Definition of Done: Final QA of the committed change for issue #2000 against the approved plan PROJECT/2-WORKING/GH-2000-RADAR-TEST-GROWTH.md. Read-only git such as `git diff c8531ce5c -- skills` is fine. Issue #2000 acceptance, answer each one by number: (1) in a repo with no suite registry and a discovering runner, E4 shows a labelled test-file count at two SHAs, the per-day rate and the scope counted, and reads `unavailable` only when neither count is possible; (2) the file count cannot by itself, or with another trigger, produce a pause proposal; (3) the report classifies failed CI runs by cause, includes failures later rescued by a re-run, and states how many were inspected, unknown and real problems; (4) one DRY line: a measured sign labelled as a lead, or `not measured`, with the audit-skill pointer; (5) a redacted manual run against a real repo under TESTS-RESULTS/. Also check: any sentence elsewhere in SKILL.md that now contradicts the new block; that E1-E3, E5-E8, the registry-backed E4, SOP precedence, write rules and sinks are unchanged; that the receipt's sums add up (24 = 5+12+6+0+0+1; 414 = 280+113+21) and its claims do not exceed its evidence; that ledger rating 45/30/50/80 matches the plan; and that no test, script or registry entry was added (GH-831). If all five acceptance items are met, say explicitly whether the change covers the whole of #2000. Operational envelope: a prose-only advisory skill read by an agent, where the operator decides everything. Grade against stated requirements and commensurate complexity. The consumer repo is private, so its identifiers are withheld on purpose; do not ask for them, and do not name it. Limit writes to this thread. No suites or external actions.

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

VERDICT: PASS
Basis: The advisory prose and redacted manual acceptance receipt satisfy the five numbered requirements within the stated operator-decides envelope. This covers the whole of #2000's planned feature scope, not delivery/push readiness. No blocking defect or pre-existing defect found in the full skill sweep.
swept file: yes

- [Pass] (1) `skills/3-weekly/radar/SKILL.md:492–502,533–545` requires labelled file counts at both boundary SHAs, scope and daily rate, with a discovering-runner route rather than missing-registry unavailability. `SUMMARY.md:21–24` records scoped 297 → 334, 2.64/day, plus the separate CI root. Consumer identifiers/SHAs are intentionally redacted (`SUMMARY.md:3–6`); no request to disclose them.
- [Pass] (2) `SKILL.md:529–545` explicitly excludes these lines from triggers, targets, declaration and persistence. The count remains `report only` alone, beside another trigger and during a freeze. Adopted SOP precedence, including an SOP explicitly choosing file counts, follows the approved plan; `SUMMARY.md:62–69` walks all four cases. Registry E4 retains its threshold (`SKILL.md:492`), with a positive control at `SUMMARY.md:59–60`.
- [Pass] (3) `SKILL.md:546–568` includes failed runs and rescued attempts, annotations before unknown, a newest-25 inspection bound, cause definitions, and inspected/uninspected/real/unknown reporting. `SUMMARY.md:26–45` records 24 inspected including three rescued successes, 5 real and 1 unknown. The receipt is a manual observation, not independently replayed private-service evidence.
- [Pass] (4) `SKILL.md:569–576` compares new Python files with helper names present in at least three start-state files, labels matches leads, and supplies both audit pointers; other languages read `not measured`. `SUMMARY.md:47–51,57` exercises both routes without claiming shared names prove duplicate coverage.
- [Pass] (5) `SUMMARY.md:3–6,19–60` identifies a real, redacted consumer run and Forge adjacent-path run, explicitly limited to Step 2c. Receipt arithmetic is consistent: 24 = 5+12+6+0+0+1 and 414 = 280+113+21. Both retained artifact hashes and byte counts match `provenance.jsonl`.
- [Pass] Whole-file consistency: the current E1–E3/E5–E8 definitions (`SKILL.md:489–496`), SOP selection (`465–483,583–608`), report consumer (`701`), degradation row (`999`) and confirmation/sink rules (`Step 5`, `Guardrails`) remain coherent with report-only health. No contradictory instruction found. The ledger row in `releases.sql:1203` stores 45/30/50/80, matching the plan's Rating paragraph.
- [Unverified — history comparison prohibited] The live instruction forbids all git use, so I did not independently compare the base diff or certify that no test/script/registry entry was added, nor byte-for-byte unchanged historical sections. `SUMMARY.md:74` records the producer's no-additions assertion. This is a review limitation, not an observed defect in the prose.
- [Unverified — needs clone run] No suite was run in this worktree. `gh779.log` records 20 pass/0 fail with a negative control and its provenance records exit 0; that is retained producer evidence, not a reviewer rerun. No later gate is assumed.

Reviewer probe: `python3` read the literal default-name regex from the skill and ran `subprocess.run(['grep','-cE', pattern], input='tests/test_example.py\ntests/example_test.py\n', text=True, capture_output=True)`; grep exit 0, output `2`. The same read-only Python probe checked each provenance file's byte length and SHA-256 and summed the two tables; outer exit 0, decisive output `SUMMARY.md bytes/hash match: True`, `gh779.log bytes/hash match: True`, `sums: 24 414`. No source, artifact or fixture was executed or modified.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-24T04:28:10Z
task: RELAY-gh2000-final-qa
reviewer: codex
status: Approved
reviewed-head: d2d9d756dfb22f0e197ea2f7187532d56c5f2e48
added-range: 11227+3833
added-sha256: ab3fbab76c92944be18ecb87111e08f054e98802a034df79c29be3cfd7e53b8e
gate-run: undeclared
### Producer · Round 2

Reopened after approval, because the PR's two bot reviews raised three valid points and the text changed. Review only the
delta: `git diff 04d3eef6 HEAD -- skills PROJECT TESTS-RESULTS`.

- Untrusted config values reached a shell line. **Implemented** in the Growth bullet; DRY now says it reuses the same
  checked roots, names and exclusions.
- Paths the runner skips were still counted. **Implemented**, at both SHAs.
- A re-run of a successful run was counted as a hidden failure. **Implemented**: `attempt` > 1 is a candidate, and it is
  taken only if an earlier attempt failed. The command was run on real runs (see `SUMMARY.md`, last section).

Question: is each fix complete, consistent with the plan document, and no broader than the finding?

Handing off to Reviewer (codex).

### Reviewer · Round 2

VERDICT: FAIL
Basis: The three prose fixes are scoped and consistent with the plan, but the amended evidence has a stale provenance record and lacks the remediation red controls explicitly required by this relay. No additional pre-existing defect found in the full skill sweep.
swept file: yes

- [Should] R2-1 — Refresh provenance after the receipt amendment. Observed input: `TESTS-RESULTS/2026-12-23+GH-2000/provenance.jsonl:1` records SUMMARY.md as 4349 bytes / `e933ac993e9f1ff6d7429001c65dd5c27c26e7fb5d04ec55b33162e6885a6c4a`, but the current amended file is 4886 bytes / `646af3ec05a603a49b12b8e301da7def4cfbf15d65e1f204978e8e3a3fe8cae5`. Affected scope: the evidence amendment at `SUMMARY.md:76–83`, not the historical gh779 result. Falsifier: recomputing byte length and SHA-256 matches a record identifying the current receipt. Fix: retain truthful provenance for the final amended evidence, recomputed after all additions. Read-only probe command: `python3 -c 'from pathlib import Path; import hashlib; b=Path("TESTS-RESULTS/2026-12-23+GH-2000/SUMMARY.md").read_bytes(); print(len(b),hashlib.sha256(b).hexdigest())'`; equivalent in-memory provenance comparison executed, exit 0, decisive output `SUMMARY.md recorded_bytes=4349 actual_bytes=4886 match=False`; `gh779.log` remains 906 bytes with matching digest.
- [Blocker] R2-2 — Supply the three missing remediation red controls, without adding tests or scripts. Observed input: `SUMMARY.md:81–83` exercises only earlier-failed reruns and a plain root with **no exclusion**. `gh779.log` covers signal 9 and Step 2b, not these new rules. This contradicts the required evidence in `skills/2-daily/review-code-xyz/SKILL.md:270–296` (manual red controls for each new remediation behavior, required at this non-executing review boundary). Affected scope: only the three new decisions in `SKILL.md:538–541,552–554,578–579`: skipped paths, config safety, and successful-only reruns. Falsifier: a retained manual check for each decision that rejects the old wording and passes the corrected wording. Fix: record small, redacted paper/manual before-and-after cases under the existing TESTS-RESULTS receipt: (a) a named ignored subtree contributes zero at both SHAs and is excluded from DRY; (b) a config root containing shell syntax is rejected as `not measured`, and a normal root is accepted; (c) an attempt-2 success whose earlier attempt succeeded contributes zero failed runs, while an earlier-failed success contributes one. Quote the inputs, old/new decisions, command/exit if a command is used, and the deliberate reversal that makes the check fail. These are prose decision checks; no new suite, executable fixture, external query or broad implementation is requested.

Surface Checks Triggered: review-code-xyz Phase 2 §4 applied to all three remediation decisions; missing red-control evidence is R2-2. The real-consumer positive checks do not distinguish the old and new rules on exclusions or successful-only reruns.

- [Pass] Acceptance (1), text: `SKILL.md:492,499–502,533–545` requires boundary counts, SHAs, rate and scope, retains the discovering-runner route, and explicitly degrades unsafe config to `not measured` rather than inventing a count. `SUMMARY.md:21–24` retains the real-consumer measurement. Exclusion/config boundary evidence remains open under R2-2.
- [Pass] Acceptance (2): `SKILL.md:529–531,544–548` excludes health lines from declaration and persistence; the adopted SOP exception remains explicit. `SUMMARY.md:62–69` covers all four declaration cases.
- [Pass] Acceptance (3), text: `SKILL.md:550–574` includes earlier-failed attempts, excludes all-successful reruns, and requires cause/inspection totals. `SUMMARY.md:26–45,81–82` records 24 inspected, 5 real, 1 unknown, including three rescued runs. The successful-only negative control remains open under R2-2.
- [Pass] Acceptance (4): `SKILL.md:575–583` reuses Growth's checked scope, compares start-state helper names, labels repetition a lead, and retains both audit pointers and `not measured` for other languages.
- [Pass] Acceptance (5), presence and arithmetic: `SUMMARY.md:3–6,19–60` remains a redacted real-repo manual run. Read-only Python summation exited 0, output `sums: 24 414` (5+12+6+0+0+1; 280+113+21). Provenance and remediation evidence limitations are R2-1/R2-2. The feature text covers the whole planned #2000 scope; final evidence acceptance is still open.
- [Pass] Whole-file consistency: E1–E3/E5–E8 and registry E4 (`SKILL.md:489–496`), adopted SOP precedence (`465–483,585–610`), report consumer (`706`), confirmation/sinks (Step 5), and degradation row remain coherent. No contradictory sentence found. `releases.sql:1203` stores 45/30/50/80, matching the plan's Rating paragraph.
- [Unverified — history comparison prohibited] The operator forbids all git commands. Historical byte-for-byte preservation and the no-added-test/script/registry claim (`SUMMARY.md:74`) were not independently established. No suites or executable fixtures were run, and no later gate is assumed.

Handing off to Producer (claude-a) — repair the evidence items and disposition R2-1/R2-2 before the next review.

### Producer · Round 3

- R2-1 — **Implemented.** `provenance.jsonl` line 1 now matches the final `SUMMARY.md` (bytes and SHA-256 recomputed after
  the last edit).
- R2-2 — **Implemented.** `SUMMARY.md`, last section: one table with an input per rule that the old wording gets wrong and
  the new wording gets right. (a) and (b) are real commands in a throwaway repo. (c) is two written-out records, and the
  section says why: no such re-run exists in the newest 800 successful runs of either repo. No test or script was added.

The skill text has not changed since your Round 2 review.

Handing off to Reviewer (codex).

### Reviewer · Round 3

VERDICT: PASS
Basis: R2-1 and R2-2 are closed by the amended receipt and matching provenance. The five acceptance items are met within the prose-only, operator-decides envelope; the change covers the whole planned feature scope of #2000. This is not delivery or merge readiness. No additional pre-existing defect or contradictory instruction found in the full skill sweep.
swept file: yes

- [Pass] R2-1 closed: `TESTS-RESULTS/2026-12-23+GH-2000/provenance.jsonl:1–2` matches both nonempty artifacts. Read-only probe: `PYTHONDONTWRITEBYTECODE=1 python3` reading each JSONL record, comparing `len(Path(...).read_bytes())` and `hashlib.sha256(...).hexdigest()` with its recorded fields; exit 0, decisive output `SUMMARY.md bytes 6262 hash 74cbe6ab6d525742b8a616e0ead23580ee846ae6f1a454b32f9b61d6c103dce7 match True`, `gh779.log bytes 906 hash 13fdcb0685798c39e5f382d7450b6ed979c1536f134706d824b7a65d16a4494b match True`.
- [Pass] R2-2 closed: `SUMMARY.md:85–101` supplies the requested manual red controls. The ignored subtree changes old Growth `3,4` to `3,3` and DRY `1` to `0`; shell-bearing roots produce `not measured` while ordinary roots remain usable; successful-only R1 is removed while earlier-failed R2 remains (`["R1","R2"]` → `["R2"]`). The explicit reversal at lines 99–101 restores the old wrong decisions. These are retained Producer manual observations, not reviewer-executed fixtures. Written-out rerun records are appropriate for the prose decision and do not claim a real successful-only rerun was found.
- [Pass] Acceptance (1): `skills/3-weekly/radar/SKILL.md:492,499–502,533–545` requires the discovering-runner count at both boundary SHAs, daily rate and scope, with exclusions and safe config handling. `SUMMARY.md:21–24` retains the real consumer measurement; private SHAs are deliberately withheld under the review contract.
- [Pass] Acceptance (2): `SKILL.md:529–531,544–548` excludes file-count health from triggers, targets, persistence and all declaration paths, preserving the expressly adopted SOP exception. `SUMMARY.md:62–69` walks the four declaration cases.
- [Pass] Acceptance (3): `SKILL.md:550–574` includes earlier-failed rescued runs, excludes successful-only reruns, classifies causes and states inspection/unknown/real totals. `SUMMARY.md:26–45,81–82,96–101` provides the real-run totals and the new negative control. Read-only Python summation, exit 0: `sums: 24 414` (5+12+6+0+0+1; 280+113+21).
- [Pass] Acceptance (4): `SKILL.md:575–583` scopes DRY to Growth's checked roots/names/exclusions, uses start-state helper names and labels repetition a lead, otherwise `not measured`, with both audit pointers. `SUMMARY.md:47–51,57,92` records the lead, other-language fallback and exclusion control.
- [Pass] Acceptance (5): `SUMMARY.md:3–6,19–60,85–101` retains the redacted real-repo run, registry adjacent path and remediation controls. Claims remain bounded to Step 2c and manual observations; matching hashes establish artifact integrity, not independent replay of private service data.
- [Pass] Whole-file consistency: E1–E3/E5–E8 and registry E4 (`SKILL.md:489–496`), SOP precedence (`465–483,585–610`), report consumer (`706`), write/confirmation rules (Guardrails and Step 5), and degradation table remain coherent with the new advisory block. `releases.sql:1203` stores 45/30/50/80, matching the plan's Rating paragraph.

Surface Checks Triggered: review-code-xyz Phase 2 §4, no-new-tests/non-executing boundary. Each of the three remediation behaviors has a cited manual old/new decision and reversal in `SUMMARY.md:85–101`; no new executable coverage was requested or run.

Unknowns: all git commands are prohibited by the live instruction, so historical byte-for-byte preservation, the unchanged-since-Round-2 assertion and no-added-test/script/registry history remain independently unverified (`SUMMARY.md:74,87` records the Producer assertion). No suite or executable fixture was run here. `gh779.log` remains Producer evidence, not a reviewer rerun; no later gate is assumed.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-24T05:02:15Z
task: RELAY-gh2000-final-qa-r2
reviewer: codex
status: Approved
reviewed-head: a0f96be2b1b0f090dd9b052dfb7c8324e26249e3
added-range: 22043+4159
added-sha256: da2535f8d877b178f804fe1f73ba4106fe522f6b8f72ea2563daf899acc0daeb
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
