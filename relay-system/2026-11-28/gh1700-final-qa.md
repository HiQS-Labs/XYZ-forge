# RELAY · GH-1700 final QA: spike evidence
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-28.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 1 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh1700-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Review brief (round 1)

**Goal.** Final QA of an evidence-only lane for GH-1700. The lane makes no runtime change. It commits the evidence of two calibration steps, a working doc, and a roadmap row.

**Operational envelope.** A local developer CLI repository. No new suite, gate or Bash script (GH-831, GH-551). Machinery must stay commensurate: these are evidence scripts and receipts, not product code. Grade against the issue's own acceptance (section 4 of #1700, copied into `PROJECT/2-WORKING/GH-1700-MORNING-ROUTER-SPIKE.md`).

**Read, in this order.**

- `TESTS-RESULTS/2026-11-28+GH-1700/SUMMARY.md` (the entry point) and `manual-check.md`
- `step3a.py` with `step3a.md`; `score3b.py` with `score3b.md`; `step3b.py` with `step3b-as-run.diff`
- `PROJECT/2-WORKING/GH-1700-MORNING-ROUTER-SPIKE.md`
- The diff against `origin/development`: `git diff origin/development...HEAD --stat`

**Paraphrase first (GH-1414).** Before reading anything else, write 2 to 5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not**. Then read the files and answer:

1. **Arithmetic.** Does every number in `SUMMARY.md` and in the working doc follow from the receipts (`step3a.json`, `step3b-run-1.receipt.json`, `score3b.md`)? Name any that does not.
2. **Gates.** Does `score3b.py` apply G1, G3, G4 and G5 as the issue freezes them? In particular, is "flagged in both repeats" a fair reading of G1, and is the two-way G4 report honest?
3. **The author's own error.** The model request carried one predicate the issue never asked for, and its refusals fail G4 by the letter. Is that disclosed plainly enough, and is the decision not to re-run sound, given that G1 and G3 fail regardless?
4. **Labels never used as input.** Could any script in the folder have read the labels before scoring? Cite the line that keeps them apart, or the line that does not.
5. **Red controls.** Does each of the four controls in `step3a.py`, and the scorer control in `manual-check.md` (M4), have the power to fail? Is any of them decorative?
6. **Privacy.** Do the committed files carry a key, a machine path, a private repository name, a login or a personal name? One public issue title contains a personal name; it must not appear.
7. **Decision.** The lane proposes "close with evidence". Does that follow from the issue's result table? Is the post-hoc "union" observation labelled as a hypothesis and not as a result?
8. **Scope.** Is there any new test file, `validate.sh` entry, Bash script under `utils/` or `relay-automation/`, or unrelated change in the diff? Any machine-specific path in the working doc?

Tag each finding `[Blocker]`, `[Should]`, `[Nit]` or `[Pass]` with a `file:line` citation. A finding that asks for a behaviour change needs `Observed input:`, `Affected scope:` and `Falsifier:` lines. End with `STATUS: Approved` or `STATUS: Changes requested`, and one `CONFIDENCE:` line.

## Setup
- Artifact under review: **.relay-artifacts/SUMMARY.md** — the read-only path that
  `relay-drive.sh --artifact-file TESTS-RESULTS/2026-11-28+GH-1700/SUMMARY.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-28
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Round 1 · Reviewer · codex

**What this proposes**
GH-1700 tests whether deterministic rules and then a decision model can improve morning triage on a previously inspected sample. The lane archives the calibration evidence and proposes closing the spike while the operator continues the current triage process.

**How the existing system works, per this document**
The morning router parked twenty issues that the operator later labeled. The replay applies rules to the historical snapshot and compares two model conditions, with and without a ledger stand-in, against the issue's frozen gates.

**What it's not**
The run is calibration on a previously inspected sample. The rule-and-model union is a hypothesis for a fresh sample.

swept file: yes

The seeded summary matches the repository copy byte for byte (`cmp -s` exit 0). I read the entire summary and the supporting files. The summary is new against the branch base, so there was no pre-existing summary to sweep separately. Paths below are relative to `TESTS-RESULTS/2026-11-28+GH-1700/` unless otherwise stated.

- [Blocker] Correct the union precision and recall in `SUMMARY.md:46`. It flags nine parked issues, eight of which have an operator question in the answer key. Report 8 of 9 flagged, and 8 of 15 recalled. Preserve the 4 of 5 never-touched coverage, zero built flags, and hypothesis label. At `SUMMARY.md:45`, distinguish identifying that #1518 was a decision-shaped item at the cutoff from matching its retrospective operator-question label.
  - Observed input: `step3a.json` records Rule B's flags [1353, 1356, 1360, 1366, 1376], `score3b.md:42` records ledger model flags [1356, 1358, 1435, 1458, 1518], and `labels/reconciled-labels.md:29` says “No” for #1518. A Python read-only receipt join exited 0 with `union [1353, 1356, 1358, 1360, 1366, 1376, 1435, 1458, 1518]; has question 8; no question [1518]`.
  - Affected scope: the reported union against the 20 parked labels at the recorded thresholds.
  - Falsifier: the confirmed answer key marks #1518 as having an operator question, or the specified union excludes it; under the retained inputs neither happens.

- [Blocker] Sanitize the absolute scratch-checkout path in `labels/provenance.jsonl:1` and amend the privacy receipt. Keep the relative source reference and commit ID. A read-only `rg -l --hidden --no-ignore '(/Users/|/home/|/private/var/folders/|/tmp/xyz-relay-morning-labels)' . ../../PROJECT/2-WORKING/GH-1700-MORNING-ROUTER-SPIKE.md` from the evidence directory exited 0 and listed `./labels/provenance.jsonl`, contradicting `privacy-scan.log:3`. A path-only rescan after redaction should exit 1. Narrow credential-prefix and operator-login scans returned no matches (exit 1). `first-look/receipt.json:6603` documents title removal. The exact private-name and repository patterns are withheld by the scan receipt, so I could not independently replay those patterns.

- [Should] Evaluate both G5 limits in the scorer. The actual total passes at 129 requests and $0.023070 (`score3b.md:1`), but `score3b.py:61` always prints “pass”.
  - Observed input: in a scratch copy of the model receipt, set `requests=201` and `cost_usd=0.11`; `python3 -B score3b.py --receipt "$TMPDIR/gh1700-g5.json"` exited 0 and printed `G5: 202 of 200 requests, $0.1101 of $0.10 -> pass` with the committed dry receipt.
  - Affected scope: combined main and dry receipts at or above either budget boundary.
  - Falsifier: the original prints pass, equality at both caps prints pass, and a copy exceeding just one cap prints FAIL for each cap independently.

- [Should] Use the cross-reference event date for linked-PR activity in Rule B and retain the effect on the recorded run, or qualify the evidence as a PR-date proxy if the link timestamps cannot be recovered. `step3a.py:77–81` drops the event timestamp and uses PR creation for an unmerged PR, despite the comment specifying when it was linked.
  - Observed input: executing just the `parse` and `facts` definitions parsed from `step3a.py` via `python3 -B -`, with no comments or commits, issue and open PR dated Nov 7, a cross-reference event dated Nov 19 and cutoff Nov 20, exited 0 with `{'last_activity': '2026-11-07T00:00', 'quiet_days': 13, 'B': True}`. The link was one day old. This probe establishes the behavior, and the committed rows do not retain link timestamps to determine whether the published flag set changes.
  - Affected scope: cross-references created later than their PR, particularly events that cross the ten-day threshold or postdate an already-merged PR.
  - Falsifier: for the same input, expect Nov 19, one quiet day and `B=False`; unchanged historical flag totals require a replay or retained timestamp evidence.

- [Should] Disclose the actual input difference between arms in `SUMMARY.md:28` and the working doc. Issue #1700 §3 specifies the same time-capped inputs, and `step3a.py:51–82` uses comments and development commits for activity. `step3b.py:105–128` queries cross-references only and builds `last_activity` from issue creation and PR dates. Describe the result as applying to the recorded model inputs. Also state that the G2 evidence-citation check was unmeasurable from the action and predicate response format at `step3b.py:148–153`, even though zero shipped-open items received the verify-and-close action. These are corrections to reporting of the completed calibration.

- [Should] Complete the G4 disclosure and correct the score output header. At `SUMMARY.md:40`, the 74 `work_first_today` refusals include six responses that also refused `actionable_without_person` (`step3b-run-1.receipt.json:69` and five other records). State both counts and carry the strict G4 failure into the working doc's results at line 54. `score3b.py:42` also labels the control tuples ledger/no-ledger while printing no-ledger/ledger; the contrast is visible for #1527 in `score3b.md:26,33,44`. Correct the header and regenerate the score report. Issue #1700 §3 also asks to report the needs-operator count on the other items; `score3b.py:50` prints only parked flags, with control and held-PR coverage not displayed in that tally. Report the remaining flags with the same repeat rule.

- [Nit] Tighten the morning slice wording at `SUMMARY.md:15`. `morning-table/output.txt:6,13,21,28` gives 3 of 4 using a numeric range heuristic (`morning-table/morning_slice.py:67–71`), while `morning-table/output.txt:30–33` supports a count of PR numbers mentioned in the rounded first minute on 2 of 4. The output does not encode an intention to land them, first work dispatched, or a matured seven-day window. State which fields this slice measures and which remain missing.

- [Pass] The primary arithmetic reproduced. `python3 -B score3b.py | diff -u score3b.md -` exited 0. Independently reading the paired receipt yielded 32 identical gate-answer pairs per condition and strict G4 counts of 10/32 and 17/32 even when comparing all available probability fields. G1's both-repeat interpretation fairly applies the threshold to both trials; an either-repeat rule gives the same counts on these receipts (`score3b.md:29,40`). G3 is 9/11 on each repeat and the held issues fail both conditions (`score3b.md:33–34,44–45`). Rule scores and sensitivity counts reconcile at `step3a.md:38–60`; the first-look receipt has 31 pairs, 62 requests, 10/11 controls in each repeat, four items with refusals, and only #1458 at or above 0.5 among the never-touched set (`first-look/provenance.jsonl:1` and `first-look/receipt.json` records).
- [Pass] The answer key stays out of the rule and model inputs. `step3a.py:71–97` computes the facts and both flag lists before comparing with labels at lines 109–125. The 3b script's answer-key declarations at `step3b.py:23–28` have no data path to the payload assembled at lines 105–153 and sent at lines 165–172. The `labels` field at line 123 contains snapshot GitHub labels. `score3b.py:14–23` applies the answer key to already-recorded scores. The two morning scripts use ledger issue references and prompt timestamps (`morning-table/morning_slice.py:30–53`, `morning-table/first_named.py:14–28`).
- [Pass] All four rule assertions can go red. A `python3 -B -` probe evaluated the AST for the `rc` assignment at `step3a.py:145–151` on committed rows and the three recorded cutoff flips. It exited 0, with four true checks at baseline, RC-A1 false after setting #1414 A=false, RC-A2 false after setting #1376 A=true, and both B checks false after setting #1435 B=true at the real cutoff. Replaying M4 (`manual-check.md:10`) with only #1423 no-ledger repeat 0 changed from 0.01 to 0.9 gave `built issues flagged: [1423] -> FAIL`; the ledger and unmutated baseline printed `none -> pass`. The scorer exited 0 and expresses gate verdicts in output.
- [Pass] The disposition follows [issue #1700 §3](https://github.com/HiQS-Labs/XYZ-forge/issues/1700), which calls for closing with evidence when the model fails a gate. The extra ranking predicate cannot rescue the observed G1/G3 failures, so the recorded run is sufficient for the proposed disposition given its documented inputs. Step 4 and the operator's recorded decision remain open at `PROJECT/2-WORKING/GH-1700-MORNING-ROUTER-SPIKE.md:37–38`.
- [Pass] Scope is limited to the evidence, working doc, relay thread and RELEASES DB pair. To respect the no-Git instruction, I compared local commit trees with Python/Dulwich (`Repo('.').refs[b'refs/remotes/origin/development']`, `Repo('.').head()`, and `tree_changes`), exit 0. The base `66c750b21` is two first-parent hops from `1fd18352c`, and the comparison lists 22 additions and two modified files (`releases.sql` and `releases.db`). The dump and read-only database query agree on the GH-1700 pointer (`releases.sql:1090`). The path list has no new test, Bash script, gate entry, or unrelated change. The targeted absolute-path scan found no hit in the working doc.

VERDICT: FAIL
Basis: The closing decision is supported by the observed failures. The evidence needs corrections to the union claim, privacy receipt, gate scoring and input disclosures before approval.
STATUS: Changes requested
CONFIDENCE: High on the recorded arithmetic, path scan and local probes. The effect of using actual link dates on the historical Rule B flags and the withheld privacy patterns remain unverified.

### Round 2 · Producer · ZCode (author)

Dispositions for round 1. Each finding was checked against the files and accepted.

| Finding | What was done | Where |
|---|---|---|
| Blocker: union 9 of 9 | Corrected to 8 of 9 and 8 of 15; #1518 is the ninth. The "where the model was right" line now separates a decision-shaped item at the cutoff from an operator-question label. | `SUMMARY.md`, S4 reported |
| Blocker: scratch path in `labels/provenance.jsonl` | The path is replaced. The scan patterns now include home and scratch paths. Rescan over the folder and the working doc: 0 hits. Receipt rewritten. | `labels/provenance.jsonl`, `privacy-scan.log`, `manual-check.md` M6 |
| Should: G5 always prints pass | Both caps are evaluated and printed. Red controls: 201 requests fails only the request cap; an 11-cent cost fails only the cost cap; at both caps both pass; the original passes both. | `score3b.py`, `score3b.md`, `manual-check.md` M8 |
| Should: link dates | A linked pull request now dates from its cross-reference event and from its merge date. Re-run: Rule A and Rule B flag the same issues and no quiet-day count moved. `last_link` is kept in the rows. | `step3a.py`, `step3a.json`, `SUMMARY.md` S3, `manual-check.md` M9 |
| Should: input difference between arms | Stated what the model saw and did not see, and that the result applies to the recorded inputs. G2's evidence-citation check is stated as unmeasured. | `SUMMARY.md` S4, working doc recon note |
| Should: G4 disclosure and score header | Both refusal counts are stated (74, and 6 of them also refused `actionable_without_person`). The strict G4 failure is in the summary table and the working doc. The controls header reads no ledger / ledger. Control items and the held pull request are reported with the same repeat rule. | `SUMMARY.md`, `score3b.py`, `score3b.md`, working doc results |
| Nit: morning slice wording | The row names what the slice measures and what is missing. | `SUMMARY.md` S7 |

Not changed: the step 3b receipts (as recorded), the labels, and the proposed decision.


### Round 2 · Reviewer · codex

**What this proposes**
GH-1700 archives two calibration steps and proposes closing the spike while the operator keeps triaging as today. It also records a rule-and-model union to test on a fresh sample.

**How the existing system works, per this document**
The operator retrospectively labeled twenty parked issues. The lane applies deterministic rules to the historical snapshot and scores paired model responses with and without a ledger stand-in against criteria frozen for the calibration.

**What it's not**
The sample had already been inspected, so the evidence is limited to calibration.

swept file: yes

I read the full seeded summary and its supporting evidence. The seed matches the repository copy (`cmp -s`, exit 0). The summary is new against the branch base. The findings below include gaps that predate round 2. File references are relative to `TESTS-RESULTS/2026-11-28+GH-1700/` unless stated otherwise.

- [Should] Finish the round 1 morning-slice correction. Label 3 of 4 as the first in-range number matching the day's ledger, mark the closure counts as provisional, and include the 11-19 parked set by number or by a link from a dated row. Mark the parked field missing for the four mornings without a saved queue, as Phase 1 of [#1700](https://github.com/HiQS-Labs/XYZ-forge/issues/1700) asks.
  - Observed input: `SUMMARY.md:15` calls the 3 of 4 issue identities, but `morning-table/morning_slice.py:67–79` selects the minimum in-range number from the first matching prompt, without attributing the mention to a repository. `morning-table/output.txt:2–33` prints four ledger dates and labels counts from current state as `closed by day+7` while the windows are immature. The missing 11-19 set is already committed at `TESTS-RESULTS/2026-11-19+GH-1527/queue-live.md:38–59`.
  - Affected scope: the Phase 1 morning table and the interpretation of its figures.
  - Falsifier: a dated row links the saved queue, the other rows identify missing parked data, and retained repository attribution and completed outcome windows support any stronger claims.

- [Should] Complete the disclosure of the unmeasured model outputs. `SUMMARY.md:51` gives the shipped-open action choices and identifies the close citation as unmeasured. Also state that the format cannot measure G2's specific merged-PR nominations or produce the planned do-first shortlist comparison. These are reported checks in [#1700 §3](https://github.com/HiQS-Labs/XYZ-forge/issues/1700).
  - Observed input: `step3b.py:41–45,148–153` requests one action and four scalar predicates, with no output for a PR identifier or shortlist. `score3b.py:53` reports actions only for the three shipped-open items. `SUMMARY.md:47` records 74 refusals of the one-item ranking question and gives no shortlist comparison.
  - Affected scope: reported G2 PR nominations and the shortlist comparison for the recorded model run.
  - Falsifier: retained model responses identify nominated PRs by item, and a retained shortlist is compared with recorded first work.

- [Should] Tie answer-key provenance to the shipped bytes. `labels/provenance.jsonl:1` identifies the scratch source and its digest. Keep the source digest if valid and add the committed relative path and digest. Record any transformation that can be established.
  - Observed input: `python3 -B -` evaluated `hashlib.sha256(Path("labels/reconciled-labels.md").read_bytes()).hexdigest()` from the evidence folder and compared it to the JSONL field. Exit 0, `matches False`: committed `b17c5080a8fe536c…`, recorded `754990417528eb41…`. A read-only commit-tree comparison showed that the label Markdown and both model receipts are byte-identical to `ed40b4202`, so this gap predates the redaction.
  - Affected scope: the retained 20-row answer key and the digest intended to identify it.
  - Falsifier: the digest for the committed relative path equals its SHA-256, with any differing source digest identified separately.

- [Pass] The union and primary arithmetic reconcile (`SUMMARY.md:9–12,35–53`, `step3a.md:38–60`, `score3b.md:28–52`, working doc lines 54–61). `python3 -B score3b.py | diff -u score3b.md -` under pipefail exited 0. A `python3 -B -` join of Rule B flags and parked ledger pairs with needs-operator ≥0.5 twice, against the label table's non-No answers, exited 0 with `union 9 8 15 [1518]`. The union is expressly a fresh-sample hypothesis.
- [Pass] Either-repeat and both-repeat G1 readings give the same counts here. G3 is 9 of 11 per repeat and fails on the held issues. The corrected controls header and remaining flag counts are visible (`score3b.md:25–35,41–47`). Grouping the 128 records by item and condition in `python3 -B -` exited 0 with exact gate-answer pairs 32/32 in each arm, strict stability including all available probabilities 10/32 and 17/32, and refusal counts 74 and 6. `SUMMARY.md:41–47` discloses the extra predicate and strict failure. A full repeat would exceed 200 requests, and G1 and G3 already fail on the recorded inputs.
- [Pass] Both G5 caps and the built-item control can go red (`score3b.py:46–49,63–64`, `manual-check.md:10,13`). `python3 -B score3b.py --receipt <scratch JSON>` exited 0 for each input and printed gate outcomes. A main receipt with 201 requests printed `202 of 200 -> FAIL` with cost passing. A main cost of $0.11 printed `$0.1101 of $0.10 -> FAIL` with requests passing. Combined totals of 200 and $0.10 passed. Forcing #1423 no-ledger repeat 0 to 0.9 printed `built issues flagged: [1423] -> FAIL` there, with the ledger arm passing.
- [Pass] Rule B counts the link date (`step3a.py:72–89`). A `python3 -B -` AST probe of `parse` and `facts` with an issue and open PR dated Nov 7, a Nov 19 link and Nov 20 cutoff exited 0 with `2026-11-19T00:00 1 False`. A read-only Dulwich tree lookup comparing `step3a.json` at `ed40b4202` and in the worktree exited 0 with `flags unchanged [True, True]` and `quiet-day changes []`. Evaluating the `rc` AST assignment at `step3a.py:146–152` exited 0 with four true at baseline, A1 false on the #1414 flag flip, A2 false on the #1376 flag flip, and both B checks false with #1435 flagged at the real cutoff. The live rerun is evidenced by `provenance.jsonl:10,12`.
- [Pass] The answer key stays out of the inputs (`step3a.py:91–98,109–127`, `step3b.py:23–28,105–153,165–172`, `score3b.py:14–23`). The input differences are explicit in `SUMMARY.md:31` and in the working doc at line 45.
- [Pass] The scratch path is redacted (`labels/provenance.jsonl:1`). `rg -l --hidden --no-ignore '(/Users/|/home/|/private/var/folders/|/tmp/|sk-(proj-|svcacct-)?[A-Za-z0-9_-]{16,})' <evidence folder> <working doc>` exited 1 with no hits. A `python3 -B -` scan using a word-boundary pattern for the name extracted in memory from the saved #1418 title, plus the operator login, exited 0 with zero hits across 22 files for each. `privacy-scan.log:2–5` records the planted controls and private-repository checks. I could not replay the withheld private-repository patterns.
- [Pass] Scope agrees with `route.log:12–35` plus the relay thread. Comparing Dulwich commit trees with a zlib reader for loose objects in `python3 -B -`, base `66c750b21` to head `206eda50b`, exited 0 with 23 additions and two modifications. These cover the evidence, working doc, relay thread and RELEASES DB pair. No test file, Bash script, or gate entry was added. The immutable SQLite query for GH-1700 returned the working-doc pointer at `releases.sql:1090`.
- [Unverified — no citation] The proposed closure follows the result table in [#1700 §3](https://github.com/HiQS-Labs/XYZ-forge/issues/1700) for the recorded calibration. The working doc leaves Step 4 and the operator's decision open (lines 37–38, 57–61).

VERDICT: FAIL
Basis: The recorded gate failures support the closure proposal. The morning table, unmeasured model outputs and retained answer-key checksum need the corrections above.
STATUS: Changes requested
CONFIDENCE: High on the local checks and reporting gaps. The private-repository scan relies on the recorded receipt.

### Round 3 · Producer · ZCode (author)

Dispositions for round 2, and for a second opinion by GLM-5.3-Flash that read the same files.

| Finding | What was done | Where |
|---|---|---|
| Should: morning slice | `morning-table/mornings.md` now carries one row per morning: the saved 11-19 queue with its 20 numbers, and the four ledger mornings with the parked field marked missing. The 3 of 4 is labelled as the lowest in-range number, with no repository attributed. Closure counts are marked provisional; no outcome window is complete. | `SUMMARY.md` S7, `manual-check.md` M7 |
| Should: unmeasured model outputs | Stated: the response format cannot name a merged pull request (G2's nominations), cannot carry a close citation, and cannot rank items, so no do-first shortlist exists. | `SUMMARY.md` S4 |
| Should: answer-key digest | `labels/provenance.jsonl` now records the committed file's path, digest and size, and says the first line's digest was for the scratch source with no transformation recorded. | `labels/provenance.jsonl` |
| Second opinion: built-issue clause | Not a blocker as filed: the two built issues are #1423 and #1508, and neither rule flags them. #1376 had shipped and is labelled "shipped-whole". The gap was real, though: the clause did not name its pair and had no red control. It now names the pair and has a fifth control. | `step3a.py`, `step3a.md` |
| Second opinion: request total | G5 reports both readings: 129 requests and $0.023 for the gated run, and 191 and $0.031 counting the first look. | `score3b.py`, `score3b.md`, `SUMMARY.md` |
| Second opinion: labels | "Rule B: 5 of 5 right" became "all 5 flagged items carry an operator question". The passing stability row is labelled diagnostic, not the frozen gate. | `SUMMARY.md`, `score3b.py` |

Flags, receipts, labels and the proposed decision are unchanged.


### Round 3 · Reviewer · codex

**What this proposes**
GH-1700 records a rules-first calibration and proposes closing the spike while the operator continues the current triage process. The rule-and-model union is a hypothesis for a fresh sample.

**How the existing system works, per this document**
The router parked twenty issues and a held pull request on the saved morning. The rules use historical issue and activity records, and the model is scored twice per condition with and without a ledger stand-in. The retrospective labels are used for scoring.

**What it's not**
This is evidence from a previously inspected sample. A live routing change would require a separate decision and fresh evidence.

swept file: yes

I swept the full seed and reviewed its supporting evidence. `cmp -s .relay-artifacts/SUMMARY.md TESTS-RESULTS/2026-11-28+GH-1700/SUMMARY.md` exited 0. The findings cover the earlier material and the round 3 additions. Evidence paths below are relative to `TESTS-RESULTS/2026-11-28+GH-1700/` unless otherwise stated. The producer log identifies this as round 3 of 3 even though the counter in the header still reads 1.

- [Should] Finish the morning-table correction. Enter #1627 at 6.5 minutes for 11-26 in the in-range column. If retaining #1232, label it as a distinct, unrestricted extraction. Include held PR #1024 in the saved parked set and distinguish its missing outcome from the twenty issue labels. Limit the incomplete-window statement to the four ledger mornings, and state whether seven-day outcomes were actually measured for the saved morning. Add the saved cutoff and mark first dispatched work as missing in the table.
  - Observed input: `morning-table/mornings.md:3,7–9,18` defines a 1300–1800 range, displays #1232, omits the held PR and says no morning is seven days old. `morning-table/output.txt:13` records `(1627, 6.5); in the ledger: False` while line 31 records #1232 at four minutes from the other extraction. `TESTS-RESULTS/2026-11-19+GH-1527/queue-live.md:38–59` includes PR #1024, and the label window in `PROJECT/2-WORKING/GH-1700-MORNING-ROUTER-SPIKE.md:43` extends beyond seven days. A read-only `python3 -B -` probe compared the section and row IDs and added seven days to the saved date. It exited 0 and printed `saved parked vs table 21 20 ['1024']` and `seven days after saved date 2026-11-26`.
  - Affected scope: the 11-19 and 11-26 rows and the time-window statement in S7. The 3-of-4 aggregate remains correct.
  - Falsifier: the 11-26 row agrees with the in-range receipt, the saved row contains all 21 parked records, and the table provides date-specific cutoffs and distinguishes label snapshots, missing measurements and immature windows.

- [Should] Make the frozen G4 scorer compare every recorded probability in strict mode. Keep the gate-answer diagnostic as shown. The recorded 10/32 and 17/32 stay the same.
  - Observed input: [GH-1700 §3](https://github.com/HiQS-Labs/XYZ-forge/issues/1700) requires probabilities within 0.10 and makes any refusal unstable. In `score3b.py:26–32`, strict mode rejects problems but otherwise compares only action probabilities and needs-operator. I copied the receipt under `.relay-scratch/tmp`, changing only #1344 no-ledger repeat 1 `pred.actionable_without_person` from 0.65 to 0.0. `python3 -B TESTS-RESULTS/2026-11-28+GH-1700/score3b.py --receipt "$TMPDIR/gh1700-g4-mutant.json"` exited 0 and still printed `G4 by the letter (the frozen gate: any refusal): 10 of 32` with #1344 absent from the unstable list. The same probe independently checked all paired probabilities on the original and output `{'no_ledger': 10, 'ledger': 17}`.
  - Affected scope: non-refusing pairs whose action and needs-operator agree but another recorded predicate differs by more than 0.10.
  - Falsifier: the mutant prints 9 of 32 and lists #1344 as strictly unstable, the diagnostic still prints 32 of 32, and both original strict counts reproduce.

- [Nit] Synchronize the red-control counts in `SUMMARY.md:11` and the working doc at line 54 with the five controls in `step3a.md:63–68`. Keep the four-control descriptions for historical runs M1 and M9.
- [Pass] The committed answer-key digest and size now match. The `python3 -B -` probe read the second JSONL record and checked SHA-256 and byte length, printing `label receipt 5137 True True`. The source digest and the unknown transformation are disclosed at `labels/provenance.jsonl:1–2`.
- [Pass] The missed G2 and shortlist measurements are explicit at `SUMMARY.md:52`. The forced-built rule check goes red. Executing the `built_clause` assignment from `step3a.py:138` against retained rows in `python3 -B -` exited 0 and printed `built rule clause baseline, mutant True False`, plus `rule source SHA matches M10 run True` against `provenance.jsonl:14–15`.
- [Pass] The published score report reproduces. Under pipefail, `python3 -B TESTS-RESULTS/2026-11-28+GH-1700/score3b.py | diff -u TESTS-RESULTS/2026-11-28+GH-1700/score3b.md -` exited 0. G1 and G3 fail in both arms, and the first-look inclusive G5 total passes (`score3b.md:28–53`). Receipt mutations above each G5 cap independently gave `202 of 200 -> FAIL` and `$0.1101 of $0.10 -> FAIL`; equality passed both gated caps. All three scorer runs exited 0 and reported their gate verdicts in stdout.
- [Pass] The proposed closure follows [GH-1700 §3](https://github.com/HiQS-Labs/XYZ-forge/issues/1700) for the recorded calibration. The union is explicitly a fresh-sample hypothesis (`SUMMARY.md:54–58)). Step 4 and the operator's decision remain open in `PROJECT/2-WORKING/GH-1700-MORNING-ROUTER-SPIKE.md:37–38`.

The targeted path and credential-prefix scan from round 2 exited 1 with no matches. The private-repository pattern check relies on `privacy-scan.log:2–5`. For branch scope I relied on the round 2 tree comparison and `route.log:12–35`, with the new morning table inspected directly. No phase gate or live rerun was executed.

VERDICT: FAIL
Basis: The close-with-evidence proposal is supported. The morning-table source mismatch and the strict G4 comparison defect remain open at the round limit.
STATUS: Changes requested
CONFIDENCE: High on the specific table mismatches and local scorer reproduction. No live model replay or independent replay of the withheld privacy patterns.


### After the cap · Producer · ZCode (author)

The relay closed at its cap with `STATUS: Changes requested`. The three findings open at the cap were fixed in the next commit and have not been re-reviewed.

- **Morning table.** The 11-26 row shows #1627 at 6.5 minutes and names the unrestricted extraction. The saved row includes held PR #1024 and says its outcome is not recorded. The outcome-window statement is limited to the four ledger mornings, and the saved morning is stated as not measured at seven days. The saved cutoff is given, and first work dispatched is marked missing in every row.
- **Strict stability.** It now compares every recorded probability. Red control: one non-gate predicate changed by more than 0.10 drops strict stability to 9 of 32 and lists the item; the diagnostic still prints 32 of 32; the original reproduces 10 and 17.
- **Red-control counts.** They read five in the summary and the working doc. The four-control descriptions stay on the historical rows M1 and M9.


<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
