# RELAY · GH-1953 review-pr-xyz author-independence final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-17.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 2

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
6. **Manual relay: commit only the relay file** (`relay(gh-1953-review-pr-xyz-author-independence-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/review-pr-xyz/SKILL.md`. The change is commit `bd7ff5851` (`git show bd7ff5851`): 8 inserted lines, the new "Author-independence check (before any human routing)" bullet at the end of Super Mode §2.
- Issue: GH-1953 (`gh issue view 1953 --repo HiQS-Labs/XYZ-forge`). Origin: calibration GH-1952. A "blind human control" turned out to be the PR's own GitHub author, so the review was a blind self-review that could not count as a non-author approval.
- Operational envelope: documentation-only skill wording, landing through `/express --docs-only`. No scripts, no runtime, no new tests (GH-831). The change only NARROWS authority: it adds a check before human routing and grants nothing.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-17
- Definition of Done. Answer each question with a `file:line` citation:
  1. Does the new bullet state the check, its two identity sources (the PR `author.login` and the GitHub-linked commit authors), and a fail-closed outcome (a match OR an unresolvable login means self-review, which never satisfies a non-author or blind-control requirement)?
  2. Is the command it names, `gh pr view <PR#> --json author,commits`, valid? Both are real `gh pr view` JSON fields.
  3. Is it consistent with the rest of §2 (Human-Mandatory Floor and Human Baseline/Control routing, "non-author human approval(s)") and §3 tripwires, and with the Phase 0 intake that already fetches `author`? Does it conflict with, or duplicate, existing wording in this file or in `skills/2-daily/review-code-xyz/SKILL.md` Super Mode?
  4. Does it widen any execution authority (merge, delete, bypass, approve)? It must not.
  5. Is it commensurate: no machinery, no new suites, no over-specification?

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
Basis: The documentation closes the stated identity gap conservatively without adding execution authority. Whole-file sweep found no additional pre-existing defects.
swept file: yes

- [Pass] DoD 1 — `skills/2-daily/review-pr-xyz/SKILL.md:327–334` requires comparison with both PR `author.login` and GitHub-linked commit authors before naming/counting a human. “A match, or a login you cannot resolve” is self-review, never qualifying for non-author or blind-control requirements; label and reroute are explicit.
- [Pass] DoD 2 — Command at `skills/2-daily/review-pr-xyz/SKILL.md:331` is valid. Read-only probe `gh pr view --help` exited 0; decisive output: `JSON FIELDS` includes `author` and `commits`, and usage accepts a PR number. No live PR fetch is needed to establish field validity.
- [Pass] DoD 3 — Human-Mandatory routing (`skills/2-daily/review-pr-xyz/SKILL.md:305–310`), Baseline/Control and non-author override restrictions (`:311–316`), Phase 0 author/commit intake (`:75`, `:82`), and tripwires (`:336–346`) are consistent with the added check. `skills/2-daily/review-code-xyz/SKILL.md:540–559` governs model-family independence, and `:601–610` governs panel escalation; neither duplicates the new human GitHub-identity check.
- [Pass] DoD 4 — The new instruction only disqualifies/reroutes human reviews (`skills/2-daily/review-pr-xyz/SKILL.md:327–334`). Report-only prohibitions remain explicit at `:277–281` and `:376–380`; no merge, delete, bypass or GitHub approval authority is added.
- [Pass] DoD 5 — The bounded prose rule at `skills/2-daily/review-pr-xyz/SKILL.md:327–334` reuses existing metadata intake (`:75`, `:82`) and adds no machinery or suites. Manual decision-rule red controls, evaluated against its literal wording: reviewer login equal to PR author → reject; equal only to a linked commit author → reject; unresolved login → reject; resolved distinct login against resolved authors → this identity check permits counting, subject to existing policy. Removing the match/unresolved rejection would wrongly admit the first three cases. This is a wording/decision-table inspection, not a runtime or model-compliance test.

Verification limits: `gh issue view 1953 --repo HiQS-Labs/XYZ-forge` exited 1: `error connecting to api.github.com`. The live issue was not verified; scope was assessed against this relay's supplied Definition of Done and the seeded artifact. No forbidden suites, executable fixtures, git commands, or artifact edits were run; no later gate is assumed.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-18T00:35:25Z
task: RELAY-gh1953-final-codex
reviewer: codex
status: Approved
reviewed-head: b849e708eaa082c98e3b9867d08bbe08ecdbc3ea
added-range: 11128+2641
added-sha256: 39a0f9d7036b939c2b43e45de20487b93e9890e47da35806163f09fdadb47e81
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
