# RELAY · GH-2021 next-steps-mod merge suggestions off by default plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2027-01-01.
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
6. **Manual relay: commit only the relay file** (`relay(gh2021-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-2021-NEXT-STEPS-MERGE-OFF.md (the plan). Code it changes, read after the paraphrase: skills/2-daily/next-steps-mod/hooks/register.tsx, skills/2-daily/next-steps-mod/SKILL.md. Context: ARCHITECTURE.md (next-steps-mod row), skills/2-daily/start-day/SKILL.md ("No piecemeal merges"), skills/2-daily/merge-prepare/SKILL.md. Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/2021
- Reviewer: codex   ·   Producer: claude-a
- Started: 2027-01-01
- Definition of Done: Plan QA (before any code is written) for a policy-text change to the next-steps-mod Claude Code mod.

  **Step A — paraphrase first (GH-1414).** Read ONLY the plan doc first. Before opening any other file, write 2–5 sentences under **What this proposes**, 2–5 under **How the existing system works, per this document**, and a short **What it's not** (ground it in the plan's non_goals / "Not built"; label inference). Then state the input boundary you used ("plan doc only").

  **Step B — source-backed assessment.** Now read the issue and the source files. Operator's words: "modify the next steps mod so it also stops offering to merge PRs unless I explicitly ask about what PRs can be merged. That turns 'on' the PR merge suggestion mode. Otherwise the PR merge suggestion mode is turned off by default." Operator decisions, recorded in the plan: on for the rest of the session once asked; while off, no merge or post-merge steps in the block (prose may still say a PR is ready); any merge question or request (which PRs can merge / are ready, merge or land PR #N, /merge-prepare, /merge-cleanup) turns it on; prompt rule only, no stored state or command.

  Envelope: a local Claude Code mod (~160 lines of TSX); single operator; no threat model beyond "never auto-submit, never approve/block tool calls". No new tests (GH-831): verification is `claude plugin validate` and a small recorded `claude -p` sample under TESTS-RESULTS/. Do not ask for new machinery, suites, stored state or extra abstraction; the operator declined a command/toggle. Grade against commensurate complexity.

  Answer each by number, citing file:line:
  1. Are the recon claims grounded in the code at this HEAD (POLICY location and the two merge mentions, prompt.compose session scope and dedupe, no mode state, no other consumer of the policy text)?
  2. Does the proposed rule wording (plan "Steps" 1) implement all three operator decisions, and is it unambiguous enough for the model — e.g. is "a step that needs the merge first" clear, does "in this conversation" cover a later turn, and does the rule still allow a PR-ready statement in prose?
  3. Does moving PR #2004's batch wording under "while on" keep it consistent with start-day "No piecemeal merges" and merge-prepare?
  4. Does the new wording risk breaking the existing parse rule (line-start labels, Next: first, block last), the template literal (backticks, ${), or the Or:/Also: label rule?
  5. For each acceptance check: what prevents an unchanged mod from passing it, and where will the rejection be observed? Is the red control (current policy offers a merge on the same no-ask prompt) adequate, and are the sample thresholds and the later-turn check (--session-id then --resume) sound for a probabilistic model?
  6. Is the rating rationale (45/25/50/95) grounded, appeal neutral?

  Write VERDICT PASS (and STATUS: Approved) only if the plan is ready to implement as written.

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

**What this proposes**
The plan changes the mod's prompt policy so merge suggestions start off and turn on when the operator asks about PR readiness or merging, requests a merge/land, or invokes either named merge skill. Once enabled, suggestions remain enabled for that conversation, with batch merging retained; the skill description gains one sentence.

**How the existing system works, per this document**
The mod appends a fixed POLICY once per session through prompt.compose with a dedupe key. Its current candidate list and Or: example encourage merge suggestions; it has no stored mode, and the proposed behavior relies on the model reading conversation history.

**What it's not**
It does not add a toggle command, stored state, parser filtering, UI/type changes, new suites, or changes to the skills that perform merges. Inference: this is a model instruction rather than an enforced merge authorization boundary.

Input boundary: plan doc only. Source-backed assessment follows below.

swept file: yes

Reviewed the whole plan, register.tsx and SKILL.md, plus the named context and types. No additional pre-existing defect found in those two source files within this review. Review-only, reversible relay annotation; no implementation changes or execution qualification claimed.

1. [Pass] Recon is grounded: `hooks/register.tsx:29` defines POLICY; `:41–46` contains the two merge mentions; `:98–102` appends it with section-ID dedupe and session scope. `:26–27` stores steps/visibility, not merge mode; `:54` and `:59–77` do not implement merge policy. Strictly, “once per session” describes the section scope, not a once-only invocation of the callback. `SKILL.md:18–22` and `ARCHITECTURE.md:118` match the proposed scope. Graph coverage returned “project not found or not indexed”; source fallback command `rg -n 'next-steps-mod:policy|text: POLICY|# Next steps \(next-steps-mod\)|merge as-is vs apply|land the next batch from the open merge plan' skills utils relay-automation --glob '!**/CHANGELOG.md'` exited 0 and returned only register.tsx:29,42,45,101. This supports the bounded policy-text consumer claim, not an exhaustive proof about dynamic/external consumers.
2. [Pass] Plan `:100–106` implements the three decisions at `:51–56`, also matching issue #2021's fetched “Decisions” section. “Then on for the rest of the conversation” covers later turns; “a step that needs the merge first” is clarified by the parenthesized post-merge examples and the instruction to choose a step that does not need it. Explicit prose permission avoids banning PR-ready status reporting. The first list's “deploy” is subject to the subsequent conditional rule, so independent deployment remains possible. No stored toggle is required.
3. [Pass] Plan `:105–106` preserves the existing batch wording under the enabled mode. It remains consistent with start-day `SKILL.md:76–79` (sequence and acceptance) and merge-prepare `SKILL.md:160–182` (offer, exact selection, accepted cleanup). Enabling suggestions does not authorize execution: register.tsx `:49–50` still distinguishes work needing the operator's decision, and merge-prepare `:20–22` explicitly separates preparation from landing authority.
4. [Pass] The retained format rule at register.tsx `:51–52` still demands line-start labels, Next first, block last. Plan `:107` provides a merge-free mutually exclusive Or example, preserving label semantics at register.tsx `:45–46`; plan `:108` expressly excludes template-literal delimiters/interpolation. Parser and UI remain untouched (`:59–77`, `:113–160`). No planned syntax or parse-rule conflict found.
5. [Pass] Acceptance has distinct roles. Plan `:34` is a syntax/type regression check; the unchanged mod can pass it legitimately, and it does not establish changed behavior. Count diagnostics as specified at `:110`, not just exit/banner (LESSONS-LEARNED.md:344–348 records why). The behavior discriminator is `:35–37`: the same no-ask prompt must elicit forbidden steps from the old policy in at least 2/3 runs and none from the new in 3/3. An unchanged candidate behaving like that old control fails the candidate threshold; chance remains possible. Rejection is observed in the recorded answer blocks, manually graded per `:113–114`, including post-merge actions without merge keywords. Missing/empty blocks cannot satisfy “gets a block.” Ask samples at `:38–40` guard against simply suppressing all merges, and paired later-turn ask/no-ask histories distinguish remembered enablement from a fresh ask. `claude --help` (exit 0) describes `--session-id <uuid>` as “Use a specific session ID” and `--resume [value]` as “Resume a conversation by session ID or name”; the planned persistence method is supported. Use distinct fresh IDs per sample/history and the same later prompt as Acceptance requires; record exact prompts, IDs and old/new copies so the comparison can be inspected. These are adequate small acceptance samples, not statistical reliability evidence; `:119–123` already discloses probabilistic behavior, compaction and unsampled slash triggers. No future gate is assumed, and no model sample or validation command was executed here.
6. [Pass] Plan `:60–65` grounds priority/severity/effort in the requested annoyance, one-press consequence and small text scope; appeal is explicitly neutral at 50. Register.tsx `:120–122` and `:145` support the required button press rather than automatic merging. “Most sessions” and historical recurrence are rationale/context, not measured frequency established by this review; neither is needed to justify this operator-requested change.

**VERDICT: PASS**

**Basis:** Ready to implement as written for the stated local, prompt-only envelope. The plan specifies the operator's default, triggers, duration and off-mode scope without adding machinery, preserves existing formatting and batch policy, and provides a discriminatory red control with appropriately limited model-sample claims. Implementation and execution evidence remain the Producer's next work.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2027-01-01T18:02:40Z
task: RELAY-gh2021-plan-qa
reviewer: codex
status: Approved
reviewed-head: 7bf6e9979d0c738b09dbdfc96261ef04e85617f2
added-range: 12794+6190
added-sha256: 588c3148a539cb8b59eeb4281b78d42d19146967076df73f00ed7e5b52502a75
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
