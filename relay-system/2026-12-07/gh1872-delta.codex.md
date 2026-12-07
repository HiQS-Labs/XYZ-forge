# RELAY · GH-1872 post-approval delta review
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-07.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 1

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
6. **Manual relay: commit only the relay file** (`relay(gh-1872-post-approval-delta-review): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/3-weekly/radar/SKILL.md`
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-07
- Definition of Done: the post-approval delta is consistent with the rest of the file and with issue HiQS-Labs/XYZ-forge#1872.

### Context for the Reviewer

Restricted review, not a new general audit. The full file was reviewed and Approved in relay-system/2026-12-07/gh1872.codex.md at commit 39902f556. After that approval, a bot review on the pull request raised four comments; this candidate (commit 6cb1b6836) changes one paragraph of the skill in response. Review only that delta and regressions it directly causes.

The delta, in the "Top 3 — highest-impact improvements" paragraph of Step 5:

1. When Step 2c's declaration rule is met, the CI churn proposal is Top 3 item 1 "shortened to one sentence that points to the report; the full Step 2c wording stays in the reply and Sink A." Reason: Step 2c requires a multi-sentence proposal printed exactly, Step 4.2 makes it the first action item, and the Top 3 rule required each item to be one sentence.
2. "A code fix that was not checked against the code keeps Step 2's label `hypothesis, not checked against code`." Reason: Step 2 allows an unverified fix to be printed with that label, and the Top 3 rule did not say the label carries over. Quick wins still excludes unverified items.

Also changed, outside the skill: the plan doc's status table and acceptance item 4 now describe the delivered scope, and the walkthrough SUMMARY records the PR review. A third bot comment asked for effort, complexity, risk and phases frontmatter on the plan doc; it is declined because that rule covers medium-large tasks.

Operational envelope: instruction text read by an LLM agent that writes one GitHub issue body per run. No new tests or machinery (AGENTS.md, GH-831). Write only to this relay file.

Questions:

1. Does the delta remove the conflict between Step 2c's "print exactly" wording, Step 4.2 and the one-sentence Top 3 item, without weakening Step 2c's requirement in the reply and Sink A? Cite lines.
2. Is the hypothesis-label sentence consistent with Step 2 "Verify before naming a fix" and with the Quick wins rule?
3. Does the delta contradict anything else in the file or introduce a new write, confirmation or execution path?

Set STATUS to Approved if it passes.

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

swept file: no
VERDICT: PASS
Basis: Restricted post-approval review of `6cb1b6836` against `39902f556`. The Step 5 edit preserves the full CI proposal, carries the Step 2 evidence label into the checklist, and satisfies the issue's layout and publication requirements. The prior relay records the whole-file sweep. This turn covered the edited paragraph and the rules it refers to.

- [Pass] Both declaration cases keep the full prescribed proposal as the reply's first action item and in Sink A (`skills/3-weekly/radar/SKILL.md:463–474,554–561,717–719`). Sink B's Top 3 uses the same proposal as item 1 in one sentence with a report pointer (:792–797). The below-threshold and open-recovery cases keep their own Step 2c wording (:475–476).
- [Pass] Step 2 labels a proposed fix a hypothesis when a required check cannot be shown. The Top 3 item carries the existing label and still needs evidence and a completion condition. Quick wins requires verification in full, so the hypothesis stays out of that list (`skills/3-weekly/radar/SKILL.md:351–358,783–801`).
- [Nit] At `skills/3-weekly/radar/SKILL.md:798–799`, “was not checked against the code” could read as only the wholly unchecked case. If the trunk file was inspected but the post-window fix check could not be shown, Step 2 still assigns the label (:351–358). An explicit “Keep Step 2's hypothesis label whenever Step 2 assigns it” would make partial verification equally clear.
- [Pass] The change is consistent with [issue #1872](https://github.com/HiQS-Labs/XYZ-forge/issues/1872). Sink B still opens with the plain-language overview and ends with the two cited checklists. A clean run skips publication, publication still has one confirmation, and the CI action is a proposal for the operator (`skills/3-weekly/radar/SKILL.md:48–67,624–626,672–681,768–804,835–838`). No directly caused regression or additional pre-existing defect surfaced within the reviewed scope.
- [Pass] The read-only object comparison `python3 "$TMPDIR/read_delta.py"` exited 0. It hash-checked loose commit, tree and blob objects and matched the four changed blobs to the seeded files. The decisive skill output was `seeded file matches candidate: skills/3-weekly/radar/SKILL.md` and `hunks: @@ -794,4 +794,7 @@`. The other paths were the plan status and acceptance text, the walkthrough summary, and the earlier relay's approval and attestation (`PROJECT/2-WORKING/GH-1872-RADAR-ISSUE-TLDR.md:19,34`, `TESTS-RESULTS/2026-12-07+GH-1872/SUMMARY.md:15–16`, `relay-system/2026-12-07/gh1872.codex.md:221–261`).

Verification was editorial and read-only. No live issue publication, suite, or reviewer phase gate ran.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-07T22:42:17Z
task: RELAY-gh1872-delta-qa
reviewer: codex
status: Approved
reviewed-head: f22227f2b346481d771387260e3c529ff5c4643e
added-range: 10879+2766
added-sha256: bfc056b1a78d8ac7d3a2a4f97d11ce07e395f0a1626d61aafa9e1804a04bff51
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
