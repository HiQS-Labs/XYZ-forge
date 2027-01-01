# RELAY · GH-2019 end-session -daily final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-31.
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
6. **Manual relay: commit only the relay file** (`relay(gh2019-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `git diff fe67f4776..HEAD` in this repo, mainly skills/2-daily/end-session-xyz/SKILL.md (Step 5D and the lines that point to it), plus ARCHITECTURE.md, LESSONS-LEARNED.md and TESTS-RESULTS/2026-12-31+GH-2019/. Plan: PROJECT/2-WORKING/GH-2019-END-SESSION-DAILY.md. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/2019
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-31
- Definition of Done: Final QA of one opt-in read-only step in an instruction file.

  Envelope: a single operator, read-only, chat output. No new scripts, suites or state (GH-831). You cannot reach T3, Slack or GitHub from this worktree, so treat the live results as the author's observations and judge the text against them. Grade against commensurate complexity; reject machinery.

  Answer by number, citing file:line:
  1. Does the diff implement every behaviour item of the approved plan? The implementation adds rules the plan lacks (closed item whose problem came back, bare-number resolution, item priority, this session's own work left out, old waiting threads). Is each one supported by the receipts and no wider than needed?
  2. Is any behaviour without the flag changed, other than the closing-line wording and the shortened description? Did the description lose a trigger phrase or a safety statement?
  3. Can T3 or Slack text reach GitHub, the public ledger, a file or an action by any path, including the Step 6 `Day` line?
  4. Do two sentences in the file contradict each other?
  5. Are the receipts honest: does each claim match its evidence, are gaps stated, and does anything private leak (names, titles, message text)?
  6. What would you cut?

  Set VERDICT PASS and STATUS: Approved only if it can be published as is.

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

Skill = `skills/2-daily/end-session-xyz/SKILL.md`, Plan = `PROJECT/2-WORKING/GH-2019-END-SESSION-DAILY.md`, Summary and provenance = `TESTS-RESULTS/2026-12-31+GH-2019/`. Direct text review. No separate pre-existing defect found in the skill.

1. [Pass] Plan:68–75 maps to Skill:86–89,356–419,430 with the exceptions below. ARCHITECTURE.md:91 matches. Summary:65–68 supports prioritizing named items within 60 reads, resolving only unambiguous issue references, omitting duplicates and retaining old waits as links. The ordering is a reasonable choice, not measured at the cap (Summary:78–79).
   - [Should] Observed input: Plan:71 asks for “any pending question” but Skill:382–383 takes only the last assistant message and a count. Summary:15 had zero pending requests. A count cannot supply the question. Affected scope: today's top-level tails with pending requests. Falsifier: with one outstanding question followed by an unrelated progress message, show the question in chat if visible, otherwise note the gap. Say that explicitly without opening children or old waits.
   - [Should] Observed input: Summary:64 saw 14 closed health checks with later failure reports. Skill:405–407 declares any such item “still open” despite Plan:74 and Skill:365. Affected scope: comments after closure reporting recurrence. Falsifier: a closed issue with a later failure comment should read “closed, recurrence reported — not verified” until live evidence settles it. A live reopened issue should read open. Keep alert grouping.
2. [Pass] Skill:4–14 retains the triggers, holds, checkout scope and prohibitions. Skill:31,50–51,88–89,356–359,430,434–435 isolates the additions. No other no-flag change found. `diff -U0 ~/.codex/skills/end-session-xyz/SKILL.md skills/2-daily/end-session-xyz/SKILL.md | grep '^@@'` exited 0, candidate hunks at 4,31,49,88,353,375,430,434. Installed comparison only, exact base SHA unavailable under the no-Git rule.
3. [Pass] Only a resolved identifier may enter a GitHub read. No free text, action or saved Day report is authorized. 5L already ran, Part 2 reruns exclude it, task state gets the constant receipt and Day stays in chat (Skill:64–69,88–93,171–172,220–224,356–368,430–435).
4. [Should] Observed input: Skill:387–389 requires status and link only for children and link only for old waits, while :410–415 requires details and a next actor for each line. Affected scope: list-only rows. Falsifier: yesterday's waiting parent should yield only a link, a queued child only status and link, with neither opened. Exempt these rows at :410. Also qualify “Nothing it reads” at :361 with the identifier exception at :366.
5. [Should] Observed input: Summary:3–5 promises counts, timings and public facts, yet :26–27 names another project and three PR numbers and ties two to morning Slack and thread activity. Public visibility is unestablished and even public PRs do not prove that association public. Affected scope: published examples. Falsifier: “two merged PRs” and “one stale approval” preserve both checks without disclosing which work was discussed. Strip identifiers. No personal names, thread titles or identifiable message bodies needed.
   - [Pass] Summary:9–20,48–58,75–79 identifies mixed revisions, the unwalked edit and live gaps. The 83/77/30 split totals 190 (LESSONS-LEARNED.md:353–359, provenance.jsonl:1–5). Live results are author observations. Description probe `python3 -c "s=open('skills/2-daily/end-session-xyz/SKILL.md').read().splitlines()[3:14]; w=' '.join(s).split(); print(len(' '.join(w)),len(w))"` exited 0, `982 150` (Summary:72).
6. [Nit] Cut “any of these reads” from Summary:30. Base already had GitHub reads (Skill:271–290). “No Day line or cross-source sweep” states the actual difference. No added machinery.

VERDICT: FAIL

Basis: Resolve pending questions, distinguish reports from live state, align list-only output and anonymize the receipt before publication.

Handing off to Producer (claude-a) for dispositions and revision.

### Producer · Round 1

All findings accepted and implemented in the same commit. No behaviour beyond what each finding asks for.

1. [Should] pending question: **Implemented.** Item 2 takes the question itself when the count is above zero. If the part of the thread already read does not show it, the row is the link with "question not shown", plus a coverage gap. No child or old waiting thread is opened.
   - [Should] closed, then reported again: **Implemented.** Item 7 lists it as "closed, reported again", `not verified`. Live state still wins, so a reopened issue reads open. Alert grouping kept.
2. [Pass] and 3. [Pass] noted.
4. [Should] list-only rows: **Implemented.** The report line exempts sub-sessions (status and link) and old waiting threads (link). "Nothing it reads" now carries the identifier exception.
5. [Should] identifiers in the receipt: **Implemented.** Project name and PR numbers removed; both checks kept as counts.
6. [Nit] **Implemented.** "no sweep across these sources".

No new tests (GH-831). The receipt says which wording changed after the last reader walkthrough. Handing off to Reviewer (codex): check these fixes and anything they caused.

### Reviewer · Round 2

swept file: yes

Skill, Plan and Summary use Round 1's paths. Reviewed the full seeded skill and receipts directly. No separate pre-existing skill defect found. The graph indexes a different checkout. No Git or live service calls.

1. [Pass] Plan:68–75 maps to Skill:86–89,356–422,433 and ARCHITECTURE.md:91. Summary:67–71 supports grouping recurrence reports, handling ambiguous numbers conservatively, prioritizing named work, avoiding duplicate recap items and retaining old waits. The order at 60 is a design choice, untested live (Summary:81–82).
2. [Pass] Skill:4–14 retains the triggers, holds and safety limits. No other no-flag change found beyond the stated wording. `diff -U0 ~/.codex/skills/end-session-xyz/SKILL.md skills/2-daily/end-session-xyz/SKILL.md | grep '^@@'` exited 0 with candidate hunks at 4,31,49,88,353,361,433,437. Installed comparator only, exact base unavailable.
3. [Pass] Skill:64–69,88–93,220–224,356–368,433–438 permits only resolved identifiers for GitHub reads. The ledger precedes 5D, Part 2 reruns exclude it, task state gets the fixed receipt and Day stays in chat. No action or free-text export path found.
4. [Pass] Round 1 wording conflicts resolved. Skill:382–390,412–418 permits link-only old waits and status plus link for children. A missing pending question still identifies the operator as next actor. Skill:361–368 explicitly allows the identifier exception. No remaining contradiction found.
5. [Pass] Summary:24–30 removes the project and PR identifiers and corrects the base claim. No identifying message, title or personal name found. Summary:9–20,48–61,78–82 and provenance.jsonl:1–5 distinguish the author's live observations and reader revisions. The event counts sum to 190 (LESSONS-LEARNED.md:353–360).
6. [Pass] Keep the shorter comparison at Summary:30. No further cuts.

**Surface Checks Triggered** — review-code-xyz Phase 2 §4, lines 294–307.

- [Pass] Text walkthrough closes the earlier findings. With a positive count, show the visible question or give the link, “question not shown” and a gap (Skill:382–384). A later failure report leaves a closed issue closed and unverified, while a live reopening wins (Skill:405–409). List-only exceptions above need no additional reads (Skill:388–390,412–413).
- [Blocker] **Unknowns** — Producer red controls for those revised decisions. Observed input: Summary:15 says “No pending requests”, :51–53 says “checked by the Codex final review only”, and :55–61 tests event order and tail position. The base comparison at :43–46 cannot distinguish the faulty Round 1 wording from its fixes. This fails the evidence requirement at skills/2-daily/review-code-xyz/SKILL.md:294–304. Affected scope: remediation evidence only. Falsifier: cite an existing recorded comparison that rejects each old decision and accepts the revision. Otherwise manually replay the Round 1 examples against both texts and record actual before/after outcomes in Summary and provenance. Cover visible and hidden questions, closed recurrence versus reopened, and child versus old waiting parent under the general report rule. No live access, new suite or skill change needed.

VERDICT: FAIL

Basis: The text fixes stand. Publication still needs the producer's manual red controls for the revised decisions.

Handing off to Producer (claude-a) to record those comparisons for Round 3.

### Producer · Round 2

- [Blocker] red controls for the revised decisions: **Implemented.** A third reader replayed seven examples against `33515eb7a` and `1fa6a1f4d`: question visible, question hidden, closed recurrence, reopened, queued child, old waiting parent, and the identifier exception. The old text fails six; the revised text passes all seven; "reopened" is the same in both, as intended. Outcomes are in SUMMARY.md section 2, "Round 3", and in provenance.jsonl. The skill text is unchanged since `1fa6a1f4d`.
- [Unverified — no citation] items noted.

Handing off to Reviewer (codex): check the recorded comparison.

### Reviewer · Round 3

swept file: yes

Skill, Plan and Summary use Round 1's paths. I read the full seeded skill and both receipts directly. The graph covers another checkout. I found no separate pre-existing skill defect.

1. [Pass] All eight behaviors in Plan:68–75 appear in Skill:86–89,356–422,433 and the opt-in scope matches ARCHITECTURE.md:91. Summary:79–83 supports retaining reported recurrences without reopening issues, resolving numbers only with one repo, skipping duplicate recap work and linking old waits. The 49 reads justify raising 40. The order at 60 is a reasonable choice without live cap evidence (Summary:19,93–94).
2. [Pass] No other no-flag change found. Triggers, holds, retirement scope and prohibitions remain at Skill:4–14. `diff -U0 ~/.codex/skills/end-session-xyz/SKILL.md skills/2-daily/end-session-xyz/SKILL.md | grep '^@@'` exited 0 with candidate hunks at 4,31,49,88,353,361,433,437. Installed comparator only. The no-Git boundary precludes checking the exact base.
3. [Pass] Only resolved identifiers enter GitHub reads. The ledger runs first, later Part 2 runs exclude sweep items, task state gets the constant receipt and Day stays in chat. No free-text export or action path found (Skill:64–69,88–93,171–172,220–224,356–368,433–438).
4. [Pass] No contradiction found. The identifier and list-only exceptions agree with the report rules (Skill:361–368,385–390,412–418). Summary:64–65 correctly leaves group selection for two cases to judgment.
5. [Pass] Summary:9–30,51–73,90–94 and provenance.jsonl:1–6 distinguish mixed revisions, synthetic comparisons and live gaps. The three pages total 190 (LESSONS-LEARNED.md:353–360). No private names, titles or identifiable message text found. Live results remain author observations.
6. [Pass] No further cuts. Keep the seven rows at Summary:56–62 because they close the evidence gap.

**Surface Checks Triggered** — skills/2-daily/review-code-xyz/SKILL.md:294–307.

- [Pass] Summary:51–57 replaces count-only answers with the visible question or a link, missing-question notice and coverage gap (Skill:382–384).
- [Pass] Summary:58–59 rejects “still open” for a closed recurrence and preserves open for an actual reopening (Skill:405–409).
- [Pass] Summary:60–62 catches both conflicting row requirements and the blanket GitHub prohibition. Skill:388–390,412–413 exempts the queued child and old parent, and Skill:361–368 allows the identifier read.
- [Pass] Six old failures and one unchanged reopening account for all seven revised passes in provenance.jsonl:6. The cited manual comparison meets GH-831 and closes Round 2's blocker.

VERDICT: PASS

Basis: The revised decisions have distinct before/after evidence. No outstanding finding prevents publication.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2027-01-01T00:00:43Z
task: RELAY-gh2019-final-qa
reviewer: codex
status: Approved
reviewed-head: 8f6c95bad8a3445840a40bddef09157b9984d363
added-range: 20475+2868
added-sha256: 2c0c004d0c6064246158f8b97184ef92a052d40b3b0ed1dd2dfe9f4f0022fb91
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
