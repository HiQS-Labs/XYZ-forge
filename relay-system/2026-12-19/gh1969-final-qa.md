# RELAY · GH-1969 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-19.
-->

NEXT: Reviewer
STATUS: Open
ROUND: 1 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1969-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/end-session-xyz/SKILL.md` (new skill), with `ARCHITECTURE.md` (one Skills Index row), `skills/1-hourly/current-session/SKILL.md` (one Neighbours pointer), the plan `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md` and the evidence folder `TESTS-RESULTS/2026-12-19+GH-1969/`. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1969
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Definition of Done: every `## Acceptance` item of #1969 (transcribed below) is met by the committed files; the skill matches the plan approved in `relay-system/2026-12-19/gh1969-plan-qa.md` or each deviation is recorded in the plan; no script, database, scheduler, new test suite or second writer was added (GH-831); no instruction licenses a comment, body edit or removal that `AGENTS.md`, `WORKTREE-SAFETY.md` or `current-session`'s Target authorization forbids; the retained evidence supports each claim made about it; the PRS rating still fits.

### Review packet (final QA)

**Change set against base `1927cb730` (no other tracked file changed):**

| Path | Change |
|---|---|
| `skills/2-daily/end-session-xyz/SKILL.md` | new, 187 lines |
| `ARCHITECTURE.md` | one `2-daily` Skills Index row after `daily-planner` |
| `skills/1-hourly/current-session/SKILL.md` | Neighbours paragraph gains one pointer; frontmatter untouched |
| `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md` | the plan, with results, deviations and Lessons Learned |
| `TESTS-RESULTS/2026-12-19+GH-1969/` | walkthrough receipt: `SUMMARY.md`, `provenance.jsonl`, scenario, questions, round 3 replies, mutation diffs, text deltas |
| `relay-system/2026-12-19/gh1969-plan-qa.md`, this file | relay threads |
| `releases.db`, `releases.sql` | ledger row `rmi-01MA8695XF2R0B1SSNT8HB89G8` for #1969, written by the `releases_app.py` CLI only |

**#1969 `## Acceptance`, transcribed:**

- A1. The skill file exists, Markdown-only (no scripts, DB, scheduler or new test suite); `description` is at most 1,024 chars and 150 words.
- A2. The skill runs the six operator steps in a stated order, each delegated to its existing owner: save the list (`todo-list`) and settle authority (`advance`); compact plain-English recap (`current-session` Part 1); 2-3 sentence project fit; done check for tasks and doc updates (`close-the-loop`); GitHub remediation of results, findings, next steps (`current-session` Part 2) and checklists; retirement of session checkouts whose work is on origin.
- A3. Authority is stated once up front, foreseeable missing grants are bundled into a single question before the first write, and `--preview` / "report only" performs zero writes and zero removals.
- A4. Checklist ticks are evidence-bound and leave script-owned checklists to their owner.
- A5. Checkout retirement is session-scoped: existing routes only, no force, no manual recursive removal, preserve on refusal or doubt, primary and peer checkouts untouched.
- A6. One GitHub writer per target: a single run never leaves both a `current-session update` and a `todo-list closeout` comment carrying the same content on one issue.
- A7. The skill never merges, deploys, promotes, closes/reopens/relabels or creates issues.
- A8. `ARCHITECTURE.md` Skills Index has the `2-daily` row; neighbour skills get a reciprocal pointer only where a reader would otherwise pick the wrong skill, with description limits re-verified.
- A9. Codex plan QA and final QA Approved, a smoke walkthrough (main path plus one adjacent path) recorded under `TESTS-RESULTS/` with `provenance.jsonl`, and the repo gates green on the final commit.

Operator ask 5 in the issue reads "tear down worktree and clone folders whose work is already on origin in a branch or PR". The plan's decision 3 delivers the PR and landed cases and **preserves** a branch on origin with no PR (plan QA finding F1, `WORKTREE-SAFETY.md` section 7). The author's position: ask 5 is partly met, so the PR will write `Refs #1969` and leave the issue open for that operator decision.

**Sources to read:** the artifact files above; `skills/2-daily/todo-list/SKILL.md`, `skills/2-daily/advance/SKILL.md`, `skills/2-daily/close-the-loop/SKILL.md`, `skills/1-hourly/handsfree/SKILL.md`, `skills/2-daily/merge-cleanup/SKILL.md` (targeted retirement, `--teardown-only`, `--prefix`, `--primary`), `skills/1-hourly/start-task/SKILL.md` (Step 9), `WORKTREE-SAFETY.md`, `AGENTS.md` (Danger list, No new tests), `PROJECT/PDDA.md` ("Closing an issue at merge"), `skills/README.md`.

**Questions. Answer each, citing `file:line`:**

1. **Acceptance map.** For A1-A9, is each met by the committed text? State in one explicit sentence whether this change covers the whole of #1969, and whether you agree that operator ask 5 is only partly met.
2. **Plan conformance.** Does the skill match design decisions 1-3 and implementation steps 1-6 of the plan? Are the recorded deviations acceptable as recorded: 187 lines against an approved "100-150"; a separate fresh reader per copy; six wording changes after round 3 that no reader walked; `validate.sh --auto` run with an explicit range?
3. **Neighbour fidelity.** Does every delegation name something that exists in its owner (a section, a mode, a flag, a receipt word)? Where the skill contradicts an owner, does it say so as an override? Name any sentence an agent could not follow because the owner has no such thing.
4. **Safety.** Is there any path through Steps 4-5 that yields a comment, a body edit or a removal forbidden by `AGENTS.md`, `WORKTREE-SAFETY.md` or `current-session`'s Target authorization? In particular: is "run `--execute` only when the preview shows the candidate as the only non-primary row" enough for the `--teardown-only --prefix` route, and can any listed hold be bypassed by a route?
5. **Authority.** Is every write and removal sourced from the operator's invocation of this skill and none from `advance`? Is the one bundled question coherent with `todo-list` starting immediately? Does preview make zero writes of any kind?
6. **Evidence honesty.** What prevents an unchanged or broken skill from being reported as delivered, and where is the observed rejection? Check `round3-mutation.diff` against `round3-mutated-reply.md`: do the two named criteria fail there and pass in `round3-final-reply.md`? Is any claim in `SUMMARY.md` unsupported by a file in the folder? Are the summarised rounds 1-2 and the six unwalked changes labelled for what they are?
7. **GH-831 and privacy.** Is there any new test suite, `validate.sh` entry, script or gate machinery? Any absolute local path, credential or private transcript in a committed file?
8. **Discovery.** Does the description tell an agent when to use this skill and when a neighbour fits better? Is the index row placed correctly, and is `current-session`'s frontmatter byte-identical to base?
9. **Rating.** Does `60/25/50/80` still fit what was built?
10. **Commensurate complexity.** Is anything over-built for a Markdown sequencer, or left so open that each run would have to improvise it?

**Gate evidence already recorded** (`TESTS-RESULTS/2026-12-19+GH-1969/SUMMARY.md`, "Gates"): `utils/pdda/pdda.sh run` exit 0 with no errors; `./validate.sh --auto origin/development..HEAD` exit 0, tier 1 docs-only, GREEN. The push hook reruns its route on the final commit.

**Operational envelope:** a Markdown-only skill run by one agent in one operator's local session against that operator's own repositories. Grade against #1969, commensurate complexity (ponytail) and XYZ-forge's own safety rules. Do not ask for scripts, databases, schedulers, sweep models or new test suites. A new test file or registry entry in this change would itself be a finding.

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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
