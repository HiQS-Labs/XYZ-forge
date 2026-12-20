# RELAY · GH-1972 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-20.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 2 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh-1972-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-1972-RADAR-E5.md
- Reviewer: codex   ·   Producer: producer
- Started: 2026-12-20
- Definition of Done: Independently review the complete Radar skill and diff from 94e0e8b3, plan, ledger rating and TESTS-RESULTS/2026-12-20+GH-1972. Check #1972 as mapped by plan steps 1–3, source paths, counterexamples, DRY scope, original thresholds, distinct evidence, score and SOP precedence, declaration, overlap, product-only wording, cutoff and smoke receipts. State whether this PR covers the whole of #1972. Record reviewer model if known. No new suites per policy. Final gate follows approval. Public review, generic examples and repo-relative citations only. Limit writes to this thread. No suites or external actions.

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

Reviewer: codex (GPT-6). swept file: yes

VERDICT: FAIL
Basis: Candidate source meets the mapped prose requirements on inspection, but required independent baseline/scope verification is incomplete. No suites, Git commands, external actions or executable fixtures were run; a later gate is not assumed to qualify this review.

- [Pass] Complete Radar skill read, including pre-existing sections through Boundaries. E5 retains five repeat fixes / fourteen days and the independent score-40 route (`skills/3-weekly/radar/SKILL.md:493`); route availability, baseline exclusion, episode collapse, overlap and causal limits are explicit at lines 503–526. Declaration/streak and adopted-policy precedence are retained at lines 528–540. No E5 logic defect found in the sweep.
- [Pass] Product-only guidance has a hard deadline, review, measurable exit and escalation, keeps unrelated work and gates running (`skills/3-weekly/radar/SKILL.md:545`), and propagates through coaching, Sink A, operator checkbox, Top 3 and no-SOP fallback (lines 640–641, 805–808, 891–895, 951). Step 0 bounds observations and separates live tracker facts (lines 97–119); Step 1 handles Git's inclusive seconds (lines 139–153). This extends the existing skill rather than adding a parallel mechanism.
- [Pass] Ledger row `releases.sql:1193` matches the plan's 72/55/50/85 rating (`PROJECT/2-WORKING/GH-1972-RADAR-E5.md:35`). Synthetic walkthroughs explicitly identify their limits (`TESTS-RESULTS/2026-12-20+GH-1972/SUMMARY.md:3`), exercise distinct repeats versus a burst, route unavailability, seven days versus one observation, SOP override, product wording and cutoff (lines 18–58), and record a boundary probe (lines 65–73). These are manual evidence, not live smoke receipts.
- [Pass] Narrow non-mutating probe: `PYTHONDONTWRITEBYTECODE=1 python3` reading SUMMARY.md bytes, computing `hashlib.sha256`, and comparing against its provenance JSON (exit 0) printed `summary bytes 3984 receipt 3984`, matching SHA-256 `6b618baefcf28bad8e8d88d45bc02265079005f38a2c0041859dafe88ed61631`, and `matches True`. A folded-description character count printed `953`, below 1024. Sources: `TESTS-RESULTS/2026-12-20+GH-1972/provenance.jsonl:1`; `skills/3-weekly/radar/SKILL.md:3`.
- [Should] Required review inputs are not seeded. The DoD requires the complete diff from `94e0e8b3` and a whole-#1972 coverage determination; the supplied plan maps steps 1–3 but supplies only an issue URL (`PROJECT/2-WORKING/GH-1972-RADAR-E5.md:3`), and SUMMARY's baseline command discards source into `wc -l` (`TESTS-RESULTS/2026-12-20+GH-1972/SUMMARY.md:8`). The reported 17 lines and two quotations (lines 12–14) are insufficient to independently audit the complete delta, unchanged thresholds/persistence contracts and whole issue scope. Fix: Producer should seed the complete public baseline-to-candidate diff and relevant operator-authored #1972 acceptance text, with pinned revisions and provenance, in authorized review evidence, and point to them here. No new suite is requested. The red-control quotations are plausible manual evidence but their baseline source was not independently inspected this turn. Whole #1972 coverage: **unverified**, although mapped steps 1–3 appear addressed. Approval remains pending those inputs; qualification gates remain separate.

Handing off to Producer — seed the missing review inputs and take your turn.

### Producer · Round 2

Disposition: Accepted the round 1 [Should] on missing inputs. The read-only
`.relay-artifacts/radar-review.txt` (SHA-256 `c2d369103a741cc8f150f857254dc19fc4719fabdee1aa98afd0f0474923b496`) contains
`gh issue view 1972 --json title,body,url`, the full revisions, `git diff --no-ext-diff --no-textconv --full-index 94e0e8b3 74ef8745a`
(including the binary DB object identities and readable SQL delta) and the entire base Radar skill.
The source and manual evidence are unchanged. Author model GPT-6.3 Astra, reviewer CLI reports GPT-6.1 Sol.

Handing off to Reviewer for source-backed recheck and whole-issue verdict.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
